"""Shared look, voice and helpers for the Disaster Sentinel maths explainer series."""
from __future__ import annotations

import re
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import numpy as np
import manimgx as m
from kokoro_voice import kokoro

# ── palette (3Blue1Brown-like on near-black) ───────────────────────────────────────────
BG = "#0b0e13"
INK = "#ECEFF4"
DIM = "#8a93a3"
FAINT = "#3a414d"
BLUE = "#58C4DD"
YELLOW = "#F4D35E"
GREEN = "#83C167"
RED = "#FC6255"
ORANGE = "#FF9F43"
TEAL = "#5CD0B3"
PURPLE = "#B189F5"
PINK = "#F28DB2"
PCB = "#1d5a3c"
CHIP = "#22262e"
GOLD = "#d9b45a"

# one colour per "language" — kept the same across the whole series
C_ANALOG = GREEN
C_DIGITAL = ORANGE
C_I2C = BLUE
C_SPI = PURPLE
C_LORA = RED

VOICE = kokoro("am_michael", 0.95)
CAPTIONS = True

MONO = "/System/Library/Fonts/Menlo.ttc"


def mono(s: str, size: float = 24, color=INK, **kw) -> m.Text:
    return m.Text(s, font_size=size, color=color, font_paths=[MONO], font="Menlo", **kw)


def label(s: str, size: float = 26, color=INK, **kw) -> m.Text:
    return m.Text(s, font_size=size, color=color, **kw)


def serif(s: str, size: float = 40, color=INK) -> m.Tex:
    return m.Tex(s, font_size=size, color=color)


def wrap(text: str, width: int = 78) -> list[str]:
    words, lines, cur = text.split(), [], ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > width:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    if cur:
        lines.append(cur)
    # balance two lines
    if len(lines) == 2:
        allw = text.split()
        best = None
        for i in range(1, len(allw)):
            a, b = " ".join(allw[:i]), " ".join(allw[i:])
            if len(a) <= width and len(b) <= width:
                d = abs(len(a) - len(b))
                if best is None or d < best[0]:
                    best = (d, [a, b])
        if best:
            lines = best[1]
    return lines


class Narrated:
    """Mixin: narrated lines with captions, pinned overlays and clean scene ends."""

    voice = VOICE

    def setup_look(self) -> None:
        self.camera.background_color = BG

    def pin(self, *mobs: m.Mobject) -> None:
        self.camera.add_fixed_in_frame_mobjects(*mobs)

    def caption(self, text: str) -> m.VGroup:
        lines = wrap(text)
        g = m.VGroup(*[m.Text(l, font_size=21, color="#c3c9d4") for l in lines])
        g.arrange(m.DOWN, buff=0.12)
        g.to_edge(m.DOWN, buff=0.42)
        return g

    def line(self, script: str, *anims: m.Animation, pause: float = 0.25) -> None:
        text = re.sub(r"[\[\]]", "", script)
        text = re.sub(r"\s+", " ", text).strip()
        cap = None
        if CAPTIONS:
            cap = self.caption(text)
            self.pin(cap)
            self.add(cap)
        self.say(script, *anims)
        if cap is not None:
            self.remove(cap)
        if pause:
            self.wait(pause)

    def clear_all(self, run_time: float = 0.8) -> None:
        mobs = [mob for mob in self.mobjects]
        if mobs:
            self.play(*[m.FadeOut(mob) for mob in mobs], run_time=run_time)
        self.clear()


# ── geometry helpers ───────────────────────────────────────────────────────────────────


def face_camera(mob: m.Mobject, phi: float, theta: float) -> m.Mobject:
    """Turn a flat (xy-plane) mobject so it faces a camera at (phi, theta)."""
    c = mob.get_center()
    mob.rotate(phi, m.RIGHT, about_point=c)
    mob.rotate(theta + 90 * m.DEGREES, m.OUT, about_point=c)
    return mob


def billboard(scene: m.ThreeDScene, mob: m.Mobject, anchor) -> m.Mobject:
    """Keep a flat label facing the camera at a fixed 3D anchor (a point or a callable)."""
    flat = mob.copy()

    def upd(x: m.Mobject) -> None:
        p = anchor() if callable(anchor) else anchor
        y = flat.copy().move_to(np.array(p, dtype=float))
        face_camera(y, scene.camera.get_phi(), scene.camera.get_theta())
        x.become(y)

    upd(mob)
    mob.add_updater(upd)
    return mob


def zigzag(start, end, n: int = 6, amp: float = 0.14, color=INK, sw: float = 3) -> m.VMobject:
    start, end = np.array(start, float), np.array(end, float)
    d = end - start
    L = np.linalg.norm(d)
    u = d / L
    nrm = np.array([-u[1], u[0], 0])
    lead = 0.18 * L
    pts = [start, start + u * lead]
    seg = (L - 2 * lead) / (2 * n)
    for i in range(2 * n):
        p = start + u * (lead + seg * (i + 0.5)) + nrm * amp * (1 if i % 2 == 0 else -1)
        pts.append(p)
    pts += [end - u * lead, end]
    return m.VMobject(stroke_color=color, stroke_width=sw).set_points_as_corners(pts)


