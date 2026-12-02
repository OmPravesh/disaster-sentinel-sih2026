"""Voiceover (macOS `say`) + synthesized sound effects, timed from shots.py.

    Blender -b --python make_audio.py      (uses Blender's bundled numpy)

Writes build/audio/vo.wav, build/audio/sfx.wav and build/audio/vo_timing.json (for captions).
"""
import os, sys, json, subprocess, wave
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shots import *

SR = 48000
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "build", "audio")
os.makedirs(OUT, exist_ok=True)
N = int(FRAME_END / FPS * SR) + SR
rng = np.random.default_rng(1)


def t_of(frame):
    return (frame - 1) / FPS


def idx(frame):
    return int(t_of(frame) * SR)


def write(path, stereo):
    stereo = np.clip(stereo, -1, 1)
    data = (stereo * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())


def read_wav(path):
    with wave.open(path) as w:
        n, ch = w.getnframes(), w.getnchannels()
        a = np.frombuffer(w.readframes(n), dtype="<i2").astype(np.float32) / 32768
    return a.reshape(-1, ch).mean(axis=1)


# ------------------------------------------------------------------------------------------------
# voiceover
# ------------------------------------------------------------------------------------------------
def split_phrases(line):
    """Split a line at , . : ? -- each piece is synthesised on its own so its timing is known."""
    out, cur = [], ""
    for ch in line:
        cur += ch
        if ch in ",.:?":
            out.append(cur.strip())
            cur = ""
    if cur.strip():
        out.append(cur.strip())
    return out




def synth_all(jobs):
    """jobs: [(text, wav path)]. Renders every line in one tts.swift run, converts to 48 kHz mono WAV.
    Returns the word timings per job: (voice sample rate, [[char loc, char len, sample], ...])."""
    here = os.path.dirname(os.path.abspath(__file__))
    spec = [[p[:-4] + ".caf", t] for t, p in jobs]
    jf = os.path.join(OUT, "tts_jobs.json")
    with open(jf, "w") as f:
        json.dump(spec, f)
    subprocess.run(["swift", os.path.join(here, "tts.swift"), VOICE_ID, str(VO_RATE), jf], check=True)
    marks = []
    for (t, p), (caf, _) in zip(jobs, spec):
        subprocess.run(["afconvert", "-f", "WAVE", "-d", f"LEI16@{SR}", "-c", "1", caf, p], check=True)
        os.remove(caf)
        mk = json.load(open(caf[:-4] + ".json"))
        marks.append((mk["sample_rate"], mk["words"]))
    return marks


def trimmed(path):
    """(audio without leading/trailing silence, number of samples cut from the start)"""
    a = read_wav(path)
    nz = np.nonzero(np.abs(a) > 0.012)[0]
    s0 = max(0, nz[0] - 240)
    return a[s0: nz[-1] + 1200], s0


def spoken(line):
    for k, v in SAY.items():
        line = line.replace(k, v)
    return line


def make_vo_timing():
    """Speak every line as one utterance (natural phrasing), write vo_timing.json with the shot length
    and the start of each caption phrase, taken from the voice's own word timings."""
    timing, clips = {}, {}
    marks = synth_all([(spoken(line), os.path.join(OUT, f"vo_{name}.wav")) for name, _, line in SHOTS])
    for (name, _, line), (vsr, words) in zip(SHOTS, marks):
        clip, s0 = trimmed(os.path.join(OUT, f"vo_{name}.wav"))
        dur = len(clip) / SR
        caps, says = split_phrases(line), split_phrases(spoken(line))
        assert len(caps) == len(says), (name, caps, says)
        phrases, pos, sl = [], 0, spoken(line)
        for cap, say in zip(caps, says):
            at = sl.index(say, pos)
            pos = at + len(say)
            w = [m for m in words if m[0] + m[1] > at]  # a marker can span several words
            t = (w[0][2] / vsr - s0 / SR) if (w and phrases) else 0.0
            phrases.append({"t": round(max(0.0, t), 3), "text": cap})
        for k, ph in enumerate(phrases):
            nxt = phrases[k + 1]["t"] if k + 1 < len(phrases) else dur
            ph["d"] = round(max(0.2, nxt - ph["t"] - (0.12 if k + 1 < len(phrases) else 0.0)), 3)
        clips[name] = clip / max(1e-6, np.abs(clip).max()) * 0.85
        timing[name] = {"seconds": round(dur, 3), "phrases": phrases, "text": line}
    with open(os.path.join(OUT, "vo_timing.json"), "w") as f:
        json.dump(timing, f, indent=1)
    return clips


