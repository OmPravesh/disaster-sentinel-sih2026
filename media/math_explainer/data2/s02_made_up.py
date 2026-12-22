"""Real data · Part 2 · Scene 2 — the old made-up flood data: a program that invented rivers, one of its storms, and what a model learns from it."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from data_common import *

S = R["synthetic"]
SURGE, RAIN = S["example_surge"], S["example_surge_rain"]
assert S["windows"] == 14400 and S["risk_pct"] == 25.5 and S["rise_0p5_in_50min_pct"] == 34.4
assert len(SURGE) == 15 and len(RAIN) == 10 and SURGE[-1] > 8.0 > max(SURGE[:10])
assert round(min(RAIN[7:])) == 255 and round(max(RAIN)) == 339 and max(RAIN[:7]) < 30


def waffle(counts, colors, cell=0.36, gap=0.07):
    cells, k = m.VGroup(), 0
    for n, col in zip(counts, colors):
        for _ in range(n):
            r, c = divmod(k, 10)
            cells.add(m.Square(side_length=cell, stroke_width=0, fill_color=col, fill_opacity=0.9)
                      .move_to([c * (cell + gap), -r * (cell + gap), 0]))
            k += 1
    return cells


class MadeUp(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        head = label("the old flood data: made up by a program", 28, C_SYN).move_to([0, 3.1, 0])
        prog = m.VGroup(m.RoundedRectangle(width=7.4, height=0.9, corner_radius=0.12, stroke_color=C_SYN, stroke_width=2.5, fill_color=CHIP, fill_opacity=1),
                        mono("generate_flood_temporal_dataset()", 22, INK)).move_to([0, 2.1, 0])
        prog[1].move_to(prog[0])
        count = label("14,400 practice windows", 30, C_SYN).move_to([0, 1.05, 0])
        self.line("Here's how the old flood data was made. [A small program invented rivers,] and cut them into "
                  "[fourteen thousand four hundred practice windows.]",
                  m.AnimationGroup(m.FadeIn(head), m.FadeIn(prog, shift=0.1 * m.DOWN)), m.FadeIn(count, shift=0.1 * m.UP))
        cw = 0.55
        hist = m.VGroup(*[m.Square(side_length=cw * 0.9, stroke_width=0, fill_color=BLUE, fill_opacity=0.85).move_to([-4.1 + cw * i, -0.4, 0]) for i in range(10)])
        fut = m.VGroup(*[m.Square(side_length=cw * 0.9, stroke_color=YELLOW, stroke_width=2.5).move_to([-4.1 + cw * (10 + i), -0.4, 0]) for i in range(5)])
        hl = m.VGroup(label("the last 100 minutes", 22, BLUE), label("10 steps of 10 min", 18, DIM)).arrange(m.DOWN, buff=0.08).next_to(hist, m.DOWN, buff=0.25)
        fl = m.VGroup(label("the next 50 minutes", 22, YELLOW), label("the model must guess", 18, DIM)).arrange(m.DOWN, buff=0.08).next_to(fut, m.DOWN, buff=0.25)
        self.line("Each window is [a hundred minutes of river history,] and [the next fifty minutes,] which the model has to guess.",
                  m.AnimationGroup(m.LaggedStart(*[m.FadeIn(s) for s in hist], lag_ratio=0.08), m.FadeIn(hl)),
                  m.AnimationGroup(m.LaggedStart(*[m.Create(s) for s in fut], lag_ratio=0.1), m.FadeIn(fl)))
        self.clear_all(0.6)

        # the dice: 55 calm, 35 surge, 10 going down
        grid = waffle([55, 35, 10], [BLUE, C_SYN, DIM]).move_to([-2.6, 0.35, 0])
        legend = m.VGroup(label("calm: 55 in 100", 26, BLUE), label("storm surge: 35 in 100", 26, C_SYN), label("going back down: 10 in 100", 26, DIM)) \
            .arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.35).move_to([2.9, 0.35, 0])
        dice = label("each made-up river: a roll of the dice", 26, INK).move_to([0, 2.95, 0])
        self.add(dice)
        self.play(m.FadeIn(dice), run_time=0.5)
        self.line("For each river, the program rolled a die: [calm, fifty-five times in a hundred,] [a storm surge, thirty-five times,] "
                  "[and a river going back down, ten times.]",
                  m.AnimationGroup(m.LaggedStart(*[m.FadeIn(c, scale=0.5) for c in grid[:55]], lag_ratio=0.02), m.FadeIn(legend[0])),
                  m.AnimationGroup(m.LaggedStart(*[m.FadeIn(c, scale=0.5) for c in grid[55:90]], lag_ratio=0.03), m.FadeIn(legend[1])),
                  m.AnimationGroup(m.LaggedStart(*[m.FadeIn(c, scale=0.5) for c in grid[90:]], lag_ratio=0.05), m.FadeIn(legend[2])))
        self.clear_all(0.6)

        # one of its storms
        ax = m.Axes(x_range=[0, 14, 1], y_range=[0, 10, 2], x_length=8.4, y_length=3.0,
                    axis_config={"color": DIM, "stroke_width": 2, "include_tip": False}).move_to([0.2, 1.15, 0])
        yn = m.VGroup(*[label(str(k), 20, DIM).next_to(ax.c2p(0, k), m.LEFT, buff=0.24) for k in range(0, 11, 2)])
        yl = label("river level (m)", 20, DIM).next_to(ax.c2p(0, 10), m.UP, buff=0.15).shift(0.55 * m.RIGHT)
        tag = label("one made-up storm", 24, C_SYN).move_to([4.6, 3.25, 0])
        rb0, rh = -2.35, 1.5
        bw = (ax.c2p(1, 0)[0] - ax.c2p(0, 0)[0]) * 0.6
        bars = m.VGroup(*[m.Rectangle(width=bw, height=max(0.02, rh * v / 350), stroke_width=0, fill_color=C_WEATHER, fill_opacity=0.85)
                          .move_to([ax.c2p(i, 0)[0], rb0 + max(0.02, rh * v / 350) / 2, 0]) for i, v in enumerate(RAIN)])
        rbase = m.Line([ax.c2p(0, 0)[0] - 0.3, rb0, 0], [ax.c2p(14, 0)[0] + 0.3, rb0, 0], color=DIM, stroke_width=2)
        rl = label("rain reading (mm)", 20, C_WEATHER).move_to([ax.c2p(0, 0)[0] - 0.2, rb0 + rh + 0.12, 0], aligned_edge=m.LEFT)
        rv = label("255 – 339 mm", 22, C_WEATHER).next_to(bars[7:], m.RIGHT, buff=0.2)
        split = m.DashedLine(ax.c2p(9.5, 0), ax.c2p(9.5, 10), color=FAINT, stroke_width=2)
        def path(a, b, col):
            return m.VMobject(stroke_color=col, stroke_width=4).set_points_as_corners([ax.c2p(i, SURGE[i]) for i in range(a, b + 1)])

        calm, climb, fut = path(0, 6, BLUE), path(6, 9, BLUE), path(9, 14, YELLOW)
        self.play(m.Create(ax), m.FadeIn(yn), m.FadeIn(yl), m.FadeIn(tag), m.Create(rbase), m.FadeIn(rl), m.Create(split), run_time=1.0)
        self.line("One of its storms: [calm water, a little rain,] then [the rain reading jumps to between 255 and 339 millimetres,] "
                  "and [the river climbs in a straight line.]",
                  m.AnimationGroup(m.Create(calm), m.LaggedStart(*[m.GrowFromEdge(b, m.DOWN) for b in bars[:7]], lag_ratio=0.15)),
                  m.AnimationGroup(m.LaggedStart(*[m.GrowFromEdge(b, m.DOWN) for b in bars[7:]], lag_ratio=0.3), m.FadeIn(rv)),
                  m.LaggedStart(m.Create(climb), m.Create(fut), lag_ratio=1.0))
        danger = m.DashedLine(ax.c2p(0, 8), ax.c2p(14, 8), color=RED, stroke_width=2.5)
        dl = label("danger: above 8 m", 22, RED).next_to(ax.c2p(3.5, 8), m.UP, buff=0.1)
        hit = m.Dot(ax.c2p(14, SURGE[-1]), radius=0.09, color=RED)
        ans = label("label: DANGER", 24, RED).next_to(hit, m.UP, buff=0.15)
        self.line("Then it wrote down the answer: [danger, if the river would pass eight metres] in the next fifty minutes. [This one does.]",
                  m.AnimationGroup(m.Create(danger), m.FadeIn(dl)), m.AnimationGroup(m.FadeIn(hit, scale=2), m.FadeIn(ans)))
        self.clear_all(0.6)

        stats = m.VGroup(
            m.VGroup(label("25.5%", 56, RED), label("of windows labelled danger", 24, INK)).arrange(m.DOWN, buff=0.15),
            m.VGroup(label("34.4%", 56, C_SYN), label("rose half a metre within 50 min", 24, INK)).arrange(m.DOWN, buff=0.15),
        ).arrange(m.RIGHT, buff=1.6).move_to([0, 1.2, 0])
        self.line("Across all fourteen thousand four hundred windows, [a quarter were labelled danger,] and in [a third, "
                  "the river rose half a metre within fifty minutes.]",
                  m.FadeIn(stats[0], shift=0.1 * m.UP), m.FadeIn(stats[1], shift=0.1 * m.UP))
        rule = m.VGroup(label("what a model learns from it:", 24, DIM),
                        label("huge rain  →  a straight-line rise", 30, YELLOW)).arrange(m.DOWN, buff=0.18).move_to([0, -1.1, 0])
        self.line("A model trained on this [learns the program's own rules,] and nothing else: [huge rain, then a straight-line rise.]",
                  m.FadeIn(rule[0]), m.FadeIn(rule[1], shift=0.1 * m.UP))
        self.clear_all(0.6)

        def paper(title, mark, col, x):
            sheet = m.RoundedRectangle(width=3.3, height=3.6, corner_radius=0.1, stroke_color=col, stroke_width=2.5, fill_color=CHIP, fill_opacity=1)
            lines = m.VGroup(*[m.Line([-1.2, 0.9 - 0.4 * k, 0], [1.2 - 0.5 * (k % 2), 0.9 - 0.4 * k, 0], color=FAINT, stroke_width=3) for k in range(4)])
            t = label(title, 22, INK).move_to([0, 1.45, 0])
            g = m.VGroup(sheet, lines, t, label(mark, 46, col).move_to([0, -1.05, 0]))
            return g.move_to([x, 0.6, 0])

        own = paper("questions I wrote myself", "100 / 100", GREEN, -2.6)
        real = paper("the real exam", "?", RED, 2.6)
        self.line("It's like revising for an exam [using only questions you wrote yourself.] You'll score full marks, "
                  "and [learn nothing about the real exam.]",
                  m.FadeIn(own, shift=0.15 * m.UP), m.FadeIn(real, shift=0.15 * m.UP))
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
