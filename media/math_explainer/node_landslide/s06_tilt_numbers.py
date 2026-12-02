"""Node SLD2 · Scene 6 — tilt in firmware: register setup, six bytes, ÷4096, averaging, the 0.3/0.7 smoother, the tilt score."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from nodes_common import *


class TiltNumbers(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        head = label("setting up the MPU-6050 over I²C", 26, C_I2C).move_to([0, 3.0, 0])
        rows = m.VGroup()
        for reg, val, what in [("0x6B", "0x01", "wake up · use the gyro's steady clock"), ("0x1C", "0x10", "range ±8 g"), ("0x1A", "0x03", "low-pass filter ≈ 44 Hz")]:
            rows.add(m.VGroup(mono(f"write {reg} ← {val}", 26, YELLOW), label(what, 22, INK)).arrange(m.RIGHT, buff=0.6))
        rows.arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.35).move_to([0, 1.2, 0])
        self.play(m.FadeIn(head), run_time=0.5)
        self.line(
            "At start-up, the firmware writes three registers, just like the I squared C writes we saw in part one. "
            "[The first wakes the chip up.] [The second sets the range to plus or minus eight g.]",
            m.FadeIn(rows[0], shift=0.15 * m.RIGHT),
            m.FadeIn(rows[1], shift=0.15 * m.RIGHT),
        )
        self.line(
            "[The third switches on a filter] that removes shaking faster than about forty-four times a second, like wind or rain on the box.",
            m.FadeIn(rows[2], shift=0.15 * m.RIGHT),
        )
        self.clear_all(0.7)

        hexes = ["03", "20", "02", "49", "0F", "85"]
        cells = m.VGroup()
        for i, hx in enumerate(hexes):
            col = [RED, RED, GREEN, GREEN, BLUE, BLUE][i]
            sq = m.Rectangle(width=0.9, height=0.75, stroke_color=col, stroke_width=2, fill_color=CHIP, fill_opacity=1)
            cells.add(m.VGroup(sq, mono(hx, 26, col).move_to(sq)))
        cells.arrange(m.RIGHT, buff=0.08).move_to([0, 2.3, 0])
        names = m.VGroup(*[label(n, 20, DIM).next_to(cells[i], m.UP, buff=0.12) for i, n in enumerate(["X high", "X low", "Y high", "Y low", "Z high", "Z low"])])
        start = label("read 6 bytes starting at register 0x3B", 22, C_I2C).next_to(names, m.UP, buff=0.25)
        self.line(
            "Then, every reading, it asks for [six bytes,] starting at register hex three B: a high byte and a low byte for [each of the three directions.]",
            m.AnimationGroup(m.FadeIn(start), m.LaggedStart(*[m.FadeIn(c, shift=0.1 * m.DOWN) for c in cells], lag_ratio=0.12)),
            m.FadeIn(names),
        )
        comb = m.MathTex(r"X = (\texttt{0x03} \ll 8)\ |\ \texttt{0x20} = 800", font_size=38, color=RED).move_to([0, 1.05, 0])
        rest = m.MathTex(r"Y = 585,\qquad Z = 3973", font_size=36).move_to([0, 0.3, 0])
        self.line(
            "Shift the high byte left by eight bits, and slot the low byte in below it. X is [eight hundred.] The same for the others: "
            "[Y is 585, and Z is 3973.]",
            m.Write(comb),
            m.Write(rest),
        )
        why = m.MathTex(r"\pm 8\,g \text{ over } 16 \text{ bits:}\quad \frac{32768}{8} = 4096 \ \text{counts per } g", font_size=34, color=YELLOW).move_to([0, -0.55, 0])
        gv = m.MathTex(r"\frac{800}{4096} = 0.195\,g,\quad \frac{585}{4096} = 0.143\,g,\quad \frac{3973}{4096} = 0.970\,g", font_size=34).move_to([0, -1.5, 0])
        self.line(
            "Sixteen bits, half for positive and half for negative, cover plus or minus eight g, so [one g is 4096 counts.] "
            "Divide, and we get [exactly the readings from our fourteen degree tilt.]",
            m.Write(why),
            m.Write(gv),
        )
        self.clear_all(0.7)

        # averaging + smoothing
        avg = m.VGroup(label("1 · average 5 quick readings, half a millisecond apart", 24, INK),
                       m.MathTex(r"\text{noise} \to \frac{\text{noise}}{\sqrt{5}} \approx 0.45 \times \text{noise}", font_size=34, color=YELLOW)).arrange(m.DOWN, buff=0.18).move_to([0, 2.6, 0])
        self.line(
            "Before computing the angle, the firmware [takes five quick readings and averages them.] As in part two, averaging five readings [divides the noise by the square root of five.]",
            m.FadeIn(avg[0]),
            m.Write(avg[1]),
        )
        ax = m.Axes(x_range=[0, 16, 2], y_range=[0, 16, 4], x_length=7.6, y_length=2.3,
                    axis_config={"color": DIM, "stroke_width": 2, "include_tip": False},
                    x_axis_config={"include_numbers": True, "font_size": 22}, y_axis_config={"include_numbers": True, "font_size": 22}).move_to([-1.6, -0.2, 0])
        xl = label("reading number", 20, DIM).next_to(ax.x_axis, m.DOWN, buff=0.4)
        yl = label("tilt (°)", 20, DIM).next_to(ax.y_axis.get_top(), m.UP, buff=0.12)
        rng = np.random.default_rng(4)
        raw = np.where(np.arange(17) < 3, 2.0, 14.0) + rng.normal(0, 0.9, 17)
        sm = np.zeros(17)
        sm[0] = raw[0]
        for i in range(1, 17):
            sm[i] = 0.3 * raw[i] + 0.7 * sm[i - 1]
        rawc = m.VGroup(*[m.Dot(ax.c2p(i, v), radius=0.05, color=RED) for i, v in enumerate(raw)])
        smc = m.VMobject(stroke_color=TEAL, stroke_width=4).set_points_as_corners([ax.c2p(i, v) for i, v in enumerate(sm)])
        ema = m.MathTex(r"\theta \leftarrow 0.3\,\theta_{\text{new}} + 0.7\,\theta", font_size=36, color=TEAL).move_to([4.5, 0.8, 0])
        frac = m.VGroup(m.MathTex(r"\text{after } n \text{ readings: } 1 - 0.7^{\,n}", font_size=30), m.MathTex(r"n = 2:\ 51\%\qquad n = 6:\ 88\%", font_size=30, color=YELLOW)).arrange(m.DOWN, buff=0.15).move_to([4.5, -0.5, 0])
        lbl = m.VGroup(label("2 · smooth across readings", 24, INK)).move_to([0, 1.45, 0])
        self.play(m.Create(ax), m.FadeIn(xl), m.FadeIn(yl), m.FadeIn(lbl), run_time=0.8)
        self.line(
            "Then it [smooths across readings.] Each new angle counts for thirty percent, and the old value keeps seventy. "
            "A real lean pulls the value up within a few readings, but [one bump of the box] barely moves it.",
            m.AnimationGroup(m.LaggedStart(*[m.FadeIn(d) for d in rawc], lag_ratio=0.05), m.Write(ema)),
            m.AnimationGroup(m.Create(smc, run_time=2.2), m.FadeIn(frac)),
        )
        self.clear_all(0.7)

        nl = m.NumberLine(x_range=[0, 20, 2], length=9.0, color=DIM, include_numbers=True, font_size=24).move_to([0, 1.6, 0])
        ul = label("degrees", 22, DIM).next_to(nl, m.RIGHT, buff=0.15)
        z = m.VGroup(m.Line(nl.n2p(0), nl.n2p(2), color=GREEN, stroke_width=10), m.Line(nl.n2p(2), nl.n2p(17), color=ORANGE, stroke_width=10),
                     m.Line(nl.n2p(17), nl.n2p(20), color=RED, stroke_width=10)).shift(0.22 * m.UP)
        zl = m.VGroup(label("score 0", 18, GREEN).next_to(z[0], m.UP, buff=0.12), label("rises linearly", 20, ORANGE).next_to(z[1], m.UP, buff=0.12),
                      label("score 1", 18, RED).next_to(z[2], m.UP, buff=0.12))
        form = m.MathTex(r"L_1 = \operatorname{clip}\!\left(\frac{\theta - 2}{15},\ 0,\ 1\right)", font_size=40, tex_to_color_map={r"\theta": YELLOW}).move_to([0, -0.1, 0])
        ex = m.MathTex(r"\theta = 14.0^\circ:\ \ \frac{14.0 - 2}{15} = 0.80", font_size=38, color=YELLOW).move_to([0, -1.2, 0])
        self.play(m.Create(nl), m.FadeIn(ul), run_time=0.7)
        self.line(
            "Finally, the tilt score. The first [two degrees] are ignored: a pole in the ground is never perfectly straight. "
            "From there it climbs steadily, reaching one at [seventeen degrees.] Our fourteen degree lean scores [0.80.]",
            m.AnimationGroup(m.Create(z[0]), m.FadeIn(zl[0]), m.Write(form)),
            m.AnimationGroup(m.Create(z[1]), m.Create(z[2]), m.FadeIn(zl[1]), m.FadeIn(zl[2])),
            m.Write(ex),
        )
        lost = label("5 failed reads in a row → marked offline · reports 0, never a guess", 22, DIM).move_to([0, -2.1, 0])
        self.line(
            "And if the chip stops answering five times in a row, the node marks it offline and reports zero. [It never makes up a number.]",
            m.FadeIn(lost),
        )
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
