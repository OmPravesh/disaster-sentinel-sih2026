"""Part 3 · Scene 1 — the problem: 29 bytes, five kilometres, fifty milliwatts."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from common import *

PKT = "FF 46 4C 44 31 01 9A 99 EC 43 5E 52 B8 1E 3F 63 CD 0C 7C 44 58 5E 02 60 D2 04 B7 65 0D".split()


class Intro(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        cells = m.VGroup()
        for i, b in enumerate(PKT):
            sq = m.Rectangle(width=0.42, height=0.6, stroke_color=RED if i == 0 else FAINT, stroke_width=1.5, fill_color=CHIP, fill_opacity=1)
            cells.add(m.VGroup(sq, mono(b, 17, RED if i == 0 else INK).move_to(sq)))
        cells.arrange(m.RIGHT, buff=0.02).move_to([0, 0.6, 0])
        cap = label("the priority packet from part 2 · 29 bytes", 24, DIM).next_to(cells, m.UP, buff=0.35)
        self.line(
            "At the end of part two, the flood node had built [a 29-byte priority packet.]",
            m.AnimationGroup(m.FadeIn(cap), m.LaggedStart(*[m.FadeIn(c, shift=0.1 * m.UP) for c in cells], lag_ratio=0.03)),
        )
        self.play(m.FadeOut(cells, shift=0.3 * m.UP), m.FadeOut(cap), run_time=0.8)

        # the valley: node on the left, hub on the right
        ridge = m.VMobject(stroke_color="#5f6b5a", stroke_width=3, fill_color="#1d2620", fill_opacity=1).set_points_smoothly(
            [[-6.3, -1.6, 0], [-5.2, -1.0, 0], [-3.8, -0.4, 0], [-2.2, 0.9, 0], [-0.8, 1.6, 0], [0.6, 1.1, 0], [2.0, 0.2, 0], [3.4, -0.5, 0], [5.0, -1.0, 0], [6.3, -1.4, 0]])
        ground = m.Polygon([-6.3, -1.6, 0], *[ridge.point_from_proportion(a) for a in np.linspace(0, 1, 80)], [6.3, -1.4, 0], [6.3, -2.2, 0], [-6.3, -2.2, 0],
                           stroke_width=0, fill_color="#1d2620", fill_opacity=1)
        node = m.VGroup(m.Line([-5.4, -1.0, 0], [-5.4, 0.1, 0], color="#cfd6df", stroke_width=4),
                        m.RoundedRectangle(width=0.5, height=0.35, corner_radius=0.05, fill_color="#e9edf2", fill_opacity=1, stroke_width=0).move_to([-5.4, 0.2, 0]))
        hub = m.RoundedRectangle(width=0.9, height=0.6, corner_radius=0.06, fill_color="#3a4250", fill_opacity=1, stroke_color=GREEN, stroke_width=2).move_to([5.3, -0.75, 0])
        t_node = label("FLD1", 22, BLUE).next_to(node, m.UP, buff=0.12)
        t_hub = label("Jetson hub", 22, GREEN).next_to(hub, m.UP, buff=0.12)
        dist = m.DoubleArrow([-5.4, -2.0, 0], [5.3, -2.0, 0], buff=0, color=YELLOW, stroke_width=3, max_tip_length_to_length_ratio=0.02)
        dl = label("≈ 5 km", 26, YELLOW).next_to(dist, m.UP, buff=0.08)
        self.play(m.FadeIn(ground), m.Create(ridge), run_time=1.0)
        self.line(
            "Now it has to reach the hub, [five kilometres away,] across a valley. "
            "[No mobile network. No internet. No cables.]",
            m.AnimationGroup(m.FadeIn(node), m.FadeIn(t_node), m.FadeIn(hub), m.FadeIn(t_hub), m.GrowFromCenter(dist), m.FadeIn(dl)),
            m.LaggedStart(*[m.FadeIn(label(t, 22, RED).move_to([x, 2.2, 0]), shift=0.2 * m.DOWN) for t, x in [("✕ mobile", 1.4), ("✕ internet", 3.2), ("✕ cables", 5.0)]], lag_ratio=0.3),
        )
        rings = m.VGroup(*[m.Arc(radius=0.3 + 0.35 * k, start_angle=-0.5, angle=1.0, color=C_LORA, stroke_width=3).move_arc_center_to([-5.4, 0.2, 0]) for k in range(4)])
        mw = m.MathTex(r"17\,\text{dBm} = 50\,\text{mW}", font_size=40, color=C_LORA).move_to([-1.0, 2.9, 0]).align_to([0.0, 0, 0], m.LEFT)
        led = label("about the power of one small LED", 22, DIM).next_to(mw, m.DOWN, buff=0.15).align_to(mw, m.LEFT)
        self.line(
            "Just a radio, sending [fifty milliwatts.] About the power of [one small LED.]",
            m.AnimationGroup(m.LaggedStart(*[m.Create(r) for r in rings], lag_ratio=0.2), m.Write(mw)),
            m.FadeIn(led),
        )
        self.clear_all(0.8)

        ideas = m.VGroup(*[m.VGroup(label(n, 34, c), label(t, 24, INK)).arrange(m.RIGHT, buff=0.35) for n, t, c in
                           [("1", "how radio waves fade with distance", BLUE), ("2", "how LoRa hears signals weaker than noise", C_LORA), ("3", "how the hub checks every byte", PURPLE)]])
        ideas.arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.45).move_to([0, 0.4, 0])
        self.line(
            "How can so little power travel so far? We need [three ideas:] [how radio waves fade,] [how LoRa hears signals weaker than the noise,] "
            "[and how the hub checks every byte.]",
            m.Wait(0.1),
            m.FadeIn(ideas[0], shift=0.2 * m.RIGHT),
            m.FadeIn(ideas[1], shift=0.2 * m.RIGHT),
            m.FadeIn(ideas[2], shift=0.2 * m.RIGHT),
        )
        self.play(m.FadeOut(ideas), run_time=0.6)
        card = section_title("PART 3", "How 29 bytes cross the mountains", color=C_LORA).move_to(m.ORIGIN)
        self.play(m.FadeIn(card, shift=0.2 * m.UP), run_time=1.2)
        self.wait(1.4)
        self.play(m.FadeOut(card), run_time=0.8)
        self.wait(0.3)
