"""Self-check for the alarm hold rules: run `python tools/test_alarm_modes.py` (no GPIO needed).

An operator's Off must survive new critical readings and LoRa-engine requests until re-armed.
"""
import contextlib
import importlib.util
import io
import os
import sys

if os.path.exists("/etc/nv_tegra_release"):
    sys.exit("Refusing to run on the Jetson: importing the server drives the real siren and strobe pins. Run it on the laptop.")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.argv = [sys.argv[0]]
spec = importlib.util.spec_from_file_location("server", os.path.join(ROOT, "web", "server.py"))
srv = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()):
    spec.loader.exec_module(srv)
c = srv.app.test_client()


def state():
    h = c.get("/api/state").json["hub"]
    return h["buzzer_gpio18"], h["strobe_gpio23"]


def post(*paths):
    with contextlib.redirect_stdout(io.StringIO()):
        for p in paths:
            assert c.post(p).json.get("success", True), p


post("/api/simulate/flash_flood")
assert state() == (True, True), "auto: critical station should sound"
post("/api/actuators/all/off")
assert state() == (False, False), "silence"
post("/api/simulate/flash_flood", "/api/actuators/buzzer/auto_on", "/api/actuators/strobe/auto_on", "/api/actuators/buzzer/pulse")
assert state() == (False, False), "silenced alarm must stay off under critical data and LoRa requests"
post("/api/actuators/all/auto")
assert state() == (True, True), "re-arm applies the current critical state"
post("/api/simulate/all_clear")
assert state() == (False, False), "auto clears with the stations"
post("/api/actuators/all/on", "/api/simulate/all_clear")
assert state() == (True, True), "master On holds through all-clear"
post("/api/actuators/buzzer/off")
assert state() == (False, True), "per-device control"
post("/api/actuators/all/auto", "/api/simulate/all_clear")

# Live landslide packet on a flat, dry slope must be Safe (regression: RF class index was inverted)
with contextlib.redirect_stdout(io.StringIO()):
    c.post("/api/telemetry", json={"node_id": "SLD2", "l1_raw": 0.0, "l2_raw": 0.0, "l3_raw": 992.7})
sld2 = c.get("/api/state").json["nodes"]["SLD2"]["status"]
assert sld2 == "Safe", f"flat dry slope classed {sld2}"
assert state() == (False, False), "no alarm for a safe slope"

# Tilt past the 45 deg critical limit: Hazardous whatever the RF says, and BOTH alarms on together
with contextlib.redirect_stdout(io.StringIO()):
    c.post("/api/telemetry", json={"node_id": "SLD2", "l1_raw": 57.6, "l2_raw": 0.0, "l3_raw": 0.0})
assert c.get("/api/state").json["nodes"]["SLD2"]["status"] == "Hazardous", "57.6 deg must be Hazardous"
assert state() == (True, True), "critical tilt sounds siren and strobe together"
print("alarm mode checks pass")