def make_vo(clips):
    vo = np.zeros(N, np.float32)
    for name, clip in clips.items():
        i0 = idx(vo_start(name))
        vo[i0:i0 + len(clip)] += clip[: max(0, N - i0)]
    write(os.path.join(OUT, "vo.wav"), np.stack([vo, vo], 1))
    return vo


# ------------------------------------------------------------------------------------------------
# synthesis helpers
# ------------------------------------------------------------------------------------------------
def shaped_noise(n, lo, hi, tilt=0.0):
    """Band-limited noise via FFT; tilt<0 gives a darker (pink/brown) spectrum."""
    spec = np.fft.rfft(rng.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / SR)
    g = ((f >= lo) & (f <= hi)).astype(float)
    g[1:] *= (f[1:] / 1000.0) ** tilt
    g[0] = 0
    out = np.fft.irfft(spec * g, n)
    return (out / (np.abs(out).max() + 1e-9)).astype(np.float32)


def envelope(points):
    """Piecewise-linear gain over the whole timeline from [(frame, gain)]."""
    xs = np.array([idx(f) for f, _ in points])
    ys = np.array([g for _, g in points])
    return np.interp(np.arange(N), xs, ys).astype(np.float32)


def place(buf, sig, frame, gain=1.0, pan=0.0):
    i = idx(frame)
    if i >= N:
        return
    s = sig[: N - i] * gain
    buf[i:i + len(s), 0] += s * (1 - max(0, pan))
    buf[i:i + len(s), 1] += s * (1 + min(0, pan))


def tone(freq, dur, decay=8.0, kind="sine"):
    t = np.arange(int(dur * SR)) / SR
    ph = 2 * np.pi * np.cumsum(np.broadcast_to(freq, t.shape)) / SR if np.ndim(freq) else 2 * np.pi * freq * t
    w = np.sin(ph) if kind == "sine" else np.sign(np.sin(ph)) * 0.6
    att = np.minimum(1, t / 0.004)
    return (w * att * np.exp(-decay * t)).astype(np.float32)


def burst(dur, lo, hi, decay, tilt=0.0):
    n = int(dur * SR)
    s = shaped_noise(max(n, 4096), lo, hi, tilt)[:n]
    t = np.arange(n) / SR
    return (s * np.minimum(1, t / 0.01) * np.exp(-decay * t)).astype(np.float32)


