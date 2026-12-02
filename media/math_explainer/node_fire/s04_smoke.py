"""Node FIR3 · Scene 4 — smelling smoke: the MQ-2's heated tin dioxide, falling resistance, divider, mapping."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from nodes_common import *


class Smoke(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        # grains of SnO2
        centers = [np.array([-4.6 + 1.3 * i, 0.9 + (0.25 if i % 2 else -0.15), 0]) for i in range(6)]
        grains = m.VGroup(*[m.Circle(0.68, color="#9aa3ad", stroke_width=2.5, fill_color="#3b4048", fill_opacity=1).move_to(c) for c in centers])
        title = label("tin dioxide grains, heated to a few hundred °C", 24, INK).move_to([-1.35, 2.85, 0])
        heater = m.VGroup(*[m.Line([-5.3 + 0.55 * k, -0.35, 0], [-5.05 + 0.55 * k, -0.15, 0], color=RED, stroke_width=4) for k in range(14)])
        heat_l = label("heater coil · needs 5 V", 20, RED).move_to([-1.35, -0.6, 0])
        rng = np.random.default_rng(1)
        electrons = m.VGroup(*[m.Dot(c + rng.uniform(-0.35, 0.35, 3) * [1, 1, 0], radius=0.05, color=YELLOW) for c in centers for _ in range(5)])
        self.line(
            "Now the smoke sensor. Inside its metal cap is a tiny ceramic bead coated with [tin dioxide,] kept hot by [a heater coil.] "
            "That's why it needs five volts.",
            m.AnimationGroup(m.FadeIn(title), m.LaggedStart(*[m.GrowFromCenter(g) for g in grains], lag_ratio=0.1), m.FadeIn(electrons)),
            m.AnimationGroup(m.Create(heater), m.FadeIn(heat_l)),
        )
        oxy = m.VGroup()
        for c in centers:
            for a in np.linspace(0, 2 * np.pi, 8, endpoint=False):
                oxy.add(m.Dot(c + 0.72 * np.array([np.cos(a), np.sin(a), 0]), radius=0.06, color=BLUE))
        trap = [e.animate.move_to(oxy[i % len(oxy)].get_center()).set_opacity(0.0) for i, e in enumerate(electrons[:20])]
        r_val = m.ValueTracker(100)
        r_read = m.always_redraw(lambda: m.VGroup(m.MathTex(r"R_s \approx", font_size=34, color=BLUE),
                                                  m.DecimalNumber(r_val.get_value(), num_decimal_places=0, unit=r"\text{k}\Omega", unit_buff_per_font_unit=0.004, font_size=34, color=BLUE))
                                 .arrange(m.RIGHT, buff=0.12).move_to([4.6, 2.2, 0]))
        self.add(r_read)
        self.line(
            "In clean air, [oxygen molecules stick to the hot surface,] and each one grabs electrons from the tin dioxide. "
            "With fewer free electrons, current struggles to cross from grain to grain: [the resistance is high.]",
            m.AnimationGroup(m.LaggedStart(*[m.FadeIn(o, scale=0.5) for o in oxy], lag_ratio=0.02), m.LaggedStart(*trap, lag_ratio=0.03)),
            m.Indicate(r_read, color=BLUE),
        )
        smoke = m.VGroup(*[m.Dot([rng.uniform(-5.3, 2.5), 3.4, 0], radius=0.08, color="#8a8f98") for _ in range(24)])
        hits = [s_.animate(run_time=1.4).move_to(oxy[(5 * i) % len(oxy)].get_center()) for i, s_ in enumerate(smoke)]
        free = [e.animate.set_opacity(1).move_to(centers[i % 6] + rng.uniform(-0.35, 0.35, 3) * [1, 1, 0]) for i, e in enumerate(electrons[:20])]
        self.line(
            "When smoke arrives, its molecules [react with that oxygen and carry it away.] The trapped electrons are set free, current flows easily, "
            "and [the resistance falls.] More smoke, lower resistance.",
            m.AnimationGroup(m.FadeIn(smoke), m.LaggedStart(*hits, lag_ratio=0.03), m.Succession(m.Wait(1.0), m.AnimationGroup(*[m.FadeOut(o) for o in oxy[::2]], run_time=0.8))),
            m.AnimationGroup(m.LaggedStart(*free, lag_ratio=0.03), r_val.animate(run_time=2.5).set_value(10)),
        )
        self.clear_all(0.7)

        # power law on log-log axes (shape of the datasheet curve)
        ax = m.Axes(x_range=[2, 4, 1], y_range=[-1, 1, 1], x_length=5.6, y_length=3.6,
                    axis_config={"color": DIM, "stroke_width": 2, "include_tip": False, "include_ticks": False}).move_to([-2.5, 0.5, 0])
        xt = m.VGroup(*[label(t, 20, DIM).next_to(ax.c2p(v, -1), m.DOWN, buff=0.15) for v, t in [(2, "100"), (3, "1,000"), (4, "10,000")]])
        yt = m.VGroup(*[label(t, 20, DIM).next_to(ax.c2p(2, v), m.LEFT, buff=0.15) for v, t in [(-1, "0.1"), (0, "1"), (1, "10")]])
        xl = label("smoke concentration (ppm, log)", 20, DIM).next_to(ax.x_axis, m.DOWN, buff=0.55)
        yl = m.MathTex(r"R_s / R_0\ \ (\log)", font_size=30, color=DIM).next_to(ax.y_axis.get_top(), m.UP, buff=0.15)
        line = m.Line(ax.c2p(2.05, 0.72), ax.c2p(3.95, -0.5), color=TEAL, stroke_width=4)
        law = m.MathTex(r"\frac{R_s}{R_0} = a\,C^{\,b},\qquad b<0", font_size=40, color=TEAL).move_to([3.4, 1.6, 0])
        logl = m.MathTex(r"\log\frac{R_s}{R_0} = \log a + b\,\log C", font_size=34).move_to([3.4, 0.4, 0])
        note = label("the shape of the datasheet curve · R₀ is the sensor's own reference resistance", 18, DIM).move_to([0, -2.15, 0])
        self.play(m.Create(ax), m.FadeIn(xt), m.FadeIn(yt), m.FadeIn(xl), m.FadeIn(yl), run_time=0.9)
        self.line(
            "How fast does it fall? On a log-log graph, the datasheet curve is [almost a straight line.] That means a power law: "
            "the resistance ratio equals a constant, times the concentration [to a negative power.]",
            m.Create(line),
            m.AnimationGroup(m.Write(law), m.Write(logl), m.FadeIn(note)),
        )
        self.clear_all(0.7)

        # divider and the 5 V caution
        X = -2.4
        top, r1a, r1b, mid, r2a, r2b, gnd = [np.array([X, y, 0]) for y in (2.9, 2.5, 1.3, 0.9, 0.5, -0.7, -1.1)]
        w = m.VGroup(m.Line(top, r1a, color=INK, stroke_width=3), zigzag(r1a, r1b, color=BLUE), m.Line(r1b, r2a, color=INK, stroke_width=3),
                     zigzag(r2a, r2b), m.Line(r2b, gnd, color=INK, stroke_width=3))
        lab = m.VGroup(label("5 V", 24, RED).next_to(top, m.UP, buff=0.08), m.MathTex(r"R_s\ \text{(sensor)}", font_size=28, color=BLUE).next_to(zigzag(r1a, r1b), m.LEFT, buff=0.3),
                       m.MathTex(r"R_L\ \text{(load)}", font_size=28).next_to(zigzag(r2a, r2b), m.LEFT, buff=0.3), ground_symbol(gnd))
        out = m.VGroup(m.Dot(mid, color=YELLOW, radius=0.07), m.Line(mid, mid + 1.3 * m.RIGHT, color=YELLOW, stroke_width=3),
                       label("AO → GPIO 35", 22, YELLOW).next_to(mid + 1.3 * m.RIGHT, m.RIGHT, buff=0.12))
        f = m.MathTex(r"V_{AO} = 5\,\text{V}\times\frac{R_L}{R_s + R_L}", font_size=40).move_to([3.3, 1.6, 0])
        f2 = label("smoke ↑  →  Rs ↓  →  V_AO ↑", 24, YELLOW).move_to([3.3, 0.5, 0])
        self.line(
            "On the module, the sensor sits on top of [a load resistor,] in a voltage divider. So when the sensor's resistance falls, "
            "[the output voltage rises.] Smoke pushes the reading up.",
            m.AnimationGroup(m.Create(w), m.FadeIn(lab)),
            m.AnimationGroup(m.FadeIn(out), m.Write(f), m.FadeIn(f2)),
        )
        caution = label("powered at 5 V, but the ESP32 pin must stay below 3.3 V", 22, RED).move_to([0, -1.85, 0])
        self.line(
            "One wiring rule from the project guide: the heater needs five volts, but [the E S P thirty two's pin must never see more than 3.3.] "
            "So the analog output must be kept below that limit, with a voltage divider if needed.",
            m.FadeIn(caution, shift=0.15 * m.UP),
        )
        self.clear_all(0.7)

        nl = m.NumberLine(x_range=[0, 4095, 500], length=9.4, color=DIM).move_to([0, 1.6, 0])
        ends = m.VGroup(mono("0", 18, DIM).next_to(nl.n2p(0), m.DOWN, buff=0.25), mono("4095", 18, DIM).next_to(nl.n2p(4095), m.DOWN, buff=0.25))
        t_clean = m.VGroup(mono("~200–700", 18, GREEN), label("clean air", 18, GREEN)).arrange(m.DOWN, buff=0.04).next_to(nl.n2p(450), m.UP, buff=0.15)
        t_smoke = m.VGroup(mono("3000+", 18, "#a3a8b0"), label("smoke", 18, "#a3a8b0")).arrange(m.DOWN, buff=0.04).next_to(nl.n2p(3300), m.UP, buff=0.15)
        form = m.MathTex(r"L_2 = \operatorname{clip}\!\left(\frac{N - 500}{3000},\ 0,\ 1\right)", font_size=40, tex_to_color_map={"N": YELLOW}).move_to([0, 0.0, 0])
        ex = m.MathTex(r"N = 2600:\ \ \frac{2600 - 500}{3000} = 0.70", font_size=38, color=YELLOW).move_to([0, -1.0, 0])
        do = label("digital pin LOW  →  L₂ at least 0.4", 22, C_DIGITAL).move_to([0, -1.9, 0])
        self.play(m.Create(nl), m.FadeIn(ends), run_time=0.7)
        self.line(
            "On the A D C, clean air reads [a few hundred.] Thick smoke drives it [past three thousand.] "
            "The smoke score is the reading, minus 500, [divided by 3,000.] A reading of 2,600 gives [0.70.]",
            m.FadeIn(t_clean, shift=0.15 * m.DOWN),
            m.FadeIn(t_smoke, shift=0.15 * m.DOWN),
            m.Write(form),
            m.Write(ex),
        )
        self.line(
            "And just like the flame sensor, if [the smoke module's digital pin] fires, the score is lifted to at least 0.4.",
            m.FadeIn(do, shift=0.15 * m.UP),
        )
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
