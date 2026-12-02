"""Software B · Scene 8 — the whole journey from a sensor to a screen, and the series end card."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from soft_common import *


class Summary(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        chain = [("sensor → ESP32", "physics → a score", C_ANALOG), ("LoRa · 29 bytes", "across the hills", C_LORA), ("SPI → Python", "decode + CRC", C_SPI),
                 ("listener", "store · validate · alert", TEAL), ("POST /api/telemetry", "JSON to the server", C_HTTP), ("Flask + AI", "forest · GRU · limits", PURPLE),
                 ("GET /api/state", "every 2.5 s", C_HTTP), ("your browser", "the live dashboard", BLUE)]
        bxs = m.VGroup(*[box(a, b, col=c_, w=2.95, h=1.0, size=20) for a, b, c_ in chain])
        for b_, (x, y) in zip(bxs, [(-4.8, 2.3), (-1.6, 2.3), (1.6, 2.3), (4.8, 2.3), (4.8, 0.6), (1.6, 0.6), (-1.6, 0.6), (-4.8, 0.6)]):
            b_.move_to([x, y, 0])
        arrs = m.VGroup(*[flow_arrow(bxs[i].get_right(), bxs[i + 1].get_left()) for i in (0, 1, 2)], flow_arrow(bxs[3].get_bottom(), bxs[4].get_top()),
                        *[flow_arrow(bxs[i].get_left(), bxs[i + 1].get_right()) for i in (4, 5, 6)])
        ssh = m.VGroup(mono("ssh user@192.168.1.50", 20, C_SSH), label("·", 20, DIM), mono("ssh -L 5000:localhost:5000 …", 20, C_SSH), label("· or http://192.168.1.50:5000", 20, C_NET)).arrange(m.RIGHT, buff=0.2).move_to([0, -0.8, 0])
        self.line(
            "So here is the whole journey. [Physics becomes a score] on the node. [Twenty-nine bytes] cross the hills. [S P I and Python] decode them on the Jetson. "
            "The listener [stores and checks them,] then [posts them as J S O N.] [Flask and the A I] judge them. "
            "Every two and a half seconds, [your browser asks,] and [the dashboard updates.] And through it all, S S H keeps the laptop in control.",
            m.FadeIn(bxs[0]),
            m.AnimationGroup(m.GrowArrow(arrs[0]), m.FadeIn(bxs[1])),
            m.AnimationGroup(m.GrowArrow(arrs[1]), m.FadeIn(bxs[2])),
            m.AnimationGroup(m.GrowArrow(arrs[2]), m.FadeIn(bxs[3])),
            m.AnimationGroup(m.GrowArrow(arrs[3]), m.FadeIn(bxs[4])),
            m.AnimationGroup(m.GrowArrow(arrs[4]), m.FadeIn(bxs[5])),
            m.AnimationGroup(m.GrowArrow(arrs[5]), m.FadeIn(bxs[6])),
            m.AnimationGroup(m.GrowArrow(arrs[6]), m.FadeIn(bxs[7]), m.FadeIn(ssh)),
        )
        time_ = label("from a slope moving to a red banner on the screen: a few seconds", 24, YELLOW).move_to([0, -1.7, 0])
        self.line(
            "From the ground moving, to a red banner on a screen in the relief centre: [a few seconds,] with no internet at all.",
            m.FadeIn(time_, shift=0.15 * m.UP),
        )
        self.clear_all(0.7)
        card, bar = end_card("The Software · Part B · From the server to your screen", "Disaster Sentinel · sensors, radio, AI and software", C_HTTP)
        self.play(m.FadeIn(card[0], shift=0.2 * m.UP), m.Create(bar), run_time=1.0)
        self.play(m.FadeIn(card[1]), run_time=0.6)
        self.play(m.FadeIn(card[2]), run_time=0.6)
        self.wait(2.5)
        self.play(m.FadeOut(m.VGroup(card, bar)), run_time=1.2)
        self.wait(0.4)
