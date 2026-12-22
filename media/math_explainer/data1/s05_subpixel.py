"""Real data · Part 1 · Scene 5 — the pixel problem: a 375 m pixel, Matson & Dozier's sub-pixel blend, 350 K at 4 µm vs 302 K at 11 µm."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from data_common import *

PIX_M = 375.0
P = 0.001  # the fire's share of the pixel
T_GROUND, T_FIRE = 300.0, 1000.0
T4 = bright_temp(4.0, P * planck(4.0, T_FIRE) + (1 - P) * planck(4.0, T_GROUND))
T11 = bright_temp(11.0, P * planck(11.0, T_FIRE) + (1 - P) * planck(11.0, T_GROUND))
assert round(T4) == 350 and round(T11) == 302
assert round(PIX_M**2 / 1e4, 1) == 14.1 and round(PIX_M**2 / (105 * 68)) == 20 and round(P * PIX_M**2) == 141


def temp_grid(center_temp, rng, n=5, size=0.62):
    """A small picture of brightness temperatures: neighbours near 300 K, the middle pixel at center_temp."""
    cells = m.VGroup()
    for r in range(n):
        for c in range(n):
            t = center_temp if (r, c) == (n // 2, n // 2) else T_GROUND + rng.normal(0, 0.6)
            col = colormap(np.array([(t - 296) / 58]), ["#12203a", "#2a4f7a", "#c9772f", "#f4d35e", "#fff4c2"])[0]
            sq = m.Square(side_length=size, stroke_color=BG, stroke_width=1.5, fill_color=m.ManimColor.from_rgb(col[:3]), fill_opacity=1)
            sq.move_to([(c - n // 2) * size, (n // 2 - r) * size, 0])
            num = label(f"{t:.0f}", 17, INK if t < 330 else BG).move_to(sq)
            cells.add(m.VGroup(sq, num))
    return cells


class SubPixel(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        rng = np.random.default_rng(3)
        size, cols_n, rows_n = 0.62, 9, 6
        greens = colormap(rng.uniform(0.15, 0.85, cols_n * rows_n), ["#1c3a26", "#2c5234", "#3f6a3f"])
        grid = m.VGroup(*[m.Square(side_length=size, stroke_color=BG, stroke_width=1.5, fill_color=m.ManimColor.from_rgb(g[:3]), fill_opacity=1)
                          .move_to([(i % cols_n - (cols_n - 1) / 2) * size, ((rows_n - 1) / 2 - i // cols_n) * size, 0])
                          for i, g in enumerate(greens)]).move_to([-1.7, 0.45, 0])
        pick = grid[2 * cols_n + 5]
        box = m.Square(side_length=size, stroke_color=YELLOW, stroke_width=4).move_to(pick)
        dim_w = m.VGroup(m.Line(pick.get_corner(m.UL) + [0, 0.25, 0], pick.get_corner(m.UR) + [0, 0.25, 0], color=YELLOW, stroke_width=2),
                         label("375 m", 22, YELLOW).next_to(pick, m.UP, buff=0.35))
        title = label("what VIIRS sees: a grid of pixels", 26, INK).move_to([-1.7, 2.75, 0])
        self.line("But there's a problem. From 824 kilometres up, VIIRS doesn't see trees or flames. It sees the ground as [a grid of squares "
                  "called pixels,] [each 375 metres across.]",
                  m.AnimationGroup(m.FadeIn(title), m.LaggedStart(*[m.FadeIn(g) for g in grid], lag_ratio=0.01, run_time=1.2)),
                  m.AnimationGroup(m.Create(box), m.FadeIn(dim_w)))
        area = m.VGroup(label("one pixel = 375 m × 375 m", 24, INK), label("= 14 hectares", 24, YELLOW), label("≈ 20 football pitches", 24, YELLOW)) \
            .arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.16).move_to([4.6, 1.2, 0])
        fire = m.Square(side_length=size * np.sqrt(P) * 1.6, stroke_width=0, fill_color=ORANGE, fill_opacity=1).move_to(pick.get_center() + [0.12, -0.08, 0])
        ring = m.Circle(radius=0.14, stroke_color=ORANGE, stroke_width=2.5).move_to(fire)
        fire_l = label("a small fire", 22, ORANGE).move_to([4.6, -0.4, 0])
        pointer = m.Arrow(fire_l.get_left(), ring.get_right(), buff=0.12, stroke_width=2.5, color=ORANGE, max_tip_length_to_length_ratio=0.12)
        self.line("One pixel covers [fourteen hectares,] about twenty football pitches. A fire burning inside it is usually [far smaller than that.]",
                  m.FadeIn(area, shift=0.1 * m.UP), m.AnimationGroup(m.FadeIn(fire), m.Create(ring), m.FadeIn(fire_l), m.GrowArrow(pointer)))
        names = m.VGroup(label("Michael Matson & Jeff Dozier, 1981", 24, INK), label("using a weather satellite's 3.7 µm channel", 22, DIM)) \
            .arrange(m.DOWN, buff=0.12).move_to([0, -2.1, 0])
        self.line("In 1981, two scientists, Michael Matson and Jeff Dozier, worked out [how to find fires smaller than a pixel.] Here's their idea.",
                  m.FadeIn(names, shift=0.1 * m.UP))
        self.clear_all(0.7)

        # the blend
        eq = m.MathTex(r"L", "=", r"p\,B(T_{\text{fire}})", "+", r"(1-p)\,B(T_{\text{ground}})", font_size=44).move_to([0, 2.75, 0])
        eq[2].set_color(C_FIRE)
        eq[4].set_color(C_WEATHER)
        self.line("The pixel's brightness is a blend: [the fire's share of the pixel, p, times the fire's glow,] "
                  "[plus the rest, one minus p, times the ground's glow.]",
                  m.AnimationGroup(m.Write(eq[:3])), m.Write(eq[3:]))
        pv = m.MathTex(r"p = \frac{1}{1000} \;\Rightarrow\; 141\ \text{m}^2", font_size=36, color=YELLOW).move_to([0, 1.7, 0])
        house = label("the floor of a small house", 22, DIM).next_to(pv, m.RIGHT, buff=0.4)
        self.line("Say the fire covers just [one thousandth] of the pixel: about a hundred and forty square metres, [the floor of a small house.]",
                  m.Write(pv), m.FadeIn(house))

        g11 = temp_grid(T11, np.random.default_rng(7)).move_to([-3.2, -0.65, 0])
        g4 = temp_grid(T4, np.random.default_rng(7)).move_to([3.2, -0.65, 0])
        t11 = label("seen at 11 µm (kelvin)", 24, ORANGE).next_to(g11, m.UP, buff=0.2)
        t4 = label("seen at 4 µm (kelvin)", 24, RED).next_to(g4, m.UP, buff=0.2)
        c11 = m.SurroundingRectangle(g11[12], color=YELLOW, buff=0.02, stroke_width=3)
        c4 = m.SurroundingRectangle(g4[12], color=YELLOW, buff=0.02, stroke_width=3)
        self.line("At eleven micrometres, the blend looks like a pixel at [302 kelvin:] just two degrees warmer than its neighbours. Easy to miss.",
                  m.AnimationGroup(m.FadeIn(t11), m.LaggedStart(*[m.FadeIn(c) for c in g11], lag_ratio=0.02), m.Create(c11)))
        self.line("But at four micrometres, the fire's glow is so strong that the same pixel looks like [350 kelvin:] fifty degrees warmer!",
                  m.AnimationGroup(m.FadeIn(t4), m.LaggedStart(*[m.FadeIn(c) for c in g4], lag_ratio=0.02), m.Create(c4)))
        rule = m.VGroup(label("a fire pixel:", 24, INK), label("much hotter at 4 µm than at 11 µm,", 24, YELLOW), label("and hotter than its neighbours", 24, YELLOW)) \
            .arrange(m.RIGHT, buff=0.2)
        self.play(m.FadeOut(pv), m.FadeOut(house), run_time=0.5)
        rule.scale_to_fit_width(min(rule.width, 12.2)).move_to([0, 1.75, 0])
        self.line("So the rule is simple: if a pixel is [much hotter at four micrometres than at eleven,] and [hotter than its neighbours,] it's probably a fire.",
                  m.AnimationGroup(m.FadeIn(rule[:2]), m.Indicate(g4[12], color=YELLOW, scale_factor=1.15)),
                  m.AnimationGroup(m.FadeIn(rule[2]), m.Indicate(m.VGroup(*g4[:12], *g4[13:]), color=BLUE, scale_factor=1.03)))
        self.clear_all(0.7)

        # VIIRS today
        head = label("VIIRS · 375 m fire product", 32, YELLOW).move_to([0, 1.9, 0])
        cmp_rows = m.VGroup(
            m.VGroup(label("compared with the older 750 m product:", 26, DIM)),
            m.VGroup(label("by day", 28, INK), label("≈ 3 × more fire pixels", 28, YELLOW)).arrange(m.RIGHT, buff=0.5),
            m.VGroup(label("at night", 28, INK), label("≈ 25 × more fire pixels", 28, YELLOW)).arrange(m.RIGHT, buff=0.5),
        ).arrange(m.DOWN, buff=0.35).move_to([0, 0.1, 0])
        src = label("Schroeder et al., 2014", 20, DIM).move_to([0, -1.55, 0])
        self.line("[VIIRS uses the same trick, just sharper.] Its 375-metre fire product finds [about three times more fire pixels by day,] "
                  "and [twenty-five times more at night,] than the older 750-metre one.",
                  m.AnimationGroup(m.FadeIn(head), m.FadeIn(cmp_rows[0]), m.FadeIn(src)),
                  m.FadeIn(cmp_rows[1], shift=0.1 * m.UP), m.FadeIn(cmp_rows[2], shift=0.1 * m.UP))
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
