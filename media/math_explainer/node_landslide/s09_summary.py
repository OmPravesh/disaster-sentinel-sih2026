"""Node SLD2 · Scene 9 — the landslide node's chain, and a bridge to the pollution node."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from nodes_common import *


class Summary(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        chain = [("water in the pores", "→ less friction", BLUE), ("proof mass + springs", "→ capacitance", C_I2C), ("6 bytes ÷ 4096", "→ g in x, y, z", YELLOW),
                 ("atan2 + smoothing", "→ tilt 0.80", YELLOW), ("blade capacitor", "→ moisture 0.80", C_ANALOG), ("BME280, bus 1", "→ pressure 0.60", TEAL),
                 ("weighted vote", "→ 0.76", ORANGE), ("LoRa", "→ priority 0xFF", C_LORA)]
        boxes = m.VGroup()
        for a, b, c in chain:
            r = m.RoundedRectangle(width=2.95, height=0.95, corner_radius=0.12, stroke_color=c, stroke_width=2.5)
            boxes.add(m.VGroup(r, m.VGroup(label(a, 20, INK), label(b, 18, c)).arrange(m.DOWN, buff=0.05).move_to(r)))
        boxes.arrange_in_grid(rows=2, cols=4, buff=(0.35, 0.6)).move_to([0, 0.8, 0])
        arrows = m.VGroup(*[m.Arrow(boxes[i][0].get_right(), boxes[i + 1][0].get_left(), buff=0.04, color=DIM, stroke_width=2.5, max_tip_length_to_length_ratio=0.3)
                            for i in (1, 2, 4, 5, 6)])
        self.line(
            "So, the landslide node. [Water in the soil] weakens the friction that holds a slope. [A tiny mass on springs] feels gravity, "
            "and [a little trigonometry] turns it into a tilt. [A blade capacitor] measures the water, the air pressure warns of storms, "
            "and [one weighted vote] decides when to shout.",
            m.FadeIn(boxes[0]),
            m.LaggedStart(m.FadeIn(boxes[1]), m.GrowArrow(arrows[0]), m.FadeIn(boxes[2]), lag_ratio=0.3),
            m.LaggedStart(m.GrowArrow(arrows[1]), m.FadeIn(boxes[3]), lag_ratio=0.3),
            m.LaggedStart(m.FadeIn(boxes[4]), m.GrowArrow(arrows[2]), m.FadeIn(boxes[5]), lag_ratio=0.3),
            m.LaggedStart(m.GrowArrow(arrows[3]), m.FadeIn(boxes[6]), m.GrowArrow(arrows[4]), m.FadeIn(boxes[7]), lag_ratio=0.3),
        )
        self.clear_all(0.7)
        nxt = m.VGroup(label("next node:  POL4 · air pollution", 32, PURPLE), label("gas sensors, dust, and an infrared LED", 24, DIM)).arrange(m.DOWN, buff=0.2).move_to([0, 0.6, 0])
        self.line(
            "Next, we come down to the city, to [the pollution node:] how a machine smells harmful gases, and how it measures [dust in the air] with a flash of light.",
            m.FadeIn(nxt[0], shift=0.2 * m.UP),
            m.AnimationGroup(m.FadeIn(nxt[1]), m.Indicate(nxt[1], color=PURPLE, scale_factor=1.04)),
        )
        self.clear_all(0.7)
        card, bar = end_card("Node SLD2 · How a machine feels the ground move", "Next — Node POL4 · How a machine smells the air", ORANGE)
        self.play(m.FadeIn(card[0], shift=0.2 * m.UP), m.Create(bar), run_time=1.0)
        self.play(m.FadeIn(card[1]), run_time=0.6)
        self.play(m.FadeIn(card[2]), run_time=0.6)
        self.wait(2.5)
        self.play(m.FadeOut(m.VGroup(card, bar)), run_time=1.2)
        self.wait(0.4)
