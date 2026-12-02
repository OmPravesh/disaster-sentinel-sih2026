"""Part 5 · Scene 9 — series finale: the whole chain, four judges, and the alert."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from common import *


class Finale(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        steps = [("rain · river", "sensors", C_ANALOG, "1"), ("ESP32", "chip & buses", YELLOW, "1"), ("baseline · z", "node maths", ORANGE, "2"),
                 ("LoRa", "chirps · CRC", C_LORA, "3"), ("Jetson", "forest", TEAL, "4"), ("GRU", "forecast", PINK, "5")]
        boxes = m.VGroup()
        for a, b, c, p in steps:
            r = m.RoundedRectangle(width=1.9, height=1.15, corner_radius=0.12, stroke_color=c, stroke_width=2.5)
            t = m.VGroup(label(a, 19, INK), label(b, 20, c)).arrange(m.DOWN, buff=0.06).move_to(r)
            pt = label(f"part {p}", 18, DIM).next_to(r, m.DOWN, buff=0.08)
            boxes.add(m.VGroup(r, t, pt))
        boxes.arrange(m.RIGHT, buff=0.2).move_to([0, 1.6, 0])
        arrows = m.VGroup(*[m.Arrow(boxes[i][0].get_right(), boxes[i + 1][0].get_left(), buff=0.04, color=DIM, stroke_width=2.5, max_tip_length_to_length_ratio=0.35) for i in range(5)])
        self.line(
            "Let's put it all together. [From a raindrop on a metal plate, through the chip, the statistics, the radio, the forest, and the forecaster.]",
            m.LaggedStart(*[m.FadeIn(b, shift=0.15 * m.UP) for b in boxes], *[m.GrowArrow(a) for a in arrows], lag_ratio=0.15, run_time=3.0),
        )
        verdicts = m.VGroup(
            m.VGroup(label("node maths", 22, ORANGE), label("PRIORITY · 0.94", 22, RED)),
            m.VGroup(label("forest", 22, TEAL), label("safe · 97%", 22, GREEN)),
            m.VGroup(label("GRU", 22, PINK), label("rising · 4.53 m at +50 min", 22, ORANGE)),
            m.VGroup(label("hard limit", 22, INK), label("warning once below 4.5 m", 22, ORANGE)),
        )
        for v in verdicts:
            v.arrange(m.RIGHT, buff=0.4)
        verdicts.arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.25).move_to([0, -0.85, 0])
        self.line(
            "For our river at 4.73 metres: the node's maths raised [a priority flag.] The forest said [safe.] The G R U saw [a rise, just short of the line.] "
            "And at three centimetres a minute, within about eight minutes the water passes 4.5 metres, and [the hard limit] turns the hub to warning.",
            m.FadeIn(verdicts[0], shift=0.15 * m.RIGHT),
            m.FadeIn(verdicts[1], shift=0.15 * m.RIGHT),
            m.FadeIn(verdicts[2], shift=0.15 * m.RIGHT),
            m.FadeIn(verdicts[3], shift=0.15 * m.RIGHT),
        )
        self.clear_all(0.7)
        layers = m.VGroup(label("simple rules", 30, INK), label("statistics", 30, ORANGE), label("a forest of questions", 30, TEAL), label("a network with memory", 30, PINK))
        layers.arrange(m.DOWN, buff=0.25).move_to([0, 1.3, 0])
        brace = m.Brace(layers, m.DOWN, color=YELLOW)
        bl = label("each covers the others' blind spots", 24, YELLOW).next_to(brace, m.DOWN, buff=0.15)
        self.line(
            "No single judge is perfect. That's why the system [layers them:] simple rules, statistics, and two kinds of A I, [each covering the others' blind spots.]",
            m.LaggedStart(*[m.FadeIn(l_, shift=0.15 * m.UP) for l_ in layers], lag_ratio=0.25),
            m.AnimationGroup(m.GrowFromCenter(brace), m.FadeIn(bl)),
        )
        self.clear_all(0.7)
        alert = m.VGroup(label("siren", 30, RED), label("strobe light", 30, ORANGE), label("SMS to phones", 30, YELLOW)).arrange(m.RIGHT, buff=1.0).move_to([0, 0.7, 0])
        rings = m.VGroup(*[m.Circle(radius=0.5 + 0.35 * k, color=RED, stroke_width=3, stroke_opacity=1 - 0.25 * k).move_to(alert[0]) for k in range(3)])
        self.line(
            "And when they agree that danger is coming, the hub [sounds the siren, flashes the strobe, and sends text messages,] "
            "minutes before anyone could have seen it coming.",
            m.AnimationGroup(m.LaggedStart(*[m.FadeIn(a, scale=1.2) for a in alert], lag_ratio=0.3), m.LaggedStart(*[m.Create(r) for r in rings], lag_ratio=0.2)),
        )
        self.clear_all(0.7)

        t1 = serif("Disaster Sentinel", 60)
        bar = m.Line(m.LEFT, m.RIGHT, color=YELLOW, stroke_width=2)
        bar.width = t1.width + 0.6
        parts = m.VGroup(*[label(t, 22, c) for t, c in [("1 · How a machine feels the world", YELLOW), ("2 · How a machine notices something is wrong", ORANGE),
                                                         ("3 · How 29 bytes cross the mountains", C_LORA), ("4 · How a forest of questions makes a decision", TEAL),
                                                         ("5 · How a network learns to see the future", PINK)]]).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.16)
        g = m.VGroup(t1, bar, parts).arrange(m.DOWN, buff=0.35).move_to([0, 0.5, 0])
        self.line(
            "That's Disaster Sentinel: [from a drop of rain on a metal plate, to a warning on a phone.] Thanks for watching.",
            m.AnimationGroup(m.FadeIn(t1, shift=0.2 * m.UP), m.Create(bar), m.LaggedStart(*[m.FadeIn(p) for p in parts], lag_ratio=0.15)),
        )
        self.wait(2.5)
        self.play(m.FadeOut(g), run_time=1.4)
        self.wait(0.4)
