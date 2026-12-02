"""Part 2 · Scene 4 — the z-score: level, rate of change, and rain, on one unitless ruler."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from common import *

phi = lambda z: np.exp(-z * z / 2) / np.sqrt(2 * np.pi)


class ZScore(Narrated, m.Scene):
    def construct(self):
        self.setup_look()

        # the new reading against the learned bell
        ax = m.Axes(x_range=[400, 640, 40], y_range=[0, 1.1, 0.5], x_length=9.0, y_length=2.8,
                    axis_config={"color": DIM, "stroke_width": 2, "include_tip": False},
                    x_axis_config={"include_numbers": True, "font_size": 24}, y_axis_config={"include_ticks": False}).move_to([-1.2, 0.9, 0])
        bell = ax.plot(lambda v: np.exp(-((v - 520) ** 2) / (2 * 30**2)), x_range=[400, 640], color=TEAL, stroke_width=3.5)
        mu = m.DashedLine(ax.c2p(520, 0), ax.c2p(520, 1.05), color=YELLOW, stroke_width=2.5)
        mu_l = m.MathTex(r"\mu = 520", font_size=30, color=YELLOW).next_to(ax.c2p(520, 1.05), m.UP, buff=0.08)
        xl = label("distance to water (cm)", 20, DIM).next_to(ax.x_axis, m.DOWN, buff=0.45)
        self.play(m.Create(ax), m.Create(bell), m.Create(mu), m.FadeIn(mu_l), m.FadeIn(xl), run_time=1.2)
        arr = m.Arrow(ax.c2p(473.2, 0.95), ax.c2p(473.2, 0.02), buff=0, color=BLUE, stroke_width=5)
        arr_l = m.MathTex(r"x = 473.2", font_size=32, color=BLUE).next_to(arr, m.UP, buff=0.08)
        self.line(
            "Now the learning is done. A new reading arrives: [473.2 centimetres.]",
            m.AnimationGroup(m.GrowArrow(arr), m.FadeIn(arr_l)),
        )

        # sigma ruler
        marks = m.VGroup()
        for k in range(-3, 4):
            if k == 0:
                continue
            p = ax.c2p(520 + 30 * k, 0)
            marks.add(m.Line(p + 0.12 * m.DOWN, p + 0.12 * m.UP, color=ORANGE, stroke_width=3))
        span = m.DoubleArrow(ax.c2p(473.2, 0.12), ax.c2p(520, 0.12), buff=0, color=ORANGE, stroke_width=3, max_tip_length_to_length_ratio=0.12)
        f = m.MathTex(r"z = \frac{|\,x - \mu\,|}{\sigma}", font_size=48).move_to([4.9, 1.6, 0])
        self.line(
            "How surprising is it? Measure its distance from the mean, [in sigmas.] That's [the z-score.]",
            m.AnimationGroup(m.LaggedStart(*[m.Create(mk) for mk in marks], lag_ratio=0.1), m.GrowFromCenter(span)),
            m.Write(f),
        )
        c1 = m.MathTex(r"z = \frac{|\,473.2 - 520\,|}{30} = \frac{46.8}{30} = 1.56", font_size=38).move_to([0, -2.1, 0])
        self.line(
            "473.2 minus 520 is minus 46.8. [Ignore the sign:] the firmware takes the absolute value, because surprise in either direction counts. "
            "[Divide by 30: z equals 1.56.]",
            m.Indicate(f, color=YELLOW),
            m.Write(c1),
        )
        self.line(
            "One and a half sigmas. [Unusual, but not alarming.] Readings like that happen about one time in eight.",
            m.Circumscribe(c1, color=BLUE),
        )
        self.clear_all(0.8)

        # one unitless ruler for everything
        zax = m.NumberLine(x_range=[0, 5, 1], length=10, color=DIM, include_numbers=True, font_size=26).move_to([0, -0.6, 0])
        zl = m.MathTex("z", font_size=40).next_to(zax, m.RIGHT, buff=0.25)
        curve = m.VMobject(stroke_color=TEAL, stroke_width=3).set_points_smoothly([zax.n2p(z) + 6.0 * phi(z) * m.UP for z in np.linspace(0, 5, 60)])
        self.play(m.Create(zax), m.FadeIn(zl), m.Create(curve), run_time=1.0)

        def marker(z, col, top, bottom):
            a = m.Arrow(zax.n2p(z) + 1.6 * m.UP, zax.n2p(z) + 0.05 * m.UP, buff=0, color=col, stroke_width=4)
            t = m.VGroup(label(top, 22, col), m.MathTex(bottom, font_size=28, color=col)).arrange(m.DOWN, buff=0.06).next_to(a, m.UP, buff=0.08)
            return m.VGroup(a, t)

        m_lvl = marker(1.56, BLUE, "water level", r"z = 1.56")
        self.add(m_lvl)
        rate = m.MathTex(r"\text{rate: }\ \frac{|-3.0 - 0.0|}{0.9} = 3.33", font_size=34, color=ORANGE).move_to([-2.6, 2.95, 0])
        m_rate = marker(3.33, ORANGE, "how fast it moves", r"z = 3.33")
        self.line(
            "But the node watches more than the level. It also watches [how fast the water is moving.] Normally, the distance changes by about zero, "
            "give or take 0.9 centimetres a minute. Right now, it's shrinking by [3 centimetres a minute.]",
            m.FadeIn(m_rate),
            m.Write(rate),
        )
        tail = m.VMobject(stroke_width=0, fill_color=ORANGE, fill_opacity=0.6).set_points_as_corners(
            [zax.n2p(3.33)] + [zax.n2p(z) + 6.0 * phi(z) * m.UP for z in np.linspace(3.33, 5, 20)] + [zax.n2p(5), zax.n2p(3.33)])
        self.line(
            "That's [3.3 sigmas:] something that happens less than one time in a thousand.",
            m.AnimationGroup(m.FadeIn(tail), m.Indicate(m_rate, color=ORANGE)),
        )
        rain = m.MathTex(r"\text{rain: }\ \frac{|\,0.62 - 0.08\,|}{0.12} = 4.5", font_size=34, color=C_ANALOG).move_to([2.9, 2.95, 0])
        m_rain = marker(4.5, C_ANALOG, "rain", r"z = 4.5")
        self.line(
            "And the rain sensor? Normal intensity is 0.08, give or take 0.12. Today it reads 0.62. That's [4.5 sigmas] away.",
            m.AnimationGroup(m.FadeIn(m_rain), m.Write(rain)),
        )
        units = label("centimetres · cm per minute · rain intensity  →  one unitless scale", 22, YELLOW).move_to([0, -1.75, 0])
        self.line(
            "Notice what happened. Centimetres, centimetres per minute, and rain intensity all became [the same kind of number.] "
            "Z-scores have no units, and that's what lets us compare them.",
            m.FadeIn(units, shift=0.2 * m.UP),
        )
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
