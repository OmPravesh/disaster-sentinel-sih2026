"""Real data · Part 3 · Scene 6 — from a clean record to training examples: windows of 10 + 5 steps, levels measured
from "now", rain from the last finished hour only, a common 0-to-1 scale, and 155,992 overlapping windows."""
import sys, pathlib
import datetime as dt
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from data_common import *

ROOT = HERE.parents[1]
F = R["flood"]
W = F["window_demo"]
SRC = (ROOT / "ai" / "train_flood_real.py").read_text()
assert "STEP_MIN, HIST, AHEAD = 15, 10, 5" in SRC and "RISE_M = 0.5" in SRC
assert 'SCALE = {"dlevel_m": (-2.0, 2.0), "rain_1h_mm": (0.0, 30.0), "rain_24h_mm": (0.0, 200.0)}' in SRC
assert "Open-Meteo's hourly value at HH:00 is the rain of the hour before it: use the last finished hour." in SRC
assert "hour = s.index.floor(\"h\")" in SRC and "w[:, 0, :HIST] - now" in SRC and "y = w[:, 0, HIST:] - now" in SRC
HIST, AHEAD = 10, 5
LV, R1, R24 = (np.array([np.nan if v is None else v for v in W[k]], float) for k in ("level", "rain_1h", "rain_24h"))
N0 = W["now_at"]
NOW = LV[N0]
assert len(LV) == 25 and np.allclose(LV[N0 - HIST + 1:N0 + 1] - NOW, W["x_dlevel"], atol=2e-3) and np.allclose(LV[N0 + 1:N0 + 6] - NOW, W["y"], atol=2e-3)
assert max(W["y"]) >= 0.5 and R1[N0] >= 1.0 and not np.isnan(LV).any() and not np.isnan(R1).any()
T_NOW = dt.datetime.fromisoformat(W["t_now"])
HOUR = T_NOW.replace(minute=0, second=0)
WIN = F["windows"]
PER_YEAR = {int(y): v[0] for y, v in WIN["per_year"].items()}
assert WIN["total"] == 155992 == sum(PER_YEAR.values()) and len(WIN["per_station"]) == 5 and sorted(PER_YEAR) == [2023, 2024, 2025, 2026]

XS = np.linspace(-5.2, 5.2, 25)
STEP = XS[1] - XS[0]
LO, HI = np.nanmin(LV) - 0.1, np.nanmax(LV) + 0.15
YB, YH = 0.75, 1.9  # level plot: bottom and height
py = lambda v: YB + YH * (v - LO) / (HI - LO)
hm = lambda t: t.strftime("%H:%M")


def rect(a, b, col, op=0.0):
    return m.Rectangle(width=XS[b] - XS[a] + STEP, height=YH + 0.4, stroke_color=col, stroke_width=3,
                       fill_color=col, fill_opacity=op).move_to([(XS[a] + XS[b]) / 2, YB + YH / 2, 0])


