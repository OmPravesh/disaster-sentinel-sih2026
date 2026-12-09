"""Real forest fires for the fire-danger model (FIR3).

1. NASA FIRMS VIIRS (375 m) active-fire detections for India, one file per year (free, no key),
   filtered to fires inside Uttarakhand. Kept: vegetation fires (type 0) of nominal/high confidence.
2. The box is cut into 0.5-degree cells. Hill cells (600-3,500 m) that burned at least 20 times are kept,
   so crop-stubble fires in the plains and the bare high Himalaya stay out.
3. Daily ERA5 weather (Open-Meteo) for every kept cell, January to June of every year (fire season + the
   month before it, for the dryness features).

Re-running skips finished files. Outputs (git-ignored): data/fire/firms_*.csv, data/fire/cells.csv, data/fire/wx/*.csv
"""
import csv
import http.client
import json
import os
import shutil
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from open_meteo import archive
from uttarakhand import in_uttarakhand

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "data", "fire")
YEARS = range(2012, date.today().year)  # VIIRS S-NPP starts Jan 2012; yearly files exist for finished years
BOX = (28.7, 31.5, 77.5, 81.1)  # lat_min, lat_max, lon_min, lon_max around Uttarakhand: a quick first cut
DAILY = ("temperature_2m_max,relative_humidity_2m_min,wind_speed_10m_max,precipitation_sum,"
         "vapour_pressure_deficit_max,soil_moisture_0_to_7cm_mean")


def cell(x):
    return int(float(x) // 0.5) * 0.5 + 0.25  # centre of the 0.5-degree cell


def fetch_file(url, path):
    """Download url to path. FIRMS often drops long downloads part-way and Python does not notice
    (a cut-off body just ends), so keep resuming with HTTP ranges until every announced byte is there."""
    total = None
    for attempt in range(10):
        have = os.path.getsize(path) if os.path.exists(path) else 0
        if have and have == total:
            return
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Range": f"bytes={have}-"})
        try:
            with urllib.request.urlopen(req, timeout=600) as r, open(path, "ab" if r.status == 206 else "wb") as f:
                total = (have if r.status == 206 else 0) + int(r.headers["Content-Length"])
                shutil.copyfileobj(r, f, 1 << 20)
            if os.path.getsize(path) == total:
                return
            print(f"[RESUME] {os.path.basename(url)} cut off at {os.path.getsize(path)}/{total} bytes", flush=True)
        except (OSError, http.client.HTTPException) as e:
            print(f"[RETRY] {os.path.basename(url)}: {e}", flush=True)
        time.sleep(30)
    raise RuntimeError(f"{url} kept failing; re-run later, finished years are kept")


def firms_year(year):
    path = os.path.join(OUT, f"firms_{year}.csv")
    if os.path.exists(path):
        return path
    url = f"https://firms.modaps.eosdis.nasa.gov/data/country/viirs-snpp/{year}/viirs-snpp_{year}_India.csv"
    raw = path + ".raw"
    if os.path.exists(raw):
        os.remove(raw)  # a left-over from a stopped run may be partial
    fetch_file(url, raw)
    rows = []
    with open(raw, encoding="utf-8") as f:
        for x in csv.DictReader(f):
            la, lo = float(x["latitude"]), float(x["longitude"])
            if (BOX[0] <= la <= BOX[1] and BOX[2] <= lo <= BOX[3] and x["type"] == "0"
                    and x["confidence"] in ("n", "h")):
                rows.append((la, lo, x["acq_date"], x["acq_time"], x["confidence"], x["frp"]))
    rows = [r for r, k in zip(rows, in_uttarakhand([r[0] for r in rows], [r[1] for r in rows])) if k]
    with open(path + ".part", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["lat", "lon", "date", "time_utc", "confidence", "frp"])
        w.writerows(rows)
    os.replace(path + ".part", path)
    os.remove(raw)
    print(f"[OK] FIRMS {year}: {len(rows)} fires in Uttarakhand (through {rows[-1][2] if rows else '-'})", flush=True)
    return path


def fire_cells(paths):
    out = os.path.join(OUT, "cells.csv")
    if os.path.exists(out):
        with open(out) as f:
            return list(csv.DictReader(f))
    counts = {}
    for p in paths:
        with open(p) as f:
            for x in csv.DictReader(f):
                k = (cell(x["lat"]), cell(x["lon"]))
                counts[k] = counts.get(k, 0) + 1
    busy = sorted(k for k, n in counts.items() if n >= 20)
    q = "latitude=" + ",".join(str(k[0]) for k in busy) + "&longitude=" + ",".join(str(k[1]) for k in busy)
    with urllib.request.urlopen(f"https://api.open-meteo.com/v1/elevation?{q}", timeout=60) as r:
        elev = json.load(r)["elevation"]
    keep = [{"cell_lat": k[0], "cell_lon": k[1], "elevation_m": e, "fires": counts[k]}
            for k, e in zip(busy, elev) if 600 <= e <= 3500]
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(keep[0]))
        w.writeheader()
        w.writerows(keep)
    return keep


def weather(job):
    c, year = job
    path = os.path.join(OUT, "wx", f"{c['cell_lat']}_{c['cell_lon']}_{year}.csv")
    if os.path.exists(path):
        return
    d = archive(c["cell_lat"], c["cell_lon"], f"{year}-01-01", f"{year}-06-30", daily=DAILY)["daily"]
    names = DAILY.split(",")
    with open(path + ".part", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["cell_lat", "cell_lon", "date", "tmax_c", "rhmin_pct", "wind_max_kmh", "rain_mm", "vpd_max_kpa",
                    "sm_0_7"])
        w.writerows([c["cell_lat"], c["cell_lon"], t, *(d[n][i] for n in names)] for i, t in enumerate(d["time"]))
    os.replace(path + ".part", path)


if __name__ == "__main__":
    os.makedirs(os.path.join(OUT, "wx"), exist_ok=True)
    with ThreadPoolExecutor(4) as ex:  # FIRMS serves each file slowly; years in parallel
        paths = list(ex.map(firms_year, YEARS))
    cells = fire_cells(paths)
    print(f"[OK] {len(cells)} forest cells kept", flush=True)
    with ThreadPoolExecutor(2) as ex:
        list(ex.map(weather, [(c, y) for c in cells for y in YEARS]))
    print("[DONE] fire data in", OUT)
