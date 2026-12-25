"""Train the flood GRU (FLD1) on real CWC river levels from Uttarakhand stations.

Data: ai/downloaders/download_cwc_levels.py (India-WRIS 15-min water levels + ERA5 hourly rain).
The model sees the last 2.5 h (10 steps of 15 min) and predicts how much the water will rise or fall over
the next 75 min (5 steps), plus the chance of a rapid rise (RISE_M or more). Levels are used RELATIVE to
the current level, so the same model works at any river or at the node's own sensor height.

Trained on the 2023-2024 monsoons, epochs picked on early 2025, then refit through July 2025.
Late 2025 calibrates rapid-rise probabilities. The 2026 monsoon is for evaluation only. Its job is the warning,
so it is saved only if it spots rapid rises better than "no change" and "trend of the last hour" and its level
forecast on moving water is within 5% of the better of the two (15-75 min ahead, persistence is hard to beat).
Outputs: models/flood_gru.pth, models/flood_gru_scaler.json
"""
import argparse
import glob
import json
import os
import sys

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from numpy.lib.stride_tricks import sliding_window_view
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from ai.model_gru import DisasterGRUForecaster

DATA = os.path.join(ROOT, "data", "flood")
MODELS = os.path.join(ROOT, "models")
STEP_MIN, HIST, AHEAD = 15, 10, 5
RISE_M = 0.5        # a rise of this much within 75 min counts as a rapid rise
VAL_YEAR, TEST_YEAR = 2025, 2026
CAL_START = pd.Timestamp(VAL_YEAR, 8, 1)
FEATURES = ["dlevel_m", "rain_1h_mm", "rain_24h_mm"]
SCALE = {"dlevel_m": (-2.0, 2.0), "rain_1h_mm": (0.0, 30.0), "rain_24h_mm": (0.0, 200.0)}
torch.manual_seed(42)
np.random.seed(42)


REGULATED = {"AG6-1111"}  # Koteshwar, just below Koteshwar dam: its level follows turbine releases, not rain
MAX_STEP_M = 2.0  # no river here moves this much in 15 min; a bigger jump is the gauge changing its datum


def clean(s):
    """Raw readings of one gauge -> 15-min levels, minus the faults found in the CWC feed: other quantities
    filed as the level (12-14 = battery volts, 1005 = air pressure), days logged in whole metres (all of 2023),
    one-reading spikes, stuck sensors (same value for over a day) and datum jumps (Marchula_1 moves by 200 m)."""
    s = s.sort_index()
    s = s[(s - s.rolling("1D", center=True).median()).abs() < 20]
    whole = (s.round(2) % 1 == 0).groupby(s.index.date).transform("mean")
    s = s[whole.values < 0.5]
    s = s.resample(f"{STEP_MIN}min").mean()
    up, down = s - s.shift(1), s - s.shift(-1)
    s[(up.abs() > 1.0) & (down.abs() > 1.0) & (np.sign(up) == np.sign(down))] = np.nan
    run = s.diff().ne(0).cumsum()
    s[s.groupby(run).transform("size") > 96] = np.nan
    s[s.diff().abs() > MAX_STEP_M] = np.nan  # break the series there; each side stays usable as changes
    return s


def station_windows(code, levels, rain_hourly):
    s = clean(levels.set_index("time").level_m)
    # A missing hour or a seasonal break must invalidate the rolling 24-hour sum.
    r = rain_hourly.set_index("time").rain_mm.sort_index().asfreq("h")
    # Open-Meteo's hourly value at HH:00 is the rain of the hour before it: use the last finished hour.
    hour = s.index.floor("h")
    r1 = r.reindex(hour).values
    r24 = r.rolling(24, min_periods=24).sum().reindex(hour).values
    lv = s.values
    w = sliding_window_view(np.column_stack([lv, r1, r24]), HIST + AHEAD, axis=0)  # (n, 3, 15)
    # Future rain is neither an input nor a target. Don't select samples by its availability.
    ok = np.isfinite(w[:, :, :HIST]).all(axis=(1, 2)) & np.isfinite(w[:, 0, HIST:]).all(axis=1)
    w, t_now = w[ok], s.index[HIST - 1:len(s) - AHEAD][ok]
    now = w[:, 0, HIST - 1:HIST]
    x = np.stack([w[:, 0, :HIST] - now, w[:, 1, :HIST], w[:, 2, :HIST]], axis=2)   # (n, 10, 3)
    y = w[:, 0, HIST:] - now                                                       # (n, 5)
    return x.astype(np.float32), y.astype(np.float32), t_now.to_numpy(), np.full(len(x), code)


