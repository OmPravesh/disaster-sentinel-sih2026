"""Part 5 · Scene 8 — how the GRU learned: windows from simulated storms, MSE + 2·BCE, gradient descent."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from common import *


class Training(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        ax = m.Axes(x_range=[0, 30, 5], y_range=[0, 16, 4], x_length=8.0, y_length=3.0,
                    axis_config={"color": DIM, "stroke_width": 2, "include_tip": False},
                    x_axis_config={"include_numbers": True, "font_size": 24}, y_axis_config={"include_numbers": True, "font_size": 24}).move_to([-0.6, 1.0, 0])
        yl = label("simulated level (m)", 18, DIM).next_to(ax.y_axis.get_top(), m.UP, buff=0.12).shift(0.6 * m.RIGHT)
        xl = label("steps of 10 min", 18, DIM).next_to(ax.x_axis, m.DOWN, buff=0.35)
        rng = np.random.default_rng(2)
        w = np.zeros(30)
        w[:6] = 2.8 + rng.normal(0, 0.05, 6)
        for t in range(6, 30):
            w[t] = w[t - 1] + 0.45 * rng.uniform(0.85, 1.25)
        storm = m.VMobject(stroke_color=BLUE, stroke_width=3).set_points_as_corners([ax.c2p(t, v) for t, v in enumerate(w)])
        win = m.Rectangle(width=ax.c2p(10, 0)[0] - ax.c2p(0, 0)[0], height=3.0, stroke_color=YELLOW, stroke_width=2.5, fill_color=YELLOW, fill_opacity=0.08)
        tgt = m.Rectangle(width=ax.c2p(5, 0)[0] - ax.c2p(0, 0)[0], height=3.0, stroke_color=PINK, stroke_width=2.5, fill_color=PINK, fill_opacity=0.08)
        k = m.ValueTracker(0)
        win.add_updater(lambda mob: mob.move_to([(ax.c2p(k.get_value(), 0)[0] + ax.c2p(k.get_value() + 10, 0)[0]) / 2, ax.c2p(0, 8)[1], 0]))
        tgt.add_updater(lambda mob: mob.move_to([(ax.c2p(k.get_value() + 10, 0)[0] + ax.c2p(k.get_value() + 15, 0)[0]) / 2, ax.c2p(0, 8)[1], 0]))
        lw = m.VGroup(label("10 readings in", 18, YELLOW), label("5 to predict", 18, PINK)).arrange(m.RIGHT, buff=1.4).move_to([-0.6, 2.95, 0])
        facts = label("900 simulated storms and calm days → 14,400 windows", 24, INK).move_to([0, -1.7, 0])
        self.play(m.Create(ax), m.FadeIn(yl), m.FadeIn(xl), m.Create(storm), run_time=1.2)
        self.add(win, tgt)
        self.line(
            "How did it learn? From [900 simulated storms and calm days.] Each one is cut into windows: [ten readings in,] and the five that really came next.",
            m.FadeIn(facts),
            m.AnimationGroup(m.FadeIn(lw), k.animate(run_time=4.0, rate_func=m.linear).set_value(15)),
        )
        self.clear_all(0.7)

        mse = m.MathTex(r"\text{MSE} = \tfrac15\sum_{i=1}^{5}(\hat y_i - y_i)^2", font_size=40, color=BLUE)
        bce = m.MathTex(r"\text{BCE} = -\big[y\log p + (1-y)\log(1-p)\big]", font_size=40, color=PINK)
        tot = m.MathTex(r"L = \text{MSE} + 2\cdot\text{BCE}", font_size=46, color=YELLOW)
        g = m.VGroup(mse, bce, tot).arrange(m.DOWN, buff=0.45).move_to([0, 1.0, 0])
        self.line(
            "For every window, the error is measured two ways: [the squared gap] between predicted and true levels, and for the risk head, "
            "[the cross-entropy,] which punishes confident wrong answers the hardest. [The two are added,] with the risk counted twice.",
            m.Write(mse),
            m.Write(bce),
            m.Write(tot),
        )
        self.clear_all(0.7)

        ax2 = m.Axes(x_range=[-3, 3, 1], y_range=[0, 5, 1], x_length=7.0, y_length=3.4,
                     axis_config={"color": DIM, "stroke_width": 2, "include_tip": False, "include_ticks": False}).move_to([-1.6, 0.6, 0])
        L = lambda x: 0.35 * x**2 + 0.25 * np.sin(3 * x) + 0.6
        curve = ax2.plot(L, x_range=[-2.9, 2.9], color=TEAL, stroke_width=4)
        xl2 = m.MathTex(r"\theta", font_size=34, color=DIM).next_to(ax2.x_axis, m.RIGHT, buff=0.15)
        yl2 = label("loss", 20, DIM).next_to(ax2.y_axis.get_top(), m.UP, buff=0.12)
        upd = m.MathTex(r"\theta \leftarrow \theta - \eta\,\nabla L", font_size=46, color=YELLOW).move_to([4.2, 1.6, 0])
        eta = label("η = 0.003 · Adam · 10 passes", 22, DIM).next_to(upd, m.DOWN, buff=0.3)
        xs = [-2.6]
        for _ in range(9):
            x = xs[-1]
            d = 0.7 * x + 0.75 * np.cos(3 * x)
            xs.append(x - 0.35 * d)
        ball = m.Dot(ax2.c2p(xs[0], L(xs[0])), color=YELLOW, radius=0.12)
        self.play(m.Create(ax2), m.Create(curve), m.FadeIn(xl2), m.FadeIn(yl2), m.FadeIn(ball), run_time=1.0)
        self.line(
            "Then every one of the 45,382 numbers is nudged [a little downhill:] theta, minus a small step, times the slope of the loss.",
            m.AnimationGroup(m.Write(upd), m.FadeIn(eta), m.Succession(*[ball.animate(run_time=0.35).move_to(ax2.c2p(x, L(x))) for x in xs[1:]])),
        )
        self.line(
            "Ten passes over the data, and the network has learned [the shape of a rising river.]",
            m.Flash(ball, color=YELLOW, flash_radius=0.4),
        )
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
