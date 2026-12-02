"""Join rendered scenes into one part: video concat, merged subtitles, and a soft ambient bed under the voice.

    .venv/bin/python assemble.py part1     (expects renders/part1/s01.mp4 … and their .srt files)

Writes out/part1.mp4 and out/part1.srt.
"""
from __future__ import annotations

import pathlib
import re
import subprocess
import sys
import wave

import numpy as np
import imageio_ffmpeg

HERE = pathlib.Path(__file__).resolve().parent
FF = imageio_ffmpeg.get_ffmpeg_exe()
part = sys.argv[1] if len(sys.argv) > 1 else "part1"
src = HERE / "renders" / part
out = HERE / "out"
out.mkdir(exist_ok=True)
clips = sorted(src.glob("s*.mp4"))
assert clips, f"no clips in {src}"


def duration(p: pathlib.Path) -> float:
    r = subprocess.run([FF, "-i", str(p)], capture_output=True, text=True).stderr
    h, mi, s = re.search(r"Duration: (\d+):(\d+):([\d.]+)", r).groups()
    return int(h) * 3600 + int(mi) * 60 + float(s)


# ── 1. concat (re-encode once, so every boundary is clean) ──────────────────────────
lst = src / "list.txt"
lst.write_text("".join(f"file '{c.name}'\n" for c in clips))
joined = src / "joined.mp4"
subprocess.run([FF, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
                "-r", "60", "-fps_mode", "cfr", "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p",
                "-c:a", "pcm_s16le", str(joined.with_suffix(".mkv"))], check=True)
joined = joined.with_suffix(".mkv")
total = duration(joined)
print(f"joined {len(clips)} scenes: {total:.1f} s")

# ── 2. subtitles with offsets ───────────────────────────────────────────────────────
def ts(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def parse(t):
    h, mi, rest = t.split(":")
    s, ms = rest.split(",")
    return int(h) * 3600 + int(mi) * 60 + int(s) + int(ms) / 1000


cues, offset = [], 0.0
for c in clips:
    srt = c.with_suffix(".srt")
    if srt.exists():
        for block in srt.read_text().strip().split("\n\n"):
            lines = block.splitlines()
            if len(lines) >= 3:
                a, b = lines[1].split(" --> ")
                cues.append((parse(a) + offset, parse(b) + offset, " ".join(lines[2:])))
    offset += duration(c)
(out / f"{part}.srt").write_text("".join(f"{i}\n{ts(a)} --> {ts(b)}\n{t}\n\n" for i, (a, b, t) in enumerate(cues, 1)))

# ── 3. a soft ambient pad (synthesised; no third-party audio) ───────────────────────
SR = 48000
n = int((total + 1) * SR)
t = np.arange(n) / SR
rng = np.random.default_rng(3)
# slow progression: Am – F – C – G (A2-based voicings), 12 s per chord, crossfaded
chords = [[110.0, 164.81, 220.0, 261.63], [87.31, 130.81, 174.61, 220.0], [130.81, 196.0, 261.63, 329.63], [98.0, 146.83, 196.0, 246.94]]
seg = 12.0
pad = np.zeros(n)
for k in range(int(total // seg) + 2):
    ch = chords[k % 4]
    t0 = k * seg - 3.0
    i0, i1 = max(0, int(t0 * SR)), min(n, int((t0 + seg + 6.0) * SR))
    if i0 >= i1:
        continue
    tt = t[i0:i1] - t0
    env = np.clip(tt / 4.0, 0, 1) * np.clip((seg + 6.0 - tt) / 4.0, 0, 1)
    env = env**2 * (3 - 2 * env)
    for f in ch:
        for det in (-0.6, 0.0, 0.6):
            ph = rng.uniform(0, 2 * np.pi)
            pad[i0:i1] += env * (np.sin(2 * np.pi * (f + det) * tt + ph) + 0.18 * np.sin(4 * np.pi * (f + det) * tt + ph))
pad *= 0.5 + 0.5 * np.sin(2 * np.pi * t / 23.0) ** 2  # slow breathing
# gentle low-pass (one-pole) and a simple stereo room (two short delays)
alpha = np.exp(-2 * np.pi * 900 / SR)
from scipy.signal import lfilter
y = lfilter([1 - alpha], [1, -alpha], pad)
L = y + 0.35 * np.roll(y, int(0.031 * SR)) + 0.2 * np.roll(y, int(0.071 * SR))
R = y + 0.35 * np.roll(y, int(0.043 * SR)) + 0.2 * np.roll(y, int(0.089 * SR))
st = np.stack([L, R], 1)
st /= np.abs(st).max() + 1e-9
fade = np.clip(t / 3.0, 0, 1) * np.clip((total - t) / 4.0, 0, 1)
st *= fade[:, None] * 0.5
pad_wav = src / "pad.wav"
with wave.open(str(pad_wav), "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((st * 32767).astype("<i2").tobytes())

# ── 4. mix: voice + pad ducked under the voice ──────────────────────────────────────
final = out / f"{part}.mp4"
filt = ("[0:a]aresample=48000,pan=stereo|c0=c0|c1=c0,volume=8dB,asplit=2[v][sc];"
        "[1:a]volume=-12dB[m];"
        "[m][sc]sidechaincompress=threshold=0.05:ratio=4:attack=40:release=600[md];"
        "[v][md]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.89[a]")
subprocess.run([FF, "-y", "-v", "error", "-i", str(joined), "-i", str(pad_wav), "-filter_complex", filt,
                "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(final)], check=True)
print("wrote", final, f"({final.stat().st_size / 1e6:.1f} MB)")