def load():
    stations = pd.read_csv(os.path.join(DATA, "cwc_stations.csv"))
    stations = stations[~stations.station_code.isin(REGULATED)]
    lv = pd.concat(pd.read_csv(p) for p in glob.glob(os.path.join(DATA, "cwc_raw", "*.csv")))
    lv = lv[lv.station_code.isin(stations.station_code) & (lv.level_m > 0) & (lv.level_m < 9999)]  # 99999.99 = no data
    lv["time"] = pd.to_datetime(lv.time)
    lv = lv.groupby(["station_code", "time"], as_index=False).level_m.mean()
    rain = pd.concat(pd.read_csv(p) for p in glob.glob(os.path.join(DATA, "rain", "*.csv")))
    rain["time"] = pd.to_datetime(rain.time)
    parts = []
    for code, g in lv.groupby("station_code"):
        parts.append(station_windows(code, g, rain[rain.station_code == code]))
        n = len(parts[-1][0])
        print(f"  {code:14s} {stations.set_index('station_code').station_name[code]:18s} windows {n:7d}  "
              f"rapid rises {int((parts[-1][1].max(1) >= RISE_M).sum()):5d}")
    x, y, times, code = (np.concatenate(p) for p in zip(*parts))
    return x, y, times, code, stations


def split_windows(times):
    """Keep entire windows on one side of the cut, including rain lookback and future labels."""
    times = pd.DatetimeIndex(times)
    start = times - pd.Timedelta(minutes=(HIST - 1) * STEP_MIN) - pd.Timedelta(hours=24)
    end = times + pd.Timedelta(minutes=AHEAD * STEP_MIN)
    train = end.year < VAL_YEAR
    validation = (start.year == VAL_YEAR) & (end < CAL_START)
    calibration = (start >= CAL_START) & (end.year == VAL_YEAR)
    test = (start.year == TEST_YEAR) & (end.year == TEST_YEAR)
    return train, validation, calibration, test


def logits(scores):
    p = np.clip(scores.astype(float), 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p))[:, None]


def norm(x):
    out = x.copy()
    for i, f in enumerate(FEATURES):
        lo, hi = SCALE[f]
        out[..., i] = (x[..., i] - lo) / (hi - lo)
    return out


def to_level(p):
    lo, hi = SCALE["dlevel_m"]
    return p * (hi - lo) + lo


