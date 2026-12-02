"""Software A · Scene 8 — the path so far, and a bridge to part B."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from soft_common import *


class Summary(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        chain = [("SX1278 radio", "433 MHz · sync word F3", C_LORA), ("SPI · /dev/spidev0.0", "two-byte register reads", C_SPI),
                 ("29 bytes", "struct.unpack + CRC", YELLOW), ("JSON", "names and values", C_JSON),
                 ("main.py pipeline", "store · validate · alert", TEAL), ("HTTP POST", "localhost:5000/api/telemetry", C_HTTP)]
        bxs = m.VGroup(*[box(a, b, col=c_, w=3.6, h=1.0, size=22) for a, b, c_ in chain])
        for b_, (x, y) in zip(bxs, [(-4.2, 2.1), (0, 2.1), (4.2, 2.1), (4.2, 0.4), (0, 0.4), (-4.2, 0.4)]):
            b_.move_to([x, y, 0])
        arrs = m.VGroup(flow_arrow(bxs[0].get_right(), bxs[1].get_left()), flow_arrow(bxs[1].get_right(), bxs[2].get_left()),
                        flow_arrow(bxs[3].get_left(), bxs[4].get_right()), flow_arrow(bxs[4].get_left(), bxs[5].get_right()),
                        flow_arrow(bxs[2].get_bottom(), bxs[3].get_top()))
        ssh = m.VGroup(label("and from the laptop:", 22, DIM), mono("ssh user@192.168.1.50", 22, C_SSH), label("or a tunnel:", 20, DIM), mono("ssh -L 5000:localhost:5000 …", 22, C_SSH)).arrange(m.RIGHT, buff=0.25).move_to([0, -1.25, 0])
        self.line(
            "So far: [radio waves] become bytes in the chip, [S P I] carries them into Linux, [struct] turns them into numbers, [J S O N] gives them names, "
            "the listener [stores and checks them,] and [one H T T P request] hands them to the web server. And from the laptop, [S S H] lets us control it all, securely.",
            m.FadeIn(bxs[0]),
            m.AnimationGroup(m.GrowArrow(arrs[0]), m.FadeIn(bxs[1])),
            m.AnimationGroup(m.GrowArrow(arrs[1]), m.FadeIn(bxs[2])),
            m.AnimationGroup(m.Create(arrs[4]), m.FadeIn(bxs[3])),
            m.AnimationGroup(m.GrowArrow(arrs[2]), m.FadeIn(bxs[4])),
            m.AnimationGroup(m.GrowArrow(arrs[3]), m.FadeIn(bxs[5])),
            m.FadeIn(ssh, shift=0.15 * m.UP),
        )
        self.clear_all(0.7)
        nxt = m.VGroup(label("next · part B", 32, C_HTTP), label("the web server, its API, and the live dashboard", 24, DIM)).arrange(m.DOWN, buff=0.2).move_to([0, 0.6, 0])
        self.line(
            "In part B, we follow that request into [the web server:] the A P I, the A I running on every packet, "
            "and [the dashboard] that turns it all into something a person can read in a glance.",
            m.FadeIn(nxt[0], shift=0.2 * m.UP),
            m.FadeIn(nxt[1]),
        )
        self.clear_all(0.7)
        card, bar = end_card("The Software · Part A · From radio waves to a web server", "Next — Part B · From the server to your screen", GREEN)
        self.play(m.FadeIn(card[0], shift=0.2 * m.UP), m.Create(bar), run_time=1.0)
        self.play(m.FadeIn(card[1]), run_time=0.6)
        self.play(m.FadeIn(card[2]), run_time=0.6)
        self.wait(2.5)
        self.play(m.FadeOut(m.VGroup(card, bar)), run_time=1.2)
        self.wait(0.4)
