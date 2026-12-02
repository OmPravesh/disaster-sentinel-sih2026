"""Part 1 · Scene 3 — analog vs digital, then the rain sensor as a voltage divider."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from common import *

R_FIXED = 10.0  # kΩ, the module's fixed resistor
R_DRY, R_WET = 200.0, 1.7  # kΩ, gives ≈3.14 V (ADC≈3900) and ≈0.48 V (ADC≈600)


def r_rain(wet: float) -> float:
    return float(np.exp(np.interp(wet, [0, 1], [np.log(R_DRY), np.log(R_WET)])))


def v_out(r: float) -> float:
    return 3.3 * r / (R_FIXED + r)


class AnalogRain(Narrated, m.Scene):
    def construct(self):
        self.setup_look()

        # ── analog vs digital ───────────────────────────────────────────────
        ax_a = m.Axes(x_range=[0, 10, 1], y_range=[0, 3.3, 1.1], x_length=9, y_length=2.4,
                      axis_config={"color": DIM, "stroke_width": 2, "include_ticks": False}).shift(1.55 * m.UP + 0.5 * m.RIGHT)
        ax_d = m.Axes(x_range=[0, 10, 1], y_range=[0, 3.3, 1.1], x_length=9, y_length=2.0,
                      axis_config={"color": DIM, "stroke_width": 2, "include_ticks": False}).shift(1.65 * m.DOWN + 0.5 * m.RIGHT)
        f = lambda t: 1.65 + 0.9 * np.sin(0.9 * t) + 0.35 * np.sin(2.3 * t + 1) + 0.15 * np.sin(5.1 * t)
        curve = ax_a.plot(f, x_range=[0, 10], color=C_ANALOG, stroke_width=4)
        va = label("volts", 20, DIM).next_to(ax_a.y_axis.get_top(), m.LEFT, buff=0.2)
        ta = label("time", 20, DIM).next_to(ax_a.x_axis, m.RIGHT, buff=0.1)
        tag_a = label("ANALOG", 30, C_ANALOG, weight=m.BOLD).next_to(ax_a, m.LEFT, buff=0.35)
        tag_d = label("DIGITAL", 30, C_DIGITAL, weight=m.BOLD).next_to(ax_d, m.LEFT, buff=0.35)
        bits = [0, 1, 1, 0, 1, 0, 0, 1, 1, 1, 0, 1, 0, 1, 1, 0, 0, 1, 0, 1]
        sq = step_wave(bits, ax_d.c2p(0, 0)[0], (ax_d.c2p(10, 0)[0] - ax_d.c2p(0, 0)[0]) / len(bits),
                       ax_d.c2p(0, 0.15)[1], ax_d.c2p(0, 3.15)[1] - ax_d.c2p(0, 0.15)[1], C_DIGITAL)
        lv0 = label("0", 22, DIM).next_to(ax_d.c2p(0, 0.15), m.LEFT, buff=0.3)
        lv1 = label("1", 22, DIM).next_to(ax_d.c2p(0, 3.15), m.LEFT, buff=0.3)

        t_dot = m.ValueTracker(0.5)
        dot = m.always_redraw(lambda: m.Dot(ax_a.c2p(t_dot.get_value(), f(t_dot.get_value())), color=YELLOW, radius=0.07))
        read = m.always_redraw(lambda: m.VGroup(m.MathTex(r"V =", font_size=30, color=YELLOW),
                               m.DecimalNumber(f(t_dot.get_value()), num_decimal_places=3, unit=r"\text{V}", unit_buff_per_font_unit=0.004, font_size=30, color=YELLOW))
                               .arrange(m.RIGHT, buff=0.12).next_to(ax_a, m.UP, buff=0.05).align_to(ax_a, m.RIGHT))

        self.play(m.Create(ax_a), m.FadeIn(va), m.FadeIn(ta), run_time=1.0)
        self.line(
            "A computer only understands numbers. But the world is not made of numbers. "
            "Rain, heat, pressure, the height of a river, all change [smoothly.]",
            m.Create(curve, run_time=2.5, rate_func=m.linear),
        )
        self.line(
            "A sensor turns them into [a voltage,] a kind of electrical pressure, measured in volts.",
            m.Indicate(va, color=YELLOW, scale_factor=1.4),
        )
        self.add(dot, read)
        self.line(
            "A voltage that can take [any value] is called an [analog signal.]",
            t_dot.animate(run_time=3.5, rate_func=m.smooth).set_value(9.3),
            m.Write(tag_a),
        )
        self.line(
            "A voltage that is only ever [low or high,] zero or one, is a [digital signal.]",
            m.AnimationGroup(m.Create(ax_d), m.FadeIn(lv0), m.FadeIn(lv1), m.Create(sq, run_time=2.4, rate_func=m.linear)),
            m.Write(tag_d),
        )
        self.wait(0.4)
        self.clear_all(0.8)

        # ── the rain plate ──────────────────────────────────────────────────
        plate = m.RoundedRectangle(width=4.6, height=3.6, corner_radius=0.1, fill_color="#173f6e", fill_opacity=1, stroke_color="#2b5f99", stroke_width=2)
        plate.move_to(3.6 * m.LEFT + 0.55 * m.UP)
        pc = plate.get_center()
        fingers_a, fingers_b = m.VGroup(), m.VGroup()
        n = 9
        ys = np.linspace(-1.45, 1.45, n)
        bus_a = m.Line(pc + [-2.0, -1.55, 0], pc + [-2.0, 1.55, 0], color=GOLD, stroke_width=6)
        bus_b = m.Line(pc + [2.0, -1.55, 0], pc + [2.0, 1.55, 0], color=GOLD, stroke_width=6)
        for i, y in enumerate(ys):
            if i % 2 == 0:
                fingers_a.add(m.Line(pc + [-2.0, y, 0], pc + [1.65, y, 0], color=GOLD, stroke_width=5))
            else:
                fingers_b.add(m.Line(pc + [2.0, y, 0], pc + [-1.65, y, 0], color=GOLD, stroke_width=5))
        tracks = m.VGroup(bus_a, bus_b, fingers_a, fingers_b)
        ptitle = label("YL-83 rain plate", 24, INK).next_to(plate, m.UP, buff=0.2)

        wet = m.ValueTracker(0.0)
        r_txt = m.always_redraw(lambda: m.VGroup(
            m.MathTex(r"R_{\text{rain}} \approx", font_size=34, color=BLUE),
            m.DecimalNumber(r_rain(wet.get_value()), num_decimal_places=1, unit=r"\text{k}\Omega", unit_buff_per_font_unit=0.004, font_size=34, color=BLUE),
        ).arrange(m.RIGHT, buff=0.15).next_to(plate, m.DOWN, buff=0.3))

        self.line(
            "Let's start with analog, and [the rain sensor.] It's a plate, covered in [thin metal tracks,] that don't touch each other.",
            m.AnimationGroup(m.FadeIn(plate), m.FadeIn(ptitle)),
            m.Create(tracks, run_time=2.0),
        )
        self.line(
            "When it's dry, electricity can't jump between them. The resistance between the tracks is [huge: hundreds of thousands of ohms.]",
            m.FadeIn(r_txt, shift=0.2 * m.UP),
        )

        # raindrops bridging fingers
        rng = np.random.default_rng(4)
        drops, puddles = [], []
        for k in range(14):
            i = rng.integers(0, n - 1)
            y = (ys[i] + ys[i + 1]) / 2
            x = rng.uniform(-1.4, 1.4)
            target = pc + np.array([x, y, 0])
            d = m.Dot(np.array([target[0], 3.2, 0]), radius=0.07, color="#9ad7ff")
            pud = m.Ellipse(width=rng.uniform(0.35, 0.6), height=0.44, color="#7cc8f5", fill_color="#7cc8f5", fill_opacity=0.55, stroke_width=1.5).move_to(target)
            drops.append((d, target))
            puddles.append(pud)
        fall = m.LaggedStart(*[m.Succession(m.FadeIn(d, run_time=0.05), d.animate(run_time=0.5, rate_func=m.rush_into).move_to(tg), m.FadeOut(d, run_time=0.05))
                               for d, tg in drops], lag_ratio=0.12)
        grow = m.LaggedStart(*[m.GrowFromCenter(p) for p in puddles], lag_ratio=0.12)
        self.line(
            "But when [a raindrop] lands across two tracks, water bridges the gap, and current can flow. "
            "[The more water, the lower the resistance.]",
            m.AnimationGroup(fall, grow, lag_ratio=0.1),
            wet.animate(run_time=3.0).set_value(0.55),
        )

        # ── the voltage divider ─────────────────────────────────────────────
        X = 1.55
        top = np.array([X, 3.0, 0])
        r1a, r1b = np.array([X, 2.55, 0]), np.array([X, 1.15, 0])
        mid = np.array([X, 0.75, 0])
        r2a, r2b = np.array([X, 0.35, 0]), np.array([X, -1.05, 0])
        gnd = np.array([X, -1.45, 0])
        vcc = label("3.3 V", 26, RED).next_to(top, m.UP, buff=0.08)
        w = m.VGroup(m.Line(top, r1a, color=INK, stroke_width=3), zigzag(r1a, r1b), m.Line(r1b, r2a, color=INK, stroke_width=3),
                     zigzag(r2a, r2b, color=BLUE), m.Line(r2b, gnd, color=INK, stroke_width=3))
        var_arrow = m.Arrow(np.array([X - 0.45, -0.95, 0]), np.array([X + 0.45, 0.25, 0]), buff=0, stroke_width=3, color=BLUE, max_tip_length_to_length_ratio=0.2)
        gs = ground_symbol(gnd)
        node = m.Dot(mid, radius=0.07, color=YELLOW)
        out_line = m.Line(mid, mid + 1.5 * m.RIGHT, color=YELLOW, stroke_width=3)
        out_lbl = m.VGroup(m.MathTex(r"V_{\text{out}}", font_size=30, color=YELLOW), label("→ GPIO 34", 22, YELLOW)).arrange(m.RIGHT, buff=0.12).next_to(out_line, m.RIGHT, buff=0.12)
        l1 = m.MathTex(r"R_{\text{fixed}} = 10\,\text{k}\Omega", font_size=28).next_to(zigzag(r1a, r1b), m.LEFT, buff=0.3)
        l2 = m.MathTex(r"R_{\text{rain}}", font_size=30, color=BLUE).next_to(zigzag(r2a, r2b), m.LEFT, buff=0.5)
        circuit = m.VGroup(vcc, w, var_arrow, gs, node, out_line, out_lbl, l1, l2)

        self.line(
            "The module puts this resistance into [a voltage divider:] two resistors in a line, sharing [the 3.3 volts] between them.",
            m.Create(m.VGroup(w, gs, var_arrow, l1, l2), run_time=2.2),
            m.AnimationGroup(m.FadeIn(vcc, shift=0.2 * m.DOWN), m.GrowFromCenter(node), m.Create(out_line), m.FadeIn(out_lbl)),
        )

        formula = m.MathTex(r"V_{\text{out}} = 3.3\,\text{V}\times\frac{R_{\text{rain}}}{R_{\text{fixed}} + R_{\text{rain}}}", font_size=40,
                            tex_to_color_map={r"R_{\text{rain}}": BLUE, r"V_{\text{out}}": YELLOW})
        formula.scale(0.92).move_to(np.array([4.15, -2.2, 0]))
        vread = m.always_redraw(lambda: m.VGroup(
            m.MathTex(r"V_{\text{out}} =", font_size=36, color=YELLOW),
            m.DecimalNumber(v_out(r_rain(wet.get_value())), num_decimal_places=2, unit=r"\text{V}", unit_buff_per_font_unit=0.004, font_size=36, color=YELLOW),
        ).arrange(m.RIGHT, buff=0.15).move_to(np.array([3.3, 2.0, 0])))
        bar_bg = m.Rectangle(width=0.35, height=3.0, stroke_color=DIM, stroke_width=2).move_to(np.array([5.8, 0.9, 0]))
        bar = m.always_redraw(lambda: m.Rectangle(width=0.35, height=max(0.01, 3.0 * v_out(r_rain(wet.get_value())) / 3.3),
                                                  stroke_width=0, fill_color=YELLOW, fill_opacity=0.85).align_to(bar_bg, m.DOWN).set_x(5.8))
        bar_lbl = label("0 – 3.3 V", 18, DIM).next_to(bar_bg, m.DOWN, buff=0.12)

        self.line("The voltage in the middle is [a simple ratio.]", m.Write(formula, run_time=2.0))
        self.play(m.FadeIn(vread), m.FadeIn(bar_bg), m.FadeIn(bar), m.FadeIn(bar_lbl),
                  wet.animate.set_value(0.0), *[m.FadeOut(p) for p in puddles], run_time=1.5)
        self.line(
            "When the plate is dry, R rain is huge, so the ratio is nearly one, and the output is [almost 3.3 volts.]",
            m.Indicate(vread, color=YELLOW),
        )
        self.play(*[m.FadeIn(p) for p in puddles], run_time=0.8)
        self.line(
            "As it gets wetter, [R rain falls, and so does the voltage.] More rain, lower voltage.",
            wet.animate(run_time=4.0, rate_func=m.smooth).set_value(1.0),
        )
        self.play(wet.animate.set_value(0.669), run_time=1.5)
        self.line(
            "So the rain has become a voltage. Now, the chip has to [measure it.]",
            m.Circumscribe(m.VGroup(node, out_lbl), color=YELLOW, run_time=1.6),
        )
        self.clear_all(0.9)
        self.wait(0.3)
