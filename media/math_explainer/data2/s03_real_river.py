"""Real data · Part 2 · Scene 3 — the real river windows: how rarely a real river rises fast, how little it usually moves, and real rain vs made-up rain."""
import sys, pathlib, datetime as dt
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from data_common import *

W = R["flood"]["windows"]
TOT, RISES = W["total"], W["rises"]
assert TOT == 155992 and RISES == 879 and round(TOT / RISES, -1) == 180 and len(W["per_station"]) == 5
CH = W["change_75min_pct"]
BINS = [100 - CH["0.1"], CH["0.1"] - CH["0.2"], CH["0.2"] - CH["0.5"], CH["0.5"] - CH["1.0"], CH["1.0"]]
assert round(BINS[0]) == 84 and round(1 / CH["1.0"] * 100, -2) == 900  # about one window in a thousand moves a metre or more
SYN_PCT = R["synthetic"]["rise_0p5_in_50min_pct"]
SURGE = R["synthetic"]["example_surge"]
CLIMB = SURGE[14] - SURGE[6]
assert round(CLIMB, 1) == 5.7

H = R["flood"]["hydrograph"]
_t0 = dt.datetime.fromisoformat(H["start"])
_rain = np.array(H["rain"], dtype=float)
_days = {}
for _h, _v in zip(H["rain_t_h"], _rain):
    _d = (_t0 + dt.timedelta(hours=_h)).date()
    _days[_d] = _days.get(_d, 0.0) + _v
WET_HOUR, WET_DAY = float(_rain.max()), max(_days.values())
_lv = np.array(H["level"], dtype=float)
SPAN = float(np.nanmax(_lv) - np.nanmin(_lv))
assert round(WET_HOUR) == 10 and round(WET_DAY) == 48 and round(SPAN, 1) == 3.1 and H["name"] == "Lambagarh"


def dots(n_on, col, cols=18, rows=10, cell=0.2, gap=0.05):
    g = m.VGroup()
    for k in range(cols * rows):
        r, c = divmod(k, cols)
        on = k < n_on
        g.add(m.Square(side_length=cell, stroke_width=0, fill_color=col if on else FAINT, fill_opacity=0.95 if on else 0.6)
              .move_to([c * (cell + gap), -r * (cell + gap), 0]))
    return g


