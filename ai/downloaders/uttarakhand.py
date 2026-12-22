"""Uttarakhand's state boundary, so the training data keeps only rivers, landslides and fires inside the state.

Boundary: geoBoundaries IND ADM1 (DataMeet India community, CC BY 2.5 IN), cached in data/uttarakhand_boundary.json.
"""
import json
import os
import urllib.request

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PATH = os.path.join(ROOT, "data", "uttarakhand_boundary.json")
API = "https://www.geoboundaries.org/api/current/gbOpen/IND/ADM1/"
_ring = None


def boundary():
    """The state's outline as an (n, 2) array of lon, lat."""
    global _ring
    if _ring is None:
        if not os.path.exists(PATH):
            get = lambda u: urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})  # default agent gets 403
            with urllib.request.urlopen(get(API), timeout=60) as r:
                url = json.load(r)["simplifiedGeometryGeoJSON"]
            with urllib.request.urlopen(get(url), timeout=300) as r:
                states = json.load(r)["features"]
            (ring,) = [f["geometry"]["coordinates"][0] for f in states
                       if f["properties"]["shapeName"] == "Uttarakhand" and f["geometry"]["type"] == "Polygon"]
            os.makedirs(os.path.dirname(PATH), exist_ok=True)
            with open(PATH, "w") as f:
                json.dump(ring, f)
        with open(PATH) as f:
            _ring = np.array(json.load(f), dtype=float)
    return _ring


def in_uttarakhand(lat, lon):
    """True where a point lies inside Uttarakhand (even-odd ray casting); takes numbers or arrays."""
    y, x = np.atleast_1d(np.asarray(lat, dtype=float)), np.atleast_1d(np.asarray(lon, dtype=float))
    ring = boundary()
    inside = np.zeros(len(x), dtype=bool)
    for (x1, y1), (x2, y2) in zip(ring, np.roll(ring, -1, axis=0)):
        if y1 != y2:
            inside ^= ((y1 > y) != (y2 > y)) & (x < x1 + (y - y1) * (x2 - x1) / (y2 - y1))
    return inside if np.ndim(lat) else bool(inside[0])


if __name__ == "__main__":  # self-check: towns on both sides of the border, and the project's own nodes
    yes = {"Dehradun": (30.3165, 78.0322), "Rishikesh (FLD1)": (30.0869, 78.2676), "Chamoli (SLD2)": (30.3844, 79.2811),
           "Almora (FIR3)": (29.62, 79.68), "Pithoragarh": (29.5829, 80.2182), "Uttarkashi": (30.7268, 78.4354)}
    no = {"Shimla": (31.1048, 77.1734), "Saharanpur": (29.9640, 77.5460), "Bareilly": (28.3670, 79.4304),
          "Dadeldhura, Nepal": (29.30, 80.58), "Lucknow": (26.85, 80.95)}
    got = in_uttarakhand([p[0] for p in {**yes, **no}.values()], [p[1] for p in {**yes, **no}.values()])
    assert list(got) == [True] * len(yes) + [False] * len(no), dict(zip({**yes, **no}, got))
    assert in_uttarakhand(30.3165, 78.0322) is True
    print("uttarakhand self-check passed")
