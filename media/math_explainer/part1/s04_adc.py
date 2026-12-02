"""Part 1 · Scene 4 — the ADC: quantisation, 12 bits, averaging, and mapping to rain intensity."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from common import *

DRY, SOAKED = 3900, 600  # firmware: rain_sensor.cpp


def staircase(ax, bits: int, color=YELLOW, sw=3.5):
    levels = 2**bits
    pts = []
    for k in range(levels):
        v0 = max(0.0, (k - 0.5) / (levels - 1) * 3.3)
        v1 = min(3.3, (k + 0.5) / (levels - 1) * 3.3)
        y = k / (levels - 1)
        pts += [ax.c2p(v0, y), ax.c2p(v1, y)]
    return m.VMobject(stroke_color=color, stroke_width=sw).set_points_as_corners(pts)


class ADC(Narrated, m.Scene):
    def construct(self):
        self.setup_look()

        # ── the converter ───────────────────────────────────────────────────
        vin = m.VGroup(m.MathTex(r"1.49\,\text{V}", font_size=40, color=YELLOW), label("analog voltage", 20, DIM)).arrange(m.DOWN, buff=0.1)
        adc = chip2d("ADC", 2.4, 1.5, color=INK, sub="analog → digital", pins=5)
        out = m.VGroup(mono("1850", 40, YELLOW), label("a number", 20, DIM)).arrange(m.DOWN, buff=0.1)
        row = m.VGroup(vin, adc, out).arrange(m.RIGHT, buff=1.4).move_to(0.5 * m.UP)
        a1 = m.Arrow(vin.get_right(), adc.get_left(), buff=0.15, color=C_ANALOG)
        a2 = m.Arrow(adc.get_right(), out.get_left(), buff=0.15, color=YELLOW)
        inside = label("inside the ESP32", 22, DIM).next_to(adc, m.UP, buff=0.35)
        self.line(
            "Now the chip has to turn this voltage into a number. Inside the E S P thirty two is "
            "[an analog to digital converter,] an A D C.",
            m.LaggedStart(m.FadeIn(vin, shift=0.3 * m.RIGHT), m.GrowArrow(a1), m.FadeIn(adc), m.FadeIn(inside), m.GrowArrow(a2), m.FadeIn(out, shift=0.3 * m.RIGHT), lag_ratio=0.3, run_time=2.6),
        )
        self.wait(0.3)
        self.clear_all(0.7)

        # ── the ruler ───────────────────────────────────────────────────────
        ax = m.Axes(x_range=[0, 3.3, 1.1], y_range=[0, 1.0, 0.25], x_length=7.0, y_length=4.6,
                    axis_config={"color": DIM, "stroke_width": 2, "include_ticks": False, "include_tip": False}).shift(1.9 * m.LEFT + 0.35 * m.UP)
        xl = label("input voltage", 20, DIM).next_to(ax.x_axis, m.DOWN, buff=0.15)
        x0 = m.MathTex("0", font_size=28, color=DIM).next_to(ax.c2p(0, 0), m.DOWN, buff=0.15)
        x1 = m.MathTex(r"3.3\,\text{V}", font_size=28, color=DIM).next_to(ax.c2p(3.3, 0), m.DOWN, buff=0.15)
        yl = label("number", 20, DIM).next_to(ax.y_axis.get_top(), m.UP, buff=0.2)
        ideal = m.DashedLine(ax.c2p(0, 0), ax.c2p(3.3, 1.0), color=FAINT, stroke_width=2)
        st3 = staircase(ax, 3)
        codes3 = m.VGroup(*[m.MathTex(str(k), font_size=24, color=YELLOW).next_to(ax.c2p(0, k / 7), m.LEFT, buff=0.15) for k in range(8)])

        self.play(m.Create(ax), m.FadeIn(xl), m.FadeIn(x0), m.FadeIn(x1), m.FadeIn(yl), m.Create(ideal), run_time=1.2)
        vt = m.ValueTracker(0.4)
        probe = m.always_redraw(lambda: m.VGroup(
            m.DashedLine(ax.c2p(vt.get_value(), 0), ax.c2p(vt.get_value(), round(vt.get_value() / 3.3 * 7) / 7), color=C_ANALOG, stroke_width=2),
            m.Dot(ax.c2p(vt.get_value(), round(vt.get_value() / 3.3 * 7) / 7), color=C_ANALOG, radius=0.08)))
        self.line(
            "Think of it as [a ruler] with a fixed number of marks. The voltage is measured against the ruler, "
            "and [rounded to the nearest mark.]",
            m.AnimationGroup(m.Create(st3, run_time=1.6), m.LaggedStart(*[m.FadeIn(c) for c in codes3], lag_ratio=0.1)),
            m.Succession(m.FadeIn(probe, run_time=0.3), vt.animate(run_time=3.0, rate_func=m.linear).set_value(3.1)),
        )

        right = 3.95
        b3 = bit_cells("000").move_to([right, 2.4, 0])
        f3 = m.MathTex(r"2^3 = 8", font_size=40).next_to(b3, m.DOWN, buff=0.3)
        self.line(
            "With just [three bits,] the ruler would have two to the power three, which is [eight marks.] Far too coarse.",
            m.FadeIn(b3, shift=0.2 * m.DOWN),
            m.Write(f3),
        )
        # count through the 8 patterns
        pats = [format(k, "03b") for k in range(8)]
        cnt = [m.Transform(b3, bit_cells(p).move_to(b3)) for p in pats[1:]]
        self.play(m.Succession(*[m.AnimationGroup(c, run_time=0.25) for c in cnt]), vt.animate(run_time=1.75).set_value(0.2))
        self.play(m.FadeOut(probe), run_time=0.3)

        st12 = staircase(ax, 12, sw=3)
        b12 = bit_cells("000000000000", size=0.31).move_to([right, 2.4, 0])
        f12 = m.MathTex(r"2^{12} = 4096", font_size=40).next_to(b12, m.DOWN, buff=0.3)
        codes12 = m.VGroup(m.MathTex("0", font_size=24, color=YELLOW).next_to(ax.c2p(0, 0), m.LEFT, buff=0.15),
                           m.MathTex("4095", font_size=24, color=YELLOW).next_to(ax.c2p(0, 1), m.LEFT, buff=0.15))
        self.line(
            "The E S P thirty two uses [twelve bits.] Two to the power twelve is [4,096 marks,] numbered from zero to 4,095.",
            m.AnimationGroup(m.Transform(b3, b12), m.Transform(st3, st12), m.FadeOut(codes3), m.FadeIn(codes12), m.FadeOut(f3)),
            m.Write(f12),
        )
        step = m.MathTex(r"\Delta V = \frac{3.3\,\text{V}}{4095} \approx 0.8\,\text{mV}", font_size=38).next_to(f12, m.DOWN, buff=0.45)
        self.line(
            "So each step is 3.3 volts divided by 4,095, [which is about 0.8 millivolts.] Smaller than the width of a hair, in voltage terms.",
            m.Write(step),
        )
        rule = m.MathTex(r"N = \operatorname{round}\!\left(\frac{V}{3.3\,\text{V}} \times 4095\right)", font_size=36, tex_to_color_map={"N": YELLOW})
        rule.next_to(step, m.DOWN, buff=0.45)
        box = m.SurroundingRectangle(rule, color=YELLOW, buff=0.15, corner_radius=0.08)
        self.line(
            "The rule is simple: [the number equals the voltage, divided by 3.3, times 4,095, then rounded.]",
            m.AnimationGroup(m.Write(rule), m.Create(box)),
        )

        # example 1.65 V
        vt.set_value(1.65)
        mark = m.VGroup(m.DashedLine(ax.c2p(1.65, 0), ax.c2p(1.65, 0.5), color=C_ANALOG, stroke_width=2.5),
                        m.DashedLine(ax.c2p(1.65, 0.5), ax.c2p(0, 0.5), color=YELLOW, stroke_width=2.5),
                        m.Dot(ax.c2p(1.65, 0.5), color=YELLOW, radius=0.08))
        m165 = m.MathTex(r"1.65\,\text{V}", font_size=28, color=C_ANALOG).next_to(ax.c2p(1.65, 0), m.UP, buff=0.12).shift(0.55 * m.RIGHT)
        m2048 = m.MathTex("2048", font_size=28, color=YELLOW).next_to(ax.c2p(0, 0.5), m.LEFT, buff=0.15)
        calc = m.MathTex(r"\frac{1.65}{3.3}\times 4095 = 2047.5 \;\rightarrow\; 2048", font_size=32).move_to([right, -0.8, 0])
        target = bit_cells("100000000000", size=0.31).move_to(b12)
        self.play(m.FadeOut(step), m.FadeOut(m.VGroup(rule, box)), run_time=0.5)
        rule2 = m.VGroup(rule, box).copy().move_to([right, 0.6, 0])
        self.play(m.FadeIn(rule2), run_time=0.4)
        self.line(
            "For example, [1.65 volts,] exactly halfway, gives [2,048.] In binary, that's [a one, followed by eleven zeros.]",
            m.AnimationGroup(m.Create(mark[0]), m.FadeIn(m165)),
            m.AnimationGroup(m.Create(mark[1]), m.GrowFromCenter(mark[2]), m.FadeIn(m2048), m.Write(calc)),
            m.Transform(b3, target),
        )
        self.wait(0.3)
        self.clear_all(0.8)

        # ── noise and averaging ─────────────────────────────────────────────
        rng = np.random.default_rng(11)
        TRUE, SIG = 1850.0, 40.0
        samples = np.round(TRUE + SIG * rng.standard_normal(12)).astype(int)
        samples = samples - int(round(samples.mean() - TRUE))  # keep the example's mean on 1850
        ax2 = m.Axes(x_range=[0, 13, 1], y_range=[1700, 2000, 50], x_length=7.2, y_length=4.4,
                     axis_config={"color": DIM, "stroke_width": 2}, y_axis_config={"include_numbers": True, "font_size": 20},
                     x_axis_config={"include_ticks": False}).shift(2.0 * m.LEFT + 0.35 * m.UP)
        xlab = label("reading number", 20, DIM).next_to(ax2.x_axis, m.DOWN, buff=0.2)
        dots = m.VGroup(*[m.Dot(ax2.c2p(i + 1, s), radius=0.07, color=C_ANALOG) for i, s in enumerate(samples)])
        vals = m.VGroup(*[mono(str(s), 18, C_ANALOG).next_to(d, m.UP if s >= TRUE else m.DOWN, buff=0.08) for d, s in zip(dots, samples)])
        self.play(m.Create(ax2), m.FadeIn(xlab), run_time=1.0)
        self.line(
            "But real signals are noisy. Each reading [jumps around a little,] even when the rain is steady.",
            m.LaggedStart(*[m.AnimationGroup(m.GrowFromCenter(d), m.FadeIn(v)) for d, v in zip(dots[:5], vals[:5])], lag_ratio=0.35, run_time=2.2),
        )
        mean_line = m.Line(ax2.c2p(0.5, TRUE), ax2.c2p(12.5, TRUE), color=YELLOW, stroke_width=3.5)
        mean_lbl = m.MathTex(r"\bar{x} = 1850", font_size=30, color=YELLOW).next_to(ax2.c2p(4.6, TRUE), m.UP, buff=0.08)
        avg = m.MathTex(r"\bar{x} = \frac{1}{12}\sum_{i=1}^{12} x_i", font_size=42, tex_to_color_map={r"\bar{x}": YELLOW, "x_i": C_ANALOG}).move_to([4.4, 2.2, 0])
        every = label("one reading every 4 ms", 20, DIM).next_to(avg, m.DOWN, buff=0.3)
        self.line(
            "So the firmware takes [twelve readings,] four milliseconds apart, and [averages them.]",
            m.LaggedStart(*[m.AnimationGroup(m.GrowFromCenter(d), m.FadeIn(v)) for d, v in zip(dots[5:], vals[5:])], lag_ratio=0.3, run_time=2.0),
            m.AnimationGroup(m.Write(avg), m.FadeIn(every), m.Create(mean_line), m.FadeIn(mean_lbl)),
        )

        # bell curves
        ax3 = m.Axes(x_range=[1730, 1970, 40], y_range=[0, 0.04, 0.01], x_length=4.5, y_length=2.4,
                     axis_config={"color": DIM, "stroke_width": 2, "include_ticks": False}).move_to([4.15, -1.3, 0])
        pdf = lambda s: (lambda x: np.exp(-((x - TRUE) ** 2) / (2 * s * s)) / (s * np.sqrt(2 * np.pi)))
        wide = ax3.plot(pdf(SIG), x_range=[1730, 1970], color=C_ANALOG, stroke_width=3)
        narrow = ax3.plot(pdf(SIG / np.sqrt(12)), x_range=[1800, 1900], color=YELLOW, stroke_width=3.5)
        lw = label("one reading", 18, C_ANALOG).next_to(ax3.c2p(1925, 0.008), m.UP, buff=0.05)
        ln = label("average of 12", 18, YELLOW).next_to(ax3.c2p(1880, 0.03), m.RIGHT, buff=0.1)
        law = m.MathTex(r"\sigma_{\bar{x}} = \frac{\sigma}{\sqrt{n}} = \frac{\sigma}{\sqrt{12}} \approx \frac{\sigma}{3.46}", font_size=36).next_to(ax3, m.UP, buff=0.25)
        self.play(m.FadeOut(every), avg.animate.scale(0.8).move_to([4.4, 2.85, 0]), run_time=0.6)
        self.line(
            "Why does that help? Random errors point both ways, so they partly [cancel out.]",
            m.AnimationGroup(m.Create(ax3), m.Create(wide), m.FadeIn(lw)),
        )
        self.line(
            "Averaging n readings shrinks the noise by [the square root of n.] With twelve, the noise becomes "
            "[about three and a half times smaller.]",
            m.Write(law),
            m.AnimationGroup(m.Create(narrow), m.FadeIn(ln)),
        )
        self.wait(0.3)
        self.clear_all(0.8)

        # ── from a number to a meaning ──────────────────────────────────────
        nl = m.NumberLine(x_range=[0, 4095, 500], length=9.2, color=DIM, include_numbers=False).shift(1.6 * m.UP + 1.2 * m.RIGHT)
        nl_lbl = label("ADC reading", 22, DIM).next_to(nl, m.LEFT, buff=0.3)
        x_of = lambda raw: nl.n2p(raw)[0]
        il = m.NumberLine(x_range=[0, 1, 0.25], length=x_of(DRY) - x_of(SOAKED), color=DIM).shift(0.6 * m.DOWN)
        il.rotate(np.pi, about_point=il.get_center())  # 1 on the left, 0 on the right
        il.set_x((x_of(DRY) + x_of(SOAKED)) / 2)
        il_lbl = label("rain intensity", 22, DIM).next_to(il, m.LEFT, buff=0.3).align_to(nl_lbl, m.RIGHT)
        t_s = m.VGroup(mono("600", 22, BLUE), label("soaked", 18, BLUE)).arrange(m.DOWN, buff=0.05).next_to(nl.n2p(SOAKED), m.UP, buff=0.15)
        t_d = m.VGroup(mono("3900", 22, INK), label("dry", 18, INK)).arrange(m.DOWN, buff=0.05).next_to(nl.n2p(DRY), m.UP, buff=0.15)
        e0 = m.MathTex("0", font_size=30).next_to(il.n2p(0), m.DOWN, buff=0.15)
        e1 = m.MathTex("1", font_size=30).next_to(il.n2p(1), m.DOWN, buff=0.15)
        links = m.VGroup(m.DashedLine(nl.n2p(SOAKED), il.n2p(1), color=BLUE, stroke_width=2), m.DashedLine(nl.n2p(DRY), il.n2p(0), color=INK, stroke_width=2))
        ends = m.VGroup(mono("0", 18, DIM).next_to(nl.n2p(0), m.DOWN, buff=0.3), mono("4095", 18, DIM).next_to(nl.n2p(4095), m.DOWN, buff=0.3))
        self.play(m.Create(nl), m.FadeIn(nl_lbl), m.FadeIn(ends), run_time=1.0)
        self.line(
            "Last step: [meaning.] A [dry plate] reads about 3,900. A [soaked plate,] about 600. "
            "The firmware maps this range onto a rain intensity, [from zero to one.]",
            m.Indicate(nl_lbl, color=YELLOW),
            m.FadeIn(t_d, shift=0.2 * m.DOWN),
            m.FadeIn(t_s, shift=0.2 * m.DOWN),
            m.AnimationGroup(m.Create(il), m.FadeIn(il_lbl), m.FadeIn(e0), m.FadeIn(e1), m.Create(links)),
        )
        form = m.MathTex(r"\text{intensity} = \operatorname{clip}\!\left(\frac{3900 - N}{3900 - 600},\; 0,\; 1\right)", font_size=40,
                         tex_to_color_map={"N": YELLOW}).move_to(2.15 * m.DOWN)
        self.line(
            "Intensity equals 3,900 minus the reading, divided by 3,300, [then clipped] to stay between zero and one.",
            m.Write(form, run_time=2.2),
        )
        raw = m.ValueTracker(3300)
        ptr = m.always_redraw(lambda: m.Triangle(fill_color=YELLOW, fill_opacity=1, stroke_width=0).scale(0.12).rotate(np.pi).next_to(nl.n2p(raw.get_value()), m.UP, buff=0.02))
        inten = lambda: float(np.clip((DRY - raw.get_value()) / (DRY - SOAKED), 0, 1))
        conn = m.always_redraw(lambda: m.Line(nl.n2p(raw.get_value()), il.n2p(inten()), color=YELLOW, stroke_width=3))
        rd = m.always_redraw(lambda: m.VGroup(m.MathTex("N =", font_size=30, color=YELLOW), m.Integer(int(round(raw.get_value())), font_size=30, color=YELLOW))
                             .arrange(m.RIGHT, buff=0.1).next_to(nl.n2p(raw.get_value()), m.UP, buff=0.4))
        it = m.always_redraw(lambda: m.DecimalNumber(inten(), num_decimal_places=2, font_size=34, color=YELLOW).next_to(il.n2p(inten()), m.DOWN, buff=0.3))
        self.add(conn, ptr, rd, it)
        self.line(
            "A reading of [1,850] gives 2,050 over 3,300, which is [0.62.] Sixty-two percent rain intensity.",
            raw.animate(run_time=2.5).set_value(1850),
            m.Circumscribe(it, color=YELLOW),
        )
        dnote = label("+ a digital wet/dry pin: if it says wet, intensity ≥ 0.35", 22, DIM).to_edge(m.UP, buff=0.35)
        self.line(
            "The module also has [a digital pin,] a simple wet or dry switch. If it says wet, the firmware makes sure the intensity is at least 0.35. A second opinion.",
            m.FadeIn(dnote, shift=0.2 * m.UP),
        )
        self.clear_all(0.8)

        chain = ["water", "resistance", "voltage", "number", "meaning"]
        cols = [BLUE, BLUE, C_ANALOG, YELLOW, YELLOW]
        items = m.VGroup(*[label(c, 34, col) for c, col in zip(chain, cols)]).arrange(m.RIGHT, buff=0.9)
        arrs = m.VGroup(*[m.Arrow(items[i].get_right(), items[i + 1].get_left(), buff=0.12, color=DIM, stroke_width=3) for i in range(4)])
        sub = m.VGroup(label("rain", 20, DIM), label("R_rain ↓", 20, DIM), label("1.49 V", 20, DIM), label("1850", 20, DIM), label("0.62", 20, DIM))
        for s_, it_ in zip(sub, items):
            s_.next_to(it_, m.DOWN, buff=0.2)
        self.line(
            "[Water, to resistance, to voltage, to a number, to a meaning.] That's the whole analog path.",
            m.LaggedStart(*[m.AnimationGroup(m.FadeIn(i, shift=0.2 * m.UP), m.FadeIn(s_)) for i, s_ in zip(items, sub)], *[m.GrowArrow(a) for a in arrs], lag_ratio=0.25, run_time=3.0),
        )
        self.wait(0.6)
        self.clear_all(0.8)
        self.wait(0.3)
