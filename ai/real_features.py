"""Model inputs shared by training (ai/train_*_real.py) and the live server (web/server.py),
so both compute them exactly the same way.

Every input is a list of daily values, oldest first, whose LAST item is today (31 days or more).
Weather comes from Open-Meteo: ERA5 history for training, the ECMWF forecast (same model family) live.
"""
import math

import numpy as np

LANDSLIDE_FEATURES = ["rain_today_mm", "rain_1d_mm", "rain_3d_mm", "rain_7d_mm", "rain_15d_mm", "rain_30d_mm",
                      "soil_0_7cm", "soil_7_28cm", "soil_28_100cm"]

FIRE_FEATURES = ["tmax_c", "rhmin_pct", "wind_max_kmh", "vpd_max_kpa", "rain_today_mm", "rain_7d_mm",
                 "rain_30d_mm", "dry_days", "soil_0_7cm", "season_sin", "season_cos"]


_RAIN_COLS = [i for i, f in enumerate(LANDSLIDE_FEATURES) if f.startswith("rain")]


def log_rain(a):
    """log1p of the landslide rain columns, for the logistic model: 300 mm is not 10x as bad as 30 mm.
    Kept here, not in the trainer, so the saved model can be unpickled by the server."""
    a = np.array(a, dtype=float)
    a[:, _RAIN_COLS] = np.log1p(a[:, _RAIN_COLS])
    return a


def _total(xs):
    return float(sum(x or 0.0 for x in xs))


def landslide_features(rain, sm_0_7, sm_7_28, sm_28_100):
    """Today's rain, the rain of the days before it, and yesterday's soil moisture at three depths."""
    past = rain[:-1]
    return [float(rain[-1] or 0.0), float(past[-1] or 0.0), _total(past[-3:]), _total(past[-7:]),
            _total(past[-15:]), _total(past[-30:]), sm_0_7[-2], sm_7_28[-2], sm_28_100[-2]]


def fire_features(day, tmax, rhmin, wind, vpd, rain, sm_0_7):
    """Today's heat, dryness and wind, how long since it rained, and where we are in the fire season."""
    past = rain[:-1]
    dry = 0
    for r in reversed(past[-30:]):
        if (r or 0.0) >= 1.0:
            break
        dry += 1
    angle = 2 * math.pi * day.timetuple().tm_yday / 365.25
    return [tmax[-1], rhmin[-1], wind[-1], vpd[-1], float(rain[-1] or 0.0), _total(past[-7:]), _total(past[-30:]),
            dry, sm_0_7[-2], math.sin(angle), math.cos(angle)]


if __name__ == "__main__":  # self-check
    from datetime import date
    rain = [0.0] * 25 + [5.0, 0.0, 0.0, 12.0, 0.0, 40.0, 7.0]
    f = landslide_features(rain, [0.3] * 32, [0.31] * 32, [0.32] * 32)
    assert f[:6] == [7.0, 40.0, 52.0, 57.0, 57.0, 57.0] and f[6:] == [0.3, 0.31, 0.32], f
    assert np.allclose(log_rain([f])[0], np.log1p(f[:6]).tolist() + f[6:]), log_rain([f])
    g = fire_features(date(2024, 4, 15), [30.0] * 32, [20] * 32, [12.0] * 32, [2.0] * 32, rain, [0.2] * 32)
    assert g[7] == 0 and g[5] == 57.0, g  # rained 40 mm yesterday -> 0 dry days
    print("real_features self-check passed")
