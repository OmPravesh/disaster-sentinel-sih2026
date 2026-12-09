"""Real river levels for the flood model (FLD1).

1. CWC telemetry stations in Uttarakhand, read from India-WRIS (free, no login).
   Each station reports the water level every 15 min; India-WRIS holds this from June 2023.
2. Hourly rain at every station from ERA5 (Open-Meteo), for the same months.

Monsoon months only (May-Oct): that is when Uttarakhand's rivers flood. Re-running skips finished files.
Outputs (git-ignored): data/flood/cwc_raw/*.csv, data/flood/cwc_stations.csv, data/flood/rain/*.csv
"""
import csv
import json
import os
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from open_meteo import archive
from uttarakhand import in_uttarakhand

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "data", "flood")
RAW = os.path.join(OUT, "cwc_raw")
YEARS = range(2023, date.today().year + (date.today().month > 10))
SEASON = ((5, 1), (10, 31))

# District names as India-WRIS spells them are not published, so common spellings are all tried.
DISTRICTS = {
    "Uttarakhand": ["Almora", "Bageshwar", "Chamoli", "Champawat", "Dehradun", "Haridwar", "Hardwar", "Nainital",
                    "Pauri Garhwal", "Pithoragarh", "Rudraprayag", "Tehri Garhwal", "Udham Singh Nagar", "Uttarkashi"],
}


def wris(state, district, start, end, size=5000):
    """POST India-WRIS 'River Water Level' for one district and date range; [] when it has none."""
    q = urllib.parse.urlencode({"stateName": state, "districtName": district, "agencyName": "CWC",
                                "startdate": start, "enddate": end, "download": "false", "page": 0, "size": size})
    req = urllib.request.Request(f"https://indiawris.gov.in/Dataset/River%20Water%20Level?{q}", method="POST",
                                 headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                body = json.load(r)
            # "no data" comes back as HTTP 200 {"statusCode":500,"message":"No data found ..."}; anything else
            # empty is a server fault and is retried, so a bad moment never silently drops a window of data
            if body.get("data") or "no data found" in str(body.get("message")).lower():
                return body.get("data") or []
            err = RuntimeError(f"unexpected reply {str(body)[:200]}")
        except urllib.error.HTTPError as e:
            if b"no data found" in e.read().lower():
                return []
            err = e
        except Exception as e:  # timeouts and dropped connections on a busy government server
            err = e
        time.sleep(20 * (attempt + 1))
    raise RuntimeError(f"India-WRIS failed for {state}/{district} {start}..{end}: {err}")


PROBE_DAYS = ("2023-08-01", "2024-08-01", "2025-07-15", "2026-08-01")  # stations come and go between years


def usable(x):
    # India-WRIS files a few stations under the wrong coordinates; one outside the state would get another
    # place's rain. Dams are left out too: reservoir levels are operated, not river flow.
    if "dam" in x["stationName"].lower() or not in_uttarakhand(float(x["latitude"]), float(x["longitude"])):
        print(f"[SKIP] {x['stationName']} ({x['state']} {x['latitude']},{x['longitude']})", flush=True)
        return False
    return True


def find_stations():
    path = os.path.join(OUT, "cwc_stations.csv")
    if os.path.exists(path):
        with open(path) as f:
            return list(csv.DictReader(f))
    jobs = [(s, d, day) for s, ds in DISTRICTS.items() for d in ds for day in PROBE_DAYS]
    with ThreadPoolExecutor(6) as ex:
        rows = [x for chunk in ex.map(lambda j: wris(j[0], j[1], j[2], j[2], size=2000), jobs) for x in chunk]
    seen = {}
    for x in {x["stationCode"]: x for x in rows}.values():
        if not usable(x):
            continue
        seen[x["stationCode"]] = {"station_code": x["stationCode"], "station_name": x["stationName"],
                                  "state": x["state"], "district": x["district"], "lat": x["latitude"],
                                  "lon": x["longitude"], "datatype": x["datatypeCode"]}
    stations = sorted(seen.values(), key=lambda s: (s["state"], s["district"], s["station_name"]))
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(stations[0]))
        w.writeheader()
        w.writerows(stations)
    return stations


def season_windows(n_stations):
    days = max(5, 4500 // (96 * n_stations))  # one request stays under the 5,000-row page
    for y in YEARS:
        d, end = date(y, *SEASON[0]), date(y, *SEASON[1])
        while d <= end:
            e = min(end, d + timedelta(days=days - 1))
            yield d.isoformat(), e.isoformat()
            d = e + timedelta(days=1)


def full_window(state, district, start, end):
    """A full 5,000-row page means rows were cut off: split the window until every page has room."""
    rows = wris(state, district, start, end)
    if len(rows) < 5000 or start == end:
        return rows
    mid = date.fromisoformat(start) + (date.fromisoformat(end) - date.fromisoformat(start)) // 2
    return (full_window(state, district, start, mid.isoformat())
            + full_window(state, district, (mid + timedelta(days=1)).isoformat(), end))


def download_district(state, district, n_stations):
    path = os.path.join(RAW, f"{state}_{district}.csv".replace(" ", "_"))
    if os.path.exists(path):
        return path
    rows = []
    for start, end in season_windows(n_stations):
        rows += [(x["stationCode"], x["dataTime"], x["dataValue"], x["datatypeCode"])
                 for x in full_window(state, district, start, end)]
    with open(path + ".part", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["station_code", "time", "level_m", "datatype"])
        w.writerows(rows)
    os.replace(path + ".part", path)  # only complete districts count as done
    print(f"[OK] {state}/{district}: {len(rows)} readings", flush=True)
    return path


def download_rain(stations):
    """One file per station, so stopping (e.g. at Open-Meteo's daily limit) keeps every finished station."""
    os.makedirs(os.path.join(OUT, "rain"), exist_ok=True)
    for s in stations:
        path = os.path.join(OUT, "rain", f"{s['station_code']}.csv")
        if os.path.exists(path):
            continue
        rows = []
        for y in YEARS:
            (m0, d0), (m1, d1) = SEASON
            r = archive(s["lat"], s["lon"], f"{y}-{m0:02d}-{d0:02d}", f"{y}-{m1:02d}-{d1:02d}", hourly="precipitation")
            rows += [(s["station_code"], t, p) for t, p in zip(r["hourly"]["time"], r["hourly"]["precipitation"])]
        with open(path + ".part", "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["station_code", "time", "rain_mm"])
            w.writerows(rows)
        os.replace(path + ".part", path)
        print(f"[OK] rain for {s['station_name']}", flush=True)


if __name__ == "__main__":
    os.makedirs(RAW, exist_ok=True)
    stations = find_stations()
    print(f"[OK] {len(stations)} CWC stations found", flush=True)
    per_district = {}
    for s in stations:
        per_district[(s["state"], s["district"])] = per_district.get((s["state"], s["district"]), 0) + 1
    with ThreadPoolExecutor(3) as ex:
        list(ex.map(lambda kv: download_district(kv[0][0], kv[0][1], kv[1]), per_district.items()))
    download_rain(stations)
    print("[DONE] flood data in", OUT)