def train(x, y, epochs, x_val=None, y_val=None):
    """Busy-river windows are rare and are what matters: keep all of them and a quarter of the calm ones. The calm
    ones count 4x in the level loss, so the model does not learn to expect movement that is not there."""
    busy = (np.abs(y).max(1) >= 0.1) | (np.abs(x[:, :, 0]).max(1) >= 0.1)
    keep = busy | (np.random.rand(len(x)) < 0.25)
    cw = torch.tensor(np.where(busy[keep], 1.0, 4.0), dtype=torch.float32)[:, None]
    cw = cw / cw.mean()
    xt = torch.tensor(norm(x[keep]))
    lo, hi = SCALE["dlevel_m"]
    yt = torch.tensor((y[keep] - lo) / (hi - lo))
    rt = torch.tensor((y[keep].max(1) >= RISE_M).astype(np.float32))[:, None]
    model = DisasterGRUForecaster(input_dim=len(FEATURES), hidden_dim=64, num_layers=2, forecast_steps=AHEAD)
    opt = torch.optim.Adam(model.parameters(), lr=2e-3)
    pos_w = float((1 - rt.mean()) / max(rt.mean(), 1e-4))
    history = []
    for ep in range(epochs):
        model.train()
        for idx in torch.randperm(len(xt)).split(512):
            pr, pk = model(xt[idx])
            w = 1 + (pos_w ** 0.5 - 1) * rt[idx]
            loss = (nn.functional.smooth_l1_loss(pr, yt[idx], beta=0.02, reduction="none") * cw[idx]).mean() + \
                0.2 * (nn.functional.binary_cross_entropy(pk, rt[idx], reduction="none") * w).mean()
            opt.zero_grad()
            loss.backward()
            opt.step()
        if x_val is not None:
            pred, _ = predict(model, x_val)
            moving = np.abs(y_val).max(1) >= 0.2
            history.append(float(np.abs(pred - y_val)[moving].mean()))
            print(f"    epoch {ep + 1:2d}  validation MAE on moving water {history[-1]:.3f} m", flush=True)
    return model, history


