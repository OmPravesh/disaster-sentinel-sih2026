"""Node POL4 · Scene 3 — smelling gas: the MQ-135, its voltage, the 0–500 scale, the AQI bands, the gas score."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from nodes_common import *


class Gas(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        rng = np.random.default_rng(2)
        grains = m.VGroup(*[m.Circle(0.42, color="#c9a46a", fill_color="#7a6040", fill_opacity=1, stroke_width=2).move_to([-4.6 + 0.86 * i, -0.2 + 0.1 * (i % 2), 0]) for i in range(5)])
        heat = label("kept hot by a 5 V heater coil", 20, RED).next_to(grains, m.DOWN, buff=0.35)
        tin = label("tin dioxide grains", 22, INK).next_to(grains, m.UP, buff=0.35)
        self.play(m.FadeIn(grains), m.FadeIn(tin), run_time=0.7)
        self.line(
            "The M Q one thirty-five works just like the smoke sensor from the fire episode: [tiny grains of tin dioxide,] kept hot by a heater.",
            m.AnimationGroup(m.FadeIn(heat), grains.animate.set_stroke(color=ORANGE)),
        )
        gases = m.VGroup(*[mono(g, 20, YELLOW) for g in ["NH₃", "NOₓ", "benzene", "smoke", "CO₂"]])
        for i, g in enumerate(gases):
            g.move_to([-4.4 + 0.95 * i, 2.1 + 0.25 * (i % 2), 0])
        elec = m.VGroup(*[m.Dot(radius=0.05, color=BLUE).move_to(grains[i % 5].get_center() + rng.uniform(-0.3, 0.3, 3) * [1, 1, 0]) for i in range(16)])
        rule = m.MathTex(r"\text{more gas} \Rightarrow \text{lower } R_s \Rightarrow \text{higher voltage on AO}", font_size=32, color=YELLOW).move_to([2.9, 1.2, 0])
        frame_ = m.Rectangle(width=0.7, height=2.0, stroke_color=DIM, stroke_width=2).move_to([4.6, -0.5, 0])
        lvl = m.Rectangle(width=0.66, height=0.5, stroke_width=0, fill_color=C_ANALOG, fill_opacity=0.9).move_to(frame_.get_bottom(), aligned_edge=m.DOWN)
        lvl_hi = m.Rectangle(width=0.66, height=1.6, stroke_width=0, fill_color=C_ANALOG, fill_opacity=0.9).move_to(frame_.get_bottom(), aligned_edge=m.DOWN)
        meter_l = label("AO voltage", 20, C_ANALOG).next_to(frame_, m.LEFT, buff=0.25)
        self.play(m.FadeIn(frame_), m.FadeIn(lvl), m.FadeIn(meter_l), run_time=0.6)
        self.line(
            "Oxygen on the hot surface traps electrons. When polluting gases arrive, like [ammonia, nitrogen oxides, benzene or smoke,] "
            "they react with that oxygen and [set the electrons free.]",
            m.LaggedStart(*[m.FadeIn(g, shift=0.4 * m.DOWN) for g in gases], lag_ratio=0.15),
            m.LaggedStart(*[m.GrowFromCenter(e) for e in elec], lag_ratio=0.05),
        )
        self.line(
            "The sensor's resistance falls, and [its output voltage rises.]",
            m.AnimationGroup(m.Write(rule), m.Transform(lvl, lvl_hi, run_time=1.5)),
        )
        self.clear_all(0.7)

        nl = m.NumberLine(x_range=[0, 4095, 500], length=9.0, color=DIM).move_to([0, 2.7, 0])
        ends = m.VGroup(mono("0", 20, DIM).next_to(nl.n2p(0), m.DOWN, buff=0.2), mono("4095", 20, DIM).next_to(nl.n2p(4095), m.DOWN, buff=0.2))
        mk = m.VGroup(m.Dot(nl.n2p(2048), color=YELLOW, radius=0.09), mono("2048", 20, YELLOW).next_to(nl.n2p(2048), m.UP, buff=0.18))
        form = m.MathTex(r"\text{AQI} = \frac{N}{4095} \times 500", font_size=42).move_to([0, 1.5, 0])
        ex = m.MathTex(r"N = 2048:\ \ \frac{2048}{4095}\times 500 = 250", font_size=36, color=YELLOW).move_to([0, 0.45, 0])
        self.play(m.Create(nl), m.FadeIn(ends), run_time=0.7)
        self.line(
            "The firmware reads the voltage with the twelve-bit A D C, and [stretches it onto a scale from zero to five hundred,] the same range as an air quality index. "
            "On a bad day, [a reading of 2048 becomes 250.]",
            m.Write(form),
            m.AnimationGroup(m.FadeIn(mk), m.Write(ex)),
        )
        bands = [(0, 50, "good", "#5cb85c"), (50, 100, "satisfactory", "#9acd32"), (100, 200, "moderate", "#f4d35e"),
                 (200, 300, "poor", "#ff9f43"), (300, 400, "very poor", "#fc6255"), (400, 500, "severe", "#d0453a")]
        bl = m.NumberLine(x_range=[0, 500, 100], length=10.0, color=DIM, include_numbers=True, font_size=22).move_to([0, -1.6, 0])
        segs = m.VGroup()
        for a, b, name, col in bands:
            r = m.Rectangle(width=bl.n2p(b)[0] - bl.n2p(a)[0], height=0.32, stroke_width=0, fill_color=col, fill_opacity=0.85)
            r.move_to([(bl.n2p(a)[0] + bl.n2p(b)[0]) / 2, -1.23, 0])
            k = len(segs)
            segs.add(m.VGroup(r, label(name, 18, col).next_to(r, m.UP, buff=0.1 + (0.32 if k % 2 else 0.0))))
        pt = m.Line(bl.n2p(250) + 0.05 * m.UP, bl.n2p(250) + 0.62 * m.UP, color=YELLOW, stroke_width=6)
        honest = label("a straight-line stand-in on the same 0–500 scale · the official index is built from measured concentrations", 17, DIM).move_to([0, -2.1, 0])
        self.line(
            "A common air quality index runs from [good, below fifty,] up to [severe, above four hundred.] Our 250 lands in [poor.] "
            "To be honest, the node's number is a simple straight-line stand-in on that scale, not the official calculation.",
            m.AnimationGroup(m.Create(bl), m.LaggedStart(*[m.FadeIn(sg) for sg in segs[:2]], lag_ratio=0.2)),
            m.LaggedStart(*[m.FadeIn(sg) for sg in segs[2:]], lag_ratio=0.2),
            m.AnimationGroup(m.FadeIn(pt, shift=0.1 * m.DOWN), m.FadeIn(honest)),
        )
        self.clear_all(0.7)

        sl = m.NumberLine(x_range=[0, 400, 50], length=9.0, color=DIM, include_numbers=True, font_size=22).move_to([0, 1.6, 0])
        z = m.VGroup(m.Line(sl.n2p(0), sl.n2p(50), color=GREEN, stroke_width=10), m.Line(sl.n2p(50), sl.n2p(300), color=ORANGE, stroke_width=10),
                     m.Line(sl.n2p(300), sl.n2p(400), color=RED, stroke_width=10)).shift(0.22 * m.UP)
        zl = m.VGroup(label("score 0", 18, GREEN).next_to(z[0], m.UP, buff=0.12), label("rises linearly", 20, ORANGE).next_to(z[1], m.UP, buff=0.12),
                      label("score 1", 18, RED).next_to(z[2], m.UP, buff=0.12))
        l1 = m.MathTex(r"L_1 = \operatorname{clip}\!\left(\frac{\text{AQI} - 50}{250},\ 0,\ 1\right)", font_size=40, color=C_ANALOG).move_to([0, -0.1, 0])
        l1e = m.MathTex(r"\frac{250 - 50}{250} = 0.80", font_size=38, color=YELLOW).move_to([0, -1.25, 0])
        self.play(m.Create(sl), run_time=0.7)
        self.line(
            "The gas score is zero for [good air, up to fifty,] climbs steadily, and reaches one at [three hundred.] Our 250 scores [0.80.]",
            m.AnimationGroup(m.Create(z[0]), m.FadeIn(zl[0]), m.Write(l1)),
            m.AnimationGroup(m.Create(z[1]), m.Create(z[2]), m.FadeIn(zl[1]), m.FadeIn(zl[2])),
            m.Write(l1e),
        )
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
