"""Software A · Scene 4 — networks for beginners: IP addresses, ports, 0.0.0.0 vs 127.0.0.1, TCP handshake, an HTTP request."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from soft_common import *


class Network(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        router = box("Wi-Fi router / hotspot", col=C_NET, w=3.6, h=0.9).move_to([0, 2.3, 0])
        lap = box("laptop", "192.168.1.20", col=INK, w=2.8, h=1.0).move_to([-3.8, -0.2, 0])
        jet = box("Jetson", "192.168.1.50", col=GREEN, w=2.8, h=1.0).move_to([3.8, -0.2, 0])
        links = m.VGroup(m.DashedLine(router.get_bottom(), lap.get_top(), color=C_NET), m.DashedLine(router.get_bottom(), jet.get_top(), color=C_NET))
        self.line(
            "First, how do two computers find each other? When the laptop and the Jetson join [the same Wi-Fi network,] "
            "each gets [an I P address,] like a house number on a street.",
            m.AnimationGroup(m.FadeIn(router), m.FadeIn(lap), m.FadeIn(jet), m.Create(links)),
            m.AnimationGroup(m.Indicate(lap[1][1], color=YELLOW, scale_factor=1.3), m.Indicate(jet[1][1], color=YELLOW, scale_factor=1.3)),
        )
        ports = m.VGroup()
        for i, (num, what, col) in enumerate([("22", "SSH · remote login", C_SSH), ("5000", "web dashboard", C_HTTP)]):
            ports.add(m.VGroup(m.RoundedRectangle(width=1.0, height=0.55, corner_radius=0.08, color=col, stroke_width=2.5), mono(num, 22, col)))
            ports[-1][1].move_to(ports[-1][0])
            ports[-1].add(label(what, 18, col).next_to(ports[-1][0], m.RIGHT, buff=0.15))
        ports.arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.18).next_to(jet, m.DOWN, buff=0.35).shift(0.4 * m.RIGHT)
        self.line(
            "But one computer runs many programs. So each address has numbered doors called [ports.] On the Jetson, [door twenty-two] is for remote login, "
            "and [door five thousand] is our dashboard.",
            m.Indicate(jet, color=GREEN, scale_factor=1.05),
            m.FadeIn(ports[0], shift=0.1 * m.RIGHT),
            m.FadeIn(ports[1], shift=0.1 * m.RIGHT),
        )
        url = mono("http://192.168.1.50:5000", 30, C_HTTP).move_to([-3.2, -2.1, 0])
        brace = m.VGroup(m.Brace(url[7:19], m.DOWN, buff=0.06, color=C_NET), m.Brace(url[20:], m.DOWN, buff=0.06, color=C_HTTP))
        bl = m.VGroup(label("which computer", 16, C_NET).next_to(brace[0], m.DOWN, buff=0.04), label("which door", 16, C_HTTP).next_to(brace[1], m.DOWN, buff=0.04))
        self.line(
            "So a web address is really [a computer and a door:] this one means the Jetson, door five thousand.",
            m.AnimationGroup(m.Write(url), m.FadeIn(brace), m.FadeIn(bl)),
        )
        self.clear_all(0.7)

        # 0.0.0.0 vs 127.0.0.1
        t1 = m.VGroup(mono("host = 127.0.0.1", 28, RED), label("listen only to programs on this same computer", 22, INK), label("(\"localhost\": the laptop can't reach it)", 20, DIM)).arrange(m.DOWN, buff=0.12)
        t2 = m.VGroup(mono("host = 0.0.0.0", 28, GREEN), label("listen on every network connection", 22, INK), label("(the laptop on Wi-Fi can reach it)", 20, DIM)).arrange(m.DOWN, buff=0.12)
        pair = m.VGroup(t1, t2).arrange(m.RIGHT, buff=1.0).move_to([0, 1.5, 0])
        cfg = terminal(["web_dashboard:", "  host: \"0.0.0.0\"", "  port: 5000"], width=4.4, title="jetson/config.yaml", colors={1: GREEN, 2: C_HTTP}).move_to([0, -1.3, 0])
        self.line(
            "A server also chooses [who it listens to.] Bound to one two seven point zero point zero point one, it only hears programs on the same computer. "
            "Our dashboard is bound to [zero point zero point zero point zero,] meaning every network, which is [why the laptop can reach it.]",
            m.FadeIn(t1, shift=0.15 * m.UP),
            m.FadeIn(t2, shift=0.15 * m.UP),
            m.FadeIn(cfg, shift=0.15 * m.UP),
        )
        self.clear_all(0.7)

        # TCP handshake + HTTP request/response
        L, R = -4.2, 4.2
        cols = m.VGroup(m.Line([L, 2.6, 0], [L, -2.2, 0], color=FAINT), m.Line([R, 2.6, 0], [R, -2.2, 0], color=FAINT))
        heads = m.VGroup(label("laptop browser", 24, INK).move_to([L, 3.0, 0]), label("Jetson · door 5000", 24, GREEN).move_to([R, 3.0, 0]))
        msgs = [("SYN: can we talk?", L, R, 2.2, C_NET), ("SYN-ACK: yes, can you hear me?", R, L, 1.6, C_NET), ("ACK: yes!", L, R, 1.0, C_NET)]
        arrows = m.VGroup()
        for txt, a, b, y, col in msgs:
            ar = m.Arrow([a, y, 0], [b, y - 0.3, 0], buff=0.05, color=col, stroke_width=3, max_tip_length_to_length_ratio=0.03)
            arrows.add(m.VGroup(ar, label(txt, 20, col).next_to(ar.get_center(), m.UP, buff=0.12)))
        self.play(m.FadeIn(cols), m.FadeIn(heads), run_time=0.6)
        self.line(
            "When the browser opens that address, the two computers first shake hands, using [T C P,] the protocol that makes sure nothing gets lost: "
            "[can we talk?] [Yes, can you hear me?] [Yes!]",
            m.Indicate(heads, color=C_NET, scale_factor=1.03),
            m.GrowFromPoint(arrows[0], [L, 2.2, 0]),
            m.GrowFromPoint(arrows[1], [R, 1.6, 0]),
            m.GrowFromPoint(arrows[2], [L, 1.0, 0]),
        )
        req = m.VGroup(mono("GET /api/state HTTP/1.1", 20, C_HTTP), mono("Host: 192.168.1.50:5000", 20, DIM)).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.06)
        res = m.VGroup(mono("HTTP/1.1 200 OK", 20, GREEN), mono("Content-Type: application/json", 20, DIM), mono('{"nodes": {...}, "hub": {...}}', 20, C_JSON)).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.06)
        a1 = m.Arrow([L, 0.2, 0], [R, -0.1, 0], buff=0.05, color=C_HTTP, stroke_width=3, max_tip_length_to_length_ratio=0.03)
        a2 = m.Arrow([R, -0.9, 0], [L, -1.2, 0], buff=0.05, color=GREEN, stroke_width=3, max_tip_length_to_length_ratio=0.03)
        req.next_to(a1, m.UP, buff=0.05)
        res.next_to(a2, m.DOWN, buff=0.08)
        self.line(
            "Then they speak [H T T P,] the language of the web. The browser sends [a request:] get me the current state. "
            "The server sends back [a response:] two hundred, O K, and the data.",
            m.Wait(0.1),
            m.AnimationGroup(m.GrowArrow(a1), m.FadeIn(req)),
            m.AnimationGroup(m.GrowArrow(a2), m.FadeIn(res)),
        )
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
