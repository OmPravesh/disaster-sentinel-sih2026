"""Pull every number the real-data series (data1-data4) shows from the project's own data and models.

Run once from the repo root with the project's .venv (it needs data/ from the downloaders and models/):
    .venv/bin/python media/math_explainer/realdata_extract.py
Writes media/math_explainer/realdata.json, which the scenes read. Nothing in the videos is typed in by hand.
"""
import glob
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from sklearn.metrics import roc_auc_score, roc_curve

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from ai.downloaders.uttarakhand import boundary, in_uttarakhand  # noqa: E402
from ai.model_gru import DisasterGRUForecaster  # noqa: E402
import ai.train_flood_real as FL  # noqa: E402
import ai.train_landslide_real as LS  # noqa: E402
import ai.train_fire_real as FI  # noqa: E402

DATA, MODELS = ROOT / "data", ROOT / "models"
OUT = Path(__file__).resolve().parent / "realdata.json"
R = {}


def r3(a):
    return [round(float(v), 3) for v in a]


def roc_pts(y, score, n=81):
    """ROC curve resampled on an even false-alarm grid (enough to draw it), plus its area."""
    fpr, tpr, _ = roc_curve(y, score)
    grid = np.linspace(0, 1, n)
    return {"fpr": r3(grid), "tpr": r3(np.interp(grid, fpr, tpr)), "auc": round(float(roc_auc_score(y, score)), 3)}


# ── map ────────────────────────────────────────────────────────────────────────────────
ring = np.asarray(boundary())
st = pd.read_csv(DATA / "flood" / "cwc_stations.csv")
cells = pd.read_csv(DATA / "fire" / "cells.csv")
glc = pd.read_csv(DATA / "landslide" / "glc_india.csv")
uk = glc[in_uttarakhand(glc.lat.values, glc.lon.values)]
box = glc.lat.between(28.7, 31.5) & glc.lon.between(77.5, 81.1)  # download_fire_events.BOX, the quick first cut
box_only = glc[box & ~in_uttarakhand(glc.lat.values, glc.lon.values)]
R["map"] = {
    "boundary": [[round(float(x), 3), round(float(y), 3)] for x, y in ring[::3]],
    "stations": [{"code": c, "name": n, "district": d, "lat": la, "lon": lo, "kind": k}
                 for c, n, d, la, lo, k in zip(st.station_code, st.station_name, st.district, st.lat, st.lon, st.datatype)],
    "nodes": {"FLD1": [30.0869, 78.2676, "Rishikesh"], "SLD2": [30.3844, 79.2811, "Chamoli"], "FIR3": [29.62, 79.68, "Almora"]},
    "fire_cells": [[float(a), float(b), int(f)] for a, b, f in zip(cells.cell_lat, cells.cell_lon, cells.fires)],
    "landslides": [[round(float(a), 3), round(float(b), 3), d] for a, b, d in zip(uk.lat, uk.lon, uk.date)],
}
assert len(R["map"]["stations"]) == 7 and len(R["map"]["fire_cells"]) == 14

