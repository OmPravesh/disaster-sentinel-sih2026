"""Real data · Part 1 · Scene 4 — everything glows: Planck's law, Wien's law, and why fire shouts at 4 µm but not at 11 µm."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from data_common import *

T_GROUND, T_FIRE = 300.0, 1000.0
R4, R11 = planck(4, T_FIRE) / planck(4, T_GROUND), planck(11, T_FIRE) / planck(11, T_GROUND)
assert round(R4, -1) == 4540 and round(R11, 1) == 28.6
assert round(2898 / T_GROUND, 1) == 9.7 and round(2898 / T_FIRE, 1) == 2.9


def glow_lines(obj, col=RED):
    """Three little infrared waves rising from an object."""
    top = obj.get_top()
    return m.VGroup(*[zigzag(top + [dx, 0.2, 0], top + [dx * 1.8, 1.35, 0], n=7, amp=0.09, color=col, sw=3) for dx in (-0.4, 0, 0.4)])


class Glow(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        person = m.VGroup(m.Circle(radius=0.26, stroke_color=INK, stroke_width=2.5),
                          m.RoundedRectangle(width=0.7, height=0.9, corner_radius=0.25, stroke_color=INK, stroke_width=2.5).shift(0.78 * m.DOWN))
        ground = m.Rectangle(width=1.6, height=0.55, stroke_color="#8a6d55", stroke_width=2.5, fill_color="#5b4636", fill_opacity=1)
        ice = m.RegularPolygon(6, stroke_color="#a8d8f0", stroke_width=2.5, fill_color="#2b4a5c", fill_opacity=1).scale(0.55)
        objs = m.VGroup(person, ground, ice)
        for o, x in zip(objs, (-4.0, 0.0, 4.0)):
            o.scale(1.5).move_to([x, -0.9, 0], aligned_edge=m.DOWN)
        tags = m.VGroup(*[label(t, 24, DIM).next_to(o, m.DOWN, buff=0.3) for t, o in
                          zip(("you · 310 K", "the ground · 300 K", "ice · 273 K"), objs)])
        waves = m.VGroup(*[glow_lines(o) for o in objs])
        head = label("everything warmer than absolute zero glows", 28, INK).move_to([0, 2.9, 0])
        self.line("Here's a strange fact: [everything glows.] You glow. The ground glows. Even ice glows. "
                  "[You just can't see it, because the glow is infrared.]",
                  m.AnimationGroup(m.FadeIn(objs), m.FadeIn(tags), m.FadeIn(head)),
                  m.LaggedStart(*[m.Create(w) for w in waves], lag_ratio=0.25))
        self.clear_all(0.7)

        planck_tex = m.MathTex(r"B(\lambda, T) = \frac{2hc^2}{\lambda^5}\,\frac{1}{e^{hc/\lambda k T} - 1}", font_size=40).move_to([0, 1.7, 0])
        who = label("Max Planck, 1900 · for a perfect glowing object, a 'black body'", 24, DIM).next_to(planck_tex, m.DOWN, buff=0.4)
        T_part = m.SurroundingRectangle(planck_tex[0][4], color=YELLOW, buff=0.06)  # the T in B(λ, T)
        self.line("In 1900, the German physicist Max Planck found the formula for that glow: how brightly a perfect glowing object "
                  "shines at each wavelength, depending only on [its temperature.]",
                  m.AnimationGroup(m.Write(planck_tex), m.FadeIn(who), m.Create(T_part)))
        self.play(m.FadeOut(who), m.FadeOut(T_part), planck_tex.animate.scale(0.62).move_to([4.15, 3.2, 0]), run_time=0.8)

        # the curves, on a log scale
        ax = m.Axes(x_range=[0, 15, 1], y_range=[0, 6, 1], x_length=10.2, y_length=4.7,
                    axis_config={"color": DIM, "stroke_width": 2, "include_tip": False}).move_to([-0.35, 0.05, 0])
        L = lambda lam, T: np.log10(planck(lam, T)) + 2  # plotted height: 0 is a brightness of 0.01, 6 is 10 000
        xn = m.VGroup(*[label(str(t), 20, DIM).next_to(ax.c2p(t, 0), m.DOWN, buff=0.12) for t in range(0, 16, 1) if t % 2 == 0])
        yn = m.VGroup(*[label(s, 20, DIM).next_to(ax.c2p(0, k), m.LEFT, buff=0.12) for k, s in
                        zip(range(0, 7), ("0.01", "0.1", "1", "10", "100", "1000", "10 000"))])
        xl = label("wavelength (µm)", 20, DIM).next_to(ax.c2p(15, 0), m.UP, buff=0.2).shift(0.4 * m.LEFT)
        yl = label("brightness (log scale)", 20, DIM).next_to(ax.c2p(0, 6), m.UP, buff=0.15).shift(0.8 * m.RIGHT)
        vis = m.VGroup(*[m.Rectangle(width=ax.c2p(0.005, 0)[0] - ax.c2p(0, 0)[0], height=0.16, stroke_width=0,
                                     fill_color=wavelength_rgb(n), fill_opacity=1).move_to(ax.c2p(n / 1000, 0) + [0, 0.08, 0])
                         for n in range(400, 700, 5)])

        def curve(T, col):
            start = next(x for x in np.arange(0.4, 15, 0.01) if planck(x, T) > 0.01)
            return ax.plot(lambda x: L(x, T), x_range=[start, 15, 0.02], color=col, stroke_width=4)

        c300 = curve(T_GROUND, C_WEATHER)
        p300 = m.Dot(ax.c2p(2898 / T_GROUND, L(2898 / T_GROUND, T_GROUND)), color=C_WEATHER, radius=0.08)
        l300 = label("ground, 300 K", 24, C_WEATHER).move_to(ax.c2p(13.4, 2.55))
        self.play(m.Create(ax), m.FadeIn(xn), m.FadeIn(yn), m.FadeIn(xl), m.FadeIn(yl), m.FadeIn(vis), run_time=1.2)
        pk300 = label("peak ≈ 9.7 µm", 22, C_WEATHER).next_to(p300, m.UP, buff=0.18)
        self.line("Here it is for the ground on a warm day: [300 kelvin,] about twenty-seven degrees Celsius. "
                  "Its glow [peaks near ten micrometres,] in the thermal infrared.",
                  m.AnimationGroup(m.Create(c300, run_time=2.0), m.FadeIn(l300)), m.AnimationGroup(m.GrowFromCenter(p300), m.FadeIn(pk300)))
        steps = m.VGroup(*[m.Line(ax.c2p(0, k), ax.c2p(15, k), color=FAINT, stroke_width=1.2) for k in range(1, 7)])
        self.line("Notice the scale on the left: [each step up is ten times brighter.] The visible colours are only [this sliver.]",
                  m.AnimationGroup(m.Create(steps), m.Indicate(yn, color=YELLOW, scale_factor=1.15)), m.Indicate(vis, scale_factor=1.6))
        c1000 = curve(T_FIRE, C_FIRE)
        p1000 = m.Dot(ax.c2p(2898 / T_FIRE, L(2898 / T_FIRE, T_FIRE)), color=C_FIRE, radius=0.08)
        l1000 = label("fire, 1000 K", 24, C_FIRE).move_to(ax.c2p(8.5, 5.55))
        pk1000 = label("peak ≈ 2.9 µm", 22, C_FIRE).next_to(p1000, m.UP, buff=0.15)
        self.line("Now a forest fire: [around a thousand kelvin,] about seven hundred degrees Celsius. Its whole curve is far higher, "
                  "and [its peak moves left,] to about three micrometres.",
                  m.AnimationGroup(m.FadeOut(yl), m.Create(c1000, run_time=2.0), m.FadeIn(l1000)),
                  m.AnimationGroup(m.GrowFromCenter(p1000), m.FadeIn(pk1000)))
        wien = m.MathTex(r"\lambda_{\text{peak}} = \frac{2898\ \mu\text{m K}}{T}", font_size=34, color=YELLOW).move_to([4.6, 3.15, 0])
        wien_n = label("Wien's law", 22, YELLOW).next_to(wien, m.LEFT, buff=0.3)
        self.line("This shift is [Wien's law:] the peak wavelength is [2,898 divided by the temperature.]",
                  m.AnimationGroup(m.FadeOut(planck_tex), m.FadeIn(wien_n)), m.Write(wien))

        # the fingerprint: compare at 4 µm and at 11 µm
        def compare(lam, col, ratio_txt, side):
            hi, lo = L(lam, T_FIRE), L(lam, T_GROUND)
            line = m.DashedLine(ax.c2p(lam, 0), ax.c2p(lam, 5.5), color=col, stroke_width=2.5)
            arrow = m.DoubleArrow(ax.c2p(lam, lo), ax.c2p(lam, hi), buff=0.05, color=col, stroke_width=4, tip_length=0.18)
            txt = label(ratio_txt, 26, col).next_to(arrow, side, buff=0.15)
            return line, m.VGroup(m.Dot(ax.c2p(lam, hi), color=C_FIRE, radius=0.07), m.Dot(ax.c2p(lam, lo), color=C_WEATHER, radius=0.07)), arrow, txt

        a_line, a_dots, a_arrow, a_txt = compare(4, YELLOW, f"× {R4:,.0f}".replace(",", " "), m.RIGHT)
        self.line("Now compare them [at four micrometres.] There, [the fire is about four and a half thousand times brighter] than the ground.",
                  m.AnimationGroup(m.FadeOut(pk300), m.FadeOut(pk1000), m.Create(a_line), m.FadeIn(a_dots)),
                  m.AnimationGroup(m.GrowFromCenter(a_arrow), m.FadeIn(a_txt)))
        b_line, b_dots, b_arrow, b_txt = compare(11, ORANGE, f"× {R11:.0f}", m.RIGHT)
        self.line("[At eleven micrometres,] [it's only about twenty-nine times brighter.]",
                  m.AnimationGroup(m.Create(b_line), m.FadeIn(b_dots)), m.AnimationGroup(m.GrowFromCenter(b_arrow), m.FadeIn(b_txt)))
        self.line("That's the fingerprint of fire. [Hot things blaze at four micrometres,] while the warm ground [glows mostly at eleven.]",
                  m.Indicate(a_txt, color=YELLOW, scale_factor=1.3), m.Indicate(b_txt, color=ORANGE, scale_factor=1.3))
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