def predict(model, x):
    model.eval()
    with torch.no_grad():
        outs = [model(torch.tensor(norm(c))) for c in np.array_split(x, max(1, len(x) // 20000))]
    return to_level(torch.cat([o[0] for o in outs]).numpy()), torch.cat([o[1] for o in outs]).numpy()[:, 0]


def report(name, pred, y, risk_score):
    moving = np.abs(y).max(1) >= 0.2
    rise = y.max(1) >= RISE_M
    out = {"mae_all_m": [round(float(v), 3) for v in np.abs(pred - y).mean(0)],
           "mae_moving_m": [round(float(v), 3) for v in np.abs(pred - y)[moving].mean(0)],
           "rapid_rise_auc": round(float(roc_auc_score(rise, risk_score)), 3),
           "rapid_rise_ap": round(float(average_precision_score(rise, risk_score)), 4)}
    print(f"  {name:22s} MAE all {out['mae_all_m']}  moving {out['mae_moving_m']}  "
          f"rise-AUC {out['rapid_rise_auc']}  average precision {out['rapid_rise_ap']}")
    return out


def evaluate(model, xt, yt, calibration):
    slope = (xt[:, -1, 0] - xt[:, -5, 0]) / 4  # metres per step over the last hour
    trend = slope[:, None] * np.arange(1, AHEAD + 1)
    pred, risk = predict(model, xt)
    res = {"no_change": report("no change (persistence)", np.zeros_like(yt), yt, np.zeros(len(yt))),
           "trend": report("trend of last hour", trend, yt, trend.max(1)),
           "gru": report("GRU (real data)", pred, yt, risk)}
    rise_t = yt.max(1) >= RISE_M
    a, b = calibration
    calibrated = 1 / (1 + np.exp(-(a * logits(risk).ravel() + b)))
    res["gru"]["brier_raw"] = float(brier_score_loss(rise_t, risk))
    res["gru"]["brier_calibrated"] = float(brier_score_loss(rise_t, calibrated))
    print("Brier score (lower is better):", res["gru"]["brier_raw"], "after calibration:",
          res["gru"]["brier_calibrated"])
    return res


def main(evaluate_only=False):
    x, y, times, code, stations = load()
    print(f"windows: {len(x)} | rapid rises (>= {RISE_M} m in 75 min): {int((y.max(1) >= RISE_M).sum())}")
    tr, va, ca, te = split_windows(times)
    counts = {}
    for name, mask in zip(("train", "validation", "calibration", "test"), (tr, va, ca, te)):
        rises = y[mask].max(1) >= RISE_M
        counts[name] = {"windows": len(rises), "rapid_rises": int(rises.sum())}
        print(name, counts[name])
        if (not evaluate_only or name == "test") and (not rises.any() or rises.all()):
            sys.exit(f"[STOP] {name} needs both rapid rises and non-events; model not saved")
    if evaluate_only:
        with open(os.path.join(MODELS, "flood_gru_scaler.json")) as f:
            meta = json.load(f)
        if meta.get("features") != FEATURES or not meta.get("rise_calibration"):
            sys.exit("[STOP] Expected the calibrated CWC flood model")
        if meta.get("rise_calibration_fit_on") == f"{TEST_YEAR} monsoon":
            print("Caution: probability calibration used this test season. Brier score is in-sample for calibration.")
        model = DisasterGRUForecaster(input_dim=len(FEATURES), forecast_steps=AHEAD)
        model.load_state_dict(torch.load(os.path.join(MODELS, "flood_gru.pth"), map_location="cpu", weights_only=True))
        evaluate(model, x[te], y[te], meta["rise_calibration"])
        return
    print(f"1) choosing epochs on {VAL_YEAR} before {CAL_START.date()}")
    _, hist = train(x[tr], y[tr], 25, x[va], y[va])
    best_ep = int(np.argmin(hist)) + 1
    print(f"2) refitting before {CAL_START.date()} for {best_ep} epochs")
    model, _ = train(x[tr | va], y[tr | va], best_ep)

    print(f"3) calibrating on the rest of {VAL_YEAR}")
    _, cal_risk = predict(model, x[ca])
    cal = LogisticRegression().fit(logits(cal_risk), y[ca].max(1) >= RISE_M)
    if cal.coef_[0, 0] <= 0:
        sys.exit("[STOP] calibration would reverse risk ranking; model not saved")
    print(f"4) testing on the {TEST_YEAR} monsoon")
    calibration = [float(cal.coef_[0, 0]), float(cal.intercept_[0])]
    res = evaluate(model, x[te], y[te], calibration)

    rise_ok = (res["gru"]["rapid_rise_auc"] or 0) > max(0.5, res["trend"]["rapid_rise_auc"] or 0)
    level_ok = np.mean(res["gru"]["mae_moving_m"]) <= 1.05 * min(np.mean(res["no_change"]["mae_moving_m"]),
                                                               np.mean(res["trend"]["mae_moving_m"]))
    if not (rise_ok and level_ok):
        sys.exit(f"[STOP] rapid-rise warning better: {rise_ok}, level forecast within 5%: {level_ok}; model not saved")
    os.makedirs(MODELS, exist_ok=True)
    torch.save(model.state_dict(), os.path.join(MODELS, "flood_gru.pth"))
    meta = {"features": FEATURES, "min": {f: SCALE[f][0] for f in FEATURES}, "max": {f: SCALE[f][1] for f in FEATURES},
            "target": "dlevel_m", "target_min": SCALE["dlevel_m"][0], "target_max": SCALE["dlevel_m"][1],
            "relative": True, "step_min": STEP_MIN, "rapid_rise_m": RISE_M, "epochs": best_ep,
            "rise_calibration": calibration,
            "rise_calibration_fit_on": f"Aug-Oct {VAL_YEAR}", "split_counts": counts,
            "test": f"{TEST_YEAR} monsoon", "metrics": res, "windows": int(len(x)),
            "stations": stations[["station_code", "station_name", "state"]].values.tolist(),
            "data": "CWC 15-min river levels from India-WRIS + ERA5 hourly rain via Open-Meteo"}
    with open(os.path.join(MODELS, "flood_gru_scaler.json"), "w") as f:
        json.dump(meta, f, indent=2)
    print(f"[SAVED] {MODELS}: flood_gru.pth + flood_gru_scaler.json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train or evaluate the CWC flood GRU")
    parser.add_argument("--data-dir", default=DATA, help="CWC station list, cwc_raw/ and rain/ directory")
    parser.add_argument("--model-dir", default=MODELS, help="Directory for weights and scaler metadata")
    parser.add_argument("--evaluate-only", action="store_true", help="Score existing weights without writing files")
    args = parser.parse_args()
    DATA, MODELS = args.data_dir, args.model_dir
    main(args.evaluate_only)
