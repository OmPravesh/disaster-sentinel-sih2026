"""Real data · Part 4 · Scene 6 — a common-sense test of the app's flood model: made-up windows (calm / rising / fast-rising
river, no to heavy rain). More rain raises the chance on a calm river but lowers it on a fast-rising one; the training data
never held that combination, and the drill's inputs lie beyond anything it saw."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from data_common import *

PR = R["train"]["flood"]["probe"]
GRID, RISE, RAIN = PR["chance_pct"], PR["rise_m"], PR["rain_1h_24h_mm"]
TRN, DR = PR["training"], PR["drill"]
assert RISE == [0.0, 0.3, 0.8] and RAIN == [[0, 0], [8, 50], [20, 120], [30, 200]]
assert GRID[0] == sorted(GRID[0]) and (GRID[0][0], GRID[0][-1]) == (0.1, 5.5)  # calm river: more rain, more worry
assert (GRID[2][0], GRID[2][2]) == (7.7, 1.3) and max(GRID[2][2:]) < min(GRID[2][:2])  # fast-rising river: heavy rain, less worry
assert TRN["wet20_rose0p8"] == 0 and round(TRN["windows"] / 1000) == 113
assert round(TRN["max_rain_24h_mm"]) == 125 and RAIN[-1][1] == 200
assert (DR["chance_pct"], round(DR["rise_m"], 1), round(DR["rain_1h_mm"])) == (1.7, 3.6, 49)
assert DR["rain_1h_mm"] > TRN["max_rain_1h_mm"] and DR["rain_24h_mm"] > 2 * TRN["max_rain_24h_mm"]


class Rain(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        ttl = label("a common-sense test: the app's rise chance for made-up windows", 22, INK).move_to([0, 3.1, 0])
        cx = [-1.2, 0.45, 2.1, 3.75]
        ry = [1.45, 0.55, -0.35]
        cw, ch = 1.5, 0.75
        col_h = m.VGroup(*[m.VGroup(label(t, 20, TEAL), label(f"{d} mm a day", 16, DIM)).arrange(m.DOWN, buff=0.05).move_to([x, 2.3, 0])
                           for x, t, d in zip(cx, ("no rain", "8 mm/h", "20 mm/h", "30 mm/h"), [r[1] for r in RAIN])])
        row_h = m.VGroup(*[label(t, 20, BLUE).move_to([cx[0] - cw / 2 - 0.25, y, 0], aligned_edge=m.RIGHT)
                           for y, t in zip(ry, ("calm river", "river up 0.3 m", "river up 0.8 m"))])
        rnote = label("rise within the window", 16, DIM).next_to(row_h, m.DOWN, buff=0.25).align_to(row_h, m.RIGHT)
        cells = [[m.VGroup(m.Rectangle(width=cw - 0.08, height=ch - 0.08, stroke_width=0, fill_color=PINK, fill_opacity=0.08 + 0.12 * v),
                           label(f"{v}%", 24, INK)).move_to([x, y, 0]) for x, v in zip(cx, row)] for y, row in zip(ry, GRID)]
        allc = m.VGroup(*[c for row in cells for c in row])
        self.line("[Now a common-sense test.] [We fed the app's model made-up windows: a calm river, a rising one, a fast-rising one,] "
                  "[with rain from none to heavy.]",
                  m.FadeIn(ttl), m.AnimationGroup(m.FadeIn(row_h, lag_ratio=0.2), m.FadeIn(rnote)), m.AnimationGroup(m.FadeIn(col_h, lag_ratio=0.15), m.FadeIn(allc, lag_ratio=0.03)))
        up = m.Arrow([cx[0], ry[0] - 0.45, 0], [cx[3], ry[0] - 0.45, 0], buff=0.3, color=GREEN, stroke_width=3)
        ok = label("✓", 30, GREEN).next_to(cells[0][3], m.RIGHT, buff=0.15)
        self.line("[With a calm river, more rain raises the chance, as it should:] [from a tenth of a percent to five and a half.]",
                  m.GrowArrow(up), m.AnimationGroup(m.FadeIn(ok), m.Indicate(cells[0][3][1], color=GREEN)))
        down = m.Arrow([cx[0], ry[2] - 0.45, 0], [cx[2], ry[2] - 0.45, 0], buff=0.3, color=RED, stroke_width=3)
        bad = label("✗", 30, RED).next_to(cells[2][3], m.RIGHT, buff=0.15)
        self.line("[But when the river has already risen eighty centimetres,] "
                  "[heavy rain makes the model less worried: seven point seven percent falls to one point three.]",
                  m.AnimationGroup(m.Indicate(row_h[2], color=RED), m.Indicate(cells[2][0][1], color=YELLOW)),
                  m.AnimationGroup(m.GrowArrow(down), m.FadeIn(bad), m.Indicate(cells[2][2][1], color=RED)))
        self.wait(0.4)
        self.clear_all(0.6)

        # ── why: it never saw this ──
        big = label(f"{TRN['wet20_rose0p8']}", 96, RED).move_to([-3.6, 1.2, 0])
        bl = m.VGroup(label(f"of {TRN['windows']:,} training windows had", 22, INK), label("20 mm of rain in an hour on a river", 22, INK),
                      label("that had already risen 0.8 m", 22, INK)).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.08).next_to(big, m.RIGHT, buff=0.5)
        self.line("[Why? Look at the hundred and thirteen thousand windows from the training years.]", m.FadeIn(bl[0]))
        self.line("[Not one had twenty millimetres of rain in an hour] [on a river that had already risen that far.]",
                  m.FadeIn(big, scale=1.3), m.FadeIn(bl[1:]))
        lx0, lx1, ly = -5.2, 5.2, -1.1
        lp = lambda mm: lx0 + (lx1 - lx0) * mm / 300
        axis = m.Line([lx0, ly, 0], [lx1, ly, 0], color=DIM, stroke_width=2)
        tk = m.VGroup(*[label(f"{v} mm", 16, DIM).next_to([lp(v), ly, 0], m.DOWN, buff=0.12) for v in (0, 100, 200, 300)])
        seen = m.Rectangle(width=lp(TRN["max_rain_24h_mm"]) - lx0, height=0.3, stroke_width=0, fill_color=BLUE, fill_opacity=0.6) \
            .move_to([lx0, ly + 0.25, 0], aligned_edge=m.LEFT)
        sl = label(f"training: up to {TRN['max_rain_24h_mm']:.0f} mm", 18, BLUE).next_to(seen, m.UP, buff=0.6).align_to(seen, m.LEFT)  # above the test marks
        ax_l = label("rain in 24 hours", 18, DIM).next_to(tk, m.DOWN, buff=0.12)
        tests = m.VGroup(*[m.Triangle(fill_color=YELLOW, fill_opacity=1, stroke_width=0).scale(0.1).rotate(m.PI).move_to([lp(r[1]), ly + 0.55, 0])
                           for r in RAIN[1:]])
        tl = label("our test", 18, YELLOW).next_to(tests[-1], m.UP, buff=0.1)
        self.line("[The most rain in any twenty-four hours of training data was a hundred and twenty-five millimetres;] [our test went up to two hundred.]",
                  m.AnimationGroup(m.Create(axis), m.FadeIn(tk), m.FadeIn(ax_l), m.GrowFromEdge(seen, m.LEFT), m.FadeIn(sl)),
                  m.AnimationGroup(m.FadeIn(tests, lag_ratio=0.2), m.FadeIn(tl)))
        lesson = label("outside what it was shown, a model guesses", 24, YELLOW).move_to([0, -2.25, 0])
        self.line("[A model only knows the world it was shown.] [Outside it, its answers are guesses.]",
                  m.Indicate(seen, color=BLUE, scale_factor=1.0), m.FadeIn(lesson, shift=0.1 * m.UP))
        self.wait(0.3)
        self.clear_all(0.6)

        # ── the drill ──
        dt = label("the app's flash-flood drill", 26, PINK).move_to([0, 3.0, 0])
        rows = m.VGroup(label(f"river: up {DR['rise_m']:.1f} m across its window", 24, BLUE),
                        label(f"rain: {DR['rain_1h_mm']:.0f} mm in the last hour", 24, TEAL),
                        label(f"{DR['rain_24h_mm']:.0f} mm in the last day", 24, TEAL)).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.2).move_to([-2.4, 1.2, 0])
        beyond = m.VGroup(label("training never went past", 20, DIM), label(f"{TRN['max_rain_1h_mm']:.0f} mm in an hour, {TRN['max_rain_24h_mm']:.0f} in a day", 20, DIM)) \
            .arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.06).next_to(rows, m.DOWN, buff=0.35).align_to(rows, m.LEFT)
        self.line("[The app's flood drill goes much further:] [three and a half metres of rise, and forty-nine millimetres of rain in an hour.]",
                  m.FadeIn(dt), m.AnimationGroup(m.FadeIn(rows, lag_ratio=0.3), m.FadeIn(beyond)))
        ans = m.VGroup(label("rise chance", 22, PINK), label(f"{DR['chance_pct']}%", 64, PINK)).arrange(m.DOWN, buff=0.12).move_to([3.6, 1.0, 0])
        self.line("[The model's answer: a one point seven percent chance of a rapid rise.]", m.FadeIn(ans, scale=1.15))
        fix = m.VGroup(label("the fix: keep inputs inside the range it learned,", 22, GREEN),
                       label("and teach it that more rain never lowers the danger", 22, GREEN)).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.08) \
            .move_to([0, -1.6, 0])
        self.line("[The fix is easy to say:] [keep inputs inside the range it learned, and teach it that more rain never lowers the danger.]",
                  m.FadeIn(fix[0], shift=0.1 * m.UP), m.FadeIn(fix[1], shift=0.1 * m.UP))
        self.wait(0.8)
        self.clear_all(0.8)
        self.wait(0.3)
