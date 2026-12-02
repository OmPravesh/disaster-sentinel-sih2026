"""Part 3 · Scene 2 — a radio wave at 433 MHz, its wavelength, the antenna, and decibels."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from common import *


class WavesDB(Narrated, m.Scene):
    def construct(self):
        self.setup_look()

        # a travelling wave
        ax = m.Axes(x_range=[0, 3, 0.5], y_range=[-1.2, 1.2, 1], x_length=10.5, y_length=2.6,
                    axis_config={"color": DIM, "stroke_width": 2, "include_tip": False, "include_ticks": False}).move_to([0.2, 1.2, 0])
        ph = m.ValueTracker(0.0)
        LAM = 1.0  # one wavelength per axis unit
        wave = m.always_redraw(lambda: ax.plot(lambda x: np.sin(2 * np.pi * (x / LAM) - ph.get_value()), x_range=[0, 3], color=C_LORA, stroke_width=4))
        ant = m.VGroup(m.Line(ax.c2p(0, -1.2), ax.c2p(0, 1.2), color=GOLD, stroke_width=5))
        self.add(ax, ant, wave)
        self.line(
            "A radio sends [a wave] of electric and magnetic fields, rippling outward at the speed of light.",
            ph.animate(run_time=3.0, rate_func=m.linear).increment_value(4 * np.pi),
        )
        fr = m.MathTex(r"f = 433\ \text{MHz} = 433\,000\,000 \ \text{wiggles per second}", font_size=36).move_to([0, 3.15, 0])
        self.line(
            "Our radio wiggles [433 million times a second.] That's its frequency: 433 megahertz.",
            m.AnimationGroup(m.Write(fr), ph.animate(run_time=3.0, rate_func=m.linear).increment_value(4 * np.pi)),
        )
        br = m.BraceBetweenPoints(ax.c2p(0.25, -1.25), ax.c2p(1.25, -1.25), direction=m.DOWN, color=YELLOW)
        lam = m.MathTex(r"\lambda = \frac{c}{f} = \frac{3\times 10^{8}\ \text{m/s}}{433\times 10^{6}\ \text{Hz}} \approx 0.69\ \text{m}", font_size=38, color=YELLOW).move_to([0, -1.25, 0])
        self.play(ph.animate(run_time=0.6).set_value(-np.pi / 2), run_time=0.6)
        self.line(
            "Light travels three hundred million metres a second, so one wiggle stretches over [about 69 centimetres.] That's the wavelength, lambda.",
            m.AnimationGroup(m.GrowFromCenter(br), m.Write(lam)),
        )
        coil = m.ParametricFunction(lambda t: np.array([-5.1 + 0.17 * np.cos(t), -2.5 + 0.035 * t, 0]), t_range=[0, 2 * np.pi * 7], color=GOLD, stroke_width=3)
        q = m.MathTex(r"\tfrac{\lambda}{4} \approx 17\ \text{cm}", font_size=36, color=GOLD).next_to(coil, m.RIGHT, buff=0.35)
        qtxt = label("the radio's spring antenna is tuned to this wave", 20, DIM).next_to(q, m.RIGHT, buff=0.3)
        self.play(lam.animate.scale(0.75).move_to([3.0, -0.65, 0]), m.FadeOut(br), run_time=0.7)
        self.line(
            "That's why the little spring on the radio module matters: it's an antenna [tuned for this wave,] about a quarter of a wavelength long.",
            m.AnimationGroup(m.Create(coil), m.Write(q), m.FadeIn(qtxt)),
        )
        self.clear_all(0.8)

        # decibels
        title = label("decibels: a ruler for huge ranges", 30, YELLOW).move_to([0, 3.2, 0])
        f_dbm = m.MathTex(r"P_{\text{dBm}} = 10\,\log_{10}\!\left(\frac{P}{1\ \text{mW}}\right)", font_size=44).move_to([0, 2.1, 0])
        self.line(
            "Radio power spans enormous ranges, so engineers measure it in [decibels:] ten times the logarithm of the power, compared with one milliwatt.",
            m.AnimationGroup(m.FadeIn(title), m.Write(f_dbm)),
        )
        nl = m.NumberLine(x_range=[-130, 30, 10], length=12.2, color=DIM, include_numbers=False).move_to([0, 0.15, 0])
        nums = m.VGroup(*[label(str(v), 18, DIM).next_to(nl.n2p(v), m.DOWN, buff=0.15) for v in range(-120, 31, 30)])
        unit = label("dBm", 20, DIM).next_to(nl, m.DOWN, buff=0.55).align_to(nl, m.RIGHT)
        self.play(m.Create(nl), m.FadeIn(nums), m.FadeIn(unit), run_time=0.9)

        def mark(v, top, bot, col, up=True):
            d = m.Dot(nl.n2p(v), color=col, radius=0.08)
            t = m.VGroup(m.MathTex(top, font_size=30, color=col), label(bot, 18, col)).arrange(m.DOWN, buff=0.05)
            t.next_to(d, m.UP if up else m.DOWN, buff=0.5 if up else 0.65)
            return m.VGroup(d, t)

        m0 = mark(0, r"0\ \text{dBm}", "1 mW", INK)
        m10 = mark(10, r"10", "10 mW", INK, up=False)
        m17 = mark(17, r"17\ \text{dBm}", "50 mW · our radio", C_LORA)
        m17[1].shift(0.95 * m.UP)
        m17.add(m.Line(m17[0].get_center(), m17[1].get_bottom(), color=C_LORA, stroke_width=1.5))
        rule = m.MathTex(r"+3\,\text{dB} \approx \times 2 \qquad +10\,\text{dB} = \times 10", font_size=36, color=YELLOW).move_to([0, -2.05, 0])
        self.line(
            "One milliwatt is [zero dBm.] Ten milliwatts is [ten.] Our radio's fifty milliwatts is [17 dBm.] "
            "[Every 3 dB doubles the power,] and every 10 multiplies it by ten.",
            m.FadeIn(m0, shift=0.2 * m.DOWN),
            m.FadeIn(m10, shift=0.2 * m.UP),
            m.FadeIn(m17, shift=0.2 * m.DOWN),
            m.Write(rule),
        )
        m82 = mark(-82, r"-82\ \text{dBm}", "6 picowatts", BLUE)
        self.line(
            "Negative numbers mean less than a milliwatt. In a moment, we'll find the signal arrives at about [minus 82 dBm:] "
            "six picowatts. About eight billion times weaker than what was sent.",
            m.FadeIn(m82, shift=0.2 * m.DOWN),
        )
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
