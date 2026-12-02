"""Node POL4 · Scene 7 — the pollution node's chain, and the whole four-node network."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from nodes_common import *


class Summary(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        chain = [("hot tin dioxide", "→ resistance", C_ANALOG), ("ADC ÷ 4095 × 500", "→ AQI 250", YELLOW), ("gas score", "→ 0.80", C_ANALOG),
                 ("IR flash + scatter", "→ voltage", RED), ("(V − 0.9) × 200", "→ 145 µg/m³", YELLOW), ("dust score", "→ 0.80", C_ANALOG),
                 ("0.55 / 0.45 vote", "→ 0.80", ORANGE), ("screen + LoRa", "→ priority 0xFF", C_SPI)]
        boxes = m.VGroup()
        for a, b, c in chain:
            r = m.RoundedRectangle(width=2.75, height=0.95, corner_radius=0.12, stroke_color=c, stroke_width=2.5)
            boxes.add(m.VGroup(r, m.VGroup(label(a, 20, INK), label(b, 18, c)).arrange(m.DOWN, buff=0.05).move_to(r)))
        pos = [(-4.9, 1.7), (-1.8, 1.7), (1.3, 1.7), (-4.9, 0.0), (-1.8, 0.0), (1.3, 0.0), (4.6, 0.85), (4.6, -1.15)]
        for bx_, (x, y) in zip(boxes, pos):
            bx_.move_to([x, y, 0])

        def arr(a, b, d1, d2):
            return m.Arrow(a.get_critical_point(d1), b.get_critical_point(d2), buff=0.06, color=DIM, stroke_width=2.5, max_tip_length_to_length_ratio=0.25)

        arrows = m.VGroup(arr(boxes[0][0], boxes[1][0], m.RIGHT, m.LEFT), arr(boxes[1][0], boxes[2][0], m.RIGHT, m.LEFT),
                          arr(boxes[3][0], boxes[4][0], m.RIGHT, m.LEFT), arr(boxes[4][0], boxes[5][0], m.RIGHT, m.LEFT),
                          arr(boxes[2][0], boxes[6][0], m.RIGHT, m.LEFT), arr(boxes[5][0], boxes[6][0], m.RIGHT, m.LEFT),
                          arr(boxes[6][0], boxes[7][0], m.DOWN, m.UP))
        self.line(
            "So, the pollution node. [Gas] changes the resistance of hot tin dioxide, and becomes a number from zero to five hundred. "
            "[Dust] scatters a flash of infrared light, and a straight line turns volts into micrograms. "
            "[Two weighted scores] decide, and the result goes [to the screen and over the air.]",
            m.LaggedStart(m.FadeIn(boxes[0]), m.GrowArrow(arrows[0]), m.FadeIn(boxes[1]), m.GrowArrow(arrows[1]), m.FadeIn(boxes[2]), lag_ratio=0.3),
            m.LaggedStart(m.FadeIn(boxes[3]), m.GrowArrow(arrows[2]), m.FadeIn(boxes[4]), m.GrowArrow(arrows[3]), m.FadeIn(boxes[5]), lag_ratio=0.3),
            m.LaggedStart(m.GrowArrow(arrows[4]), m.GrowArrow(arrows[5]), m.FadeIn(boxes[6]), lag_ratio=0.3),
            m.LaggedStart(m.GrowArrow(arrows[6]), m.FadeIn(boxes[7]), lag_ratio=0.3),
        )
        self.clear_all(0.7)

        nodes = m.VGroup()
        for name, what, col in [("FLD1", "water level · rain", BLUE), ("SLD2", "tilt · soil water", ORANGE), ("FIR3", "flame · smoke · heat", RED), ("POL4", "gas · dust", PURPLE)]:
            c = m.Circle(0.7, color=col, stroke_width=3, fill_color=col, fill_opacity=0.12)
            nodes.add(m.VGroup(c, label(name, 24, col).move_to(c), label(what, 18, DIM).next_to(c, m.DOWN, buff=0.15)))
        nodes.arrange(m.RIGHT, buff=1.1).move_to([0, 1.6, 0])
        hub = m.VGroup(m.RoundedRectangle(width=3.0, height=0.9, corner_radius=0.15, color=GREEN, stroke_width=3), label("Jetson hub", 24, GREEN)).move_to([0, -1.0, 0])
        hub[1].move_to(hub[0])
        links = m.VGroup(*[m.DashedLine(n[0].get_bottom() + 0.45 * m.DOWN, hub[0].get_top(), color=C_LORA, stroke_width=2.5) for n in nodes])
        self.line(
            "And that completes the tour. [Four nodes,] each turning physics into a handful of numbers, [all speaking the same 29-byte language] over LoRa, "
            "to [one hub,] where the random forest and the G R U from parts four and five take over.",
            m.LaggedStart(*[m.FadeIn(n, shift=0.2 * m.UP) for n in nodes], lag_ratio=0.2),
            m.LaggedStart(*[m.Create(l_) for l_ in links], lag_ratio=0.15),
            m.FadeIn(hub, shift=0.2 * m.UP),
        )
        self.clear_all(0.7)
        card, bar = end_card("Node POL4 · How a machine smells the air", "The node series · flood · landslide · fire · pollution", PURPLE)
        self.play(m.FadeIn(card[0], shift=0.2 * m.UP), m.Create(bar), run_time=1.0)
        self.play(m.FadeIn(card[1]), run_time=0.6)
        self.play(m.FadeIn(card[2]), run_time=0.6)
        self.wait(2.5)
        self.play(m.FadeOut(m.VGroup(card, bar)), run_time=1.2)
        self.wait(0.4)
