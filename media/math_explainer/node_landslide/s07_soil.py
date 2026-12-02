"""Node SLD2 · Scene 7 — water in the soil: the capacitive probe, dielectric constants, the inverted voltage, the soil score."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from nodes_common import *


def probe_2d(at):
    at = np.array(at, float)
    blade = m.Polygon(at + [-0.35, 1.4, 0], at + [0.35, 1.4, 0], at + [0.35, -1.6, 0], at + [0, -1.95, 0], at + [-0.35, -1.6, 0],
                      stroke_color=DIM, stroke_width=2, fill_color="#15171c", fill_opacity=1)
    top = m.Rectangle(width=0.7, height=0.7, stroke_width=0, fill_color="#20242b", fill_opacity=1).move_to(at + [0, 1.75, 0])
    chip = m.Rectangle(width=0.3, height=0.24, stroke_width=0, fill_color="#3a3f48", fill_opacity=1).move_to(at + [0, 1.75, 0])
    pa = m.Rectangle(width=0.12, height=2.6, stroke_width=0, fill_color=GOLD, fill_opacity=0.55).move_to(at + [-0.17, -0.2, 0])
    pb = m.Rectangle(width=0.12, height=2.6, stroke_width=0, fill_color=GOLD, fill_opacity=0.55).move_to(at + [0.17, -0.2, 0])
    return m.VGroup(blade, top, chip, pa, pb)


class Soil(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        ground = m.Rectangle(width=6.0, height=3.4, stroke_width=0, fill_color="#4a3826", fill_opacity=1).move_to([-3.0, -0.7, 0])
        sky = m.Line([-6.0, 1.0, 0], [0.0, 1.0, 0], color="#6b5a3e", stroke_width=3)
        pr = probe_2d([-3.0, 0.1, 0])
        self.play(m.FadeIn(ground), m.Create(sky), run_time=0.6)
        self.line(
            "Now the second clue: water. The soil probe is [a single black blade,] pushed into the ground. "
            "There are no bare metal contacts touching the soil at all.",
            m.FadeIn(pr, shift=0.6 * m.DOWN),
        )
        field = m.VGroup()
        for k in range(5):
            y = -1.1 + 0.45 * k
            for w_ in (1.3, 2.2):
                field.add(m.Ellipse(width=w_, height=0.3, color=YELLOW, stroke_width=2, stroke_opacity=0.75).move_to([-3.0, y, 0]))
        cap = m.MathTex(r"C = \varepsilon_0\,\varepsilon_r\,\frac{A}{d}", font_size=44).move_to([3.4, 2.5, 0])
        self.line(
            "Hidden under its coating are [two copper strips,] forming a capacitor. The electric field between them [bulges out into the soil,] "
            "so the soil itself becomes part of the capacitor.",
            m.Indicate(m.VGroup(pr[3], pr[4]), color=YELLOW, scale_factor=1.05),
            m.AnimationGroup(m.LaggedStart(*[m.Create(f) for f in field], lag_ratio=0.08, run_time=1.6), m.Write(cap)),
        )
        bars = m.VGroup()
        bx = m.Axes(x_range=[0, 3, 1], y_range=[0, 85, 20], x_length=4.2, y_length=2.6, axis_config={"color": DIM, "stroke_width": 2, "include_tip": False, "include_ticks": False}).move_to([3.4, 0.1, 0])
        for i, (name, v, col) in enumerate([("air", 1, "#cfd6df"), ("dry soil", 4, "#8b6a45"), ("water", 80, BLUE)]):
            r = m.Rectangle(width=0.8, height=max(0.04, bx.c2p(0, v)[1] - bx.c2p(0, 0)[1]), stroke_width=0, fill_color=col, fill_opacity=1)
            r.move_to(bx.c2p(i + 0.5, 0), aligned_edge=m.DOWN)
            bars.add(m.VGroup(r, mono(str(v), 20, col).next_to(r, m.UP, buff=0.08), label(name, 18, DIM).next_to(bx.c2p(i + 0.5, 0), m.DOWN, buff=0.15)))
        er = m.MathTex(r"\varepsilon_r", font_size=32, color=DIM).next_to(bx.y_axis.get_top(), m.LEFT, buff=0.15)
        self.play(m.Create(bx), m.FadeIn(er), run_time=0.6)
        self.line(
            "How much charge a capacitor holds depends on the material in the field, its [relative permittivity,] epsilon r. "
            "Air is one, dry soil about four, but [water is about eighty.] So wetter soil means a much [bigger capacitance.]",
            m.Indicate(cap, color=YELLOW, scale_factor=1.08),
            m.LaggedStart(*[m.GrowFromEdge(b, m.DOWN) for b in bars], lag_ratio=0.3, run_time=1.8),
            m.AnimationGroup(ground.animate.set_fill("#2d2a26"), m.Indicate(bars[2], color=BLUE)),
        )
        self.clear_all(0.7)

        osc = m.VGroup(chip2d("timer chip", w=1.8, h=1.1, color=INK, sub="square wave"), ).move_to([-5.0, 1.8, 0])
        wave_in = step_wave([0, 1, 0, 1, 0, 1, 0, 1], -3.9, 0.22, 1.45, 0.6, ORANGE, sw=3)
        res = zigzag([-2.0, 1.75, 0], [-0.8, 1.75, 0], n=5, amp=0.14, color=INK, sw=3)
        probe_c = m.VGroup(m.Line([-0.3, 1.75, 0], [-0.3, 0.75, 0], color=INK, stroke_width=3),
                           m.Line([-0.65, 0.75, 0], [0.05, 0.75, 0], color=YELLOW, stroke_width=4), m.Line([-0.65, 0.55, 0], [0.05, 0.55, 0], color=YELLOW, stroke_width=4),
                           m.Line([-0.3, 0.55, 0], [-0.3, -0.1, 0], color=INK, stroke_width=3))
        gnd = ground_symbol([-0.3, -0.1, 0])
        wire_ = m.Line([-0.8, 1.75, 0], [1.0, 1.75, 0], color=INK, stroke_width=3)
        out = m.VGroup(chip2d("smoother", w=1.6, h=0.9, color=INK), ).move_to([1.9, 1.75, 0])
        aout = m.Arrow([2.75, 1.75, 0], [4.2, 1.75, 0], buff=0, color=C_ANALOG, stroke_width=4)
        aout_l = label("AO → GPIO 32", 20, C_ANALOG).next_to(aout, m.DOWN, buff=0.15).shift(0.3 * m.RIGHT)
        probe_l = label("probe = capacitor", 18, YELLOW).next_to(probe_c[1], m.RIGHT, buff=0.25)
        self.line(
            "On the board, [a small timer chip] makes a fast square wave. It passes through a resistor into [the probe's capacitor,] "
            "and the result is [smoothed into a steady voltage] for the E S P.",
            m.AnimationGroup(m.FadeIn(osc), m.Create(wave_in)),
            m.AnimationGroup(m.Create(res), m.Create(probe_c), m.FadeIn(gnd), m.FadeIn(probe_l)),
            m.AnimationGroup(m.Create(wire_), m.FadeIn(out), m.GrowArrow(aout), m.FadeIn(aout_l)),
        )
        rule = m.MathTex(r"\text{more water} \Rightarrow \text{bigger } C \Rightarrow \text{less voltage left} \Rightarrow \text{lower reading}", font_size=32, color=YELLOW).move_to([0, -0.6, 0])
        tau = m.MathTex(r"\text{a big capacitor soaks up each pulse: it needs time } RC \text{ to charge}", font_size=28, color=DIM).move_to([0, -1.45, 0])
        self.line(
            "A bigger capacitor [soaks up each pulse] before it can charge, so less voltage is left over. Just like the flame sensor, it's upside down: "
            "[more water, lower reading.]",
            m.FadeIn(tau),
            m.Write(rule),
        )
        self.clear_all(0.7)

        nl = m.NumberLine(x_range=[0, 4095, 500], length=9.6, color=DIM).move_to([0, 2.0, 0])
        ends = m.VGroup(mono("0", 20, DIM).next_to(nl.n2p(0), m.DOWN, buff=0.2), mono("4095", 20, DIM).next_to(nl.n2p(4095), m.DOWN, buff=0.2))
        wet = m.VGroup(mono("1200", 22, BLUE), label("in water · 100%", 20, BLUE)).arrange(m.DOWN, buff=0.04).next_to(nl.n2p(1200), m.UP, buff=0.15)
        dry = m.VGroup(mono("2800", 22, "#cfd6df"), label("in dry air · 0%", 20, "#cfd6df")).arrange(m.DOWN, buff=0.04).next_to(nl.n2p(2800), m.UP, buff=0.15)
        span = m.Line(nl.n2p(1200), nl.n2p(2800), color=C_ANALOG, stroke_width=10)
        ours = m.VGroup(m.Triangle(color=YELLOW, fill_color=YELLOW, fill_opacity=1).scale(0.1).rotate(np.pi).next_to(nl.n2p(1520), m.DOWN, buff=0.05),
                        mono("1520", 20, YELLOW)).arrange(m.DOWN, buff=0.06)
        ours.next_to(nl.n2p(1520), m.DOWN, buff=0.05)
        self.play(m.Create(nl), m.FadeIn(ends), run_time=0.7)
        self.line(
            "The firmware was calibrated with two readings: [about 1200 with the probe in water,] [and 2800 in dry air.] "
            "Everything in between is mapped onto zero to a hundred percent.",
            m.FadeIn(wet, shift=0.15 * m.DOWN),
            m.AnimationGroup(m.FadeIn(dry, shift=0.15 * m.DOWN), m.Create(span)),
        )
        pct = m.MathTex(r"\text{moisture} = \frac{2800 - N}{2800 - 1200}\times 100\%", font_size=38).move_to([0, 0.35, 0])
        pv = m.MathTex(r"N = 1520:\ \ \frac{1280}{1600}\times 100 = 80\%", font_size=36, color=YELLOW).move_to([0, -0.65, 0])
        self.line(
            "Our soaked slope reads [fifteen twenty.] That's 1280 counts below dry, out of sixteen hundred: [eighty percent.]",
            m.FadeIn(ours, shift=0.1 * m.UP),
            m.AnimationGroup(m.Write(pct), m.Write(pv)),
        )
        l2 = m.MathTex(r"L_2 = \operatorname{clip}\!\left(\frac{\text{moisture} - 40}{50},\ 0,\ 1\right) = \frac{80 - 40}{50} = 0.80", font_size=36, color=C_ANALOG).move_to([0, -1.75, 0])
        self.line(
            "The soil score ignores anything up to [forty percent,] normal damp ground, and reaches one at [ninety.] Eighty percent scores [0.80.]",
            m.Write(l2),
            m.Indicate(l2, color=YELLOW, scale_factor=1.04),
            m.Wait(0.1),
        )
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
