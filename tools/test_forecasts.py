"""Offline regression checks. Run python -m unittest tools.test_forecasts."""
import sys
import unittest
from datetime import datetime, timedelta
from unittest.mock import patch

import numpy as np
import pandas as pd

from ai.train_flood_real import split_windows, station_windows

# Never initialise the physical siren/strobe on import.
with patch.dict(sys.modules, {"Jetson.GPIO": None}):
    from web import server as hub


class ForecastTests(unittest.TestCase):
    def setUp(self):
        self.client = hub.app.test_client()
        self.client.post("/api/simulate/all_clear")
        for rows in hub.node_sequence_buffers.values():
            rows.clear()
        hub._gru_bins.clear()
        hub.live_weather.clear()
        hub.history_log.clear()

    def packet(self, seconds, cm=550):
        with patch.object(hub.time, "time", return_value=seconds):
            result = self.client.post("/api/telemetry", json={"node_id": "FLD1", "l1_raw": cm})
        self.assertEqual(result.status_code, 200)
        return result.json["forecast"]

    def test_wait_warm_live_outage(self):
        forecasts = self.client.get("/api/state").json["forecasts"]
        for fc in forecasts.values():
            self.assertEqual(fc["forecast_state"], "waiting")
            self.assertFalse(fc["future_steps"])
        for i in range(9):
            self.assertEqual(self.packet(i * 900)["forecast_state"], "warming")
        live = self.packet(8100, 530)
        self.assertEqual(live["forecast_state"], "live")
        self.assertEqual(live["history_values"], [5.5] * 9 + [5.3])
        self.assertEqual([p["time_min"] for p in live["future_steps"]], [15, 30, 45, 60, 75])
        self.assertFalse(live["rain_available"])
        with patch.object(hub.time, "time", return_value=8116):
            stale = self.client.get("/api/forecast/FLD1").json
            self.assertEqual(stale["forecast_state"], "stale")
            self.assertFalse(stale["future_steps"])
        self.assertEqual(self.packet(10800)["forecast_state"], "warming")
        self.assertEqual(hub.node_sequence_buffers["FLD1"], [])

    def test_drill_isolation(self):
        self.packet(0)
        self.packet(900)
        for scenario, node in (("flash_flood", "FLD1"), ("forest_fire", "FIR3"),
                               ("landslide_collapse", "SLD2"), ("toxic_smog", "POL4")):
            fc = self.client.post("/api/simulate/" + scenario).json["forecasts"][node]
            self.assertEqual(fc["forecast_state"], "drill")
            self.assertEqual(len(fc["future_steps"]), 5)
        self.assertEqual(self.packet(905)["forecast_state"], "warming")
        self.assertEqual(len(hub.node_sequence_buffers["FLD1"]), 1)
        self.assertEqual(hub.node_states["FLD1"]["sensors"]["Temperature_C"],
                         hub._baseline_sensors["FLD1"]["Temperature_C"])
        history = self.client.get("/api/history").json["history"]
        self.assertEqual([row["node_id"] for row in history], ["FLD1"] * 3)

    def test_bad_packets_do_not_update_link_or_history(self):
        for invalid in ({}, {"l1_raw": "NaN"}, {"l1_raw": 500, "l2_raw": None}, {"l1_raw": False},
                        {"l1_raw": 0}, {"l1_raw": 601}):
            result = self.client.post("/api/telemetry", json={"node_id": "FLD1", **invalid})
            self.assertEqual(result.status_code, 400)
        self.assertIsNone(hub.node_states["FLD1"]["last_seen"])
        self.assertFalse(hub.history_log)

    def test_close_range_sensor_during_warmup(self):
        self.assertEqual(self.packet(1, 18)["forecast_state"], "warming")
        flood = hub.node_states["FLD1"]
        self.assertEqual(flood["sensors"]["Water_Distance_m"], 0.18)
        self.assertEqual(flood["status"], "Hazardous")

    def test_windows_do_not_drift_or_duplicate(self):
        for t, value in [(0, 1), (300, 3), (901, 6), (1800, 7)]:
            hub.add_to_gru_step("FLD1", {"v": value}, t)
        self.assertEqual(hub.node_sequence_buffers["FLD1"], [{"v": 2}, {"v": 6}])

    def test_expired_rain_is_not_reused(self):
        now = datetime.now(hub.IST)
        hours = [(now - timedelta(hours=i)).strftime("%Y-%m-%dT%H:00") for i in reversed(range(24))]
        hub.live_weather["FLD1"] = {"fetched_at": 10, "fetched": "test",
                                    "hourly": {"time": hours, "precipitation": [1] * 24}}
        with patch.object(hub.time, "time", return_value=12):
            self.assertEqual(hub.weather_inputs("FLD1"), {"rain_1h_mm": 1, "rain_24h_mm": 24})
        with patch.object(hub.time, "time", return_value=3610):
            self.assertEqual(hub.weather_inputs("FLD1"), {})

    def test_daily_weather_score_is_independent_of_station_forecast(self):
        today = datetime.now(hub.IST).date()
        dates = [(today - timedelta(days=i)).isoformat() for i in reversed(range(32))]
        daily = {key: [0.2] * 32 for key in hub.WEATHER_DAILY["SLD2"].split(",")}
        daily["time"] = dates
        hub.live_weather["SLD2"] = {"fetched_at": hub.time.time(), "fetched": "test", "daily": daily}
        result = self.client.get("/api/forecast/SLD2").json
        self.assertEqual(result["forecast_state"], "waiting")
        self.assertIn(result["danger_index"], range(101))
        self.assertFalse(result["future_steps"])
        dates[-1] = dates[-2]
        self.assertNotIn("danger_index", self.client.get("/api/forecast/SLD2").json)


class TrainingTests(unittest.TestCase):
    def test_calibration_excludes_test_and_straddling_windows(self):
        times = pd.to_datetime(["2024-07-01 08:00", "2025-07-20 12:00", "2025-07-31 23:45",
                                "2025-08-01 05:00", "2025-08-03 12:00", "2026-07-01 09:00"])
        self.assertEqual([np.flatnonzero(mask).tolist() for mask in split_windows(times)],
                         [[0], [1], [4], [5]])

    def test_missing_past_hour_invalidates_rain_but_future_hour_does_not(self):
        levels = pd.DataFrame({"time": pd.date_range("2025-08-03", periods=15, freq="15min"),
                               "level_m": 40.2 + np.arange(15) * 0.01})
        rain = pd.DataFrame({"time": pd.date_range("2025-08-01", periods=51, freq="h"), "rain_mm": 1.0})
        x, y, _, _ = station_windows("gauge", levels, rain)
        self.assertEqual(x.shape, (1, 10, 3))
        self.assertAlmostEqual(y[0, -1], 0.05)
        self.assertEqual(len(station_windows("gauge", levels, rain.drop(40))[0]), 0)
