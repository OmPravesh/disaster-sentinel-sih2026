"""Train the forest-fire danger model (FIR3) on real satellite fire detections over Uttarakhand.

Data: ai/downloaders/download_fire_events.py (NASA FIRMS VIIRS fires + ERA5 daily weather per 0.5-degree cell).
Each row is one day (1 Feb - 30 Jun) in one forest cell: did the satellite see a fire there that day, given
that day's heat, dryness and wind, the days since rain and the time of year. Fire times are converted from
UTC to IST first, so the 01:30 IST night pass lands on the right day.

Tested on years it never saw (train 2012-2021, test 2022 onwards) against the fire "calendar" (how often each
cell burned on that date in the training years), and saved only if it beats it.
Outputs: models/fire_danger_model.joblib, models/fire_danger_model.json
"""
import glob
import json
import os
import sys
from datetime import date

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from ai.real_features import FIRE_FEATURES, fire_features

DATA = os.path.join(ROOT, "data", "fire")
MODELS = os.path.join(ROOT, "models")
TEST_FROM = 2022


def cell(x):
    return np.floor(np.asarray(x, dtype=float) / 0.5) * 0.5 + 0.25  # same 0.5-degree cells as the downloader


def fire_days():
    f = pd.concat(pd.read_csv(p) for p in glob.glob(os.path.join(DATA, "firms_*.csv")))
    ist = (pd.to_datetime(f.date) + pd.to_timedelta(f.time_utc // 100, unit="h")
           + pd.to_timedelta(f.time_utc % 100, unit="m") + pd.Timedelta(hours=5, minutes=30))
    f = pd.DataFrame({"cell_lat": cell(f.lat), "cell_lon": cell(f.lon), "date": ist.dt.date.astype(str)})
    return f.groupby(["cell_lat", "cell_lon", "date"]).size().to_dict()


def build_rows():
    fires = fire_days()
    rows = []
    for path in glob.glob(os.path.join(DATA, "wx", "*.csv")):
        w = pd.read_csv(path)
        if w.isna().any().any():
            continue
        la, lo = float(w.cell_lat[0]), float(w.cell_lon[0])
        cols = [list(w[c]) for c in ("tmax_c", "rhmin_pct", "wind_max_kmh", "vpd_max_kpa", "rain_mm", "sm_0_7")]
        for i in range(31, len(w)):
            d = w.date[i]
            feats = fire_features(date.fromisoformat(d), *(c[i - 31:i + 1] for c in cols))
            yesterday = fires.get((la, lo, w.date[i - 1]), 0)
            rows.append([la, lo, d, int(fires.get((la, lo, d), 0) > 0), np.log1p(yesterday), *feats])
    df = pd.DataFrame(rows, columns=["cell_lat", "cell_lon", "date", "fire", "fires_yesterday_log", *FIRE_FEATURES])
    df["year"] = df.date.str[:4].astype(int)
    df["doy"] = pd.to_datetime(df.date).dt.dayofyear
    return df


def calendar_baseline(train, test):
    """How often this cell burned within a week of this date in the training years."""
    rate = {}
    for (la, lo), g in train.groupby(["cell_lat", "cell_lon"]):
        by_day = g.groupby("doy").fire.mean().reindex(range(1, 367), fill_value=np.nan)
        rate[(la, lo)] = by_day.rolling(15, center=True, min_periods=1).mean().fillna(0).values
    return np.array([rate.get((la, lo), np.zeros(366))[d - 1]
                     for la, lo, d in zip(test.cell_lat, test.cell_lon, test.doy)])


def evaluate(y, p):
    order = np.argsort(-p)
    top = order[: max(1, int(0.10 * len(p)))]  # the 10% most dangerous cell-days get a warning
    return {"roc_auc": round(roc_auc_score(y, p), 3), "pr_auc": round(average_precision_score(y, p), 3),
            "fire_days_warned_pct_top10": round(100 * y[top].sum() / y.sum(), 1)}


if __name__ == "__main__":
    df = build_rows()
    train, test = df[df.year < TEST_FROM], df[df.year >= TEST_FROM]
    y, yt = train.fire.values, test.fire.values
    print(f"rows: train {len(train)} ({y.sum()} fire days), test {len(test)} ({yt.sum()} fire days)")
    results = {"calendar": evaluate(yt, calendar_baseline(train, test))}
    fitted = {}
    for extra in ([], ["fires_yesterday_log"]):
        cols = FIRE_FEATURES + extra
        for name, m in {"logistic": make_pipeline(StandardScaler(), LogisticRegression(C=0.5, max_iter=3000)),
                        "boosted_trees": HistGradientBoostingClassifier(max_depth=4, max_iter=200,
                                                                        learning_rate=0.05, random_state=42)}.items():
            key = name + ("+yesterday" if extra else "")
            m.fit(train[cols].values, y)
            results[key] = evaluate(yt, m.predict_proba(test[cols].values)[:, 1])
            fitted[key] = (m, cols)
    for k, v in results.items():
        print(f"{k:24s} {v}")

    weather_only = [k for k in fitted if "+yesterday" not in k]
    best = max(weather_only, key=lambda k: results[k]["pr_auc"])
    if results[best]["pr_auc"] <= results["calendar"]["pr_auc"]:
        sys.exit(f"[STOP] {best} does not beat the fire calendar; model not saved")
    m, cols = fitted[best]
    m.fit(df[cols].values, df.fire.values)  # final fit on every year
    joblib.dump(m, os.path.join(MODELS, "fire_danger_model.joblib"))
    # The server shows today's danger as 0-100: where today's chance falls among all fire-season cell-days.
    quantiles = np.quantile(m.predict_proba(df[cols].values)[:, 1], np.linspace(0, 1, 101))
    meta = {"features": cols, "model": best, "test_years": f"{TEST_FROM}-{df.year.max()}", "metrics": results,
            "danger_quantiles": [round(float(q), 6) for q in quantiles], "warning_index": 90,
            "rows": {"train": int(len(train)), "test": int(len(test)), "fire_days": int(df.fire.sum())},
            "cells": sorted({(float(a), float(b)) for a, b in zip(df.cell_lat, df.cell_lon)}),
            "data": "NASA FIRMS VIIRS S-NPP (vegetation fires, nominal/high confidence) + ERA5 via Open-Meteo"}
    with open(os.path.join(MODELS, "fire_danger_model.json"), "w") as f:
        json.dump(meta, f, indent=2)
    print(f"[SAVED] {best} -> models/fire_danger_model.joblib")
