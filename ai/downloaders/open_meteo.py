"""Tiny client for Open-Meteo's free ERA5 archive (no key, CC BY 4.0: "Weather data by Open-Meteo.com").

Free tier: 10,000 calls/day, 5,000/hour, 600/min; a request longer than 2 weeks or with more than
10 variables counts as several calls, so callers keep requests to one season at a time.
"""
import http.client
import json
import time
import urllib.error
import urllib.parse
import urllib.request

ARCHIVE = "https://archive-api.open-meteo.com/v1/archive"


def archive(lat, lon, start, end, **params):
    """ERA5 history for one point, e.g. archive(30.1, 78.3, "2024-06-01", "2024-06-30", hourly="precipitation")."""
    q = urllib.parse.urlencode({"latitude": lat, "longitude": lon, "start_date": start, "end_date": end,
                                "timezone": "Asia/Kolkata", **params})
    for attempt in range(8):
        try:
            with urllib.request.urlopen(f"{ARCHIVE}?{q}", timeout=120) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            body = e.read().decode(errors="replace")
            if "Daily" in body:
                raise RuntimeError("Open-Meteo daily limit reached: re-run tomorrow, finished files are kept") from e
            if e.code != 429 and e.code < 500:
                raise RuntimeError(f"Open-Meteo {e.code}: {body[:200]}") from e
            wait = 1800 if "Hourly" in body else 65
        except (OSError, http.client.HTTPException, ValueError):  # timeouts, drops, cut-off or garbled replies
            wait = 30 * (attempt + 1)
        time.sleep(wait)
    raise RuntimeError(f"Open-Meteo kept failing for {lat},{lon} {start}..{end}")
