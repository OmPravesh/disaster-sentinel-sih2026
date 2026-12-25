import os
import sys
import time
import threading
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
import json
import math
import numpy as np
try:
    import torch
    HAS_TORCH = True
except ImportError:
    torch = None
    HAS_TORCH = False
import joblib
import pandas as pd
from flask import Flask, jsonify, render_template, request, redirect, url_for

# Set up paths relative to project root
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(BASE_DIR)
sys.path.insert(0, PROJECT_ROOT)
sys.path.insert(0, os.path.join(PROJECT_ROOT, "ai"))

# Import GRU Model Definition
if HAS_TORCH:
    try:
        from ai.model_gru import DisasterGRUForecaster
    except ImportError:
        try:
            from model_gru import DisasterGRUForecaster
        except ImportError:
            DisasterGRUForecaster = None
else:
    DisasterGRUForecaster = None

# Ensure UTF-8 output encoding for Windows PowerShell / CMD
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        pass

# -------------------------------------------------------------
# Hardware GPIO Setup for Buzzer & Strobe (Jetson Orin Nano)
# -------------------------------------------------------------
HAS_JETSON_GPIO = False
GPIO = None
strobe_active_low = False

try:
    os.environ["JETSON_MODEL_NAME"] = "JETSON_ORIN_NANO"
    import Jetson.GPIO as GPIO_LIB
    GPIO_LIB.setmode(GPIO_LIB.BOARD)
    # Physical Pin 12 (BCM 18) = Buzzer primary
    # Physical Pin 32 (BCM 12) = Buzzer alternate
    # Physical Pin 16 (BCM 23) = Strobe Relay primary
    # Physical Pin 36 (BCM 16) = Strobe Relay alternate
    for p in [12, 16, 32, 36]:
        try:
            GPIO_LIB.setup(p, GPIO_LIB.OUT, initial=GPIO_LIB.LOW)
        except Exception as _p_err:
            print(f"⚠️ [GPIO] Pin {p} setup warning: {_p_err}")
    GPIO = GPIO_LIB
    HAS_JETSON_GPIO = True
    print("✅ [GPIO] Jetson.GPIO initialized: Buzzer (Pins 12 & 32) & Strobe (Pins 16 & 36)")
except Exception as _gpio_err:
    print(f"ℹ️ [GPIO] Hardware GPIO not active: {_gpio_err}")

app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, "templates"),
    static_folder=os.path.join(BASE_DIR, "static")
)
app.config["TEMPLATES_AUTO_RELOAD"] = True
app.config["SEND_FILE_MAX_AGE_DEFAULT"] = 0

