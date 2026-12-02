"""Shot list and timing for the ~2-minute Disaster Sentinel explainer.

The voiceover drives the edit: make_audio.py synthesises every line phrase by phrase, measures each
phrase and writes build/audio/vo_timing.json. Shot lengths are then  lead + voice + tail  (never
shorter than the shot's minimum), and scripts key events to phrase starts with phrase(name, k), so
picture, captions and voice stay in sync whenever a line is rewritten.
"""
import json, os

FPS = 30
RES_W, RES_H = 1080, 1920
VOICE_ID = "com.apple.siri.natural.Riya"   # Siri neural voice, Indian English (rendered by tts.swift)
VO_RATE = 0.5           # AVSpeechUtterance rate (0.5 = natural speed)
LEAD = 0.35             # seconds of picture before the voice starts in each shot
TAIL = 0.65             # seconds after the voice ends before the cut

# (name, minimum seconds, voiceover line)
SHOTS = [
    ("hook",      5.0, "What if the mountains could warn you, before disaster strikes?"),
    ("village",   5.5, "This village in Uttarakhand sleeps beside the river, the way it has for a hundred years."),
    ("fire",      5.5, "Late at night, dry lightning strikes the ridge. One spark becomes a wildfire."),
    ("smoke",     5.5, "Its smoke rolls down into the village. The air turns toxic, and nobody knows."),
    ("burst",     5.0, "Then, the cloudburst. A month of rain falls in a single hour."),
    ("flood",     5.5, "In minutes, the river becomes a roaring flood, sweeping through the street."),
    ("slide",     5.5, "And the soaked slope above the houses gives way."),
    ("silent",    5.0, "Grandma's phone stays silent. Nobody got a warning. Nobody had time."),
    ("rewind",    4.0, "Now, let's rewind."),
    ("nodes",     7.0, "Same village. Same night. But this time, Disaster Sentinel is watching. "
                       "Four solar-powered sensor nodes stand guard."),
    ("fir3",      5.0, "The fire node sees the flame and smells the smoke, seconds after the strike."),
    ("pol4",      5.0, "The air node tracks the smoke drifting into the village, and tells families to stay indoors."),
    ("fld1",      5.0, "The flood node pings the river with ultrasound, and sees it rising fast."),
    ("sld2",      5.0, "The landslide node feels the slope begin to tilt, as the soil soaks through."),
    ("lora",      5.5, "There is no internet up here, so the nodes talk by LoRa radio, across the ridges."),
    ("ai",        7.0, "At the relief centre, an AI model forecasts the river an hour ahead. "
                       "Flood risk: eighty-seven percent."),
    ("alert",     5.5, "So the alert goes out early. Every phone buzzes. The sirens sound."),
    ("evac",      6.5, "Families walk calmly to higher ground, with time to spare."),
    ("safe",      7.0, "When the water comes, the village is empty. Everyone is safe, watching from the hill."),
    ("outro",     5.0, "Disaster Sentinel. Now, the mountains have a voice."),
    ("end",       5.0, "Would you want this in your city?"),
]
NAMES = [s[0] for s in SHOTS]
# spoken-only respellings (captions keep the written form); must not add or remove punctuation
SAY = {"LoRa": "Lora"}
EDIT_ONLY = {"rewind"}            # built in the edit from earlier shots played backwards
REWIND_SRC = ("fire", "silent")   # shots replayed backwards in the rewind

_HERE = os.path.dirname(os.path.abspath(__file__))
TIMING_PATH = os.path.join(_HERE, "build", "audio", "vo_timing.json")
TIMING = json.load(open(TIMING_PATH)) if os.path.exists(TIMING_PATH) else {}


def _ranges():
    out, f = {}, 1
    for name, mn, _ in SHOTS:
        vo = TIMING.get(name, {}).get("seconds", mn)
        n = round(max(mn, LEAD + vo + TAIL) * FPS)
        out[name] = (f, f + n - 1)
        f += n
    return out


RANGES = _ranges()
FRAME_END = max(e for _, e in RANGES.values())


def start(name, t=0.0):
    """Frame t seconds into the shot."""
    return RANGES[name][0] + round(t * FPS)


def end(name):
    return RANGES[name][1]


def mid(name, u=0.5):
    a, b = RANGES[name]
    return round(a + (b - a) * u)


def vo_start(name):
    return RANGES[name][0] + round(LEAD * FPS)


def phrase(name, k=0):
    """First frame of the k-th spoken phrase of a shot (falls back to an even split)."""
    ph = TIMING.get(name, {}).get("phrases")
    if ph:
        k = min(k, len(ph) - 1)
        return vo_start(name) + round(ph[k]["t"] * FPS)
    return vo_start(name) + k * FPS


if __name__ == "__main__":
    for name, _, line in SHOTS:
        a, b = RANGES[name]
        print(f"{name:8s} {a:5d}-{b:5d} {(b - a + 1) / FPS:5.1f}s  {line}")
    print("total", FRAME_END, "frames =", round(FRAME_END / FPS, 1), "s")


def _events():
    """Story beats, in frames, shared by the 3D build and the sound design."""
    reset = start("rewind")
    return {
        "strike1": phrase("fire", 1) + 14,      # "...dry lightning strikes the ridge"
        "ignite": phrase("fire", 1) + 18,
        "smoke_in": start("smoke"),
        "rain1": phrase("burst", 0) + 4,        # "Then, the cloudburst."
        "fire_out": start("burst"),             # the downpour kills the blaze (no rain + fire together)
        "flood1": phrase("flood", 1) - 6,       # "...the river becomes a roaring flood"
        "slide": phrase("slide", 0) + 12,
        "reset": reset,
        "pops": [phrase("nodes", 4) + i * 12 for i in range(4)],
        "strike2": start("fir3") + 6,
        "fir3_alarm": phrase("fir3", 0) + 20,
        "pol4_alarm": phrase("pol4", 0) + 20,
        "rain2": start("fld1"),
        "fld1_alarm": phrase("fld1", 1),
        "sld2_alarm": phrase("sld2", 0) + 25,
        "forecast": phrase("ai", 2),           # "Flood risk: eighty-seven percent."
        "sms": phrase("alert", 1),             # "Every phone buzzes."
        "siren": phrase("alert", 2),
        "fire2_out": start("evac"),
        "flood2": phrase("safe", 0) + 8,
    }


def _flashes(ev):
    return [ev["strike1"], ev["rain1"] + 40, ev["flood1"] + 25, start("silent", 1.5), ev["strike2"],
            start("lora", 2.0), ev["flood2"] + 60]


EV = _events()
EV["flashes"] = _flashes(EV)
