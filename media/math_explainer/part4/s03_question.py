"""Part 4 · Scene 3 — one good question: toy data, Gini impurity, and a threshold scan."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common import *
from toy import toy_data, gini, split_scan, best_split

COL = [GREEN, ORANGE, RED]


class Question(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        X, y = toy_data()
        ax = m.Axes(x_range=[0, 12, 2], y_range=[0, 300, 100], x_length=6.0, y_length=4.0,
                    axis_config={"color": DIM, "stroke_width": 2, "include_tip": False},
                    x_axis_config={"include_numbers": True, "font_size": 22}, y_axis_config={"include_numbers": True, "font_size": 22}).move_to([-2.5, 0.55, 0])
        xl = label("water level (m)", 20, DIM).next_to(ax.x_axis, m.DOWN, buff=0.42)
        yl = label("rainfall total (mm)", 20, DIM).next_to(ax.y_axis.get_top(), m.UP, buff=0.15).shift(0.75 * m.RIGHT)
        toy = label("toy data · 2 of the 6 inputs", 20, YELLOW).move_to([-2.5, 3.35, 0])
        dots = m.VGroup(*[m.Dot(ax.c2p(*p), radius=0.055, color=COL[c]) for p, c in zip(X, y)])
        key = m.VGroup(*[m.VGroup(m.Dot(radius=0.08, color=c), label(t, 22, c)).arrange(m.RIGHT, buff=0.12) for t, c in zip(["safe", "warning", "hazardous"], COL)]).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.18).move_to([3.4, 2.3, 0])
        self.play(m.Create(ax), m.FadeIn(xl), m.FadeIn(yl), m.FadeIn(toy), run_time=1.0)
        self.line(
            "A decision tree learns from examples. Here's a toy version with just two inputs, water level and total rainfall. "
            "Each dot is a past moment, [coloured by what happened:] safe, warning, or hazardous.",
            m.AnimationGroup(m.LaggedStart(*[m.FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.01, run_time=1.8), m.FadeIn(key)),
        )
        q = m.DashedLine(ax.c2p(6, 0), ax.c2p(6, 300), color=YELLOW, stroke_width=3)
        ql = label("level < 6 m ?", 24, YELLOW).next_to(ax.c2p(6, 300), m.UP, buff=0.12)
        self.line(
            "A tree asks one question at a time, like: [is the level below six metres?] Each answer sends the dots to one side.",
            m.AnimationGroup(m.Create(q), m.FadeIn(ql)),
        )
        self.play(m.FadeOut(key), run_time=0.4)

        # Gini impurity
        g = m.MathTex(r"G = 1 - \sum_i p_i^{\,2}", font_size=46).move_to([3.4, 2.5, 0])
        self.line(
            "But which question is best? We need a way to measure [how mixed] a group is. That's the Gini impurity: "
            "one, minus the sum of each colour's share, squared.",
            m.Write(g),
        )
        def bag(colors, x):
            ds = m.VGroup(*[m.Dot(radius=0.1, color=c) for c in colors]).arrange_in_grid(rows=2, buff=0.08)
            return ds.move_to([x, 1.1, 0])
        b1 = bag([GREEN] * 8, 2.3)
        b2 = bag([GREEN] * 4 + [ORANGE] * 4, 4.6)
        g1 = m.MathTex(r"1 - 1^2 = 0", font_size=30).next_to(b1, m.DOWN, buff=0.2)
        g2 = m.MathTex(r"1 - (0.5^2 + 0.5^2) = 0.5", font_size=30).next_to(b2, m.DOWN, buff=0.2)
        self.line(
            "A pure group scores [zero.] A fifty-fifty mix scores [one half.]",
            m.AnimationGroup(m.FadeIn(b1), m.Write(g1)),
            m.AnimationGroup(m.FadeIn(b2), m.Write(g2)),
        )
        self.play(*[m.FadeOut(x) for x in (b1, b2, g1, g2)], m.FadeOut(q), m.FadeOut(ql), run_time=0.6)

        # threshold scan
        ths = np.linspace(1.3, 11.7, 105)
        G = split_scan(X, y, 0, ths)
        ax2 = m.Axes(x_range=[0, 12, 2], y_range=[0.4, 0.62, 0.1], x_length=4.3, y_length=2.6,
                     axis_config={"color": DIM, "stroke_width": 2, "include_tip": False},
                     x_axis_config={"include_numbers": True, "font_size": 24}, y_axis_config={"include_numbers": True, "font_size": 24, "decimal_number_config": {"num_decimal_places": 1}}).move_to([3.85, -0.3, 0])
        ax2l = label("impurity after the split", 20, DIM).next_to(ax2, m.UP, buff=0.12)
        th = m.ValueTracker(1.3)
        scan_line = m.always_redraw(lambda: m.DashedLine(ax.c2p(th.get_value(), 0), ax.c2p(th.get_value(), 300), color=YELLOW, stroke_width=3))
        curve_pts = lambda: [ax2.c2p(t, gv) for t, gv in zip(ths, G) if t <= th.get_value() + 1e-9]
        curve = m.always_redraw(lambda: m.VMobject(stroke_color=YELLOW, stroke_width=3).set_points_as_corners(curve_pts() if len(curve_pts()) > 1 else [ax2.c2p(1.3, G[0]), ax2.c2p(1.31, G[0])]))
        wform = m.MathTex(r"\tfrac{n_L}{n}G_L + \tfrac{n_R}{n}G_R", font_size=32, color=YELLOW).move_to([3.5, -2.2, 0])
        self.play(m.Create(ax2), m.FadeIn(ax2l), run_time=0.8)
        self.add(scan_line, curve)
        self.line(
            "Now slide the question along. For every threshold, compute the impurity on both sides, weighted by how many dots each side holds, "
            "and [plot it.]",
            m.AnimationGroup(th.animate(run_time=5.0, rate_func=m.linear).set_value(11.7), m.Write(wform)),
        )
        f, t_best, g_best = best_split(X, y, [0])
        best = m.VGroup(m.Dot(ax2.c2p(t_best, g_best), color=RED, radius=0.09),
                        m.MathTex(rf"\text{{best: }} {t_best:.1f}\ \text{{m}},\ G = {g_best:.2f}", font_size=28, color=RED).next_to(ax2.c2p(t_best, g_best), m.DOWN, buff=0.25))
        self.line(
            "The best question is [where the curve dips lowest.] The tree tries this for every input, and keeps the winner.",
            m.AnimationGroup(th.animate(run_time=1.2).set_value(t_best), m.FadeIn(best)),
        )
        self.clear_all(0.7)

        real = m.VGroup(label("the real flood forest · tree 0 · first question", 26, TEAL),
                        m.MathTex(r"\text{rainfall total} \le 69.3\ \text{mm} \,?", font_size=46),
                        m.MathTex(r"G:\ 0.50 \ \longrightarrow\ 0.20", font_size=44, color=YELLOW),
                        label("12,000 training examples", 22, DIM)).arrange(m.DOWN, buff=0.4).move_to([0, 0.5, 0])
        self.line(
            "In the real flood forest, the very first question of tree number zero is: [is total rainfall below 69.3 millimetres?] "
            "On its 12,000 training examples, that one question cuts the impurity [from 0.50 to 0.20.]",
            m.AnimationGroup(m.FadeIn(real[0]), m.Write(real[1]), m.FadeIn(real[3])),
            m.Write(real[2]),
        )
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
