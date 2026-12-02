"""Software A · Scene 2 — what a Jetson is: ESP32 vs Jetson, why compute at the edge, CPU vs GPU intuition."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from soft_common import *


class Jetson(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        rows = [("", "ESP32 node", "Jetson Orin Nano hub"),
                ("processor", "2 cores · 240 MHz", "6 Arm cores + 1024-core GPU"),
                ("memory", "520 KB", "8 GB"),
                ("software", "one program, forever", "full Linux: many programs"),
                ("power", "under a watt", "about 7 to 25 watts")]
        tbl = m.VGroup()
        for i, (a, b, c) in enumerate(rows):
            col = DIM if i else INK
            tbl.add(m.VGroup(label(a, 22, DIM), label(b, 24, ORANGE if i == 0 else INK), label(c, 24, GREEN if i == 0 else INK)))
        for r in tbl:
            r[0].move_to([-4.6, 0, 0]); r[1].move_to([-1.2, 0, 0]); r[2].move_to([3.4, 0, 0])
        for i, r in enumerate(tbl):
            r.shift((2.6 - 0.75 * i) * m.UP)
        lines = m.VGroup(*[m.Line([-6.0, 2.6 - 0.75 * i - 0.37, 0], [6.0, 2.6 - 0.75 * i - 0.37, 0], color=FAINT, stroke_width=1) for i in range(4)])
        self.line(
            "The nodes run on [an E S P thirty two:] a tiny chip, perfect for reading sensors forever on a little battery. "
            "The hub is different. It's [an Nvidia Jetson Orin Nano,] a small but complete computer.",
            m.AnimationGroup(m.FadeIn(tbl[0][1]), m.FadeIn(lines)),
            m.FadeIn(tbl[0][2]),
        )
        self.line(
            "Compare them. [Six processor cores instead of two,] plus a graphics processor with over a thousand small cores. "
            "[Eight gigabytes of memory instead of half a megabyte:] about sixteen thousand times more. "
            "And instead of one program running forever, [a full Linux operating system,] like a laptop.",
            m.FadeIn(tbl[1], shift=0.1 * m.UP),
            m.FadeIn(tbl[2], shift=0.1 * m.UP),
            m.AnimationGroup(m.FadeIn(tbl[3], shift=0.1 * m.UP), m.FadeIn(tbl[4], shift=0.1 * m.UP)),
        )
        ratio = m.MathTex(r"\frac{8\ \text{GB}}{520\ \text{KB}} = \frac{8 \times 1024 \times 1024\ \text{KB}}{520\ \text{KB}} \approx 16{,}000", font_size=34, color=YELLOW).move_to([0, -1.55, 0])
        self.play(m.Write(ratio), run_time=1.4)
        self.wait(0.8)
        self.clear_all(0.7)

        # why a computer at the edge
        jobs = [("receive radio packets", C_LORA), ("decode + check every byte", C_JSON), ("random forest + GRU", PURPLE),
                ("store history in a database", TEAL), ("serve the web dashboard", C_HTTP), ("sound sirens, send SMS", RED)]
        cards = m.VGroup(*[box(t, col=c_, w=3.7, h=0.85, size=22) for t, c_ in jobs]).arrange_in_grid(rows=3, cols=2, buff=(0.5, 0.3)).move_to([0, 0.9, 0])
        no_net = m.VGroup(label("no internet needed", 26, GREEN), label("the decisions are made right at the relief centre", 20, DIM)).arrange(m.DOWN, buff=0.1).move_to([0, -1.55, 0])
        self.line(
            "Why such a powerful hub? Because it has many jobs at once: [receive radio packets, decode them,] [run the A I,] "
            "[keep a history, serve the dashboard,] and [sound the alarm.]",
            m.LaggedStart(*[m.FadeIn(c_) for c_ in cards[:2]], lag_ratio=0.3),
            m.FadeIn(cards[2]),
            m.LaggedStart(*[m.FadeIn(c_) for c_ in cards[3:5]], lag_ratio=0.3),
            m.FadeIn(cards[5]),
        )
        self.line(
            "And it does all of this [without the internet.] In a disaster, the mobile network is often the first thing to fail, "
            "so the thinking happens right at the edge, next to the people who need the warning.",
            m.FadeIn(no_net, shift=0.15 * m.UP),
        )
        self.clear_all(0.7)

        # CPU vs GPU intuition
        ttl = label("one GRU step: a 64 × 64 grid of multiply-adds = 4,096 small sums", 24, INK).move_to([0, 3.0, 0])
        n = 16
        grid = m.VGroup(*[m.Square(0.14, stroke_width=0.6, stroke_color=FAINT, fill_color=CHIP, fill_opacity=1) for _ in range(n * n)]).arrange_in_grid(rows=n, cols=n, buff=0.03)
        gA = grid.copy().move_to([-3.3, 0.3, 0])
        gB = grid.copy().move_to([3.3, 0.3, 0])
        la = m.VGroup(label("CPU core", 24, ORANGE), label("one after another", 20, DIM)).arrange(m.DOWN, buff=0.08).next_to(gA, m.UP, buff=0.2)
        lb = m.VGroup(label("GPU", 24, GREEN), label("1024 at a time", 20, DIM)).arrange(m.DOWN, buff=0.08).next_to(gB, m.UP, buff=0.2)
        self.play(m.FadeIn(ttl), m.FadeIn(gA), m.FadeIn(gB), m.FadeIn(la), m.FadeIn(lb), run_time=0.8)
        cpu = m.LaggedStart(*[c_.animate.set_fill(ORANGE) for c_ in gA[:64]], lag_ratio=0.15, run_time=3.0)
        gpu = m.LaggedStart(*[m.AnimationGroup(*[c_.animate.set_fill(GREEN) for c_ in gB[k * 64:(k + 1) * 64]]) for k in range(4)], lag_ratio=1.0, run_time=1.2)
        self.line(
            "The A I is mostly multiplication. One step of our G R U is like a grid of four thousand small multiply-adds. "
            "[A processor core works through them one after another.] [A graphics processor does a thousand at once.]",
            cpu,
            gpu,
        )
        honest = m.VGroup(label("today our GRU is small: the server runs it on the CPU in milliseconds", 22, YELLOW),
                          label("the GPU is headroom for bigger models, or cameras later", 20, DIM)).arrange(m.DOWN, buff=0.1).move_to([0, -2.0, 0])
        self.line(
            "To be honest, our models are small enough that [the server currently runs them on the processor,] in a few milliseconds. "
            "The graphics processor is spare power, room to grow.",
            m.FadeIn(honest, shift=0.15 * m.UP),
        )
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