# ------------------------------------------------------------------------------------------------
def make_sfx():
    sfx = np.zeros((N, 2), np.float32)
    R = EV["reset"]
    # rain: only after the cloudburst (disaster) and from the flood-node shot on (replay)
    rain_env = envelope([(1, 0), (EV["rain1"] - 6, 0), (EV["rain1"] + 30, 1), (R - 1, 1), (R, 0),
                         (EV["rain2"] - 1, 0), (EV["rain2"] + 20, 0.6), (start("end"), 0.6), (end("end"), 0.15)])
    indoor = envelope([(start("silent") - 1, 1), (start("silent"), 0.25), (end("silent"), 0.25), (end("silent") + 1, 1),
                       (start("ai") - 1, 1), (start("ai"), 0.0), (end("ai"), 0.0), (end("ai") + 1, 1),
                       (start("alert") - 1, 1), (start("alert"), 0.3), (EV["siren"] - 1, 0.3), (EV["siren"], 1)])
    for ch in (0, 1):
        sfx[:, ch] += shaped_noise(N, 400, 12000, -0.5) * rain_env * indoor * 0.22
    # night ambience: crickets + wind before the storm, and in the replay before the rain
    t = np.arange(N) / SR
    crick = shaped_noise(N, 3800, 5200) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 14 * t))) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.7 * t))
    amb = envelope([(1, 0.05), (EV["rain1"], 0.05), (EV["rain1"] + 20, 0), (R, 0), (R + 10, 0.05), (EV["rain2"], 0.05),
                    (EV["rain2"] + 20, 0)])
    wind = shaped_noise(N, 60, 900, -1.2) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.08 * t))
    for ch in (0, 1):
        sfx[:, ch] += crick * amb * 0.5 * indoor + wind * 0.06 * indoor
    # river: calm babble, roar in the floods
    river_env = envelope([(1, 0.10), (EV["rain1"], 0.12), (EV["flood1"] - 20, 0.25), (EV["flood1"] + 30, 0.8),
                          (end("slide"), 0.6), (start("silent"), 0.06), (end("silent"), 0.06), (R, 0.10),
                          (EV["rain2"], 0.12), (end("sld2"), 0.25), (start("ai"), 0.0), (end("ai"), 0.0),
                          (start("alert"), 0.2), (EV["flood2"] - 10, 0.25), (EV["flood2"] + 40, 0.75),
                          (end("safe"), 0.5), (end("outro"), 0.3), (end("end"), 0.1)])
    for ch in (0, 1):
        sfx[:, ch] += shaped_noise(N, 30, 1500, -1.0) * river_env * 0.5
    # thunder: the dry strike, the cloudburst, distant rumbles later
    for k, (f, g) in enumerate(zip(EV["flashes"], (1.0, 0.7, 0.5, 0.35, 0.8, 0.35, 0.5))):
        place(sfx, burst(0.25, 800, 9000, 18), f, 0.6 * g, pan=0.3 * (k % 3 - 1))
        place(sfx, burst(4.0, 25, 300, 1.1, -1.0), f + 4, 0.9 * g, pan=-0.2)
    # wildfire crackle (dry only), small fire in the replay
    def crackle(f0, f1, gain, density):
        n = idx(f1) - idx(f0)
        if n <= 0:
            return
        buf = shaped_noise(n, 200, 3000, -0.8) * 0.25
        for _ in range(int(density * n / SR)):
            i = rng.integers(0, n - 2000)
            buf[i:i + 1440] += burst(0.03, 1500, 9000, 120) * rng.uniform(0.3, 1.0)
        fade = np.minimum(1, np.minimum(np.arange(n), np.arange(n)[::-1]) / (0.3 * SR))
        place(sfx, buf * fade, f0, gain)
    crackle(EV["ignite"], end("smoke"), 0.55, 18)
    crackle(EV["strike2"], end("pol4"), 0.22, 9)
    # coughing in the smoke (short noisy bursts)
    for k in range(6):
        c = burst(0.18, 300, 2500, 12) + burst(0.18, 300, 2500, 12) * 0.6
        place(sfx, c, start("smoke", 1.2 + k * 0.7), 0.35, pan=rng.uniform(-0.6, 0.6))
    # flood surge whoosh
    place(sfx, burst(3.0, 40, 3000, 0.9, -0.6), EV["flood1"] - 10, 0.8)
    place(sfx, burst(3.0, 40, 3000, 0.9, -0.6), EV["flood2"] - 10, 0.6)
    # landslide: deep rumble, cracks and rock thuds
    place(sfx, burst(5.0, 20, 400, 0.5, -1.0), EV["slide"] - 6, 1.0)
    place(sfx, burst(0.3, 600, 6000, 14), EV["slide"] - 10, 0.6)
    for k in range(16):
        place(sfx, tone(50 + 25 * rng.random(), 0.4, 9) + burst(0.4, 100, 1200, 20), EV["slide"] + 8 + k * 7,
              0.6, pan=rng.uniform(-0.6, 0.6))
    # rewind: tape whirr
    n = idx(end("rewind")) - idx(start("rewind"))
    tt = np.arange(n) / SR
    sweep = 200 + 1800 * (tt / tt[-1]) ** 1.5
    whirr = np.sin(2 * np.pi * np.cumsum(sweep) / SR) * 0.3 + shaped_noise(n, 1500, 8000) * 0.25
    whirr *= np.minimum(1, np.minimum(tt, tt[-1] - tt) / 0.15)
    place(sfx, whirr.astype(np.float32), start("rewind"), 0.9)
    # node pop-ins
    for k, f in enumerate(EV["pops"]):
        place(sfx, tone(np.linspace(500, 1300, int(0.12 * SR)), 0.12, 25), f, 0.5, pan=0.4 * (k - 1.5) / 1.5)
    # alarm beeps per node, sonar pings for the flood node
    for f, fr in ((EV["fir3_alarm"], 1400), (EV["pol4_alarm"], 1100), (EV["sld2_alarm"], 900)):
        for k in range(4):
            place(sfx, tone(fr, 0.09, 6), f + k * 9, 0.22)
    for k in range(5):
        place(sfx, tone(2200, 0.35, 14), start("fld1", 0.4 + k * 1.0), 0.25)
    # LoRa chirps
    for s0, s1 in ((start("lora"), end("lora")), (start("outro"), end("outro"))):
        f, k = s0 + 6, 0
        while f < s1 - 10:
            place(sfx, tone(np.linspace(500, 1700, int(0.22 * SR)), 0.22, 4), f, 0.10, pan=0.5 * np.sin(k))
            f += 14
            k += 1
    # relief centre hum + forecast beeps
    a, b = RANGES["ai"]
    hum = tone(110, (b - a) / FPS, 0) * 0.3 + tone(220, (b - a) / FPS, 0) * 0.1
    hum *= np.minimum(1, np.minimum(np.arange(len(hum)), np.arange(len(hum))[::-1]) / (0.3 * SR))
    place(sfx, hum, a, 0.25)
    for k, fr in enumerate((880, 1100, 1320)):
        place(sfx, tone(fr, 0.25, 10), phrase("ai", 1) + k * 20, 0.3)
    place(sfx, tone(660, 0.4, 4) + tone(990, 0.4, 4), EV["forecast"], 0.3)
    # phone buzz + chime
    for k in range(3):
        place(sfx, tone(170, 0.35, 1.5, "square"), EV["sms"] + k * 14, 0.25)
    place(sfx, tone(880, 0.5, 5), EV["sms"] - 4, 0.3)
    place(sfx, tone(1320, 0.4, 5), EV["sms"], 0.2)
    # siren, fading as the families climb
    s0, s1 = EV["siren"], end("safe")
    n = idx(s1) - idx(s0)
    tt = np.arange(n) / SR
    fr = 650 + 450 * (0.5 - 0.5 * np.cos(2 * np.pi * tt / 2.2))
    sir = np.sin(2 * np.pi * np.cumsum(fr) / SR) + 0.3 * np.sin(4 * np.pi * np.cumsum(fr) / SR)
    g = np.interp(tt, [0, 0.3, (start("evac") - s0) / FPS, (start("safe") - s0) / FPS, tt[-1]], [0, 0.32, 0.3, 0.12, 0.0])
    place(sfx, (sir * g).astype(np.float32), s0, 1.0)
    # footsteps on the hill path (soft thuds at walking cadence)
    for k in range(int((end("evac") - start("evac")) / 9)):
        place(sfx, burst(0.06, 80, 900, 40), start("evac") + k * 9 + int(rng.integers(0, 4)), 0.12, pan=rng.uniform(-0.5, 0.5))
    # hits under title, node reveal, end card
    for f in (start("hook", 0.2), start("nodes"), start("end")):
        place(sfx, tone(48, 1.8, 2.2) + burst(1.8, 40, 2000, 8, -1) * 0.4, f, 0.8)
    # music bed: tense drone in the disaster, warm pad in the replay, swell at the end
    drone = (np.sin(2 * np.pi * 55 * t) + 0.6 * np.sin(2 * np.pi * 82.4 * t) + 0.3 * np.sin(2 * np.pi * 110.3 * t))
    drone *= 0.7 + 0.3 * np.sin(2 * np.pi * 0.25 * t)
    pad = sum(np.sin(2 * np.pi * f * t + 0.3 * np.sin(2 * np.pi * 5 * t)) * a_
              for f, a_ in ((130.8, 1), (164.8, 0.8), (196.0, 0.7), (261.6, 0.4), (329.6, 0.25)))
    denv = envelope([(1, 0.0), (start("hook", 1), 0.08), (start("fire"), 0.13), (end("silent"), 0.14), (R, 0.0), (FRAME_END, 0.0)])
    penv = envelope([(1, 0), (start("nodes"), 0.0), (start("nodes", 2), 0.07), (start("alert"), 0.08), (start("safe"), 0.10),
                     (start("outro"), 0.16), (end("end") - 30, 0.16), (end("end"), 0.0)])
    music = (drone * denv + pad * penv).astype(np.float32)
    sfx[:, 0] += music
    sfx[:, 1] += music
    return sfx


if __name__ == "__main__":
    import importlib, shots
    clips = make_vo_timing()
    importlib.reload(shots)                     # timings now come from the measured voice
    globals().update({k: getattr(shots, k) for k in dir(shots) if not k.startswith("_")})
    N = int(FRAME_END / FPS * SR) + SR
    vo = make_vo(clips)
    sfx = make_sfx()
    env = np.convolve(np.abs(vo), np.ones(4800) / 4800, mode="same")
    sfx *= (1 - 0.45 * np.clip(env / 0.05, 0, 1))[:, None]
    sfx /= max(1.0, np.abs(sfx).max() / 0.7)
    write(os.path.join(OUT, "sfx.wav"), sfx)
    print("AUDIO", OUT, "seconds", round(N / SR, 1), "frames", FRAME_END)
