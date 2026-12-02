"""Node POL4 · Scene 4 — seeing dust: light scattering in the GP2Y1010, the 0.32 ms pulse, sampling at 0.28 ms, volts to µg/m³, the dust score."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from nodes_common import *


class Dust(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        H = np.array([-2.2, 0.4, 0])
        LEDP, SENP = np.array([-5.1, 1.9, 0]), np.array([0.7, 1.9, 0])
        box = m.Rectangle(width=7.0, height=3.8, stroke_color=DIM, stroke_width=3, fill_color="#16191f", fill_opacity=1).move_to(H)
        hole = m.Circle(0.9, color=DIM, stroke_width=2, fill_color=BG, fill_opacity=1).move_to(H)
        dvec = (H - LEDP) / np.linalg.norm(H - LEDP)
        led = m.VGroup(m.Triangle(color=RED, fill_color=RED, fill_opacity=1).scale(0.22).rotate(-np.pi / 2 + np.arctan2(dvec[1], dvec[0])).move_to(LEDP), label("IR LED", 20, RED).move_to(LEDP + [0, 0.95, 0]))
        pd = m.VGroup(m.Square(0.4, color=TEAL, fill_color=TEAL, fill_opacity=0.8).move_to(SENP), label("light sensor", 20, TEAL).move_to(SENP + [0, 0.95, 0]))
        t_end = (1.2 - LEDP[0]) / dvec[0]
        beam = m.Line(LEDP + 0.3 * dvec, LEDP + t_end * dvec, color=RED, stroke_width=12, stroke_opacity=0.35)
        self.play(m.FadeIn(box), m.FadeIn(hole), run_time=0.7)
        self.line(
            "The dust sensor is a dark box with [a hole through the middle,] so air can drift through it. On one side, [an infrared LED.] "
            "On the other, [a light sensor,] angled so that it can't see the LED directly.",
            m.Indicate(hole, color=YELLOW),
            m.FadeIn(led),
            m.FadeIn(pd),
        )
        self.line(
            "In clean air, the LED's beam [crosses the hole and hits the far wall.] The light sensor sees almost nothing.",
            m.Create(beam),
        )
        rng = np.random.default_rng(5)
        perp = np.array([-dvec[1], dvec[0], 0])
        on_beam = [H + rng.uniform(-0.75, 0.75) * dvec + rng.normal(0, 0.05) * perp for _ in range(9)]
        off_beam = [H + rng.uniform(-0.6, 0.6) * dvec + rng.choice([-1, 1]) * rng.uniform(0.25, 0.6) * perp for _ in range(7)]
        parts = m.VGroup(*[m.Dot(p_, radius=0.045 + 0.03 * rng.random(), color="#d9c9a3") for p_ in on_beam + off_beam])
        rays = m.VGroup(*[m.Line(p_, SENP + 0.2 * (p_ - SENP) / np.linalg.norm(p_ - SENP), color=RED, stroke_width=2, stroke_opacity=0.6) for p_ in on_beam])
        self.line(
            "But when dust floats through, each grain [scatters a little of the light sideways,] and some of it reaches the sensor. "
            "[More dust, more scattered light, more voltage.] This time it's not upside down.",
            m.AnimationGroup(m.LaggedStart(*[m.FadeIn(p_) for p_ in parts], lag_ratio=0.05), m.LaggedStart(*[m.Create(r) for r in rays], lag_ratio=0.1, run_time=2.0)),
            m.Indicate(pd, color=YELLOW, scale_factor=1.3),
        )
        size = m.VGroup(m.Circle(1.4, color=DIM, stroke_width=2).move_to([4.3, 0.9, 0]), m.Dot([4.3, 0.9, 0], radius=0.05, color=YELLOW),
                        label("a hair ≈ 70 µm", 18, DIM).move_to([4.3, -0.75, 0]), label("PM2.5 ≤ 2.5 µm", 18, YELLOW).move_to([4.3, -1.1, 0]))
        caveat = label("this sensor measures dust in general · the firmware treats its reading as PM2.5", 19, DIM).move_to([0, -1.95, 0])
        self.line(
            "The firmware reports this as [P M two point five:] particles smaller than two and a half micrometres, about [thirty times thinner than a human hair.]",
            m.FadeIn(size[0]),
            m.FadeIn(size[1:]),
        )
        self.line(
            "Strictly, this simple sensor [can't sort dust by size,] so treat that label as an approximation.",
            m.FadeIn(caveat),
        )
        self.clear_all(0.7)

        # timing: pulse the LED for 0.32 ms, sample at 0.28 ms
        ax = m.Axes(x_range=[0, 0.5, 0.1], y_range=[0, 1, 1], x_length=8.0, y_length=1.6, axis_config={"color": DIM, "stroke_width": 2, "include_tip": False, "include_ticks": False}).move_to([0.4, 1.9, 0])
        ax2 = m.Axes(x_range=[0, 0.5, 0.1], y_range=[0, 1, 1], x_length=8.0, y_length=1.6, axis_config={"color": DIM, "stroke_width": 2, "include_tip": False, "include_ticks": False}).move_to([0.4, -0.3, 0])
        ledw = m.VMobject(stroke_color=C_DIGITAL, stroke_width=4).set_points_as_corners([ax.c2p(0, 0.9), ax.c2p(0.05, 0.9), ax.c2p(0.05, 0.1), ax.c2p(0.37, 0.1), ax.c2p(0.37, 0.9), ax.c2p(0.5, 0.9)])
        def vfun(t):
            if t < 0.05:
                return 0.1
            if t < 0.37:
                return 0.1 + 0.8 * (1 - np.exp(-(t - 0.05) / 0.07))
            return 0.1 + 0.8 * (1 - np.exp(-0.32 / 0.07)) * np.exp(-(t - 0.37) / 0.03)

        vo = ax2.plot(vfun, x_range=[0, 0.5, 0.002], color=C_ANALOG, stroke_width=4)
        lab = m.VGroup(label("LED pin", 20, C_DIGITAL).next_to(ax.c2p(0, 0.5), m.LEFT, buff=0.3), label("sensor Vo", 20, C_ANALOG).next_to(ax2.c2p(0, 0.5), m.LEFT, buff=0.3))
        on = label("LOW = LED on", 18, C_DIGITAL).move_to(ax.c2p(0.21, 0.35))
        span = m.VGroup(m.DoubleArrow(ax.c2p(0.05, 1.15), ax.c2p(0.37, 1.15), buff=0, color=DIM, stroke_width=2, tip_length=0.12), label("0.32 ms", 18, DIM).move_to(ax.c2p(0.21, 1.42)))
        samp = m.VGroup(m.DashedLine(ax.c2p(0.33, 1.0), ax2.c2p(0.33, 0.0), color=YELLOW, stroke_width=2), m.Dot(ax2.c2p(0.33, vfun(0.33)), color=YELLOW, radius=0.08),
                        label("read the ADC 0.28 ms after switching on", 18, YELLOW).move_to(ax2.c2p(0.25, -0.35)))
        self.play(m.Create(ax), m.Create(ax2), m.FadeIn(lab), run_time=0.8)
        self.line(
            "Timing matters. The firmware [pulls the LED pin low,] which switches the LED on, for just a third of a millisecond. "
            "The sensor's output [takes a moment to rise,] so the firmware waits [0.28 milliseconds,] reads the A D C near the peak, then switches the LED off.",
            m.AnimationGroup(m.Create(ledw), m.FadeIn(on), m.FadeIn(span)),
            m.Create(vo, run_time=2.0),
            m.FadeIn(samp),
        )
        self.clear_all(0.7)

        form = m.MathTex(r"\text{dust} = (V - 0.9) \times 0.2 \times 1000\ \ \mu\text{g/m}^3", font_size=40).move_to([0, 2.5, 0])
        why = m.VGroup(label("0.9 V = clean-air output", 20, DIM), label("0.2 mg/m³ per extra volt (0.5 V per 0.1 mg/m³)", 20, DIM)).arrange(m.DOWN, buff=0.1).move_to([0, 1.45, 0])
        ex = m.MathTex(r"N = 2017:\ V = \tfrac{2017}{4095}\times 3.3 = 1.625\ \text{V}\ \Rightarrow\ (0.725)(200) = 145\ \mu\text{g/m}^3", font_size=32, color=YELLOW).move_to([0, 0.45, 0])
        self.line(
            "Turning volts into dust is a straight line. [Clean air gives about 0.9 volts,] and [each extra volt means 0.2 milligrams of dust per cubic metre.] "
            "Our reading of 2017 is [1.625 volts: 145 micrograms per cubic metre.]",
            m.Write(form),
            m.FadeIn(why),
            m.Write(ex),
        )
        l2 = m.MathTex(r"L_2 = \operatorname{clip}\!\left(\frac{\text{dust} - 25}{150},\ 0,\ 1\right) = \frac{145 - 25}{150} = 0.80", font_size=36, color=C_ANALOG).move_to([0, -0.75, 0])
        self.line(
            "The dust score ignores anything up to [twenty-five,] and reaches one at [a hundred and seventy-five.] So 145 scores [0.80.]",
            m.Write(l2),
            m.Indicate(l2, color=YELLOW, scale_factor=1.04),
            m.Wait(0.1),
        )
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
