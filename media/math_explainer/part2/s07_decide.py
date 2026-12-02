"""Part 2 · Scene 7 — decide and send: the priority packet, faster reports, and why the maths beats a fixed rule."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from common import *

# the real 29-byte SentinelPacket for this example (struct layout and CRC-16/CCITT from packet_format.h)
PKT = "FF 46 4C 44 31 01 9A 99 EC 43 5E 52 B8 1E 3F 63 CD 0C 7C 44 58 5E 02 60 D2 04 B7 65 0D".split()
FIELDS = [(0, 1, "header", RED), (1, 5, "node ID", INK), (5, 6, "type", DIM), (6, 10, "L1 raw", BLUE), (10, 11, "L1", BLUE),
          (11, 15, "L2 raw", C_ANALOG), (15, 16, "L2", C_ANALOG), (16, 20, "L3 raw", TEAL), (20, 21, "L3", TEAL), (21, 22, "S", YELLOW),
          (22, 23, "rate", ORANGE), (23, 24, "batt", DIM), (24, 26, "seq", DIM), (26, 28, "CRC", PURPLE), (28, 29, "end", DIM)]


class Decide(Narrated, m.Scene):
    def construct(self):
        self.setup_look()

        # the decision
        s = m.MathTex(r"S = 0.94 \ \ge\ 0.70", font_size=56, color=YELLOW).move_to([0, 2.4, 0])
        hdr_n = m.VGroup(m.RoundedRectangle(width=1.6, height=1.0, corner_radius=0.1, stroke_color=DIM, stroke_width=2.5), mono("0xAA", 34, DIM))
        hdr_p = m.VGroup(m.RoundedRectangle(width=1.6, height=1.0, corner_radius=0.1, stroke_color=RED, stroke_width=3), mono("0xFF", 34, RED))
        for g in (hdr_n, hdr_p):
            g[1].move_to(g[0])
        hdr_n.move_to([-2.2, 0.6, 0])
        hdr_p.move_to([2.2, 0.6, 0])
        l_n = label("normal packet", 22, DIM).next_to(hdr_n, m.DOWN, buff=0.2)
        l_p = label("priority packet", 22, RED).next_to(hdr_p, m.DOWN, buff=0.2)
        arr = m.Arrow(hdr_n.get_right(), hdr_p.get_left(), buff=0.25, color=YELLOW, stroke_width=4)
        self.line(
            "Last step: [decide.] If the combined score reaches 0.7, the packet becomes a priority packet. "
            "Its first byte changes from [hex double A,] to [hex double F.]",
            m.Write(s),
            m.AnimationGroup(m.FadeIn(hdr_n), m.FadeIn(l_n)),
            m.AnimationGroup(m.GrowArrow(arr), m.FadeIn(hdr_p), m.FadeIn(l_p)),
        )
        self.clear_all(0.7)

        # the 29 bytes
        cells = m.VGroup()
        for b in PKT:
            sq = m.Rectangle(width=0.42, height=0.6, stroke_color=FAINT, stroke_width=1.5, fill_color=CHIP, fill_opacity=1)
            cells.add(m.VGroup(sq, mono(b, 17, INK).move_to(sq)))
        cells.arrange(m.RIGHT, buff=0.02).move_to([0, 0.9, 0])
        title = label("one SentinelPacket · 29 bytes", 26, INK).move_to([0, 2.6, 0])
        braces = m.VGroup()
        for i, (a, b, name, col) in enumerate(FIELDS):
            grp = m.VGroup(*cells[a:b])
            br = m.Brace(grp, m.DOWN if i % 2 == 0 else m.UP, buff=0.06, color=col)
            t = label(name, 17, col).next_to(br, m.DOWN if i % 2 == 0 else m.UP, buff=0.05)
            braces.add(m.VGroup(br, t))
        self.play(m.FadeIn(title), m.LaggedStart(*[m.FadeIn(c) for c in cells], lag_ratio=0.03), run_time=1.6)
        self.play(m.LaggedStart(*[m.FadeIn(b_) for b_ in braces], lag_ratio=0.05), run_time=1.4)
        hl = lambda i: m.Indicate(cells[i][1], color=YELLOW, scale_factor=1.5)
        dec = m.VGroup(m.MathTex(r"0.94 \times 100 = 94 = \texttt{0x5E}", font_size=30, color=BLUE),
                       m.MathTex(r"0.99 \to 99 = \texttt{0x63}", font_size=30, color=C_ANALOG),
                       m.MathTex(r"0.88 \to 88 = \texttt{0x58}", font_size=30, color=TEAL)).arrange(m.RIGHT, buff=0.6).move_to([0, -1.2, 0])
        self.line(
            "The scores travel as whole numbers from 0 to 100: [94,] [99,] [88,] [and 94 combined.] "
            "The raw readings ride along too, so the hub can do its own maths later.",
            m.AnimationGroup(hl(10), m.FadeIn(dec[0])),
            m.AnimationGroup(hl(15), m.FadeIn(dec[1])),
            m.AnimationGroup(hl(20), m.FadeIn(dec[2])),
            hl(21),
        )
        crc = label("CRC-16: a checksum, so the hub can tell if the radio garbled anything (part 3)", 20, PURPLE).move_to([0, -2.0, 0])
        self.line(
            "At the end comes [a checksum,] so the hub can tell if anything was garbled on the way. We'll open that up in part three.",
            m.AnimationGroup(m.Indicate(m.VGroup(*cells[26:28]), color=PURPLE, scale_factor=1.3), m.FadeIn(crc)),
        )
        self.clear_all(0.7)

        # faster reports
        tl = m.NumberLine(x_range=[0, 14, 1], length=11, color=DIM).move_to([0, -0.2, 0])
        tl_n = m.VGroup(*[label(str(v), 22, DIM).next_to(tl.n2p(v), m.DOWN, buff=0.15) for v in range(0, 15, 2)])
        tl_l = label("seconds", 20, DIM).next_to(tl, m.DOWN, buff=0.45)
        slow = m.VGroup(*[m.Dot(tl.n2p(t_) + 1.0 * m.UP, color=DIM, radius=0.1) for t_ in np.arange(0, 14.01, 3.5)])
        fast = m.VGroup(*[m.Dot(tl.n2p(t_) + 2.0 * m.UP, color=RED, radius=0.1) for t_ in np.arange(0, 14.01, 1.5)])
        ls = label("normal: every 3.5 s", 22, DIM).move_to([-3.6, 1.45, 0])
        lf = label("priority: every 1.5 s", 22, RED).move_to([-3.6, 2.45, 0])
        self.play(m.Create(tl), m.FadeIn(tl_n), m.FadeIn(tl_l), run_time=0.8)
        self.line(
            "And the node speeds up. Instead of every [3.5 seconds,] it now reports every [1.5 seconds.]",
            m.AnimationGroup(m.FadeIn(ls), m.LaggedStart(*[m.GrowFromCenter(d) for d in slow], lag_ratio=0.2)),
            m.AnimationGroup(m.FadeIn(lf), m.LaggedStart(*[m.GrowFromCenter(d) for d in fast], lag_ratio=0.1)),
        )
        self.clear_all(0.7)

        # why it matters
        ax = m.Axes(x_range=[0, 12, 2], y_range=[430, 480, 10], x_length=8.5, y_length=3.4,
                    axis_config={"color": DIM, "stroke_width": 2, "include_tip": False},
                    x_axis_config={"include_numbers": True, "font_size": 24}, y_axis_config={"include_numbers": True, "font_size": 24}).move_to([-0.6, 0.6, 0])
        xl = label("minutes from now", 20, DIM).next_to(ax.x_axis, m.DOWN, buff=0.4)
        yl = label("distance to water (cm)", 20, DIM).next_to(ax.y_axis, m.UP, buff=0.15)
        line = ax.plot(lambda t_: 473.2 - 3.0 * t_, x_range=[0, 12], color=BLUE, stroke_width=4)
        rule = m.DashedLine(ax.c2p(0, 450), ax.c2p(12, 450), color=ORANGE, stroke_width=3)
        rl = label("fixed rule: 4.5 m", 20, ORANGE).next_to(ax.c2p(12, 450), m.UP, buff=0.1).shift(0.3 * m.LEFT)
        now = m.Dot(ax.c2p(0, 473.2), color=RED, radius=0.11)
        nl_ = label("the maths: alarm now", 22, RED).next_to(now, m.RIGHT, buff=0.2).shift(0.25 * m.UP)
        cross = m.Dot(ax.c2p(7.73, 450), color=ORANGE, radius=0.1)
        gap = m.DoubleArrow(ax.c2p(0, 440), ax.c2p(7.73, 440), buff=0, color=YELLOW, stroke_width=3, max_tip_length_to_length_ratio=0.06)
        gl = label("≈ 8 minutes earlier", 26, YELLOW).next_to(gap, m.DOWN, buff=0.12)
        self.play(m.Create(ax), m.FadeIn(xl), m.FadeIn(yl), m.Create(rule), m.FadeIn(rl), run_time=1.0)
        self.line(
            "Notice: the river is still 4.7 metres down, above the fixed warning line. A simple threshold would say [everything's fine.] "
            "But the maths has already noticed: [the river is rising fast, it's pouring, and the pressure is falling.]",
            m.AnimationGroup(m.GrowFromCenter(now)),
            m.AnimationGroup(m.FadeIn(nl_), m.Create(line, run_time=2.2)),
        )
        self.line(
            "At three centimetres a minute, the fixed rule would only fire [in about eight minutes.] That's eight minutes of extra warning.",
            m.AnimationGroup(m.GrowFromCenter(cross), m.GrowFromCenter(gap), m.FadeIn(gl)),
        )
        self.clear_all(0.8)

        # other nodes
        nodes = m.VGroup()
        for name, layers, col in [("FLD1 flood", "level · rain · weather", BLUE), ("FIR3 fire", "flame · smoke · heat", RED),
                                  ("SLD2 landslide", "tilt · soil moisture · pressure", ORANGE), ("POL4 air", "gas · dust (two layers)", PURPLE)]:
            box = m.RoundedRectangle(width=5.4, height=1.0, corner_radius=0.12, stroke_color=col, stroke_width=2.5)
            nodes.add(m.VGroup(box, m.VGroup(label(name, 24, col), label(layers, 18, DIM)).arrange(m.DOWN, buff=0.06).move_to(box)))
        nodes.arrange_in_grid(rows=2, cols=2, buff=(0.4, 0.35)).move_to([0, 0.7, 0])
        same = label("same final step: weighted vote, alarm at 0.7", 24, YELLOW).move_to([0, -1.25, 0])
        self.line(
            "The other nodes share the same final step, [a weighted vote with an alarm line at 0.7,] using layers that suit their sensors: "
            "[flame, smoke and heat in the forest; tilt and soil moisture on the slopes.]",
            m.AnimationGroup(m.LaggedStart(*[m.FadeIn(n) for n in nodes], lag_ratio=0.15), m.FadeIn(same)),
            m.AnimationGroup(m.Indicate(nodes[1], color=RED, scale_factor=1.04), m.Indicate(nodes[2], color=ORANGE, scale_factor=1.04)),
        )
        self.clear_all(0.8)

        # teaser
        bytes_row = m.VGroup(*[mono(b, 22, DIM) for b in PKT]).arrange(m.RIGHT, buff=0.12).scale_to_fit_width(11.5).move_to([0, 0.6, 0])
        tease = m.MathTex(r"17\,\text{dBm} = 50\,\text{mW}", font_size=40, color=C_LORA).move_to([0, -0.7, 0])
        self.line(
            "In part three, these 29 bytes leave the node. How do they cross kilometres of mountains, on [just fifty milliwatts] of radio power?",
            m.AnimationGroup(m.Write(tease), m.LaggedStart(*[m.FadeIn(b_, shift=0.2 * m.RIGHT) for b_ in bytes_row], lag_ratio=0.03)),
        )
        self.play(bytes_row.animate.shift(2.5 * m.RIGHT).set_opacity(0), m.FadeOut(tease), run_time=1.4, rate_func=m.rush_into)

        t1 = serif("Disaster Sentinel", 54)
        t2 = label("Part 2 · How a machine notices something is wrong", 28, ORANGE)
        t3 = label("Next — Part 3 · How 29 bytes cross the mountains (LoRa)", 24, DIM)
        card = m.VGroup(t1, t2, t3).arrange(m.DOWN, buff=0.35)
        bar = m.Line(m.LEFT, m.RIGHT, color=ORANGE, stroke_width=2)
        bar.width = t1.width + 0.6
        bar.next_to(t1, m.DOWN, buff=0.15)
        self.play(m.FadeIn(t1, shift=0.2 * m.UP), m.Create(bar), run_time=1.0)
        self.play(m.FadeIn(t2), run_time=0.6)
        self.play(m.FadeIn(t3), run_time=0.6)
        self.wait(2.5)
        self.play(m.FadeOut(m.VGroup(card, bar)), run_time=1.2)
        self.wait(0.4)
