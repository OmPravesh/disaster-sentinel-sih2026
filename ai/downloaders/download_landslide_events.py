"""Real landslides for the landslide model (SLD2).

1. NASA Global Landslide Catalog (2007-2016 export, free): rain-triggered landslides in India whose
   location is known to 25 km or better; weather is fetched for the ones inside Uttarakhand.
2. Daily ERA5 rain and soil moisture (Open-Meteo) for a window around each event, so every event comes
   with the weeks of weather before it, and the other days of the window are same-place, same-season
   "no landslide" examples.

Re-running skips finished windows. Outputs (git-ignored): data/landslide/glc_india.csv, data/landslide/wx/*.csv
"""
import csv
import os
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from open_meteo import archive
from uttarakhand import in_uttarakhand

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "data", "landslide")
GLC_URL = "https://data.nasa.gov/docs/legacy/Global_Landslide_Catalog_Export/Global_Landslide_Catalog_Export_rows.csv"
RAIN_TRIGGERS = {"downpour", "rain", "continuous_rain", "monsoon", "tropical_cyclone", "flooding"}
GOOD_ACCURACY = {"exact", "1km", "5km", "10km", "25km"}
DAILY = "precipitation_sum,soil_moisture_0_to_7cm_mean,soil_moisture_7_to_28cm_mean,soil_moisture_28_to_100cm_mean"
BEFORE, AFTER = 45, 20  # days of weather kept around each event cluster


def cell(x):
    return round(float(x) * 4) / 4  # ERA5 grid is 0.25 degrees


def india_events():
    path = os.path.join(OUT, "glc_india.csv")
    if not os.path.exists(path):
        for attempt in range(5):  # data.nasa.gov often drops the connection mid-download
            try:
                with urllib.request.urlopen(urllib.request.Request(GLC_URL, headers={"User-Agent": "Mozilla/5.0"}),
                                            timeout=300) as r:
                    rows = list(csv.DictReader(r.read().decode("utf-8", errors="replace").splitlines()))
                break
            except OSError as e:
                print(f"[RETRY] NASA catalogue download failed ({e}); trying again", flush=True)
                time.sleep(30)
        else:
            raise RuntimeError("NASA landslide catalogue could not be downloaded; re-run later")
        keep = []
        for x in rows:
            if (x["country_name"] == "India" and x["landslide_trigger"] in RAIN_TRIGGERS
                    and x["location_accuracy"] in GOOD_ACCURACY):
                day = datetime.strptime(x["event_date"], "%m/%d/%Y %I:%M:%S %p").date()
                keep.append({"event_id": x["event_id"], "date": day.isoformat(), "lat": x["latitude"],
                             "lon": x["longitude"], "cell_lat": cell(x["latitude"]), "cell_lon": cell(x["longitude"]),
                             "trigger": x["landslide_trigger"], "accuracy": x["location_accuracy"],
                             "fatalities": x["fatality_count"]})
        with open(path, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(keep[0]))
            w.writeheader()
            w.writerows(keep)
    with open(path) as f:
        return list(csv.DictReader(f))


def windows(events):
    """One weather window per cluster of events in the same cell less than 30 days apart."""
    by_cell = {}
    for e in events:
        by_cell.setdefault((e["cell_lat"], e["cell_lon"]), []).append(datetime.fromisoformat(e["date"]).date())
    for (la, lo), days in by_cell.items():
        days.sort()
        first = last = days[0]
        for d in days[1:] + [None]:
            if d is not None and (d - last).days < 30:
                last = d
                continue
            yield la, lo, first - timedelta(days=BEFORE), last + timedelta(days=AFTER)
            if d is not None:
                first = last = d


def fetch(win):
    la, lo, start, end = win
    path = os.path.join(OUT, "wx", f"{la}_{lo}_{start}.csv")
    if os.path.exists(path):
        return
    d = archive(la, lo, start.isoformat(), end.isoformat(), daily=DAILY)["daily"]
    with open(path + ".part", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["cell_lat", "cell_lon", "date", "rain_mm", "sm_0_7", "sm_7_28", "sm_28_100"])
        w.writerows([la, lo, *v] for v in zip(d["time"], d["precipitation_sum"], d["soil_moisture_0_to_7cm_mean"],
                                               d["soil_moisture_7_to_28cm_mean"], d["soil_moisture_28_to_100cm_mean"]))
    os.replace(path + ".part", path)


if __name__ == "__main__":
    os.makedirs(os.path.join(OUT, "wx"), exist_ok=True)
    events = india_events()
    events = [e for e, k in zip(events, in_uttarakhand([e["lat"] for e in events], [e["lon"] for e in events])) if k]
    wins = list(windows(events))
    print(f"[OK] {len(events)} rain-triggered landslides in Uttarakhand -> {len(wins)} weather windows", flush=True)
    with ThreadPoolExecutor(2) as ex:
        for i, _ in enumerate(ex.map(fetch, wins), 1):
            if i % 50 == 0:
                print(f"  {i}/{len(wins)} windows", flush=True)
    print("[DONE] landslide data in", OUT)
