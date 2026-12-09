"""Train the rain-triggered landslide model (SLD2) on real Uttarakhand landslides.

Data: ai/downloaders/download_landslide_events.py (NASA Global Landslide Catalog + ERA5 rain/soil moisture).
Each row is one day at one landslide-prone place: was there a landslide that day, given the rain of that day,
the rain of the 30 days before and yesterday's soil moisture. Days within 3 days of a landslide are dropped
from the "no landslide" side because catalogue dates can be a day or two off.

Tested on later years it never saw (train 2007-2013, test 2014-2016) against the classic one-number rule
"3-day rain total", and saved only if it beats that rule.
Outputs: models/landslide_rain_model.joblib, models/landslide_rain_model.json
"""
import glob
import json
import os
import sys
from datetime import date, timedelta

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from ai.downloaders.uttarakhand import in_uttarakhand
from ai.real_features import LANDSLIDE_FEATURES, landslide_features, log_rain

DATA = os.path.join(ROOT, "data", "landslide")
MODELS = os.path.join(ROOT, "models")
TEST_FROM = 2014


def build_rows():
    events = pd.read_csv(os.path.join(DATA, "glc_india.csv"))
    every = {(f"{la}", f"{lo}", d) for la, lo, d in zip(events.cell_lat, events.cell_lon, events.date)}
    uk = events[in_uttarakhand(events.lat.values, events.lon.values)]
    event_days = {(f"{la}", f"{lo}", d) for la, lo, d in zip(uk.cell_lat, uk.cell_lon, uk.date)}
    # never a "no landslide" day within 3 days of any catalogued landslide (dates can be off; a border cell
    # can also hold one just outside the state)
    near = {(la, lo, (date.fromisoformat(d) + timedelta(days=k)).isoformat())
            for la, lo, d in every for k in range(-3, 4)}
    rows = {}
    for path in glob.glob(os.path.join(DATA, "wx", "*.csv")):
        w = pd.read_csv(path, dtype={"cell_lat": str, "cell_lon": str})
        if w[["rain_mm", "sm_0_7", "sm_7_28", "sm_28_100"]].isna().any().any():
            continue  # ERA5 has no gaps over land; a gap means a bad point, skip it
        la, lo = w.cell_lat[0], w.cell_lon[0]
        for i in range(31, len(w)):
            key = (la, lo, w.date[i])
            label = int(key in event_days)
            if key in rows or (not label and key in near):
                continue
            s = slice(i - 31, i + 1)
            rows[key] = [*key, label, *landslide_features(list(w.rain_mm.iloc[s]), list(w.sm_0_7.iloc[s]),
                                                         list(w.sm_7_28.iloc[s]), list(w.sm_28_100.iloc[s]))]
    df = pd.DataFrame(list(rows.values()), columns=["cell_lat", "cell_lon", "date", "landslide", *LANDSLIDE_FEATURES])
    df["year"] = df.date.str[:4].astype(int)
    return df


def evaluate(y, p):
    order = np.argsort(-p)
    top = order[: max(1, int(0.05 * len(p)))]  # the 5% riskiest days get a warning
    return {"roc_auc": round(roc_auc_score(y, p), 3), "pr_auc": round(average_precision_score(y, p), 3),
            "landslides_warned_pct_top5": round(100 * y[top].sum() / y.sum(), 1)}


if __name__ == "__main__":
    df = build_rows()
    train, test = df[df.year < TEST_FROM], df[df.year >= TEST_FROM]
    X, Xt = train[LANDSLIDE_FEATURES].values, test[LANDSLIDE_FEATURES].values
    y, yt = train.landslide.values, test.landslide.values
    print(f"rows: train {len(train)} ({y.sum()} landslides), test {len(test)} ({yt.sum()} landslides)")

    candidates = {
        "logistic": make_pipeline(FunctionTransformer(log_rain), StandardScaler(),
                                  LogisticRegression(C=0.5, class_weight="balanced", max_iter=2000)),
        "boosted_trees": HistGradientBoostingClassifier(max_depth=3, max_iter=150, learning_rate=0.05,
                                                        class_weight="balanced", random_state=42),
    }
    results = {"rule_3day_rain": evaluate(yt, test.rain_3d_mm.values + test.rain_today_mm.values)}
    for name, m in candidates.items():
        m.fit(X, y)
        results[name] = evaluate(yt, m.predict_proba(Xt)[:, 1])
    for k, v in results.items():
        print(f"{k:15s} {v}")

    best = max(candidates, key=lambda k: results[k]["pr_auc"])
    if results[best]["pr_auc"] <= results["rule_3day_rain"]["pr_auc"]:
        sys.exit(f"[STOP] {best} does not beat the 3-day rain rule; model not saved")
    XA = np.vstack([X, Xt])
    model = candidates[best].fit(XA, np.concatenate([y, yt]))  # final fit on every year
    joblib.dump(model, os.path.join(MODELS, "landslide_rain_model.joblib"))
    # The server shows today's danger as 0-100: where today's chance falls among all these days. (Balanced class
    # weights make the raw chance far too high to show as a percentage.) 95+ = the riskiest 5% = a warning.
    quantiles = np.quantile(model.predict_proba(XA)[:, 1], np.linspace(0, 1, 101))
    meta = {"features": LANDSLIDE_FEATURES, "model": best, "test_years": f"{TEST_FROM}-2016", "metrics": results,
            "danger_quantiles": [round(float(q), 6) for q in quantiles], "warning_index": 95,
            "rows": {"train": int(len(train)), "test": int(len(test)), "landslides": int(df.landslide.sum())},
            "data": "NASA Global Landslide Catalog (rain-triggered, Uttarakhand, location <= 25 km) + ERA5 via Open-Meteo"}
    with open(os.path.join(MODELS, "landslide_rain_model.json"), "w") as f:
        json.dump(meta, f, indent=2)
    print(f"[SAVED] {best} -> models/landslide_rain_model.joblib")
