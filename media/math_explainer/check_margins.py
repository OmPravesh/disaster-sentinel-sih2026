"""Flag moments where anything is drawn too close to (or past) the edge of the frame.

    .venv/bin/python check_margins.py renders/part1/s02.mp4 [more.mp4 ...] [--every 0.5] [--margin 0.035]

Works on finished video, so it covers 3D scenes too. It samples frames, looks at a border band
(default 3.5% of the width/height on each side), and reports the times and sides where pixels
differ clearly from the background. Captions sit inside the band check's safe area by design.
"""
from __future__ import annotations

import subprocess
import sys

import imageio_ffmpeg
import numpy as np

FF = imageio_ffmpeg.get_ffmpeg_exe()
BG = np.array([0x0B, 0x0E, 0x13], dtype=np.int16)


def frames(path: str, every: float, w: int = 640, h: int = 360):
    cmd = [FF, "-v", "error", "-i", path, "-vf", f"fps=1/{every},scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    size = w * h * 3
    i = 0
    while True:
        buf = p.stdout.read(size)
        if len(buf) < size:
            break
        yield i * every, np.frombuffer(buf, np.uint8).reshape(h, w, 3)
        i += 1


def check(path: str, every: float, margin: float) -> list[tuple[float, str]]:
    hits = []
    for t, img in frames(path, every):
        h, w, _ = img.shape
        mx, my = max(2, int(w * margin)), max(2, int(h * margin))
        diff = np.abs(img.astype(np.int16) - BG).max(axis=2) > 40
        sides = []
        if diff[:, :mx].sum() > 6:
            sides.append("left")
        if diff[:, -mx:].sum() > 6:
            sides.append("right")
        if diff[:my, :].sum() > 6:
            sides.append("top")
        if diff[-my:, :].sum() > 6:
            sides.append("bottom")
        if sides:
            hits.append((t, ",".join(sides)))
    return hits


if __name__ == "__main__":
    args = sys.argv[1:]
    every = float(args[args.index("--every") + 1]) if "--every" in args else 0.5
    margin = float(args[args.index("--margin") + 1]) if "--margin" in args else 0.035
    paths = [a for a in args if a.endswith(".mp4")]
    bad = 0
    for p in paths:
        hits = check(p, every, margin)
        # merge consecutive samples into spans
        spans = []
        for t, s in hits:
            if spans and abs(spans[-1][1] - (t - every)) < 1e-6 and spans[-1][2] == s:
                spans[-1][1] = t
            else:
                spans.append([t, t, s])
        print(f"{p}: {'OK' if not spans else f'{len(spans)} span(s) touching the edge'}")
        for a, b, s in spans:
            print(f"   {a:7.1f}–{b:7.1f}s  {s}")
        bad += len(spans)
    sys.exit(1 if bad else 0)
