"""Real data · Part 1 · Scene 3 — the first eyes: TIROS-1's TV cameras, light as a wave, Landsat's four bands, VIIRS's 22."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from data_common import *

# VIIRS band centres in micrometres: 16 moderate (M), 5 imaging (I) and the day/night band
VIIRS_M = [0.412, 0.445, 0.488, 0.555, 0.672, 0.746, 0.865, 1.24, 1.378, 1.61, 2.25, 3.7, 4.05, 8.55, 10.763, 12.013]
VIIRS_I = [0.64, 0.865, 1.61, 3.74, 11.45]
DNB = 0.7
assert len(VIIRS_M) + len(VIIRS_I) + 1 == 22
LANDSAT_MSS = [(0.5, 0.6), (0.6, 0.7), (0.7, 0.8), (0.8, 1.1)]


def tiros(s=1.0) -> m.VGroup:
    """TIROS-1 from the side: an 18-sided drum covered in solar cells, a camera lens underneath."""
    w, h = 2.0 * s, 0.95 * s
    body = m.Rectangle(width=w, height=h, stroke_color=INK, stroke_width=2, fill_color="#1f2c48", fill_opacity=1)
    facets = m.VGroup(*[m.Line([w / 2 * np.cos(t), -h / 2, 0], [w / 2 * np.cos(t), h / 2, 0], color=BLUE, stroke_width=1.2, stroke_opacity=0.7)
                        for t in np.linspace(0, np.pi, 10)[1:-1]])
    top = m.Ellipse(width=w, height=0.32 * s, stroke_color=INK, stroke_width=2, fill_color="#2c3a5c", fill_opacity=1).move_to([0, h / 2, 0])
    rods = m.VGroup(*[m.Line([x * s, h / 2 + 0.05, 0], [x * s * 1.35, h / 2 + 0.7 * s, 0], color=DIM, stroke_width=2) for x in (-0.5, 0.5)])
    lens = m.VGroup(m.Rectangle(width=0.3 * s, height=0.16 * s, stroke_color=INK, stroke_width=2, fill_color=CHIP, fill_opacity=1).move_to([0.35 * s, -h / 2 - 0.08 * s, 0]),
                    m.Circle(radius=0.07 * s, stroke_width=0, fill_color=BLUE, fill_opacity=1).move_to([0.35 * s, -h / 2 - 0.08 * s, 0]))
    return m.VGroup(rods, body, facets, top, lens)


class FirstEyes(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        steps = [("1957", "Sputnik"), ("1960", "TIROS-1"), ("1972", "Landsat 1"), ("2011", "Suomi NPP")]
        chips = m.VGroup(*[m.VGroup(label(y, 22, DIM), label(n, 22, DIM)).arrange(m.RIGHT, buff=0.15) for y, n in steps]).arrange(m.RIGHT, buff=0.95)
        chips.move_to([0, 3.25, 0])
        arrows = m.VGroup(*[m.Arrow(chips[i].get_right(), chips[i + 1].get_left(), buff=0.15, stroke_width=2, color=FAINT,
                                    max_tip_length_to_length_ratio=0.3) for i in range(3)])

        def light(i):
            return m.AnimationGroup(*[c.animate.set_color(YELLOW if j == i else DIM) for j, c in enumerate(chips)])

        self.play(m.FadeIn(chips), m.FadeIn(arrows), run_time=0.6)  # on screen before light() recolours them
        self.line("Sputnik couldn't see. [The first satellite with eyes came three years later.]", light(1))
        sat = tiros(1.2).move_to([-3.3, 0.5, 0])
        name = label("TIROS-1", 40, INK).move_to([2.6, 1.9, 0])
        f1 = m.VGroup(label("1 April 1960", 26, DIM), label("the first weather satellite", 26, DIM)) \
            .arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.14).next_to(name, m.DOWN, buff=0.35)
        self.line("On the first of April, 1960, NASA launched [TIROS one,] the first weather satellite.",
                  m.AnimationGroup(m.FadeIn(sat, shift=0.3 * m.UP), m.FadeIn(name), m.FadeIn(f1, shift=0.1 * m.UP)))
        cam_note = label("two small TV cameras", 26, BLUE).next_to(f1, m.DOWN, buff=0.4, aligned_edge=m.LEFT)
        days = label("78 days  ·  about 23,000 pictures", 26, YELLOW).next_to(cam_note, m.DOWN, buff=0.2, aligned_edge=m.LEFT)
        self.line("It carried [two small television cameras.] In seventy-eight days, it sent back [about twenty-three thousand pictures,] mostly of clouds.",
                  m.AnimationGroup(m.FadeIn(cam_note), m.Indicate(sat[4], color=BLUE, scale_factor=1.4)), m.FadeIn(days, shift=0.1 * m.UP))
        storms = label("for the first time: whole storm systems, seen from above", 26, INK).move_to([0, -1.75, 0])
        self.line("For the first time, forecasters could see [whole storm systems from above.]", m.FadeIn(storms, shift=0.1 * m.UP))
        self.play(*[m.FadeOut(x) for x in (sat, name, f1, cam_note, days, storms)], run_time=0.7)

        # light is a wave; visible light is a thin slice
        ax = LogAxis(0.3, 20, -6.0, 6.0, -1.6)
        axis = ax.draw([0.5, 1, 2, 5, 10, 20])
        rainbow = ax.rainbow()
        vis = label("visible light", 24, INK).move_to(ax.p(0.53, 0.45))
        self.line("But a camera sees only what our eyes see: [visible light.] And visible light is a tiny slice of something much bigger.",
                  m.AnimationGroup(m.FadeIn(rainbow), m.FadeIn(vis)))
        self.play(m.Create(axis), run_time=1.0)

        def wave(lam_vis, col, y):
            k = 2 * np.pi / lam_vis
            return m.FunctionGraph(lambda x: y + 0.3 * np.sin(k * (x + 6)), x_range=[-6.0, -1.2], color=col, stroke_width=3.5)

        w_violet = wave(0.4 * 1.5, wavelength_rgb(400), 2.0)
        w_red = wave(0.7 * 1.5, wavelength_rgb(700), 0.8)
        l_violet = label("violet:  0.4 µm", 24, wavelength_rgb(420)).move_to([1.2, 2.0, 0])
        l_red = label("red:  0.7 µm", 24, wavelength_rgb(690)).move_to([1.05, 0.8, 0])
        um = label("1 µm = one thousandth of a millimetre", 22, DIM).move_to([3.4, -0.1, 0])
        self.line("Light is a wave. Its colour is set by its wavelength: [violet is about 0.4 micrometres,] [red about 0.7.] "
                  "[A micrometre is a thousandth of a millimetre.]",
                  m.AnimationGroup(m.Create(w_violet), m.FadeIn(l_violet)), m.AnimationGroup(m.Create(w_red), m.FadeIn(l_red)), m.FadeIn(um))
        ir = ax.strip(0.75, 20, "#5a2a2a", h=0.28, opacity=0.85)
        ir_l = label("infrared: invisible to us", 24, ORANGE).move_to(ax.p(3.9, 0.45))
        self.line("Beyond red, [there's infrared:] waves too long for our eyes. And every warm object gives it off.",
                  m.AnimationGroup(m.FadeOut(w_violet), m.FadeOut(w_red), m.FadeOut(l_violet), m.FadeOut(l_red), m.FadeOut(um),
                                   m.GrowFromEdge(ir, m.LEFT), m.FadeIn(ir_l)))

        # Landsat 1: four bands at once
        ls_name = label("Landsat 1 · 1972", 26, GREEN).move_to([-3.4, 0.5, 0])
        ls = m.VGroup(*[ax.strip(a, b, GREEN, h=0.36, dy=1.6, opacity=0.35 + 0.15 * i).set_stroke(GREEN, 1.5) for i, (a, b) in enumerate(LANDSAT_MSS)])
        ls_l = label("4 bands: green, red, two near infrared", 22, GREEN).next_to(ls, m.RIGHT, buff=0.35)
        self.line("In 1972, [Landsat one] took the next step. Instead of a camera, it carried a scanner that saw the ground in "
                  "[four bands at once:] green, red, and two of near infrared.",
                  m.AnimationGroup(m.FadeIn(ls_name), light(2)), m.AnimationGroup(m.LaggedStart(*[m.GrowFromCenter(b) for b in ls], lag_ratio=0.2), m.FadeIn(ls_l)))
        plant = label("healthy plants reflect near infrared strongly", 22, GREEN).next_to(ls_l, m.DOWN, buff=0.15, aligned_edge=m.LEFT)
        self.line("Each band is like a separate camera, tuned to one range of wavelengths. Different things shine in different bands: "
                  "healthy plants, for example, [reflect near infrared strongly.]",
                  m.AnimationGroup(m.FadeIn(plant), m.Indicate(m.VGroup(*ls[2:]), color=GREEN, scale_factor=1.1)))

        # VIIRS: 22 bands; two of them matter for fire
        vi_name = label("VIIRS on Suomi NPP · 2011", 26, YELLOW).move_to([-3.6, 2.15, 0])
        ticks = m.VGroup(*[m.Line(ax.p(c, 2.8), ax.p(c, 3.25), color=YELLOW, stroke_width=3) for c in VIIRS_M + VIIRS_I + [DNB]])
        self.play(m.FadeOut(plant), m.FadeOut(ls_l), m.FadeOut(ls_name), m.VGroup(*ls).animate.set_opacity(0.18), run_time=0.6)
        vi_l = label("22 bands", 26, YELLOW).next_to(vi_name, m.RIGHT, buff=0.5)
        self.line("Our satellite's main instrument, VIIRS, has [twenty-two bands,] from violet to deep infrared.",
                  m.AnimationGroup(light(3), m.FadeIn(vi_name), m.LaggedStart(*[m.GrowFromEdge(t, m.DOWN) for t in ticks], lag_ratio=0.05), m.FadeIn(vi_l)))
        i4 = m.SurroundingRectangle(m.VGroup(ax.strip(3.55, 3.93, RED, h=0.45, dy=3.02)), color=RED, buff=0.08, stroke_width=3)
        i5 = m.SurroundingRectangle(m.VGroup(ax.strip(10.5, 12.4, ORANGE, h=0.45, dy=3.02)), color=ORANGE, buff=0.08, stroke_width=3)
        i4l = label("≈ 4 µm", 24, RED).next_to(i4, m.DOWN, buff=0.12)
        i5l = label("≈ 11 µm", 24, ORANGE).next_to(i5, m.DOWN, buff=0.12)
        self.line("For fire, two matter most: [one around four micrometres,] in the middle infrared, and [one around eleven,] in the thermal infrared.",
                  m.AnimationGroup(m.Create(i4), m.FadeIn(i4l)), m.AnimationGroup(m.Create(i5), m.FadeIn(i5l)))
        self.line("Why those two? [The answer is in how hot things glow.]",
                  m.AnimationGroup(m.Indicate(i4l, color=RED, scale_factor=1.25), m.Indicate(i5l, color=ORANGE, scale_factor=1.25)))
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