# ── fire detections (NASA FIRMS, VIIRS S-NPP) ──────────────────────────────────────────
f = pd.concat(pd.read_csv(p) for p in sorted(glob.glob(str(DATA / "fire" / "firms_*.csv"))))
ist = (pd.to_datetime(f.date) + pd.to_timedelta(f.time_utc // 100, unit="h")
       + pd.to_timedelta(f.time_utc % 100, unit="m") + pd.Timedelta(hours=5, minutes=30))
fm = json.loads((MODELS / "fire_danger_model.json").read_text())
f24 = f[f.date.str.startswith("2024")].sort_values("frp")
R["fire"] = {
    "per_year": {int(y): int(n) for y, n in f.groupby(pd.to_datetime(f.date).dt.year).size().items()},
    "total": int(len(f)),
    "in_cells": int(cells.fires.sum()),
    "hour_ist": [int((ist.dt.hour == h).sum()) for h in range(24)],
    "per_month": [int((ist.dt.month == mo).sum()) for mo in range(1, 13)],
    "frp_mw": {"median": round(float(f.frp.median()), 1), "p99": round(float(f.frp.quantile(0.99)), 1), "max": round(float(f.frp.max()), 1)},
    "confidence": {k: int(v) for k, v in f.confidence.value_counts().items()},
    "sample": f24.iloc[[len(f24) // 2, -1]].astype(str).values.tolist(),  # a typical and the strongest 2024 fire
    "columns": list(f.columns),
    "rows": fm["rows"], "metrics": fm["metrics"], "features": fm["features"], "warning_index": fm["warning_index"],
}
assert sum(R["fire"]["per_year"].values()) == len(f)
fs = f.sample(4000, random_state=0)  # a fixed random sample of real detections, for the map scenes
R["map"]["fire_points"] = [[round(float(a), 3), round(float(b), 3)] for a, b in zip(fs.lat, fs.lon)]

# ── landslides (NASA Global Landslide Catalog) ─────────────────────────────────────────
lm = json.loads((MODELS / "landslide_rain_model.json").read_text())
lmodel = __import__("joblib").load(MODELS / "landslide_rain_model.joblib")
R["landslide"] = {
    "india_events": int(len(glc)), "uk_events": int(len(uk)),
    "in_box": int(box.sum()), "box_not_state": [[round(float(a), 3), round(float(b), 3)] for a, b in zip(box_only.lat, box_only.lon)],
    "uk_per_year": {int(y): int(n) for y, n in pd.to_datetime(uk.date).dt.year.value_counts().sort_index().items()},
    "uk_per_month": [int((pd.to_datetime(uk.date).dt.month == mo).sum()) for mo in range(1, 13)],
    "uk_accuracy": {k: int(v) for k, v in uk.accuracy.value_counts().items()},
    "uk_trigger": {k: int(v) for k, v in uk.trigger.value_counts().items()},
    "windows": len(glob.glob(str(DATA / "landslide" / "wx" / "*.csv"))),
    "rows": lm["rows"], "metrics": lm["metrics"], "features": lm["features"], "warning_index": lm["warning_index"],
    "coef": dict(zip(lm["features"], r3(lmodel[-1].coef_[0]))),
}

# ── river levels (CWC via India-WRIS): raw faults and what each cleaning step removes ───
raw = pd.concat(pd.read_csv(p) for p in glob.glob(str(DATA / "flood" / "cwc_raw" / "*.csv")))
raw["time"] = pd.to_datetime(raw.time)
u = raw[raw.station_code == "73DA46AE"].level_m.dropna()
u = u[(u > 0) & (u < 9999)]  # without its 5 zeros (sentinels)
RAW = {"rows": int(len(raw)), "empty": int(raw.level_m.isna().sum()), "first": str(raw.time.min()), "last": str(raw.time.max()),
       "per_station": {c: int(n) for c, n in raw.station_code.value_counts().items()},
       # 12.0-14.4 is a lead-acid battery's range, read as a level at gauges whose river sits hundreds of metres up
       "battery_like": {c: int(n) for c, n in raw[raw.level_m.between(11.9, 14.5)].station_code.value_counts().items()},
       "ukhimath_scales": {"near_3_m": int((u < 50).sum()), "near_1000_m": int((u > 900).sum())}}
raw = raw.groupby(["station_code", "time"], as_index=False).level_m.mean().sort_values(["station_code", "time"])
names = dict(zip(st.station_code, st.station_name))


def clean_counted(s, ev=None, jumps=True):
    """FL.clean step by step, counting what each step removes (checked against FL.clean below).
    ev (a dict) collects what each rule caught; jumps=False skips the jump rule, to price it."""
    n = {"readings": int(len(s))}
    s = s.sort_index()
    keep = (s - s.rolling("1D", center=True).median()).abs() < 20
    n["far_from_daily_median"] = int((~keep).sum()); s = s[keep]
    whole = (s.round(2) % 1 == 0).groupby(s.index.date).transform("mean")
    n["whole_metre_days"] = int((whole.values >= 0.5).sum())
    if ev is not None:
        ev["whole_by_year"] = {int(y): [int(w.sum()), int(len(w))] for y, w in pd.Series(whole.values >= 0.5, index=s.index).groupby(s.index.year)}
    s = s[whole.values < 0.5]
    s = s.resample(f"{FL.STEP_MIN}min").mean()
    n["steps_15min"] = int(s.notna().sum())
    up, down = s - s.shift(1), s - s.shift(-1)
    spike = (up.abs() > 1.0) & (down.abs() > 1.0) & (np.sign(up) == np.sign(down))
    n["spikes"] = int(spike.sum())
    q = pd.Timedelta("30min")
    if ev is not None:
        ev["spikes"] = [{"time": str(t), "v": r3(s[t - q:t + q].values)} for t in s.index[spike]]
    s[spike] = np.nan
    run = s.diff().ne(0).cumsum()
    stuck = s.groupby(run).transform("size") > 96
    n["stuck"] = int((stuck & s.notna()).sum())
    if ev is not None:
        runs = s[stuck & s.notna()].groupby(run[stuck & s.notna()])
        ev["stuck_runs"] = [{"start": str(g.index[0]), "steps": int(len(g)), "value": float(g.iloc[0])} for _, g in runs]
    s[stuck] = np.nan
    jump = s.diff().abs() > FL.MAX_STEP_M
    n["jumps"] = int(jump.sum())
    if ev is not None:
        ev["jumps"] = [{"time": str(t), "from": float(s.shift(1)[t]), "to": float(s[t]),
                        "series": r3(s[t - pd.Timedelta("3h"):t + pd.Timedelta("9h")].values)} for t in s.index[jump]]
    if jumps:
        s[jump] = np.nan
    n["kept_steps"] = int(s.notna().sum())
    return s, n


steps, sampling, rules = {}, {}, {}
for code, g in raw.groupby("station_code"):
    s = g.set_index("time").level_m
    sampling[code] = round(float(s.index.to_series().diff().dt.total_seconds().median() / 60), 1)
    bad = int(((s <= 0) | (s >= 9999)).sum())
    s = s[(s > 0) & (s < 9999)]
    rules[code] = {}
    cs, n = clean_counted(s, rules[code])
    assert cs.equals(FL.clean(s)), code  # the counted copy is the real cleaning, step for step
    steps[code] = {"sentinels": bad, **n}
    steps[code]["median_m"] = round(float(cs.median()), 2)  # each gauge's own zero shows here (Marchula: 581 vs 783)
R["flood"] = {"steps": steps, "sampling_min": sampling, "regulated": sorted(FL.REGULATED)}
R["flood"]["raw"] = RAW
for code in FL.REGULATED:  # the dam's 30 jumps: counted, not drawn
    for j in rules[code]["jumps"]:
        j.pop("series")
R["flood"]["rules"] = rules
# Marchula under two codes 33 m apart: how far apart their readings sat while both reported
mar = [FL.clean(raw[(raw.station_code == c) & (raw.level_m > 0) & (raw.level_m < 9999)].set_index("time").level_m) for c in ("AG6-1250", "AG6-1364")]
both = (mar[1] - mar[0]).dropna()
R["flood"]["marchula"] = {"common_steps": int(len(both)), "offset_m": round(float(both.median()), 2), "years": sorted({int(y) for y in both.index.year})}
moves = pd.concat([mar[0].diff(), mar[1].diff()], axis=1).dropna()  # the same 15 minutes, as each code saw them
R["flood"]["marchula"]["change_corr_15min"] = round(float(moves.corr().iloc[0, 1]), 3)


def stretch(code, t0, hours):
    s = raw[raw.station_code == code].set_index("time").level_m
    s = s[(s.index >= t0) & (s.index < t0 + pd.Timedelta(hours=hours))]
    return {"code": code, "name": names[code], "start": str(t0), "t_h": r3((s.index - t0).total_seconds() / 3600), "v": r3(s.values)}


faults = {}
USED = ["AG6-1115", "AG6-1114", "AG6-1364", "AG6-1259", "AG6-1250"]  # gauges the model learned from, busiest first
for code in USED + ["AG6-1111", "73DA46AE"]:
    s = raw[raw.station_code == code].set_index("time").level_m.dropna()
    med = s.rolling("1D", center=True).median()
    late = s.index.year >= 2024  # after the whole-metre year, so each example shows one fault only
    finders = {"battery_volts": (s > 11) & (s < 15) & (med > 100) & late,
               "air_pressure": (s > 990) & (s < 1020) & ((s - med).abs() > 100) & late,
               "no_data": (s >= 9999) & late, "zero": (s <= 0) & late}
    for key, mask in finders.items():
        if key not in faults and mask.any():
            faults[key] = stretch(code, mask[mask].index[0] - pd.Timedelta(hours=6), 12)
    per_day = s.groupby(s.index.date)
    whole = per_day.apply(lambda v: (v.round(2) % 1 == 0).mean())
    full = per_day.size() >= 80
    if "whole_metres" not in faults and (full & (whole > 0.9)).any():
        faults["whole_metres"] = stretch(code, pd.Timestamp((full & (whole > 0.9))[lambda v: v].index[0]), 24)
    dm = s[(s > 0) & (s < 9999)].resample("1D").median()
    jump = dm.diff().abs() > 150  # day-to-day median jump; empty days are NaN, so season gaps never count
    if "datum_jump" not in faults and jump.any():
        faults["datum_jump"] = stretch(code, jump[jump].index[0] - pd.Timedelta(days=1), 48)
    frac = s[(s.round(2) % 1 != 0) & late]
    run = frac.diff().ne(0).cumsum()
    size = frac.groupby(run).transform("size")
    if "stuck" not in faults and (size > 96).any():
        faults["stuck"] = stretch(code, size[size > 96].index[0] - pd.Timedelta(hours=12), 48)
k = raw[(raw.station_code == "AG6-1111") & (raw.time.dt.year >= 2024)].set_index("time").level_m
k = k[(k > 0) & (k < 9999)]
day = k.groupby(k.index.date).agg(["size", "max", "min"])
d = pd.Timestamp(day[(day["size"] >= 90) & ((day["max"] - day["min"]) > 2)].index[0])
faults["dam_peaking"] = stretch("AG6-1111", d, 72)
R["flood"]["faults"] = faults
print("faults found:", sorted(faults))

# a real monsoon at the busiest gauge: cleaned level (hourly) + rain
rain = pd.concat(pd.read_csv(p) for p in glob.glob(str(DATA / "flood" / "rain" / "*.csv")))
rain["time"] = pd.to_datetime(rain.time)
code = "AG6-1115"
s = FL.clean(raw[(raw.station_code == code) & (raw.level_m > 0) & (raw.level_m < 9999)].set_index("time").level_m)
s = s[s.index.year == 2025]
h = s.resample("1h").mean()
rr = rain[rain.station_code == code].set_index("time").rain_mm
rr = rr[(rr.index >= h.index[0]) & (rr.index <= h.index[-1])]
rise = (s.shift(-5).rolling(5).max() - s) >= FL.RISE_M  # max of the next 5 steps (75 min) minus now
R["flood"]["hydrograph"] = {"code": code, "name": names[code], "start": str(h.index[0]),
                            "t_h": r3((h.index - h.index[0]).total_seconds() / 3600), "level": r3(h.values),
                            "rain_t_h": r3((rr.index - h.index[0]).total_seconds() / 3600), "rain": r3(rr.values),
                            "rise_t_h": r3(np.unique(((rise[rise].index - h.index[0]).total_seconds() // 3600)))}

# windows, splits, and the test monsoon
x, y, year, wcode, stations = FL.load()
rises = y.max(1) >= FL.RISE_M
R["flood"]["windows"] = {"total": int(len(x)), "rises": int(rises.sum()),
                         "per_station": {c: [int((wcode == c).sum()), int(rises[wcode == c].sum())] for c in np.unique(wcode)},
                         "per_year": {int(yr): [int((year == yr).sum()), int(rises[year == yr].sum())] for yr in np.unique(year)},
                         "change_75min_pct": {str(t): round(100 * float((np.abs(y).max(1) >= t).mean()), 2) for t in (0.1, 0.2, 0.5, 1.0)}}
# the price of the jump rule: the same windows built without it
FL.clean, real_clean = (lambda s: clean_counted(s, jumps=False)[0]), FL.clean
_, y2, _, wcode2, _ = FL.load()
FL.clean = real_clean
rises2 = y2.max(1) >= FL.RISE_M
R["flood"]["without_jump_rule"] = {"total": int(len(y2)), "rises": int(rises2.sum()),
                                   "per_station_rises": {c: int(rises2[wcode2 == c].sum()) for c in np.unique(wcode2)}}

# one real training window to draw in Part 3: Lambagarh, 2024, rain falling, river about to rise fast
from numpy.lib.stride_tricks import sliding_window_view  # noqa: E402
code = "AG6-1115"
s = FL.clean(raw[(raw.station_code == code) & (raw.level_m > 0) & (raw.level_m < 9999)].set_index("time").level_m)
rr = rain[rain.station_code == code].set_index("time").rain_mm.sort_index()
hour = s.index.floor("h")
r1, r24 = rr.reindex(hour).values, rr.rolling(24, min_periods=24).sum().reindex(hour).values
w = sliding_window_view(np.column_stack([s.values, r1, r24]), FL.HIST + FL.AHEAD, axis=0)  # same as FL.station_windows
ok = ~np.isnan(w).any(axis=(1, 2))
now = w[:, 0, FL.HIST - 1]
t_now = s.index[FL.HIST - 1:len(s) - FL.AHEAD]
pick = ok & ((w[:, 0, FL.HIST:].max(1) - now) >= FL.RISE_M) & (t_now.year == 2024) & (w[:, 1, FL.HIST - 1] >= 1.0)
i = int(np.argmin(np.where(pick, np.ptp(w[:, 0, :FL.HIST], axis=1), np.inf)))  # the calmest history before a fast rise
mine = np.stack([w[i, 0, :FL.HIST] - now[i], w[i, 1, :FL.HIST], w[i, 2, :FL.HIST]], axis=1)
assert np.abs(x[wcode == code] - mine).max(axis=(1, 2)).min() < 1e-4  # it is one of the windows the model trained on
k = i + FL.HIST - 1  # "now" in s
lo_, hi_ = k - 16, k + 9
R["flood"]["window_demo"] = {"code": code, "name": names[code], "t_now": str(s.index[k]), "now_at": 16,
                             "level": r3(s.values[lo_:hi_]), "rain_1h": r3(r1[lo_:hi_]), "rain_24h": r3(r24[lo_:hi_]),
                             "x_dlevel": r3(mine[:, 0]), "y": r3(w[i, 0, FL.HIST:] - now[i])}
meta = json.loads((MODELS / "flood_gru_scaler.json").read_text())
model = DisasterGRUForecaster(input_dim=3, hidden_dim=64, num_layers=2, forecast_steps=5)
model.load_state_dict(torch.load(MODELS / "flood_gru.pth", map_location="cpu"))
te = year == FL.TEST_YEAR
xt, yt = x[te], y[te]
pred, risk = FL.predict(model, xt)
a, b = meta["rise_calibration"]
cal = 1 / (1 + np.exp(-(a * np.log(np.clip(risk, 1e-6, 1 - 1e-6) / np.clip(1 - risk, 1e-6, 1)) + b)))
rise_t = yt.max(1) >= FL.RISE_M
slope = (xt[:, -1, 0] - xt[:, -5, 0]) / 4
trend = slope[:, None] * np.arange(1, FL.AHEAD + 1)
roc = {"flood_gru": roc_pts(rise_t, risk), "flood_trend": roc_pts(rise_t, trend.max(1))}
assert abs(roc["flood_gru"]["auc"] - meta["metrics"]["gru"]["rapid_rise_auc"]) < 0.002
alarms = []
for thr in (0.01, 0.02, 0.05, 0.10, 0.20):
    on = cal >= thr
    alarms.append({"threshold": thr, "alarms": int(on.sum()), "caught": int((on & rise_t).sum()), "rises": int(rise_t.sum())})
steady = rise_t & (np.diff(yt, axis=1).min(1) > -0.05) & (xt[:, :, 0].max(1) <= 0.02) & (xt[:, -1, 2] > 5)
i_hit = int(np.argmax(np.where(steady, cal, -1)))  # a clean flood: river already rising, rain falling, no wobble
R_hit_code = str(wcode[te][i_hit]) if steady.any() else None
i_calm = int(np.argmin(np.abs(xt[:, :, 0]).max(1) + np.abs(yt).max(1) + (xt[:, :, 1].max(1) > 0)))
ex = lambda i: {"x_dlevel": r3(xt[i, :, 0]), "rain_1h": r3(xt[i, :, 1]), "rain_24h": r3(xt[i, :, 2]), "y": r3(yt[i]),
                "pred": r3(pred[i]), "risk_pct": round(100 * float(cal[i]), 2), "trend": r3(trend[i])}
# how the app's rise chance answers rain: windows built the way web/server.py builds them from a node's buffer
SRV = (ROOT / "web" / "server.py").read_text()
assert "recent_seq = buf[-9:] + [{**weather_inputs(node_id), **buf[-1], **node_states[node_id][\"sensors\"]}]" in SRV
assert '"Water_Distance_m": round(5.8 - 0.43 * i, 2)' in SRV and 'node["sensors"]["Water_Distance_m"] = 1.75' in SRV
assert '"rain_1h_mm": round(6.0 + 4.8 * i, 1)' in SRV and '"rain_24h_mm": round(45.0 + 24.5 * i, 1)' in SRV


def app_chance(dist, r1h, r24h, d_now):
    """The last 9 buffered rows plus "now" (the live reading, carrying the last row's rain), as the server does."""
    dist, r1h, r24h = [*dist[-9:], d_now], [*r1h[-9:], r1h[-1]], [*r24h[-9:], r24h[-1]]
    xx = np.stack([d_now - np.array(dist), r1h, r24h], axis=1)[None].astype(np.float32)  # the GRU takes float32
    p = float(FL.predict(model, xx)[1][0])
    return round(100 / (1 + math.exp(-(a * math.log(max(p, 1e-6) / max(1 - p, 1e-6)) + b))), 1), xx[0]


ramp = np.arange(10) / 9
RAINS = [(0, 0), (8, 50), (20, 120), (30, 200)]
# the 9 kept readings + now span the whole rise, so the model's window rose exactly `rise`
grid = [[app_chance(4.0 + rise * (1 - np.arange(9) / 9), r1 * ramp, r24 * ramp, 4.0)[0] for r1, r24 in RAINS] for rise in (0.0, 0.3, 0.8)]
i10 = np.arange(10)
drill_pct, drill_x = app_chance(np.round(5.8 - 0.43 * i10, 2), np.round(6.0 + 4.8 * i10, 1), np.round(45.0 + 24.5 * i10, 1), 1.75)
PROBE = {"rise_m": [0.0, 0.3, 0.8], "rain_1h_24h_mm": RAINS, "chance_pct": grid,
         "drill": {"chance_pct": drill_pct, "rise_m": round(float(-drill_x[0, 0]), 2), "rain_1h_mm": float(drill_x[-1, 1]),
                   "rain_24h_mm": float(drill_x[-1, 2])}}
PROBE["drill"]["rain_1h_mm"] = round(PROBE["drill"]["rain_1h_mm"], 1)  # float32 noise
fit_ = year <= FL.VAL_YEAR  # what the final model trained on (2023-2025)
wet, rose = x[:, :, 1].max(1), -x[:, 0, 0]  # a window's wettest hour; how far the river rose over its 2.5 h
PROBE["training"] = {"windows": int(fit_.sum()), "wet20": int((fit_ & (wet >= 20)).sum()), "rose0p8": int((fit_ & (rose >= 0.8)).sum()),
                     "wet20_rose0p8": int((fit_ & (wet >= 20) & (rose >= 0.8)).sum()),
                     "max_rain_1h_mm": round(float(x[fit_, :, 1].max()), 1), "max_rain_24h_mm": round(float(x[fit_, :, 2].max()), 1)}
print("probe", PROBE)
log = (ROOT / "data" / "flood" / "train.log").read_text().splitlines()
val = [float(l.split()[-2]) for l in log if l.strip().startswith("epoch")]
# the class balance the final model trained with (2023-2025), replaying FL.train's seeded draw: one draw for the
# epoch-choosing run on 2023-2024, then the one for the refit
def balance(xx, yy):
    busy = (np.abs(yy).max(1) >= 0.1) | (np.abs(xx[:, :, 0]).max(1) >= 0.1)
    return busy, busy | (np.random.rand(len(xx)) < 0.25)
tr, fit = year < FL.VAL_YEAR, year <= FL.VAL_YEAR
np.random.seed(42)
balance(x[tr], y[tr])
busy, keep = balance(x[fit], y[fit])
rise = y[fit].max(1) >= FL.RISE_M
p_rise = rise[keep].mean()
BAL = {"windows": int(fit.sum()), "rises": int(rise.sum()), "busy": int(busy.sum()), "calm": int((~busy).sum()),
       "calm_kept": int((keep & ~busy).sum()), "rises_kept": int(rise[keep].sum()), "rise_weight": round(float(((1 - p_rise) / p_rise) ** 0.5), 2)}
assert BAL["rises_kept"] == BAL["rises"]  # every rise is a busy window, so none is dropped
R["train"] = {"flood": {"val_mae": val, "best_epoch": meta["epochs"], "metrics": meta["metrics"], "calibration": [a, b],
                        "test_windows": int(te.sum()), "test_rises": int(rise_t.sum()), "alarms": alarms,
                        "example_hit": {**ex(i_hit), "code": R_hit_code, "steady_rises": int(steady.sum())},
                        "example_calm": ex(i_calm), "balance": BAL, "probe": PROBE,
                        "weights": int(sum(t.numel() for t in model.parameters())),
                        "risk_pct_quantiles": r3(100 * np.quantile(cal, [0.5, 0.9, 0.99, 0.999]))}}

# ── landslide and fire: refit on the training years only (as the trainers do) to draw their test curves ──
df = LS.build_rows()
trn, tst = df[df.year < LS.TEST_FROM], df[df.year >= LS.TEST_FROM]
from sklearn.ensemble import HistGradientBoostingClassifier  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
from sklearn.pipeline import make_pipeline  # noqa: E402
from sklearn.preprocessing import FunctionTransformer, StandardScaler  # noqa: E402
from ai.real_features import log_rain, LANDSLIDE_FEATURES, FIRE_FEATURES  # noqa: E402
lg = make_pipeline(FunctionTransformer(log_rain), StandardScaler(), LogisticRegression(C=0.5, class_weight="balanced", max_iter=2000))
lg.fit(trn[LANDSLIDE_FEATURES].values, trn.landslide.values)
yl = tst.landslide.values
roc["landslide_logistic"] = roc_pts(yl, lg.predict_proba(tst[LANDSLIDE_FEATURES].values)[:, 1])
roc["landslide_rule"] = roc_pts(yl, tst.rain_3d_mm.values + tst.rain_today_mm.values)
assert abs(roc["landslide_logistic"]["auc"] - lm["metrics"]["logistic"]["roc_auc"]) < 0.002
R["landslide"]["test_rate_pct"] = round(100 * float(yl.mean()), 2)
R["landslide"]["months_of_rows"] = [int((pd.to_datetime(df.date).dt.month == mo).sum()) for mo in range(1, 13)]

dff = FI.build_rows()
trf, tsf = dff[dff.year < FI.TEST_FROM], dff[dff.year >= FI.TEST_FROM]
# one forest square (the busiest) through a big and a quiet fire season, for Part 2: fire days and that day's weather
R["fire"]["rows_total"], R["fire"]["fire_rows"] = int(len(dff)), int(dff.fire.sum())
R["fire"]["season_strips"] = {}
for yr in (2016, 2013):
    one = dff[(dff.cell_lat == 29.75) & (dff.cell_lon == 79.25) & (dff.year == yr)].sort_values("date")
    R["fire"]["season_strips"][str(yr)] = {"cell": [29.75, 79.25], "first": one.date.iloc[0], "last": one.date.iloc[-1],
                                          "fire": one.fire.astype(int).tolist(), "rhmin_pct": r3(one.rhmin_pct.values),
                                          "tmax_c": r3(one.tmax_c.values), "rain_mm": r3(one.rain_today_mm.values)}
bt = HistGradientBoostingClassifier(max_depth=4, max_iter=200, learning_rate=0.05, random_state=42)
bt.fit(trf[FIRE_FEATURES].values, trf.fire.values)
yf = tsf.fire.values
pf = bt.predict_proba(tsf[FIRE_FEATURES].values)[:, 1]
roc["fire_trees"] = roc_pts(yf, pf)
roc["fire_calendar"] = roc_pts(yf, FI.calendar_baseline(trf, tsf))
assert abs(roc["fire_trees"]["auc"] - fm["metrics"]["boosted_trees"]["roc_auc"]) < 0.002
from sklearn.inspection import permutation_importance  # noqa: E402
imp = permutation_importance(bt, tsf[FIRE_FEATURES].values, yf, scoring="roc_auc", n_repeats=5, random_state=0)
R["fire"]["importance"] = dict(zip(FIRE_FEATURES, r3(imp.importances_mean)))
R["fire"]["test_rate_pct"] = round(100 * float(yf.mean()), 2)
R["train"]["roc"] = roc

# ── the old synthetic flood data (ai/train_gru.py before this change), for the comparison ──
src = subprocess.run(["git", "show", "bae0d3a:ai/train_gru.py"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
code_txt = src[src.index("def generate_flood_temporal_dataset"):src.index("def train_flood_gru")]
ns = {"np": np}
exec(code_txt, ns)
np.random.seed(42)
sx, sy, srisk = ns["generate_flood_temporal_dataset"]()
full = np.concatenate([sx[:, :, 0], sy], axis=1)   # 15 steps of 10 min: water LEVEL in metres
jump75 = full[:, 10:].max(1) - full[:, 9]
surge = int(np.argmax(np.where(srisk[:, 0] > 0, (full[:, 9] < 5) * 1.0, 0)))
calm = int(np.argmin(np.abs(np.diff(full, axis=1)).max(1)))
R["synthetic"] = {"windows": int(len(sx)), "risk_pct": round(100 * float(srisk.mean()), 1),
                  "rise_0p5_in_50min_pct": round(100 * float((jump75 >= 0.5).mean()), 1),
                  "rain_mm_range": [float(sx[:, :, 1].min()), float(sx[:, :, 1].max())],
                  "example_surge": r3(full[surge]), "example_calm": r3(full[calm]),
                  "example_surge_rain": r3(sx[surge, :, 1])}

OUT.write_text(json.dumps(R, indent=1))
print(f"wrote {OUT} ({OUT.stat().st_size // 1024} KB)")
print("fire per year:", R["fire"]["per_year"])
print("landslides UK:", R["landslide"]["uk_events"], "per year", R["landslide"]["uk_per_year"])
print("clean steps:", {k: v for k, v in steps.items()})
print("windows:", R["flood"]["windows"])
print("AUCs:", {k: v["auc"] for k, v in roc.items()})
print("alarms:", alarms)
print("synthetic:", {k: v for k, v in R["synthetic"].items() if not k.startswith("example")})
print("landslide coef:", R["landslide"]["coef"])
print("fire importance:", R["fire"]["importance"])
