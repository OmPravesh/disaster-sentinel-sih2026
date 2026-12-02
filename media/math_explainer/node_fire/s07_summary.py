"""Node FIR3 · Scene 7 — the fire node's loop, its three numbers, and a bridge to the landslide node."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from nodes_common import *


class Summary(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        chain = [("infrared", "Planck · Wien", RED), ("photo-transistor", "→ voltage", C_ANALOG), ("ADC 0–4095", "→ flame 0.875", YELLOW),
                 ("tin dioxide", "→ resistance", C_ANALOG), ("divider", "→ smoke 0.70", YELLOW), ("BME280 + filter", "→ heat 0.5", TEAL),
                 ("weighted vote", "→ 0.7475", ORANGE), ("LoRa", "→ priority 0xFF", C_LORA)]
        boxes = m.VGroup()
        for a, b, c in chain:
            r = m.RoundedRectangle(width=2.75, height=0.95, corner_radius=0.12, stroke_color=c, stroke_width=2.5)
            boxes.add(m.VGroup(r, m.VGroup(label(a, 21, INK), label(b, 18, c)).arrange(m.DOWN, buff=0.05).move_to(r)))
        boxes.arrange_in_grid(rows=2, cols=4, buff=(0.35, 0.6)).move_to([0, 0.8, 0])
        arrows = m.VGroup(*[m.Arrow(boxes[i][0].get_right(), boxes[i + 1][0].get_left(), buff=0.04, color=DIM, stroke_width=2.5, max_tip_length_to_length_ratio=0.3)
                            for i in (0, 1, 2, 4, 5, 6)])
        self.line(
            "So, the fire node. [Infrared light] becomes a current, then a voltage, then a flame score. [Smoke] changes the resistance of hot tin dioxide. "
            "[Heat] is measured, smoothed and scaled. And [one weighted vote] decides whether to shout.",
            m.LaggedStart(*[m.FadeIn(b) for b in boxes[:3]], *[m.GrowArrow(a) for a in arrows[:2]], lag_ratio=0.25),
            m.LaggedStart(*[m.FadeIn(b) for b in boxes[3:5]], m.GrowArrow(arrows[2]), lag_ratio=0.25),
            m.FadeIn(boxes[5]),
            m.LaggedStart(m.GrowArrow(arrows[3]), m.FadeIn(boxes[6]), m.GrowArrow(arrows[4]), m.FadeIn(boxes[7]), lag_ratio=0.3),
        )
        self.clear_all(0.7)
        nxt = m.VGroup(label("next node:  SLD2 · landslide", 32, ORANGE), label("tilt sensors, soil moisture, and gravity", 24, DIM)).arrange(m.DOWN, buff=0.2).move_to([0, 0.6, 0])
        self.line(
            "Next, we climb the slopes, to [the landslide node:] how a machine feels the ground [tilting,] using gravity, and how it measures [water inside the soil.]",
            m.FadeIn(nxt[0], shift=0.2 * m.UP),
            m.FadeIn(nxt[1]),
            m.Indicate(nxt[1], color=ORANGE, scale_factor=1.04),
        )
        self.clear_all(0.7)
        card, bar = end_card("Node FIR3 · How a machine senses fire", "Next — Node SLD2 · How a machine feels the ground move", RED)
        self.play(m.FadeIn(card[0], shift=0.2 * m.UP), m.Create(bar), run_time=1.0)
        self.play(m.FadeIn(card[1]), run_time=0.6)
        self.play(m.FadeIn(card[2]), run_time=0.6)
        self.wait(2.5)
        self.play(m.FadeOut(m.VGroup(card, bar)), run_time=1.2)
        self.wait(0.4)