# Enable Cross-Origin Resource Sharing (CORS) for VS Code Live Preview (port 3000)
@app.after_request
def add_cors_headers(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type,Authorization"
    response.headers["Access-Control-Allow-Methods"] = "GET,POST,OPTIONS"
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response

# -------------------------------------------------------------
# 1. LOAD TRAINED ML MODELS (Brain 1: Random Forest)
# -------------------------------------------------------------
MODELS_DIR = os.path.abspath(os.path.join(PROJECT_ROOT, "models"))
models = {}

def load_ml_models():
    hazard_models = {
        "fire": "fire_model.joblib",
        "pollution": "pollution_model.joblib",
        "flood": "flood_model.joblib",
        "landslide": "landslide_model.joblib"
    }
    for hazard, filename in hazard_models.items():
        path = os.path.join(MODELS_DIR, filename)
        if os.path.exists(path):
            try:
                models[hazard] = joblib.load(path)
                print(f"[OK] Loaded {hazard.upper()} Random Forest model from: {path}")
            except Exception as e:
                print(f"[WARN] Error loading {hazard} model: {e}")
        else:
            print(f"[WARN] Model file not found: {path}")

load_ml_models()

# -------------------------------------------------------------
# 1B. LOAD PYTORCH GRU FORECASTERS (Brain 2: Jetson Deep Learning)
# -------------------------------------------------------------
gru_models = {}
gru_scalers = {}

def load_gru_models():
    if not HAS_TORCH:
        print("[INFO] PyTorch not installed — running in Standard Telemetry Mode.")
        return
    # Flood GRU (FLD1)
    f_weights = os.path.join(MODELS_DIR, "flood_gru.pth")
    f_scaler = os.path.join(MODELS_DIR, "flood_gru_scaler.json")
    if os.path.exists(f_weights) and os.path.exists(f_scaler):
        try:
            with open(f_scaler, "r") as f:
                gru_scalers["FLD1"] = json.load(f)
            model = DisasterGRUForecaster(
                input_dim=len(gru_scalers["FLD1"]["features"]),
                hidden_dim=64,
                num_layers=2,
                forecast_steps=5
            )
            model.load_state_dict(torch.load(f_weights, map_location=torch.device('cpu'), weights_only=True))
            model.eval()
            gru_models["FLD1"] = model
            print(f"[OK] Loaded FLOOD PyTorch GRU Forecaster on Jetson Orin Nano Hub!")
        except Exception as e:
            print(f"[WARN] Loading Flood GRU: {e}")

    # Landslide GRU (SLD2)
    l_weights = os.path.join(MODELS_DIR, "landslide_gru.pth")
    l_scaler = os.path.join(MODELS_DIR, "landslide_gru_scaler.json")
    if os.path.exists(l_weights) and os.path.exists(l_scaler):
        try:
            with open(l_scaler, "r") as f:
                gru_scalers["SLD2"] = json.load(f)
            model = DisasterGRUForecaster(
                input_dim=len(gru_scalers["SLD2"]["features"]),
                hidden_dim=64,
                num_layers=2,
                forecast_steps=5
            )
            model.load_state_dict(torch.load(l_weights, map_location=torch.device('cpu'), weights_only=True))
            model.eval()
            gru_models["SLD2"] = model
            print(f"[OK] Loaded LANDSLIDE PyTorch GRU Forecaster on Jetson Orin Nano Hub!")
        except Exception as e:
            print(f"[WARN] Loading Landslide GRU: {e}")

    # Wildfire GRU (FIR3)
    fi_weights = os.path.join(MODELS_DIR, "fire_gru.pth")
    fi_scaler = os.path.join(MODELS_DIR, "fire_gru_scaler.json")
    if os.path.exists(fi_weights) and os.path.exists(fi_scaler):
        try:
            with open(fi_scaler, "r") as f:
                gru_scalers["FIR3"] = json.load(f)
            model = DisasterGRUForecaster(
                input_dim=len(gru_scalers["FIR3"]["features"]),
                hidden_dim=64,
                num_layers=2,
                forecast_steps=5
            )
            model.load_state_dict(torch.load(fi_weights, map_location=torch.device('cpu'), weights_only=True))
            model.eval()
            gru_models["FIR3"] = model
            print(f"[OK] Loaded WILDFIRE PyTorch GRU Forecaster on Jetson Orin Nano Hub!")
        except Exception as e:
            print(f"[WARN] Loading Wildfire GRU: {e}")

    # Pollution / Toxic Smog GRU (POL4)
    p_weights = os.path.join(MODELS_DIR, "pollution_gru.pth")
    p_scaler = os.path.join(MODELS_DIR, "pollution_gru_scaler.json")
    if os.path.exists(p_weights) and os.path.exists(p_scaler):
        try:
            with open(p_scaler, "r") as f:
                gru_scalers["POL4"] = json.load(f)
            model = DisasterGRUForecaster(
                input_dim=len(gru_scalers["POL4"]["features"]),
                hidden_dim=64,
                num_layers=2,
                forecast_steps=5
            )
            model.load_state_dict(torch.load(p_weights, map_location=torch.device('cpu'), weights_only=True))
            model.eval()
            gru_models["POL4"] = model
            print(f"[OK] Loaded POLLUTION PyTorch GRU Forecaster on Jetson Orin Nano Hub!")
        except Exception as e:
            print(f"[WARN] Loading Pollution GRU: {e}")

load_gru_models()

# Real-data danger models (see ai/train_landslide_real.py, ai/train_fire_real.py): today's danger of a
# rain-triggered landslide at SLD2 and of a forest fire around FIR3, from live weather at the node.
danger_models = {}
for _nid, _name in (("SLD2", "landslide_rain_model"), ("FIR3", "fire_danger_model")):
    try:
        from ai.real_features import fire_features, landslide_features  # also needed to unpickle the models
        with open(os.path.join(MODELS_DIR, _name + ".json")) as _f:
            danger_models[_nid] = (joblib.load(os.path.join(MODELS_DIR, _name + ".joblib")), json.load(_f))
        print(f"[OK] Loaded {_name} (real data) for {_nid}")
    except Exception as e:  # a missing file or a scikit-learn version mismatch must not stop the hub
        print(f"[WARN] {_name} not loaded ({e}): {_nid} keeps the GRU risk")

# Live weather for the real-data models: Open-Meteo's ECMWF IFS feed (the model family behind the ERA5 training
# data), fetched in the background every 30 min so a slow network never delays a forecast. FLD1 uses the last
# 24 h of hourly rain, SLD2 and FIR3 the last 31 days of daily weather. Weather data by Open-Meteo.com (CC BY 4.0).
WEATHER_DAILY = {"SLD2": "precipitation_sum,soil_moisture_0_to_7cm_mean,soil_moisture_7_to_28cm_mean,"
                         "soil_moisture_28_to_100cm_mean",
                 "FIR3": "temperature_2m_max,relative_humidity_2m_min,wind_speed_10m_max,vapour_pressure_deficit_max,"
                         "precipitation_sum,soil_moisture_0_to_7cm_mean"}
IST = timezone(timedelta(hours=5, minutes=30))
live_weather = {}  # node_id -> Open-Meteo reply + "fetched" (IST)

def weather_loop():
    while True:
        failed = False
        for nid in ("FLD1", "SLD2", "FIR3"):
            gps = node_states[nid]["gps"]
            q = {"latitude": gps["lat"], "longitude": gps["lng"], "models": "ecmwf_ifs025", "timezone": "Asia/Kolkata",
                 "past_days": 31, "forecast_days": 1,
                 **({"hourly": "precipitation"} if nid == "FLD1" else {"daily": WEATHER_DAILY[nid]})}
            try:
                with urllib.request.urlopen("https://api.open-meteo.com/v1/forecast?" + urllib.parse.urlencode(q),
                                            timeout=30) as r:
                    live_weather[nid] = {**json.load(r), "fetched": datetime.now(IST).strftime("%d %b %H:%M"),
                                         "fetched_at": time.time()}
            except Exception as e:  # keep the last good data and try again sooner
                failed = True
                print(f"[WARN] live weather for {nid}: {e}")
        time.sleep(300 if failed else 1800)

def current_weather(node_id):
    # Allow one missed 30-minute refresh, then stop using the cached feed.
    w = live_weather.get(node_id)
    return w if w and 0 <= time.time() - w["fetched_at"] < 3600 else None

def weather_inputs(node_id):
    """FLD1's rain inputs as its GRU was trained: rain of the last finished hour and of the 24 h up to it (IST)."""
    w = current_weather(node_id) if node_id == "FLD1" else None
    if not w:
        return {}
    hourly = w.get("hourly", {})
    times, rain = hourly.get("time", []), hourly.get("precipitation", [])
    now = datetime.now(IST)
    hour = now.strftime("%Y-%m-%dT%H:00")
    i = times.index(hour) if hour in times else -1
    if i < 23 or times[i - 23] != (now - timedelta(hours=23)).strftime("%Y-%m-%dT%H:00"):
        return {}
    day = rain[i - 23:i + 1]
    if len(day) != 24 or any(x is None or not math.isfinite(x) for x in day):
        return {}
    return {"rain_1h_mm": float(day[-1]), "rain_24h_mm": float(sum(day))}

# FLD1 measures the DISTANCE from the fixed ultrasonic sensor down to the water (lower = higher water).
FLOOD_WARN_DIST_M = 4.5
FLOOD_CRIT_DIST_M = 3.0

def flood_level(dist_m):
    # shortcut: the flood RF model was trained on synthetic water LEVEL (warn 6 m, crit 10 m). This linear map lines
    # those limits up with distance warn 4.5 m / crit 3 m (and 6 m sensor range -> level 2). Retrain on distance later.
    return 18.0 - (8.0 / 3.0) * float(dist_m)

# One limits table: (sensor key, warning, critical, lower_is_worse). Used by the forecast and by the status rule.
LIMITS = {
    "FLD1": ("Water_Distance_m", FLOOD_WARN_DIST_M, FLOOD_CRIT_DIST_M, True),
    "SLD2": ("Slope_Angle", 30.0, 45.0, False),
    "FIR3": ("TVOC[ppb]", 1500.0, 5000.0, False),
    "POL4": ("pm25", 60.0, 150.0, False),
}

def enforce_limits(node_id):
    """A reading past a hard limit is at least that severe, whatever the RF model says."""
    key, warn, crit, lower = LIMITS[node_id]
    node = node_states[node_id]
    v = float(node["sensors"].get(key, 0.0))
    past = (lambda th: v <= th) if lower else (lambda th: v >= th)
    if past(crit):
        node["status"] = "Hazardous"
    elif past(warn) and node["status"] == "Safe":
        node["status"] = "Warning"

def model_row(hazard_key, sensors):
    """One RF input row in the model's own feature order (FLD1 distance converted to the trained level)."""
    src = dict(sensors)
    if "Water_Distance_m" in src:
        src["River_Water_Level_m"] = flood_level(src["Water_Distance_m"])
    return pd.DataFrame([{c: src.get(c, 0.0) for c in models[hazard_key].feature_names_in_}])

# Rolling sequence buffer for all 4 GRU temporal inputs.
# Each row is ONE MODEL STEP (the mean of every packet in that window): 15 min for the flood GRU trained on
# CWC 15-min river levels, 10 min for the others. Packets arrive every few seconds, so feeding them in raw
# would squeeze ~50 s of data into what the model reads as hours.
def step_sec(node_id):
    return int(gru_scalers.get(node_id, {}).get("step_min", 10)) * 60

LINK_TIMEOUT = 15.0
CLOSED_STEPS = 9  # 9 means + the latest reading = 10 GRU inputs
node_sequence_buffers = {nid: [] for nid in LIMITS}
drill_sequences = {}
_gru_bins = {}

def add_to_gru_step(node_id, sensors, now):
    """Average packets into model steps; close the window into the GRU buffer once it has elapsed."""
    b = _gru_bins.get(node_id)
    step = step_sec(node_id)
    buf = node_sequence_buffers[node_id]
    if b and (now < b["last"] or now - b["last"] > step):
        # No packet for more than a model step. Never invent observations across a gap.
        buf.clear()
        b = None
    if b and now - b["start"] >= step:
        row = {k: round(s / c, 3) for k, (s, c) in b["sums"].items()}
        buf.append(row)
        del buf[:-CLOSED_STEPS]
        b = _gru_bins[node_id] = {"start": b["start"] + step, "sums": {}}
    if b is None:
        b = _gru_bins[node_id] = {"start": now, "sums": {}}
    b["last"] = now
    for k, v in sensors.items():
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            s = b["sums"].setdefault(k, [0.0, 0])
            s[0] += v
            s[1] += 1

# -------------------------------------------------------------
# 2. SYSTEM & NODE STATE MANAGEMENT
# -------------------------------------------------------------
hub_state = {
    "hub_id": "JETSON-ORIN-NANO-01",
    "hub_name": "NVIDIA Jetson Orin Nano (Central Hub)",
    "processor": "6-core ARM v8.2 64-bit | 1024-core Ampere GPU",
    "lora_protocol": "SX1278 LoRa SPI0 @ 433.0 MHz",
    "lora_status": "ONLINE",
    "gsm_status": "ONLINE (SIM800L RSSI: 28/31)",
    "buzzer_gpio18": False,
    "strobe_gpio23": False,
    "last_sync": datetime.now().strftime("%H:%M:%S"),
    "active_alerts_count": 0
}

# Baseline safe telemetry for the 4 nodes
node_states = {
    "FLD1": {
        "node_id": "FLD1",
        "name": "Flood Monitoring Node",
        "hazard": "Flood",
        "location": "Rishikesh · Ganga River Basin Catchment, Uttarakhand",
        "gps": {"lat": 30.0869, "lng": 78.2676},
        "status": "Safe",
        "status_display": "Disconnected",
        "connected": False,
        "last_seen": None,
        "last_seen_ago": None,
        "battery": 95,
        "lora_rssi": -68,
        "sensors": {
            "Water_Distance_m": 5.90,
            "Rainfall_mm": 12.24,
            "Rainfall_Intensity_mm_hr": 1.54,
            "Atmospheric_Pressure_hPa": 1005.40,
            "Temperature_C": 31.5,
            "Relative_Humidity_pct": 78.0
        },
        "units": {
            "Water_Distance_m": "m",
            "Rainfall_mm": "mm",
            "Rainfall_Intensity_mm_hr": "mm/h",
            "Atmospheric_Pressure_hPa": "hPa",
            "Temperature_C": "°C",
            "Relative_Humidity_pct": "%"
        },
        "hardware_layers": "Layer 1: BME280 | Layer 2: YL-83 | Layer 3: HC-SR04/JSN-SR04T"
    },
    "SLD2": {
        "node_id": "SLD2",
        "name": "Landslide Monitoring Node",
        "hazard": "Landslide",
        "location": "Chamoli · Garhwal Mountain Slope Sector 2B, Uttarakhand",
        "gps": {"lat": 30.3844, "lng": 79.2811},
        "status": "Safe",
        "status_display": "Disconnected",
        "connected": False,
        "last_seen": None,
        "last_seen_ago": None,
        "risk_prob": 0.0,
        "battery": 89,
        "lora_rssi": -72,
        "sensors": {
            "Slope_Angle": 12.0,
            "Soil_Saturation": 0.15,
            "Rainfall_mm": 10.0,
            "Temperature_C": 22.0,
            "Humidity_percent": 45.0
        },
        "units": {
            "Slope_Angle": "°",
            "Soil_Saturation": "fraction",
            "Rainfall_mm": "mm",
            "Temperature_C": "°C",
            "Humidity_percent": "%"
        },
        "hardware_layers": "Layer 1: BME280 | Layer 2: Soil Moisture v1.2 | Layer 3: MPU6050 Gyro/Tilt"
    },
    "FIR3": {
        "node_id": "FIR3",
        "name": "Fire Monitoring Node",
        "hazard": "Fire",
        "location": "Almora · Kumaon Pine Forest Perimeter, Uttarakhand",
        "gps": {"lat": 29.6200, "lng": 79.6800},
        "status": "Safe",
        "status_display": "Disconnected",
        "connected": False,
        "last_seen": None,
        "last_seen_ago": None,
        "battery": 92,
        "lora_rssi": -65,
        "sensors": {
            "Temperature[C]": 22.5,
            "Humidity[%]": 52.0,
            "TVOC[ppb]": 25.0,
            "eCO2[ppm]": 415.0,
            "Raw H2": 12300.0,
            "Raw Ethanol": 18550.0,
            "Pressure[hPa]": 939.5,
            "PM1.0": 0.5,
            "PM2.5": 0.8,
            "NC0.5": 0.5,
            "NC1.0": 0.1,
            "NC2.5": 0.01
        },
        "units": {
            "Temperature[C]": "°C",
            "Humidity[%]": "%",
            "TVOC[ppb]": "ppb",
            "eCO2[ppm]": "ppm",
            "Pressure[hPa]": "hPa",
            "PM2.5": "µg/m³"
        },
        "hardware_layers": "Layer 1: BME280 | Layer 2: MQ-2 Gas/Smoke | Layer 3: KY-026 Flame IR"
    },
    "POL4": {
        "node_id": "POL4",
        "name": "Air Quality Monitoring Node",
        "hazard": "Pollution",
        "location": "Dehradun · Selaqui Valley Industrial Corridor, Uttarakhand",
        "gps": {"lat": 30.3400, "lng": 77.8700},
        "status": "Safe",
        "status_display": "Disconnected",
        "connected": False,
        "last_seen": None,
        "last_seen_ago": None,
        "battery": 87,
        "lora_rssi": -70,
        "sensors": {
            "no2": 14.5,
            "co": 2.1,
            "pm10": 42.0,
            "pm25": 11.5
        },
        "units": {
            "no2": "ppm",
            "co": "ppm",
            "pm10": "µg/m³",
            "pm25": "µg/m³"
        },
        "hardware_layers": "Layer 1: GP2Y1010AU0F Optical Dust | Layer 2: MQ-135 Gas"
    }
}

# Keep the startup sensor defaults separate from readings modified by drills.
_baseline_sensors = {nid: dict(node["sensors"]) for nid, node in node_states.items()}

# Hub snapshots are tagged so one station's packet cannot count as another station's sample.
history_log = []

def record_history(node_id):
    now_str = datetime.now().strftime("%H:%M:%S")
    entry = {
        "node_id": node_id,
        "time": now_str,
        "fld1_distance": node_states["FLD1"]["sensors"]["Water_Distance_m"],
        "fld1_rain": node_states["FLD1"]["sensors"]["Rainfall_mm"],
        "sld2_slope": node_states["SLD2"]["sensors"]["Slope_Angle"],
        "sld2_soil": node_states["SLD2"]["sensors"]["Soil_Saturation"] * 100,
        "pol4_pm25": node_states["POL4"]["sensors"]["pm25"],
        "pol4_no2": node_states["POL4"]["sensors"]["no2"],
        "fir3_temp": node_states["FIR3"]["sensors"]["Temperature[C]"],
        "fir3_smoke": node_states["FIR3"]["sensors"]["TVOC[ppb]"]
    }
    history_log.append(entry)
    if len(history_log) > 20:
        history_log.pop(0)

# Incident history log for NDRF Operations and Incident Management
incident_log = [
    {
        "id": "INC-101",
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "node_id": "SYS",
        "hazard": "System",
        "title": "Autonomous Edge Hub Boot Sequence",
        "severity": "INFO",
        "status": "Resolved",
        "details": "NVIDIA Jetson Orin Nano AI Hub initialized. LoRa SX1278 SPI link online @ 433.0 MHz."
    }
]

# No seed points: the history chart shows an empty state until real packets arrive.

# Alarm mode per device, the single source of truth for every caller (dashboard, LoRa engine, drills):
#   "auto" - follows station limits;  "on" / "off" - operator's choice, automation can't change it
#   until the operator re-arms auto. Lives in hub_state so the dashboard shows exactly what the pins do.
alarm_mode = {"buzzer": "auto", "strobe": "auto"}
hub_state["alarm_mode"] = alarm_mode

def set_actuator_state(device: str, active: bool, is_manual: bool = False):
    """Sets actuator state in hub_state and physically writes to Jetson GPIO."""
    global HAS_JETSON_GPIO, GPIO, strobe_active_low
    active = bool(active)

    if is_manual:
        alarm_mode[device] = "on" if active else "off"
    elif alarm_mode.get(device) != "auto":
        return  # operator holds this device on or off; automation never overrides it

    if device == "buzzer":
        hub_state["buzzer_gpio18"] = active
        _drive_pins(device, [12, 32], 1 if active else 0)
        print(f"🔊 [ACTUATOR] Buzzer set to {'HIGH (3.3V ON)' if active else 'LOW (0V OFF)'} (Pins 12 & 32) [manual={is_manual}]", flush=True)
    elif device == "strobe":
        hub_state["strobe_gpio23"] = active
        hub_state["strobe_active_low"] = strobe_active_low
        # If active-low relay: LOW turns ON, HIGH turns OFF
        _drive_pins(device, [16, 36], (0 if active else 1) if strobe_active_low else (1 if active else 0))
        print(f"💡 [ACTUATOR] Strobe set to {'HIGH (3.3V ON)' if active else 'LOW (0V OFF)'} (Pins 16 & 36) [active_low={strobe_active_low}, manual={is_manual}]", flush=True)

# One lock for node/hub state: a packet is processed as a whole (AI status -> limit check -> both alarm pins)
# before any poll can read it, so the dashboard never shows a half-updated status or siren-without-strobe.
import threading as _threading
import functools as _functools
_state_lock = _threading.RLock()

def locked(fn):
    @_functools.wraps(fn)
    def wrapper(*a, **kw):
        with _state_lock:
            return fn(*a, **kw)
    return wrapper

# Pad level read back after each write: proves whether the header pin really moved (shown on Hub & LoRa)
hub_state["pin_level"] = {}

def _drive_pins(device, pins, level):
    if not (HAS_JETSON_GPIO and GPIO):
        return
    for p in pins:
        try:
            GPIO.output(p, GPIO.HIGH if level else GPIO.LOW)
            got = GPIO.input(p)
            hub_state["pin_level"][str(p)] = got
            if got != level:
                print(f"❌ [GPIO] {device} pin {p}: wrote {level}, pad reads {got} (pad not driving: pinmux/tristate?)", flush=True)
        except Exception as e:
            hub_state["pin_level"][str(p)] = None
            print(f"❌ [GPIO] {device} pin {p} write error: {e}", flush=True)

def update_hub_alert_status():
    """Syncs buzzer and strobe states with active hazardous alerts."""
    del incident_log[200:]  # bounded: drills and live alerts would otherwise grow it forever
    for nid in LIMITS:
        enforce_limits(nid)
    hazardous = [n for n in node_states.values() if n["status"] == "Hazardous"]
    warnings = [n for n in node_states.values() if n["status"] == "Warning"]
    
    hub_state["active_alerts_count"] = len(hazardous) + len(warnings)
    hub_state["last_sync"] = datetime.now().strftime("%H:%M:%S")
    
    # Auto devices follow the stations; held devices are skipped inside set_actuator_state
    set_actuator_state("buzzer", len(hazardous) > 0)
    set_actuator_state("strobe", len(hazardous) > 0)

# -------------------------------------------------------------
# 3. REST API ENDPOINTS
# -------------------------------------------------------------

_forecast_cache = {}

def all_forecasts():
    return {nid: run_gru_forecast(nid) for nid in ("FLD1", "SLD2", "FIR3", "POL4")}

def danger_index(node_id, w):
    """Today's landslide (SLD2) or fire (FIR3) danger, 0-100: where today's model chance falls among all the days
    the model was trained on. None without a model or live weather, with a gap in the feed, or (fire) off-season."""
    if node_id not in danger_models or not w or not w.get("daily"):
        return None
    model, meta = danger_models[node_id]
    today = datetime.now(IST).date()
    if w["daily"].get("time", [])[-1:] != [today.isoformat()]:
        return None
    if "danger_index" in w:
        return w["danger_index"]
    d = {key: w["daily"].get(key, [])[-32:] for key in WEATHER_DAILY[node_id].split(",")}
    if (w["daily"]["time"][-32:] != [(today - timedelta(days=i)).isoformat() for i in reversed(range(32))]
            or any(len(v) < 32 or any(x is None or not math.isfinite(x) for x in v) for v in d.values())):
        return None
    if node_id == "SLD2":
        x = landslide_features(d["precipitation_sum"], d["soil_moisture_0_to_7cm_mean"],
                               d["soil_moisture_7_to_28cm_mean"], d["soil_moisture_28_to_100cm_mean"])
    else:
        if not 2 <= today.month <= 6:
            return None  # the fire model only knows the February-June fire season
        x = fire_features(today, d["temperature_2m_max"], d["relative_humidity_2m_min"], d["wind_speed_10m_max"],
                          d["vapour_pressure_deficit_max"], d["precipitation_sum"], d["soil_moisture_0_to_7cm_mean"])
    p = model.predict_proba([x])[0, 1]
    w["danger_index"] = int(np.clip(np.searchsorted(meta["danger_quantiles"], p, side="right") - 1, 0, 100))
    return w["danger_index"]


def daily_danger(node_id, weather):
    """A weather percentile can be shown even while the sensor GRU is collecting history."""
    idx = danger_index(node_id, weather)
    if idx is None:
        return {}
    kind = "landslide" if node_id == "SLD2" else "fire"
    top = 100 - danger_models[node_id][1]["warning_index"]
    return {
        "danger_index": idx, "risk_text": f"{idx} / 100", "risk_label": f"{kind.capitalize()} danger today",
        "risk_tip": (f"Today's weather percentile among Uttarakhand {kind}-season days, 0–100. "
                     f"{100 - top}+ is the riskiest {top}% of days. Model trained on NASA {kind} records. "
                     f"Weather updated {weather['fetched']} IST."),
    }

def run_gru_forecast(node_id):
    """
    Executes PyTorch GRU multi-step future forecasting on NVIDIA Jetson Orin Nano.
    Takes a sliding window of 10 steps and projects:
    - 5 future steps (10 min each; 15 min = +75 min for the flood GRU trained on real CWC river gauges)
    - a risk: FLD1 the chance of a rapid rise, SLD2 / FIR3 today's landslide / fire danger from live weather
      (real-data models), otherwise the GRU's P(Hazardous at t+30m)
    - Early Warning Lead Time (mins before threshold breach)
    """
    drill = node_id in drill_sequences
    weather = None if drill else current_weather(node_id)
    danger = daily_danger(node_id, weather)

    def unavailable(state, reason):
        return {"success": False, "node_id": node_id, "forecast_state": state, "error": reason,
                "future_steps": [], "history_values": [], "threat_level": "UNKNOWN",
                "lead_time_minutes": None, "lead_time_label": reason, **danger}

    if not HAS_TORCH or node_id not in gru_models or node_id not in gru_scalers:
        return unavailable("unavailable", f"No GRU model registered for node {node_id}")
    
    scaler = gru_scalers[node_id]
    model = gru_models[node_id]
    features = scaler["features"]
    step_min = step_sec(node_id) // 60
    relative = bool(scaler.get("relative"))  # flood GRU from real rivers: levels are changes vs. now
    
    node = node_states[node_id]
    if drill:
        rows = drill_sequences[node_id]
        recent_seq = rows[:CLOSED_STEPS] + [{**rows[-1], **node["sensors"]}]
    else:
        if node["last_seen"] is None:
            return unavailable("waiting", "Waiting for the first station reading")
        if time.time() - node["last_seen"] > LINK_TIMEOUT:
            return unavailable("stale", "Station offline · forecast paused")
        buf = node_sequence_buffers[node_id]
        if len(buf) < CLOSED_STEPS:
            return unavailable("warming", f"Collecting history · {len(buf)}/{CLOSED_STEPS} complete {step_min}-minute intervals")
        recent_seq = buf + [{**node["sensors"], **weather_inputs(node_id)}]
    cache_key = json.dumps([drill, recent_seq, danger], sort_keys=True, default=str)
    cached = _forecast_cache.get(node_id)
    if cached and cached[0] == cache_key:
        return cached[1]  # inputs unchanged since the last poll: skip inference
    d_now = float(recent_seq[-1].get("Water_Distance_m", 0.0))
    norm_rows = []
    for row in recent_seq:
        vec = []
        for f in features:
            if relative and f == "dlevel_m":
                val = d_now - float(row.get("Water_Distance_m", d_now))  # level vs. now (the sensor looks DOWN)
            else:
                val = float(row.get(f, scaler["min"][f]))
            min_v = float(scaler["min"][f])
            max_v = float(scaler["max"][f])
            diff = max_v - min_v
            norm_v = (val - min_v) / (diff if diff != 0 else 1.0)
            vec.append(norm_v)
        norm_rows.append(vec)
        
    x_tensor = torch.tensor([norm_rows], dtype=torch.float32)
    with torch.no_grad():
        pred_reg, pred_risk = model(x_tensor)
        
    target_min = float(scaler["target_min"])
    target_max = float(scaler["target_max"])
    denorm_future = pred_reg[0].cpu().numpy() * (target_max - target_min) + target_min
    if relative:
        denorm_future = [d_now - v for v in denorm_future]  # a rise of v metres = v metres less distance
    future_vals = [round(float(v), 2) for v in denorm_future]
    horizon = len(future_vals) * step_min

    p = float(pred_risk[0][0])
    if relative and scaler.get("rise_calibration"):  # the raw head overstates the chance (re-weighted training)
        a, b = scaler["rise_calibration"]
        p = float(1.0 / (1.0 + np.exp(-(a * np.log(max(p, 1e-6) / max(1.0 - p, 1e-6)) + b))))
    risk_pct = round(p * 100, 1)
    risk_text = "<0.1%" if 0 < p < 0.001 else f"{risk_pct:.1f}%" if risk_pct < 10 else f"{risk_pct:.0f}%"
    if relative:
        risk_label = "Rapid-rise estimate"
        risk_tip = (f"Chance the river rises {scaler['rapid_rise_m']} m or more within {horizon} min "
                    "(GRU trained on CWC river gauges in Uttarakhand)"
                    + ("" if all("rain_1h_mm" in row for row in recent_seq) else ". Missing rain inputs use zero."))
        if scaler.get("rise_calibration_fit_on") == scaler.get("test") and scaler.get("test"):
            risk_tip += " Calibration used the test season. Percentages still need independent validation."
    else:
        risk_label, risk_tip = "Breach risk", "GRU probability of a hazardous state 30 min ahead"
    
    target_name, unit = {"FLD1": ("Distance to water", "m"), "SLD2": ("Slope Incline Angle", "°"),
                         "FIR3": ("Combustion Gas Density", "ppb"), "POL4": ("PM2.5 Particulate Dust", "µg/m³")}[node_id]
    _, warn_th, crit_th, lower_is_worse = LIMITS[node_id]
    past = (lambda v, th: v <= th) if lower_is_worse else (lambda v, th: v >= th)
    crit_step = next((i for i, v in enumerate(future_vals) if past(v, crit_th)), None)
    warn_step = next((i for i, v in enumerate(future_vals) if past(v, warn_th)), None)
    
    if crit_step is not None:
        lead_time_min = (crit_step + 1) * step_min
        threat_level = "CRITICAL"
        lead_time_label = f"BREACH PREDICTED IN {lead_time_min} MINS"
    elif warn_step is not None:
        lead_time_min = (warn_step + 1) * step_min
        threat_level = "WARNING"
        lead_time_label = f"SURGE PROJECTED IN {lead_time_min} MINS"
    else:
        lead_time_min = None
        threat_level = "SAFE"
        lead_time_label = f"No projected limit crossing in the next {horizon} min"
        
    steps_data = [
        {"step": f"+{(i+1)*step_min}m", "time_min": (i+1)*step_min, "predicted_value": future_vals[i]}
        for i in range(len(future_vals))
    ]
    
    target_key = "Water_Distance_m" if node_id == "FLD1" else scaler["target"]
    history_vals = [round(float(r.get(target_key, 0)), 2) for r in recent_seq]
    
    hazards_map = {
        "FLD1": "Flood",
        "SLD2": "Landslide",
        "FIR3": "Wildfire",
        "POL4": "Air Pollution"
    }

    result = {
        "success": True,
        "forecast_state": "drill" if drill else "live",
        "rain_available": all("rain_1h_mm" in row for row in recent_seq) if relative else None,
        "node_id": node_id,
        "hazard": hazards_map.get(node_id, "Hazard"),
        "target_name": target_name,
        "unit": unit,
        "thresholds": {"warning": warn_th, "critical": crit_th},
        "lower_is_worse": lower_is_worse,
        "history_values": history_vals,
        "current_value": history_vals[-1] if history_vals else 0,
        "future_steps": steps_data,
        "forecast_horizon_min": horizon,
        "risk_probability_pct": risk_pct,
        "risk_text": risk_text,
        "risk_label": risk_label,
        "risk_tip": risk_tip,
        "threat_level": threat_level,
        "lead_time_minutes": lead_time_min,
        "lead_time_label": lead_time_label,
        "ai_engine": f"DisasterGRUForecaster (PyTorch {torch.__version__} on {'Jetson Orin Nano' if HAS_JETSON_GPIO else 'CPU'})",
        **danger,
    }
    _forecast_cache[node_id] = (cache_key, result)
    return result

# -------------------------------------------------------------
# 3. PAGE VIEW ROUTES (Clean 7-Page Enterprise Platform Architecture)
# -------------------------------------------------------------

@app.route("/")
@app.route("/dashboard")
@app.route("/overview")
def dashboard_page():
    """Page 1 — Executive Command Dashboard (Foxstocks UI/UX)."""
    return render_template("dashboard.html", active_page="dashboard")

@app.route("/monitoring")
def monitoring_page():
    """Page 2 — Live Monitoring: Dedicated 4-disaster telemetry & risk tracking."""
    return render_template("monitoring.html", active_page="monitoring")

@app.route("/map")
def map_page():
    """Page 3 — Disaster Map: GIS spatial risk zones & active incidents."""
    api_key = os.environ.get("MAP_API_KEY", "")
    return render_template("map.html", active_page="map", map_api_key=api_key)

@app.route("/map3d")
def map3d_page():
    """Page 3B — 3D Himalayan Disaster GIS: WebGL 3D digital elevation model and photorealistic terrain."""
    return render_template("map3d.html", active_page="map3d")

@app.route("/alerts")
def alerts_page():
    """Page 4 — Alerts & Emergency: Prioritized alerts & NDRF SOS dispatch."""
    return render_template("alerts.html", active_page="alerts")

@app.route("/analytics")
def analytics_page():
    """Page 5 — Analytics & ML: Multi-step GRU predictions & model evaluation."""
    return render_template("analytics.html", active_page="analytics")

@app.route("/hardware")
def hardware_page():
    """Page 6 — IoT Hardware: ESP32 nodes, LoRa SPI, GPIOs, & diagnostics."""
    return render_template("hardware.html", active_page="hardware")

@app.route("/about")
def about_page():
    """Page 7 — About / System: Architecture, data pipeline, & SIH 2026 specs."""
    return render_template("about.html", active_page="about")

# Backward Compatibility Aliases & Redirects
@app.route("/nodes")
def redirect_nodes():
    return redirect(url_for('monitoring_page'))

@app.route("/forecast")
def redirect_forecast():
    return redirect(url_for('analytics_page'))

@app.route("/incidents")
def redirect_incidents():
    return redirect(url_for('alerts_page'))

@app.route("/legacy")
def legacy_page():
    """Preserves access to the legacy single-page dashboard."""
    return render_template("index.html", active_page="legacy")

# -------------------------------------------------------------
# 4. REST API DATA ENDPOINTS
# -------------------------------------------------------------

@app.route("/api/telemetry", methods=["POST"])
@locked
def ingest_telemetry():
    """
    Ingests live decoded LoRa telemetry packets from field nodes, gateway, or serial bridge.
    Executes real-time Random Forest tripwire and updates PyTorch GRU temporal buffer.
    """
    data = request.get_json(force=True, silent=True)
    if not isinstance(data, dict) or not isinstance(data.get("node_id"), str):
        return jsonify({"success": False, "error": "Missing node_id in payload"}), 400
        
    node_id = data["node_id"].upper()
    if node_id not in node_states:
        return jsonify({"success": False, "error": f"Unknown node: {node_id}"}), 404

    # A heartbeat or a broken packet must not turn a baseline or an old reading into live data.
    primary = "l1_raw" if node_id in ("FLD1", "SLD2") else "l2_raw"
    if primary not in data:
        return jsonify({"success": False, "error": f"Missing {primary} for {node_id}"}), 400
    for key in ("l1_raw", "l2_raw", "l3_raw", "battery", "rssi"):
        if key not in data:
            continue
        try:
            if isinstance(data[key], bool) or not math.isfinite(float(data[key])):
                raise ValueError
            data[key] = int(data[key]) if key in ("battery", "rssi") else float(data[key])
        except (TypeError, ValueError, OverflowError):
            return jsonify({"success": False, "error": f"Invalid {key}"}), 400

    if node_id == "FLD1":
        raw = data["l1_raw"]
        # Valid ultrasonic range in firmware is 18–600 cm. Legacy clients also send metres.
        if not (18 <= raw <= 600 or 0.18 <= raw <= 6):
            return jsonify({"success": False, "error": "Flood distance outside sensor range"}), 400

    node = node_states[node_id]
    if drill_sequences.pop(node_id, None) is not None:
        node["sensors"] = dict(_baseline_sensors[node_id])
    
    # Record heartbeat timestamp
    node["last_seen"] = time.time()
    node["connected"] = True
    node["last_seen_ago"] = 0.0
    
    # Update battery & RSSI if provided
    if "battery" in data:
        node["battery"] = data["battery"]
    if "rssi" in data:
        node["lora_rssi"] = data["rssi"]
        
    # Map physical sensor inputs to node sensor attributes
    if node_id == "FLD1":
        node["sensors"]["Water_Distance_m"] = round(raw / 100.0 if raw >= 18 else raw, 2)
        if "l2_raw" in data:
            r_val = round(float(data["l2_raw"]) * 20.0, 2)
            node["sensors"]["Rainfall_Intensity_mm_hr"] = r_val
            node["sensors"]["Rain_Intensity_mm_h"] = r_val
        if "l3_raw" in data:
            p_val = round(float(data["l3_raw"]), 1)
            node["sensors"]["Atmospheric_Pressure_hPa"] = p_val
            node["sensors"]["Pressure_hPa"] = p_val
            
    elif node_id == "SLD2":
        if "l1_raw" in data:
            node["sensors"]["Slope_Angle"] = round(float(data["l1_raw"]), 1)
        if "l2_raw" in data:
            raw_s = float(data["l2_raw"])
            node["sensors"]["Soil_Saturation"] = round(raw_s / 100.0 if raw_s > 1.0 else raw_s, 2)
            node["sensors"]["Soil_Moisture_pct"] = round(raw_s if raw_s > 1.0 else raw_s * 100.0, 1)
        if "l3_raw" in data:
            p_val = round(float(data["l3_raw"]), 1)
            node["sensors"]["Atmospheric_Pressure_hPa"] = p_val
            node["sensors"]["Pressure_hPa"] = p_val
            node["sensors"]["Pore_Pressure_kPa"] = round(max(0.0, (1013.25 - p_val) * 0.1), 1)
            
    elif node_id == "FIR3":
        if "l1_raw" in data:
            flame = float(data["l1_raw"])
        if "l2_raw" in data:
            raw_g = float(data["l2_raw"])
            node["sensors"]["TVOC[ppb]"] = round(raw_g * 5000.0 if raw_g <= 1.0 else raw_g, 1)
        if "l3_raw" in data:
            node["sensors"]["Temperature[C]"] = round(float(data["l3_raw"]), 1)
            
    elif node_id == "POL4":
        if "l1_raw" in data:
            raw_aqi = float(data["l1_raw"])
            node["sensors"]["co"] = round(raw_aqi / 20.0, 1)
        if "l2_raw" in data:
            raw_pm = float(data["l2_raw"])
            node["sensors"]["pm25"] = round(raw_pm, 1)
            node["sensors"]["pm10"] = round(raw_pm * 2.2, 1)

    # Average into the current GRU step (FLD1 also carries the live rain its GRU was trained with)
    if node_id in node_sequence_buffers:
        add_to_gru_step(node_id, {**node["sensors"], **weather_inputs(node_id)}, node["last_seen"])

    # Run AI inference:
    # 1. Random Forest Tripwire
    hazard_key = node["hazard"].lower()
    if hazard_key in models:
        try:
            df = model_row(hazard_key, node["sensors"])
            if hazard_key == "fire":
                pred = models[hazard_key].predict(df)[0]
                node["status"] = "Hazardous" if pred == 1 else "Safe"
            elif hazard_key == "landslide":
                prob = models[hazard_key].predict_proba(df)[0][list(models[hazard_key].classes_).index('Hazardous')]  # classes are ['Hazardous','Safe']: never index blindly
                node["risk_prob"] = round(prob * 100, 1)
                node["status"] = "Hazardous" if prob >= 0.70 else ("Warning" if prob >= 0.35 else "Safe")
            else:
                pred = models[hazard_key].predict(df)[0]
                node["status"] = str(pred)
        except Exception:
            pass

    # 2. PyTorch GRU 5-step future forecast
    forecast_result = run_gru_forecast(node_id)
    if forecast_result and forecast_result.get("success"):
        threat = forecast_result.get("threat_level")
        if threat == "CRITICAL" and node["status"] != "Hazardous":
            node["status"] = "Warning"

    # Record point into history log & update actuators
    record_history(node_id)
    update_hub_alert_status()

    return jsonify({
        "success": True,
        "node_id": node_id,
        "status": node["status"],
        "sensors": node["sensors"],
        "forecast": forecast_result
    })

@app.route("/api/incidents", methods=["GET"])
def get_incidents():
    """Returns chronological disaster incident history log."""
    return jsonify({
        "success": True,
        "incidents": incident_log
    })

@app.route("/api/nodes", methods=["GET"])
def get_nodes():
    """Returns real-time telemetry, node health, and hub status with active heartbeat detection."""
    refresh_links()
    return jsonify({"success": True, "hub": hub_state, "nodes": node_states})

@app.route("/api/state", methods=["GET"])
@locked
def get_state():
    """Everything a page polls, in one request (nodes, hub, forecasts, recent incidents)."""
    refresh_links()
    return jsonify({"success": True, "hub": hub_state, "nodes": node_states,
                    "forecasts": all_forecasts(), "incidents": incident_log[:50]})

def refresh_links():
    now = time.time()
    for nid, node in node_states.items():
        last = node.get("last_seen")
        if last is None:
            node["connected"] = False
            node["last_seen_ago"] = None
            node["status_display"] = "Disconnected"
        elif (now - last) > LINK_TIMEOUT:
            node["connected"] = False
            node["last_seen_ago"] = round(now - last, 1)
            node["status_display"] = "Disconnected"
        else:
            node["connected"] = True
            node["last_seen_ago"] = round(now - last, 1)
            node["status_display"] = node["status"]

@app.route("/api/history", methods=["GET"])
@locked
def get_history():
    """Returns telemetry history for Chart.js trend lines."""
    return jsonify({
        "success": True,
        "history": history_log
    })

@app.route("/api/forecast/<node_id>", methods=["GET"])
@locked
def get_node_forecast(node_id):
    """Returns Jetson GRU 5-step future forecast and early lead-time for specific node."""
    res = run_gru_forecast(node_id.upper())
    return jsonify(res)

@app.route("/api/forecast", methods=["GET"])
@locked
def get_all_forecasts():
    """Returns forecasts for all 4 deep-learning enabled edge nodes (FLD1, SLD2, FIR3, POL4)."""
    return jsonify({
        "success": True,
        "forecasts": all_forecasts()
    })

@app.route("/api/actuators", methods=["GET"])
def get_actuators_status():
    """Returns the live state of physical actuators (Buzzer & Strobe) on Jetson."""
    return jsonify({
        "success": True,
        "actuators": {
            "buzzer": {
                "name": "Acoustic Siren (Buzzer)",
                "physical_pin": 12,
                "bcm_gpio": 18,
                "state": hub_state.get("buzzer_gpio18", False),
                "mode": alarm_mode["buzzer"],
                "manual_override": alarm_mode["buzzer"] != "auto",
                "gpio_hardware_active": HAS_JETSON_GPIO
            },
            "strobe": {
                "name": "Warning Strobe / LEDs",
                "physical_pin": 16,
                "bcm_gpio": 23,
                "state": hub_state.get("strobe_gpio23", False),
                "mode": alarm_mode["strobe"],
                "manual_override": alarm_mode["strobe"] != "auto",
                "active_low": strobe_active_low,
                "gpio_hardware_active": HAS_JETSON_GPIO
            }
        }
    })

@app.route("/api/actuators/<device>/toggle", methods=["POST"])
@locked
def toggle_actuator(device):
    """Allows manual override of Jetson GPIO18 Buzzer or GPIO23 Strobe."""
    if device == "buzzer":
        new_state = not hub_state["buzzer_gpio18"]
        set_actuator_state("buzzer", new_state, is_manual=True)
        return jsonify({"success": True, "device": device, "state": new_state})
    elif device == "strobe":
        new_state = not hub_state["strobe_gpio23"]
        set_actuator_state("strobe", new_state, is_manual=True)
        return jsonify({"success": True, "device": device, "state": new_state})
    else:
        return jsonify({"success": False, "error": "Unknown device"}), 400

@app.route("/api/actuators/<device>/<action>", methods=["POST"])
@locked
def control_actuator(device, action):
    """Explicit on / off / pulse control for actuators: /api/actuators/buzzer/on or off or pulse."""
    if device not in ["buzzer", "strobe"]:
        return jsonify({"success": False, "error": "Unknown device"}), 400
        
    action = action.lower()
    if action in ["on", "1", "true", "start", "activate"]:
        set_actuator_state(device, True, is_manual=True)
        return jsonify({"success": True, "device": device, "action": action, "state": True})
    elif action in ["off", "0", "false", "stop", "deactivate"]:
        set_actuator_state(device, False, is_manual=True)
        return jsonify({"success": True, "device": device, "action": action, "state": False})
    elif action in ["auto_on", "auto_off"]:
        # Automation (LoRa engine): obeys the operator's hold, so a silenced alarm stays silent
        set_actuator_state(device, action == "auto_on", is_manual=False)
        return jsonify({"success": True, "device": device, "action": action, "state": hub_state[DEVICE_KEY[device]], "mode": alarm_mode[device]})
    elif action == "auto":
        # Re-arm: hand the device back to the station limits and apply them now
        alarm_mode[device] = "auto"
        update_hub_alert_status()
        return jsonify({"success": True, "device": device, "action": action, "state": hub_state[DEVICE_KEY[device]], "mode": "auto"})
    elif action == "pulse":
        if alarm_mode[device] != "auto":
            return jsonify({"success": True, "device": device, "action": "pulse", "skipped": "held by operator"})
        import threading
        def _pulse():
            with _state_lock:
                set_actuator_state(device, True)
            time.sleep(2.5)
            with _state_lock:
                set_actuator_state(device, False)
                update_hub_alert_status()  # back to whatever the stations call for
        threading.Thread(target=_pulse, daemon=True).start()
        return jsonify({"success": True, "device": device, "action": "pulse", "duration_sec": 2.5})
    else:
        return jsonify({"success": False, "error": f"Unknown action: {action}"}), 400

DEVICE_KEY = {"buzzer": "buzzer_gpio18", "strobe": "strobe_gpio23"}

@app.route("/api/actuators/all/<action>", methods=["POST"])
@locked
def all_actuators(action):
    """Master control for siren + strobe together: on, off (silenced until re-armed) or auto."""
    action = action.lower()
    if action not in ("on", "off", "auto"):
        return jsonify({"success": False, "error": f"Unknown action: {action}"}), 400
    for dev in ("buzzer", "strobe"):
        if action == "auto":
            alarm_mode[dev] = "auto"
        else:
            set_actuator_state(dev, action == "on", is_manual=True)
    if action == "auto":
        update_hub_alert_status()
    return jsonify({"success": True, "mode": dict(alarm_mode),
                    "buzzer": hub_state["buzzer_gpio18"], "strobe": hub_state["strobe_gpio23"]})

@app.route("/api/actuators/strobe/mode", methods=["POST", "GET"])
@locked
def toggle_strobe_polarity():
    """Toggles or sets relay polarity: active-high (standard) or active-low."""
    global strobe_active_low
    if request.method == "POST":
        data = request.get_json(silent=True) or {}
        mode = data.get("mode", "").lower()
        if mode in ["low", "active_low"]:
            strobe_active_low = True
        elif mode in ["high", "active_high"]:
            strobe_active_low = False
        else:
            strobe_active_low = not strobe_active_low
        hub_state["strobe_active_low"] = strobe_active_low
        # Re-apply current state with the new polarity
        set_actuator_state("strobe", hub_state.get("strobe_gpio23", False), is_manual=alarm_mode["strobe"] != "auto")  # same state, new pin level
    return jsonify({
        "success": True, 
        "active_low": strobe_active_low, 
        "mode": "Active-LOW (LOW=ON)" if strobe_active_low else "Active-HIGH (HIGH=ON)"
    })

@app.route("/api/simulate/<scenario>", methods=["POST"])
@locked
def simulate_scenario(scenario):
    """
    SIH Presentation Endpoint:
    Triggers simulated disaster events on hardware nodes and executes live ML inference!
    """
    scenario = scenario.lower()
    
    if scenario == "flash_flood":
        node = node_states["FLD1"]
        node["sensors"]["Water_Distance_m"] = 1.75
        node["sensors"]["Rainfall_mm"] = 275.40
        node["sensors"]["Rainfall_Intensity_mm_hr"] = 52.10
        node["sensors"]["Atmospheric_Pressure_hPa"] = 979.40
        node["sensors"]["Temperature_C"] = 17.2
        node["sensors"]["Relative_Humidity_pct"] = 96.0
        
        # Update GRU sequence buffer with surge trajectory
        drill_sequences["FLD1"] = [
            {
                "Water_Distance_m": round(5.8 - 0.43 * i, 2),
                "Rainfall_mm": round(45.0 + 24.5 * i, 1),
                "Rainfall_Intensity_mm_hr": round(6.0 + 4.8 * i, 1),
                "rain_1h_mm": round(6.0 + 4.8 * i, 1),  # the flood GRU's rain inputs (live weather outside drills)
                "rain_24h_mm": round(45.0 + 24.5 * i, 1),
                "Atmospheric_Pressure_hPa": round(1005.0 - 2.7 * i, 1),
                "Temperature_C": round(30.0 - 1.3 * i, 1),
                "Relative_Humidity_pct": round(75.0 + 2.2 * i, 1)
            }
            for i in range(10)
        ]
        
        # Run Random Forest Tripwire
        if "flood" in models:
            df = model_row("flood", node["sensors"])
            pred = models["flood"].predict(df)[0]
            node["status"] = pred
        else:
            node["status"] = "Hazardous"
            
        incident_log.insert(0, {
            "id": f"INC-{len(incident_log)+101}",
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "node_id": "FLD1",
            "hazard": "Flood",
            "title": "Rishikesh Ganga River Surge Detected",
            "severity": "CRITICAL",
            "status": "Active",
            "details": "Water surface rose to 1.75 m below the sensor at Rishikesh Ganga Station #4 (critical under 3.0 m)."
        })

    elif scenario == "landslide_collapse":
        node = node_states["SLD2"]
        node["sensors"]["Slope_Angle"] = 58.5
        node["sensors"]["Soil_Saturation"] = 0.86
        node["sensors"]["Rainfall_mm"] = 168.0
        node["sensors"]["Temperature_C"] = 14.2
        node["sensors"]["Humidity_percent"] = 93.0
        
        # Update GRU sequence buffer with landslide slope tilt trajectory
        drill_sequences["SLD2"] = [
            {
                "Slope_Angle": round(12.0 + 4.9 * i, 1),
                "Soil_Saturation": round(0.18 + 0.072 * i, 2),
                "Rainfall_mm": round(15.0 + 16.2 * i, 1),
                "Temperature_C": round(22.0 - 0.8 * i, 1),
                "Humidity_percent": round(48.0 + 4.8 * i, 1)
            }
            for i in range(10)
        ]
        
        if "landslide" in models:
            df = model_row("landslide", node["sensors"])
            prob = models["landslide"].predict_proba(df)[0][list(models["landslide"].classes_).index('Hazardous')]
            node["risk_prob"] = round(prob * 100, 1)
            node["status"] = "Hazardous" if prob >= 0.70 else ("Warning" if prob >= 0.35 else "Safe")
        else:
            node["status"] = "Hazardous"
            node["risk_prob"] = 98.4

        incident_log.insert(0, {
            "id": f"INC-{len(incident_log)+101}",
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "node_id": "SLD2",
            "hazard": "Landslide",
            "title": "Chamoli Garhwal Slope Shear Failure",
            "severity": "CRITICAL",
            "status": "Active",
            "details": "Chamoli slope tilt angle accelerated to 58.5°. Soil saturation at 86%. Rapid downslope displacement imminent."
        })

    elif scenario == "forest_fire":
        node = node_states["FIR3"]
        node["sensors"]["Temperature[C]"] = 78.4
        node["sensors"]["Humidity[%]"] = 14.2
        node["sensors"]["TVOC[ppb]"] = 18450
        node["sensors"]["eCO2[ppm]"] = 4210
        node["sensors"]["Raw H2"] = 12800.0
        node["sensors"]["Raw Ethanol"] = 19500.0
        node["sensors"]["Pressure[hPa]"] = 939.1
        node["sensors"]["PM1.0"] = 25.0
        node["sensors"]["PM2.5"] = 385.0
        node["sensors"]["NC0.5"] = 120.0
        node["sensors"]["NC1.0"] = 45.0
        node["sensors"]["NC2.5"] = 8.0
        
        # Update GRU sequence buffer with smoldering combustion surge trajectory
        drill_sequences["FIR3"] = [
            {
                "Temperature[C]": round(25.0 + 5.5 * i, 1),
                "Humidity[%]": round(50.0 - 3.8 * i, 1),
                "TVOC[ppb]": round(800.0 + 1850.0 * i, 1),
                "eCO2[ppm]": round(717.0 + 380.0 * i, 1),
                "Pressure[hPa]": round(939.1 - 0.3 * i, 1),
                "PM2.5": round(2.5 + 40.0 * i, 1)
            }
            for i in range(10)
        ]
        
        if "fire" in models:
            df = model_row("fire", node["sensors"])
            pred = models["fire"].predict(df)[0]
            node["status"] = "Hazardous" if pred == 1 else "Safe"
        else:
            node["status"] = "Hazardous"

        incident_log.insert(0, {
            "id": f"INC-{len(incident_log)+101}",
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "node_id": "FIR3",
            "hazard": "Wildfire",
            "title": "Almora Kumaon Pine Forest Wildfire",
            "severity": "CRITICAL",
            "status": "Active",
            "details": "Combustion gas TVOC spiked to 18,450 ppb in Almora Pine Forest Reserve. Ambient temperature 78.4°C. Flame sensor tripwire positive."
        })

    elif scenario == "toxic_smog":
        node = node_states["POL4"]
        node["sensors"]["no2"] = 96.5
        node["sensors"]["co"] = 39.2
        node["sensors"]["pm10"] = 460.0
        node["sensors"]["pm25"] = 275.0
        
        # Update GRU sequence buffer with industrial smog inversion surge trajectory
        drill_sequences["POL4"] = [
            {
                "no2": round(14.5 + 8.5 * i, 1),
                "co": round(2.1 + 3.8 * i, 1),
                "pm10": round(42.0 + 42.5 * i, 1),
                "pm25": round(11.5 + 27.5 * i, 1)
            }
            for i in range(10)
        ]
        
        if "pollution" in models:
            df = model_row("pollution", node["sensors"])
            pred = models["pollution"].predict(df)[0]
            node["status"] = pred
        else:
            node["status"] = "Hazardous"

        incident_log.insert(0, {
            "id": f"INC-{len(incident_log)+101}",
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "node_id": "POL4",
            "hazard": "Air Pollution",
            "title": "Dehradun Selaqui Valley Severe Smog Inversion",
            "severity": "CRITICAL",
            "status": "Active",
            "details": "Particulate dust PM2.5 jumped to 275 µg/m³ in Dehradun Selaqui Industrial Corridor (Severe Hazardous > 150 µg/m³). Atmospheric inversion layer trapped pollutants."
        })

    elif scenario == "all_clear":
        drill_sequences.clear()
        
        # Reset FLD1
        node_states["FLD1"]["sensors"] = {
            "Water_Distance_m": 5.90, "Rainfall_mm": 12.24, "Rainfall_Intensity_mm_hr": 1.54,
            "Atmospheric_Pressure_hPa": 1005.40, "Temperature_C": 31.5, "Relative_Humidity_pct": 78.0
        }
        node_states["FLD1"]["status"] = "Safe"
        
        # Reset SLD2
        node_states["SLD2"]["sensors"] = {
            "Slope_Angle": 12.0, "Soil_Saturation": 0.15, "Rainfall_mm": 10.0,
            "Temperature_C": 22.0, "Humidity_percent": 45.0
        }
        node_states["SLD2"]["risk_prob"] = 0.0
        node_states["SLD2"]["status"] = "Safe"
        
        # Reset FIR3
        node_states["FIR3"]["sensors"] = {
            "Temperature[C]": 22.5, "Humidity[%]": 52.0, "TVOC[ppb]": 25.0, "eCO2[ppm]": 415.0,
            "Raw H2": 12300.0, "Raw Ethanol": 18550.0, "Pressure[hPa]": 939.5, "PM1.0": 0.5,
            "PM2.5": 0.8, "NC0.5": 0.5, "NC1.0": 0.1, "NC2.5": 0.01
        }
        node_states["FIR3"]["status"] = "Safe"
        
        # Reset POL4
        node_states["POL4"]["sensors"] = {
            "no2": 14.5, "co": 2.1, "pm10": 42.0, "pm25": 11.5
        }
        node_states["POL4"]["status"] = "Safe"

        for inc in incident_log:
            if inc["status"] == "Active":
                inc["status"] = "Resolved"
                
        incident_log.insert(0, {
            "id": f"INC-{len(incident_log)+101}",
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "node_id": "ALL",
            "hazard": "System",
            "title": "Network All Clear · Environmental Normalization",
            "severity": "INFO",
            "status": "Resolved",
            "details": "All 4 edge stations returned to nominal safe baseline levels. Actuators reset."
        })

    else:
        return jsonify({"success": False, "error": "Unknown scenario"}), 400

    # Drills do not update radio timestamps, live sample history, or live GRU windows.
    for nid in (node_states if scenario == "all_clear" else drill_sequences):
        node_states[nid].update(last_seen=None, last_seen_ago=None, connected=False,
                                status_display="Disconnected")
    update_hub_alert_status()
    
    return jsonify({
        "success": True,
        "scenario": scenario,
        "hub": hub_state,
        "nodes": node_states,
        "forecasts": all_forecasts()
    })

@app.route("/api/sos", methods=["POST"])
def send_sos():
    """Simulates an automated SIM800L GSM emergency broadcast to NDRF."""
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    active_threats = [
        f"{n['node_id']} ({n['hazard'].upper()} - {n['location']})" 
        for n in node_states.values() if n["status"] in ["Warning", "Hazardous"]
    ]
    
    sms_payload = {
        "timestamp": now_str,
        "source": "DISASTER-SENTINEL-ORIN-HUB",
        "recipient": "+91-11-24363260 (National Disaster Response Force HQ)",
        "protocol": "GSM AT+CMGS via SIM800L UART1",
        "message": f"CRITICAL DISASTER SOS [{now_str}]: Active emergency triggered at: {', '.join(active_threats) if active_threats else 'Manual Evacuation Alert'}. Deploy response units immediately."
    }
    return jsonify({"success": True, "sms": sms_payload})

def load_web_config():
    config_path = os.path.join(PROJECT_ROOT, "jetson", "config.yaml")
    if os.path.exists(config_path):
        try:
            import yaml
            with open(config_path, "r", encoding="utf-8") as f:
                cfg = yaml.safe_load(f)
                return cfg.get("web_dashboard", {})
        except Exception:
            pass
    return {}

if __name__ == "__main__":
    import argparse
    import socket

    parser = argparse.ArgumentParser(description="Disaster Sentinel Central Command Server")
    parser.add_argument("--port", type=int, default=None, help="Port to run the server on")
    parser.add_argument("--host", type=str, default=None, help="Host to bind to")
    parser.add_argument("--debug", action="store_true", help="Flask debugger (local use only)")
    args, _ = parser.parse_known_args()

    web_cfg = load_web_config()
    host = args.host or os.environ.get("HOST") or web_cfg.get("host", "0.0.0.0")

    def is_port_available(p, h="127.0.0.1"):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind((h, p))
                return True
            except OSError:
                return False

    port_candidate = args.port or (int(os.environ["PORT"]) if "PORT" in os.environ else int(web_cfg.get("port", 5000)))
    port = port_candidate

    if not is_port_available(port):
        for fallback in [5001, 8080, 5050, 8000]:
            if is_port_available(fallback):
                print(f"[!] Notice: Port {port} is occupied by another process. Automatically using port {fallback}.")
                port = fallback
                break

    debug = "--debug" in sys.argv  # never by default: the Werkzeug debugger on 0.0.0.0 allows remote code execution

    print("\n=======================================================")
    print("  DISASTER SENTINEL - CENTRAL COMMAND DASHBOARD SERVER")
    print("  NVIDIA Jetson Orin Nano AI Hub | SIH 2026 Qualcomm")
    print("=======================================================")
    print(f"  -> Web Dashboard URL: http://localhost:{port}")
    print(f"  -> LoRa Receiver API: http://localhost:{port}/api/nodes")
    print("=======================================================\n")
    threading.Thread(target=weather_loop, daemon=True).start()
    app.run(host=host, port=port, debug=debug, use_reloader=False, threaded=True)

