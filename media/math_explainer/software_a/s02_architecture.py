"""Software A · Scene 2 — the software architecture on one map: field → radio → two processes on the hub → outputs → laptop."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from soft_common import *


class Architecture(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        A = architecture()
        m.VGroup(*A.values()).scale(0.9, about_point=m.ORIGIN).shift(0.12 * m.UP)
        self.line(
            "Before the details, here's [the whole software system on one map.] On the left, [the field:] four nodes, each running its own C plus plus firmware. "
            "They have only one way to talk: [LoRa radio.]",
            m.FadeIn(A["hub"]),
            m.FadeIn(A["field"], shift=0.15 * m.RIGHT),
            m.AnimationGroup(m.FadeIn(A["radio"]), m.LaggedStart(*[m.Create(x) for x in A["lora"]], lag_ratio=0.15)),
        )
        self.line(
            "In the middle, [the hub:] a Jetson running Linux. Its radio chip hands every packet, over S P I, to [program one, the radio listener.] "
            "It [decodes] the bytes, [stores them in a small database,] and [judges the risk.]",
            m.Indicate(A["hub"][1], color=GREEN, scale_factor=1.05),
            m.AnimationGroup(m.FadeIn(A["spi"]), m.FadeIn(A["p1"][0]), m.FadeIn(A["p1"][1])),
            m.FadeIn(A["p1"][2][0], shift=0.1 * m.UP),
            m.FadeIn(A["p1"][2][1], shift=0.1 * m.UP),
            m.FadeIn(A["p1"][2][2], shift=0.1 * m.UP),
        )
        self.line(
            "Then it passes the packet to [program two, the web server,] with [one H T T P request.] The server holds the live state of every station, "
            "and runs [the A P I, the random forest and G R U, the safety limits,] and [the alarm pins.]",
            m.AnimationGroup(m.FadeIn(A["p2"][0]), m.FadeIn(A["p2"][1])),
            m.GrowFromPoint(A["post"], A["post"][0].get_start()),
            m.LaggedStart(*[m.FadeIn(x, shift=0.1 * m.UP) for x in A["p2"][2][:3]], m.FadeIn(A["p2"][3]), lag_ratio=0.2),
            m.FadeIn(A["p2"][2][3], shift=0.1 * m.UP),
        )
        out = A["outputs"]
        self.line(
            "Two kinds of output leave the hub: [text messages,] sent by the listener through a G S M module, and [the siren and strobe light,] "
            "switched by the web server.",
            m.AnimationGroup(m.FadeIn(out[0]), m.FadeIn(out[2]), m.GrowArrow(out[3]), m.FadeIn(out[4])),
            m.AnimationGroup(m.FadeIn(out[1]), m.GrowArrow(out[5]), m.FadeIn(out[6])),
        )
        acc = A["access"]
        self.line(
            "And on the right, [your laptop,] on the same Wi-Fi. It reaches the hub through two doors: [S S H, door twenty-two,] to control it, "
            "and [H T T P, door five thousand,] to view the dashboard, which asks the server for fresh data every two and a half seconds.",
            m.FadeIn(A["laptop"], shift=0.15 * m.LEFT),
            m.AnimationGroup(m.GrowFromCenter(acc[0]), m.FadeIn(acc[1])),
            m.AnimationGroup(m.GrowFromCenter(acc[2]), m.FadeIn(acc[3])),
        )
        why = m.VGroup(label("why two programs?", 22, YELLOW), label("each has one job · if the web server restarts, the radio keeps listening and storing", 18, INK)).arrange(m.RIGHT, buff=0.3)
        why.move_to([0, -1.95, 0])
        self.play(m.FadeIn(why, shift=0.1 * m.UP), run_time=0.6)
        self.line(
            "Why two programs instead of one? Each has [a single job.] If the web server restarts, the radio listener carries on receiving and storing, "
            "so [no packet is lost.] The rest of this episode walks through this map, piece by piece.",
            m.Indicate(m.VGroup(A["p1"][1], A["p2"][1]), color=YELLOW, scale_factor=1.06),
            m.Indicate(A["p1"][2][1], color=TEAL, scale_factor=1.15),
        )
        self.wait(0.5)
        self.clear_all(0.8)
        self.wait(0.3)