def ground_symbol(at, color=INK) -> m.VGroup:
    at = np.array(at, float)
    lines = m.VGroup(*[
        m.Line(at + np.array([-w, -0.1 * i, 0]), at + np.array([w, -0.1 * i, 0]), color=color, stroke_width=3)
        for i, w in enumerate([0.22, 0.14, 0.06])
    ])
    return lines


def step_wave(levels: list[int], x0: float, dx: float, y0: float, h: float, color, sw: float = 4) -> m.VMobject:
    """A digital waveform: levels[i] (0/1) held for dx each, starting at x0."""
    pts = []
    for i, lv in enumerate(levels):
        y = y0 + h * lv
        xa, xb = x0 + i * dx, x0 + (i + 1) * dx
        if pts and abs(pts[-1][1] - y) > 1e-9:
            pts.append(np.array([xa, y, 0]))
        elif not pts:
            pts.append(np.array([xa, y, 0]))
        pts.append(np.array([xb, y, 0]))
    return m.VMobject(stroke_color=color, stroke_width=sw).set_points_as_corners(pts)


def wave_from_edges(edges: list[tuple[float, int]], x_end: float, y0: float, h: float, color, sw: float = 4) -> m.VMobject:
    """A digital waveform from (x, level) change points."""
    pts = []
    for i, (x, lv) in enumerate(edges):
        y = y0 + h * lv
        if pts:
            pts.append(np.array([x, pts[-1][1], 0]))
        pts.append(np.array([x, y, 0]))
    pts.append(np.array([x_end, pts[-1][1], 0]))
    return m.VMobject(stroke_color=color, stroke_width=sw).set_points_as_corners(pts)


def chip2d(name: str, w: float = 2.2, h: float = 1.4, color=INK, sub: str | None = None, pins: int = 0) -> m.VGroup:
    body = m.RoundedRectangle(width=w, height=h, corner_radius=0.12, stroke_color=color, stroke_width=2.5,
                              fill_color=CHIP, fill_opacity=1)
    t = label(name, 26, color)
    g = m.VGroup(body, t)
    if sub:
        s = label(sub, 18, DIM)
        m.VGroup(t, s).arrange(m.DOWN, buff=0.08).move_to(body)
        g.add(s)
    else:
        t.move_to(body)
    for i in range(pins):
        x = -w / 2 + (i + 1) * w / (pins + 1)
        for sgn in (1, -1):
            g.add(m.Line([x, sgn * h / 2, 0], [x, sgn * (h / 2 + 0.12), 0], color=DIM, stroke_width=3).shift(body.get_center()))
    return g


def bit_cells(bits: str, size: float = 0.48, color=INK, fill=CHIP) -> m.VGroup:
    cells = m.VGroup()
    for b in bits:
        sq = m.Square(size, stroke_color=color, stroke_width=2, fill_color=fill, fill_opacity=1)
        t = mono(b, size * 58, YELLOW if b == "1" else DIM).move_to(sq)
        cells.add(m.VGroup(sq, t))
    cells.arrange(m.RIGHT, buff=0.06)
    return cells


def box3d(dims, color, center=(0, 0, 0), metallic: float = 0.0, roughness: float = 0.55, opacity: float = 1.0):
    p = m.Prism(dimensions=list(dims), fill_color=color, fill_opacity=opacity)
    p.move_to(np.array(center, float))
    try:
        p.set_material(m.Material(metallic=metallic, roughness=roughness))
    except Exception:
        pass
    return p


def grid_mesh(points: np.ndarray, colors: np.ndarray | None = None, fill_color=BLUE, opacity: float = 1.0) -> m.MeshMobject:
    nu, nv = points.shape[0] - 1, points.shape[1] - 1
    idx = np.arange((nu + 1) * (nv + 1)).reshape(nu + 1, nv + 1)
    a, b, c, d = idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]
    cells = np.stack([np.stack([a, b, c], -1), np.stack([a, c, d], -1)], 2)
    mesh = m.MeshMobject(points.reshape(-1, 3), cells.reshape(-1, 3), shade_in_3d=True,
                         fill_color=fill_color, fill_opacity=opacity)
    if colors is not None:
        mesh.paint = mesh.paint.but(fill=colors)
    return mesh


def colormap(values: np.ndarray, stops: list[str], alpha: float = 1.0) -> np.ndarray:
    rgb = np.array([m.ManimColor(s).to_rgb() for s in stops])
    x = np.clip(values, 0, 1) * (len(stops) - 1)
    i = np.minimum(x.astype(int), len(stops) - 2)
    f = (x - i)[:, None]
    out = np.ones((len(values), 4))
    out[:, :3] = rgb[i] * (1 - f) + rgb[i + 1] * f
    out[:, 3] = alpha
    return out


def section_title(num: str, title: str, color=YELLOW) -> m.VGroup:
    n = label(num, 26, color)
    t = serif(title, 60)
    bar = m.Line(m.LEFT * 3, m.RIGHT * 3, color=color, stroke_width=2)
    g = m.VGroup(n, t, bar).arrange(m.DOWN, buff=0.3)
    bar.width = t.width + 0.6
    return g
