"""Part 4 · Scene 1 — the hub's question: Safe, Warning or Hazardous?"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from common import *


class Intro(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        jet = chip2d("Jetson Orin Nano", 3.4, 2.0, color=GREEN, sub="the AI hub").move_to([0, 0.6, 0])
        pk = m.VGroup(*[m.Rectangle(width=0.22, height=0.32, stroke_color=FAINT, stroke_width=1, fill_color=CHIP, fill_opacity=1) for _ in range(29)]).arrange(m.RIGHT, buff=0.01)
        pk[0].set_stroke(RED, 2)
        pk.move_to([-5.0, 2.6, 0]).scale(0.8)
        self.play(m.FadeIn(jet), run_time=0.7)
        self.line(
            "The packet has arrived. [The Jetson hub] now holds a fresh reading from the river, and it has to answer one question.",
            m.AnimationGroup(m.FadeIn(pk), pk.animate(run_time=1.6, path_arc=-0.6).move_to(jet.get_center()).scale(0.4).set_opacity(0)),
        )
        tiers = m.VGroup(*[m.VGroup(m.RoundedRectangle(width=2.6, height=0.9, corner_radius=0.14, stroke_color=c, stroke_width=3), label(t, 30, c))
                           for t, c in [("Safe", GREEN), ("Warning", ORANGE), ("Hazardous", RED)]])
        for t in tiers:
            t[1].move_to(t[0])
        tiers.arrange(m.RIGHT, buff=0.5).move_to([0, -1.35, 0])
        arrows = m.VGroup(*[m.Arrow(jet.get_bottom(), t.get_top(), buff=0.12, color=DIM, stroke_width=2.5) for t in tiers])
        self.line(
            "Is this river [safe,] does it need [a warning,] or is it [hazardous?]",
            m.AnimationGroup(m.GrowArrow(arrows[0]), m.FadeIn(tiers[0], shift=0.2 * m.DOWN)),
            m.AnimationGroup(m.GrowArrow(arrows[1]), m.FadeIn(tiers[1], shift=0.2 * m.DOWN)),
            m.AnimationGroup(m.GrowArrow(arrows[2]), m.FadeIn(tiers[2], shift=0.2 * m.DOWN)),
        )
        self.clear_all(0.7)

        two = m.VGroup(
            m.VGroup(label("Random Forest", 32, TEAL), label("judges the moment", 24, INK), label("part 4 · today", 20, DIM)).arrange(m.DOWN, buff=0.15),
            m.VGroup(label("GRU network", 32, PINK), label("forecasts the next hour", 24, INK), label("part 5", 20, DIM)).arrange(m.DOWN, buff=0.15),
        ).arrange(m.RIGHT, buff=2.2).move_to([0, 0.6, 0])
        boxes = m.VGroup(*[m.SurroundingRectangle(g, color=c, buff=0.35, corner_radius=0.15) for g, c in zip(two, [TEAL, PINK])])
        self.line(
            "The hub uses two kinds of A I. [A Random Forest,] that judges this exact moment, and [a neural network,] that forecasts the next hour. "
            "Today: [the forest.]",
            m.AnimationGroup(m.Create(boxes[0]), m.FadeIn(two[0])),
            m.AnimationGroup(m.Create(boxes[1]), m.FadeIn(two[1])),
            m.AnimationGroup(m.Indicate(two[0], color=TEAL, scale_factor=1.06), two[1].animate.set_opacity(0.3), boxes[1].animate.set_stroke(opacity=0.3)),
        )
        self.clear_all(0.7)
        card = section_title("PART 4", "How a forest of questions makes a decision", color=TEAL).move_to(m.ORIGIN)
        self.play(m.FadeIn(card, shift=0.2 * m.UP), run_time=1.2)
        self.wait(1.4)
        self.play(m.FadeOut(card), run_time=0.8)
        self.wait(0.3)
