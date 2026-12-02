"""Part 2 · Scene 5 — from z to a 0–1 score: hard switch vs the sigmoid, then the layer scores."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from common import *


def sig(z, k=2.0, z0=2.0):
    return 1.0 / (1.0 + np.exp(-k * (z - z0)))


class Sigmoid(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        ax = m.Axes(x_range=[0, 5, 1], y_range=[0, 1, 0.5], x_length=7.6, y_length=3.8,
                    axis_config={"color": DIM, "stroke_width": 2, "include_tip": False},
                    x_axis_config={"include_numbers": True, "font_size": 24}, y_axis_config={"include_numbers": True, "font_size": 24}).move_to([-2.2, 0.35, 0])
        xl = m.MathTex("z", font_size=36).next_to(ax.x_axis, m.RIGHT, buff=0.2)
        yl = label("score", 26, DIM).next_to(ax.y_axis, m.UP, buff=0.15)
        self.play(m.Create(ax), m.FadeIn(xl), m.FadeIn(yl), run_time=1.0)

        # hard switch
        step = m.VMobject(stroke_color=RED, stroke_width=4).set_points_as_corners([ax.c2p(0, 0), ax.c2p(2, 0), ax.c2p(2, 1), ax.c2p(5, 1)])
        st_l = label("hard switch", 24, RED).move_to([3.6, 2.4, 0])
        self.line(
            "Next, the node needs a score between zero and one. The obvious way is [a hard switch:] zero below two sigmas, one above.",
            m.AnimationGroup(m.Create(step), m.FadeIn(st_l)),
        )
        zt = m.ValueTracker(1.99)
        dot = m.always_redraw(lambda: m.Dot(ax.c2p(zt.get_value(), 1.0 if zt.get_value() >= 2 else 0.0), color=YELLOW, radius=0.09))
        alarm = m.always_redraw(lambda: label("ALARM" if zt.get_value() >= 2 else "quiet", 30, RED if zt.get_value() >= 2 else DIM, weight=m.BOLD).move_to([3.6, 1.4, 0]))
        zread = m.always_redraw(lambda: m.MathTex(f"z = {zt.get_value():.2f}", font_size=34, color=YELLOW).move_to([3.6, 0.6, 0]))
        self.add(dot, alarm, zread)
        wob = [2.01, 1.98, 2.02, 1.99, 2.01, 1.97, 2.02]
        self.line(
            "But hard switches are jumpy. A reading that wobbles around two, [1.99, 2.01, 1.98,] would flick the alarm on and off, again and again.",
            m.Succession(*[zt.animate(run_time=0.45, rate_func=m.linear).set_value(w) for w in wob]),
        )
        self.remove(dot, alarm, zread)
        self.play(m.FadeOut(step), m.FadeOut(st_l), run_time=0.6)

        # the sigmoid
        k = m.ValueTracker(2.0)
        curve = m.always_redraw(lambda: ax.plot(lambda z: sig(z, k.get_value()), x_range=[0, 5], color=ORANGE, stroke_width=4))
        form = m.MathTex(r"s(z) = \frac{1}{1 + e^{-k\,(z - 2)}}", font_size=44, color=ORANGE).move_to([4.3, 2.3, 0])
        self.line(
            "So the firmware uses [a smooth switch: the sigmoid.] One, over one plus e to the minus k, times z minus two.",
            m.AnimationGroup(m.Create(curve), m.Write(form)),
        )
        half = m.VGroup(m.DashedLine(ax.c2p(2, 0), ax.c2p(2, 0.5), color=DIM), m.DashedLine(ax.c2p(0, 0.5), ax.c2p(2, 0.5), color=DIM), m.Dot(ax.c2p(2, 0.5), color=YELLOW))
        lo = m.Dot(ax.c2p(0.3, sig(0.3)), color=DIM)
        hi = m.Dot(ax.c2p(4.6, sig(4.6)), color=DIM)
        self.add(curve)
        self.line(
            "At [z equals two,] it gives exactly one half. [Far below,] it fades to zero. [Far above,] it rises to one.",
            m.Create(half),
            m.Flash(lo, color=ORANGE),
            m.Flash(hi, color=ORANGE),
        )
        kread = m.always_redraw(lambda: m.MathTex(f"k = {k.get_value():.1f}", font_size=36, color=ORANGE).move_to([3.9, 0.9, 0]))
        self.add(kread)
        self.line(
            "The number k sets [how steep the switch is.] The firmware uses [k equals 2.]",
            m.Succession(k.animate(run_time=1.4).set_value(0.7), k.animate(run_time=1.6).set_value(6.0)),
            k.animate(run_time=1.2).set_value(2.0),
        )
        self.remove(kread)
        self.play(m.FadeOut(half), run_time=0.4)

        # our z-scores
        pts = [(46.8 / 30, "1.56", BLUE), (3.0 / 0.9, "3.33", ORANGE), (0.54 / 0.12, "4.5", C_ANALOG)]
        tags = []
        for z, zs, c in pts:
            s = sig(z)
            d = m.Dot(ax.c2p(z, s), color=c, radius=0.1)
            g = m.VGroup(m.DashedLine(ax.c2p(z, 0), ax.c2p(z, s), color=c, stroke_width=2), d)
            t = m.MathTex(rf"s({zs}) = {s:.2f}", font_size=32, color=c)
            tags.append((g, t))
        col = m.VGroup(*[t for _, t in tags]).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.3).move_to([4.0, 0.55, 0])
        self.line(
            "Now feed in our z-scores. [The level: 1.56 gives 0.29.] [The rate: 3.33 gives 0.94.] [The rain: 4.5 gives 0.99.]",
            *[m.AnimationGroup(m.Create(g), m.Write(t)) for g, t in tags],
        )
        l1 = m.MathTex(r"L_1 = \max(0.29,\ 0.94) = 0.94", font_size=34, color=BLUE).move_to([4.2, -0.95, 0])
        self.line(
            "For the water layer, the node keeps [the larger of the two,] level or rate. So [layer one scores 0.94.] "
            "The river isn't high yet, but it's rising fast.",
            m.Write(l1),
            m.Circumscribe(l1, color=BLUE),
        )
        self.clear_all(0.8)

        # layer 3 the same way
        rows = m.VGroup(
            m.MathTex(r"\text{pressure: }\ z = \frac{|\,1008.2 - 1013.0\,|}{1.6} = 3.0 \ \rightarrow\ s = 0.88", font_size=36, color=TEAL),
            m.MathTex(r"\text{humidity: }\ z = \frac{|\,81 - 68\,|}{7} = 1.86 \ \rightarrow\ s = 0.43", font_size=36, color=BLUE),
            m.MathTex(r"L_3 = \max(0.88,\ 0.43) = 0.88", font_size=40, color=TEAL),
        ).arrange(m.DOWN, buff=0.5).move_to([0, 0.4, 0])
        l2 = m.MathTex(r"L_2 = s(4.5) = 0.99", font_size=40, color=C_ANALOG).next_to(rows, m.UP, buff=0.6)
        self.line(
            "The rain layer is simply its own score, [0.99.] The weather layer does the same as the water layer, with pressure and humidity. "
            "Pressure has dropped [three sigmas, which gives 0.88.]",
            m.Write(l2),
            m.AnimationGroup(m.Write(rows[0]), m.Write(rows[1]), m.Succession(m.Wait(0.8), m.Write(rows[2]))),
        )
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