class RealRiver(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        head = label("the real river data", 28, C_RIVER).move_to([0, 3.1, 0])
        big = label(f"{TOT:,} windows", 52, C_RIVER).move_to([0, 1.9, 0])
        sub = label("from 5 river gauges in Uttarakhand, 2023 – 2026", 22, DIM).next_to(big, m.DOWN, buff=0.2)
        self.line("[Now the real thing.] From five of our seven river gauges, we cut [a hundred and fifty-six thousand windows.]",
                  m.FadeIn(head), m.AnimationGroup(m.FadeIn(big, shift=0.1 * m.UP), m.FadeIn(sub)))
        cw = 0.55
        hist = m.VGroup(*[m.Square(side_length=cw * 0.9, stroke_width=0, fill_color=BLUE, fill_opacity=0.85).move_to([-4.1 + cw * i, -0.3, 0]) for i in range(10)])
        fut = m.VGroup(*[m.Square(side_length=cw * 0.9, stroke_color=YELLOW, stroke_width=2.5).move_to([-4.1 + cw * (10 + i), -0.3, 0]) for i in range(5)])
        hl = m.VGroup(label("the last 2½ hours", 22, BLUE), label("10 steps of 15 min", 18, DIM)).arrange(m.DOWN, buff=0.08).next_to(hist, m.DOWN, buff=0.25)
        fl = m.VGroup(label("the next 75 minutes", 22, YELLOW), label("the model must guess", 18, DIM)).arrange(m.DOWN, buff=0.08).next_to(fut, m.DOWN, buff=0.25)
        note = label("2 of the 7 gauges are left out: Part 3 explains why", 20, DIM).move_to([0, -2.25, 0])
        self.line("Each one holds [the last two and a half hours of the river,] and [the next seventy-five minutes.]",
                  m.AnimationGroup(m.LaggedStart(*[m.FadeIn(s) for s in hist], lag_ratio=0.08), m.FadeIn(hl)),
                  m.AnimationGroup(m.LaggedStart(*[m.Create(s) for s in fut], lag_ratio=0.1), m.FadeIn(fl), m.FadeIn(note)))
        self.clear_all(0.6)

        # one window in three vs about one in 180
        q = label("how often does the river rise half a metre?", 28, INK).move_to([0, 3.05, 0])
        left = dots(round(180 * SYN_PCT / 100), C_SYN).move_to([-3.3, 0.35, 0])
        right = dots(1, BLUE).move_to([3.3, 0.35, 0])
        lt = m.VGroup(label("made-up data", 26, C_SYN), label("34.4%: one window in three", 22, INK)).arrange(m.DOWN, buff=0.1).next_to(left, m.UP, buff=0.3)
        rt = m.VGroup(label("real data", 26, BLUE), label(f"{RISES} of {TOT:,}: about one in 180", 22, INK)).arrange(m.DOWN, buff=0.1).next_to(right, m.UP, buff=0.3)
        foot = label("and the real windows even look further ahead: 75 minutes, not 50", 20, DIM).move_to([0, -1.85, 0])
        ring = m.Circle(radius=0.22, color=YELLOW, stroke_width=3).move_to(right[0])
        self.play(m.FadeIn(q), m.FadeIn(left, lag_ratio=0.002), m.FadeIn(right, lag_ratio=0.002), run_time=1.0)
        self.line("How often does the river rise half a metre? [Made-up data: one window in three.] "
                  "[Real data: about one in a hundred and eighty.]",
                  m.AnimationGroup(m.FadeIn(lt), m.Indicate(left[:62], color=YELLOW, scale_factor=1.1)),
                  m.AnimationGroup(m.FadeIn(rt), m.Create(ring), m.FadeIn(foot)))
        self.clear_all(0.6)

        # most of the time a real river barely moves
        names = ["under 10 cm", "10 – 20 cm", "20 – 50 cm", "50 cm – 1 m", "1 m or more"]
        vals = ["84.4%", "9.8%", "4.9%", "0.74%", "0.11%"]
        top = label("biggest change in the next 75 minutes (real windows)", 24, INK).move_to([0, 2.95, 0])
        rows = m.VGroup()
        for i, (nme, v, p) in enumerate(zip(names, vals, BINS)):
            y = 1.85 - 0.85 * i
            bar = m.Rectangle(width=max(0.03, 7.0 * p / 100), height=0.5, stroke_width=0, fill_color=BLUE, fill_opacity=0.9)
            bar.move_to([-2.6 + bar.width / 2, y, 0])
            rows.add(m.VGroup(label(nme, 22, INK).move_to([-2.85, y, 0], aligned_edge=m.RIGHT), bar,
                              label(v, 22, YELLOW if i == 0 else DIM).next_to(bar, m.RIGHT, buff=0.2)))
        self.play(m.FadeIn(top), run_time=0.5)
        self.line("Most of the time, a real river barely moves. [In eighty-four windows out of a hundred,] it moved less than ten centimetres.",
                  m.AnimationGroup(*[m.FadeIn(r[0]) for r in rows], *[m.GrowFromEdge(r[1], m.LEFT) for r in rows], m.FadeIn(rows[0][2])))
        self.line("[Only about one in a thousand moved a metre or more.]",
                  m.AnimationGroup(*[m.FadeIn(r[2]) for r in rows[1:]], m.Indicate(rows[4][0], color=YELLOW)))
        self.clear_all(0.6)

        # made-up storm vs a real monsoon
        def card(title, col, x):
            box = m.RoundedRectangle(width=5.9, height=4.1, corner_radius=0.15, stroke_color=col, stroke_width=2.5, fill_color=CHIP, fill_opacity=1)
            return m.VGroup(box, label(title, 26, col).move_to([0, 1.65, 0])).move_to([x, 0.45, 0])

        cl, cr = card("a made-up storm", C_SYN, -3.15), card("real: Lambagarh, 2025 monsoon", C_RIVER, 3.15)
        rain_l = m.VGroup(label("rain reading:", 22, DIM), label("255 – 339 mm", 30, INK)).arrange(m.DOWN, buff=0.1).move_to(cl[0].get_center() + [0, 0.55, 0])
        lvl_l = m.VGroup(label("river:", 22, DIM), label(f"+{CLIMB:.1f} m in 80 minutes", 30, INK)).arrange(m.DOWN, buff=0.1).move_to(cl[0].get_center() + [0, -0.95, 0])
        hour_r = m.VGroup(label("wettest hour:", 22, DIM), label(f"{WET_HOUR:.0f} mm", 30, INK)).arrange(m.DOWN, buff=0.1).move_to(cr[0].get_center() + [-1.3, 0.55, 0])
        day_r = m.VGroup(label("wettest day:", 22, DIM), label(f"{WET_DAY:.0f} mm", 30, INK)).arrange(m.DOWN, buff=0.1).move_to(cr[0].get_center() + [1.3, 0.55, 0])
        lvl_r = m.VGroup(label("river, all monsoon:", 22, DIM), label(f"stayed within {SPAN:.1f} m", 30, INK)).arrange(m.DOWN, buff=0.1).move_to(cr[0].get_center() + [0, -0.95, 0])
        src = label("rain: ERA5 weather data · level: CWC gauge", 18, DIM).move_to([3.15, -1.95, 0])
        self.play(m.FadeIn(cl), m.FadeIn(cr), m.FadeIn(rain_l), m.FadeIn(src), run_time=0.8)
        self.line("The rain is different too. At Lambagarh, [the wettest hour of the 2025 monsoon had ten millimetres,] "
                  "[and the wettest day, forty-eight.]",
                  m.FadeIn(hour_r, shift=0.1 * m.UP), m.FadeIn(day_r, shift=0.1 * m.UP))
        self.line("And the river: [in that whole monsoon, its level stayed within about three metres.] "
                  "The made-up storm [climbed almost six metres in eighty minutes.]",
                  m.FadeIn(lvl_r, shift=0.1 * m.UP), m.FadeIn(lvl_l, shift=0.1 * m.UP))
        self.clear_all(0.6)
        a = m.VGroup(label("a model raised on made-up rivers", 30, C_SYN), label("expects danger a quarter of the time,", 28, INK),
                     label("and has never seen numbers like the real ones", 28, INK)).arrange(m.DOWN, buff=0.22).move_to([0, 1.2, 0])
        b = label("so we started again, from real measurements", 30, C_RIVER).move_to([0, -0.9, 0])
        self.line("A model raised on made-up rivers [expects danger a quarter of the time,] and [has never seen numbers like the real ones.]",
                  m.AnimationGroup(m.FadeIn(a[0]), m.FadeIn(a[1])), m.FadeIn(a[2]))
        self.line("[So we started again, from real measurements.]", m.FadeIn(b, shift=0.1 * m.UP))
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