class Windows(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        pts = [[x, py(v), 0] for x, v in zip(XS, LV) if not np.isnan(v)]
        line = m.VMobject(stroke_color=C_RIVER, stroke_width=2.5).set_points_as_corners(pts)
        dots = m.VGroup(*[m.Dot([x, py(v), 0], radius=0.06, color=C_RIVER) for x, v in zip(XS, LV) if not np.isnan(v)])
        title = label(f"{W['name']}, {T_NOW.day} {T_NOW:%B %Y}: a reading every 15 minutes", 22, DIM).move_to([0, 3.25, 0])
        a, b = N0 - HIST + 1, N0 + AHEAD
        win = rect(a, b, GREEN)
        self.line("[To learn, the model reads short slices of the river's record,] [called windows.]",
                  m.AnimationGroup(m.FadeIn(title), m.Create(line, run_time=2.0), m.FadeIn(dots, lag_ratio=0.03)),
                  m.Create(win))
        past = m.VGroup(*[dots[k] for k in range(a, N0 + 1)])
        fut = m.VGroup(*[dots[k] for k in range(N0 + 1, b + 1)])
        bp = m.Brace(m.Line([XS[a] - 0.1, 0.45, 0], [XS[N0] + 0.1, 0.45, 0]), m.DOWN, color=C_RIVER)
        bf = m.Brace(m.Line([XS[N0 + 1] - 0.1, 0.45, 0], [XS[b] + 0.1, 0.45, 0]), m.DOWN, color=YELLOW)
        lp = label("2½ hours: what it sees", 20, C_RIVER).next_to(bp, m.DOWN, buff=0.08)
        lf = label("75 min: the answer", 20, YELLOW).next_to(bf, m.DOWN, buff=0.08)
        self.line("[Each window holds two and a half hours of readings,] [plus the next seventy-five minutes: the answer it must learn to give.]",
                  m.AnimationGroup(m.Indicate(past, color=C_RIVER, scale_factor=1.3), m.GrowFromCenter(bp), m.FadeIn(lp)),
                  m.AnimationGroup(fut.animate.set_color(YELLOW), m.GrowFromCenter(bf), m.FadeIn(lf)))
        nowline = m.DashedLine([XS[0] - 0.3, py(NOW), 0], [XS[-1] + 0.3, py(NOW), 0], color=GREEN, stroke_width=2)
        absl = label(f"{NOW:,.2f} m", 20, DIM).move_to([XS[-1] + 0.15, py(NOW) - 0.25, 0])  # clear of the window after it slides
        rel = label("now = 0", 20, GREEN).move_to(absl, aligned_edge=m.RIGHT)
        top = max(W["y"])
        upl = label(f"+{top:.2f} m", 20, YELLOW).next_to(dots[b], m.LEFT, buff=0.15)
        self.line("[Every level is measured from the latest reading, called now,] [so the model sees changes, never heights.]",
                  m.AnimationGroup(m.Create(nowline), m.FadeIn(absl), m.Indicate(dots[N0], color=GREEN, scale_factor=2.0)),
                  m.AnimationGroup(m.Transform(absl, rel), m.FadeIn(upl)))

        # ── rain: two numbers per step, from finished hours only ──
        rmax = max(np.nanmax(R1), 1.0)
        bars = m.VGroup(*[m.Rectangle(width=STEP * 0.8, height=max(0.01, 0.75 * v / rmax), stroke_width=0, fill_color=C_WEATHER, fill_opacity=0.85)
                          .move_to([x, -1.05, 0], aligned_edge=m.DOWN) for x, v in zip(XS, R1) if not np.isnan(v)])
        rl = label("rain in the last finished hour", 18, C_WEATHER).move_to([XS[0] - 0.2, -0.05, 0], aligned_edge=m.LEFT)
        r1l = label(f"{R1[N0]:.1f} mm", 20, C_WEATHER).next_to(bars[N0], m.UP, buff=0.08)
        hl = bars[N0].copy().set_fill(YELLOW)  # a separate overlay: animating a child of a group that is still fading in pops it in
        r24l = label(f"last 24 h: {R24[N0]:.0f} mm", 22, C_WEATHER).move_to([3.6, -0.05, 0])
        self.play(m.FadeOut(bp), m.FadeOut(lp), m.FadeOut(bf), m.FadeOut(lf), run_time=0.4)
        self.line("[Rain comes as two numbers for every step:] [the rain in the last finished hour,] [and the rain over the last twenty-four hours.]",
                  m.AnimationGroup(m.FadeIn(bars, lag_ratio=0.03), m.FadeIn(rl)),
                  m.AnimationGroup(m.FadeIn(hl), m.FadeIn(r1l)),
                  m.FadeIn(r24l, shift=0.1 * m.UP))
        # the hour timeline under the bars
        t0 = HOUR - dt.timedelta(hours=1)
        tx = lambda t: XS[N0] + (t - T_NOW).total_seconds() / 900 * STEP
        done = m.Line([tx(t0), -1.7, 0], [tx(HOUR), -1.7, 0], color=C_WEATHER, stroke_width=8)
        open_ = m.DashedLine([tx(HOUR), -1.7, 0], [tx(HOUR + dt.timedelta(hours=1)), -1.7, 0], color=FAINT, stroke_width=6)
        nowt = m.VGroup(m.Line([XS[N0], -1.5, 0], [XS[N0], -1.9, 0], color=GREEN, stroke_width=3), label(f"now, {hm(T_NOW)}", 18, GREEN).move_to([XS[N0], -1.3, 0]))
        dl = m.VGroup(label(f"{hm(t0)} – {hm(HOUR)}", 18, C_WEATHER), label("finished: used", 18, C_WEATHER)).arrange(m.DOWN, buff=0.05) \
            .next_to(done, m.DOWN, buff=0.15)
        ol = m.VGroup(label(f"{hm(HOUR)} – {hm(HOUR + dt.timedelta(hours=1))}", 18, DIM), label("not over yet", 18, DIM)).arrange(m.DOWN, buff=0.05) \
            .next_to(open_, m.DOWN, buff=0.15)
        self.line("[An hour's rain is only known once the hour ends,] [so each step uses the last finished hour: no peeking at the future.]",
                  m.AnimationGroup(m.Create(done), m.Create(open_), m.FadeIn(nowt)),
                  m.AnimationGroup(m.FadeIn(dl), m.FadeIn(ol)))
        self.wait(0.4)
        self.play(*[m.FadeOut(x) for x in (bars, hl, rl, r1l, r24l, done, open_, nowt, dl, ol)], run_time=0.5)

        # ── one scale for all three numbers ──
        rows = [("river change", -2.0, 2.0, "m", max(W["y"])), ("rain, last hour", 0.0, 30.0, "mm", R1[N0]), ("rain, last 24 h", 0.0, 200.0, "mm", R24[N0])]
        scale = m.VGroup()
        for k, (name, lo, hi, u, v) in enumerate(rows):
            y = -0.35 - 0.68 * k
            ln = m.Line([-1.6, y, 0], [3.4, y, 0], color=DIM, stroke_width=2)
            ends = m.VGroup(label(f"−{-lo:g} {u}" if lo < 0 else f"{lo:g} {u}", 18, DIM).next_to(ln, m.LEFT, buff=0.15),
                            label(f"+{hi:g} {u}" if lo < 0 else f"{hi:g} {u}", 18, DIM).next_to(ln, m.RIGHT, buff=0.15))
            z = (v - lo) / (hi - lo)
            dot = m.Dot([-1.6 + 5.0 * z, y, 0], radius=0.08, color=YELLOW)
            val = label(f"{v:g} {u} → {z:.2f}", 18, YELLOW).next_to(dot, m.UP, buff=0.06)
            scale.add(m.VGroup(label(name, 20, INK).move_to([-5.9, y, 0], aligned_edge=m.LEFT), ln, ends, dot, val))
        zl = m.VGroup(label("0", 20, GREEN).move_to([-1.6, 0.12, 0]), label("1", 20, GREEN).move_to([3.4, 0.12, 0]))
        self.line("[Then all three are put on one common scale, from zero to one,] [so metres and millimetres speak at the same volume.]",
                  m.AnimationGroup(*[m.FadeIn(r[:3]) for r in scale], m.FadeIn(zl)),
                  m.AnimationGroup(*[m.FadeIn(r[3:]) for r in scale]))
        self.wait(0.4)
        self.play(m.FadeOut(scale), m.FadeOut(zl), run_time=0.5)

        # ── slide, count, overlap ──
        ghost = rect(a, b, GREEN)
        nxt = rect(a + 1, b + 1, GREEN)
        plus = label("+1 window", 24, GREEN).move_to([0, -0.55, 0])
        self.add(ghost)
        self.line("[Slide the window on by fifteen minutes,] [and there's the next example.]",
                  m.AnimationGroup(ghost.animate.set_stroke(opacity=0.35), m.Transform(win, nxt)),
                  m.FadeIn(plus, shift=0.1 * m.UP))
        years = sorted(PER_YEAR)
        ybars = bar_chart([PER_YEAR[y] for y in years], [str(y) for y in years], -4.4, -2.2, 5.0, 1.15, GREEN, size=18)
        yvals = m.VGroup(*[label(f"{PER_YEAR[y]:,}", 17, DIM).next_to(bb, m.UP, buff=0.05) for y, bb in zip(years, ybars[0])])
        total = label(f"{WIN['total']:,} windows", 30, YELLOW).move_to([3.4, -1.3, 0])
        sub = label("five gauges, four seasons", 20, DIM).next_to(total, m.DOWN, buff=0.12)
        self.line("[Across five gauges and four seasons, that made a hundred and fifty-six thousand windows.]",
                  m.AnimationGroup(m.FadeOut(plus), m.Create(ybars[2]), m.FadeIn(ybars[1]),
                                   m.LaggedStart(*[m.GrowFromEdge(r, m.DOWN) for r in ybars[0]], lag_ratio=0.1), m.FadeIn(yvals),
                                   m.FadeIn(total), m.FadeIn(sub)))
        shared = m.Rectangle(width=XS[b] - XS[a + 1] + STEP, height=YH + 0.4, stroke_width=0, fill_color=YELLOW, fill_opacity=0.18) \
            .move_to([(XS[a + 1] + XS[b]) / 2, YB + YH / 2, 0])
        note = label("14 of 15 steps shared: remember this", 22, YELLOW).move_to([0, 0.25, 0])
        self.line("[Two neighbouring windows share fourteen of their fifteen steps,] [which will matter when we test the model.]",
                  m.FadeIn(shared), m.FadeIn(note, shift=0.1 * m.UP))
        self.wait(0.8)
        self.clear_all(0.8)
        self.wait(0.3)
