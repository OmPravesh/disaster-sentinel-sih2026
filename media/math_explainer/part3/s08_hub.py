"""Part 3 · Scene 8 — the hub receives, unpacks and checks the packet; recap and bridge to Part 4."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from common import *


class Hub(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        jet = chip2d("Jetson Orin Nano", 3.2, 2.0, color=GREEN, sub="AI hub").move_to([-3.9, 0.6, 0])
        rad = chip2d("SX1278", 2.2, 2.0, color=C_SPI, sub="same radio").move_to([2.2, 0.6, 0])
        spi = m.VGroup(*[m.Line(jet.get_right() + [0, 0.6 - 0.4 * k, 0], rad.get_left() + [0, 0.6 - 0.4 * k, 0], color=C_SPI, stroke_width=3) for k in range(4)])
        spi_l = label("SPI · pins 19 21 23 24", 20, C_SPI).next_to(spi, m.DOWN, buff=0.35)
        ant = m.VGroup(m.Line(rad.get_top() + 0.6 * m.RIGHT, rad.get_top() + 0.6 * m.RIGHT + 0.9 * m.UP, color=GOLD, stroke_width=4))
        mode = m.MathTex(r"\text{RegOpMode } \texttt{0x01} = \texttt{0x8D}:\ \text{continuous receive}", font_size=30, color=C_SPI).move_to([0, 2.95, 0])
        self.line(
            "At the hub, the Jetson has [an identical SX1278 radio] on its own S P I bus, sitting in [continuous receive mode.]",
            m.AnimationGroup(m.FadeIn(jet), m.FadeIn(rad), m.Create(spi), m.FadeIn(spi_l), m.Create(ant)),
            m.Write(mode),
        )
        rings = m.VGroup(*[m.Arc(radius=0.3 + 0.3 * k, start_angle=np.pi * 0.25, angle=np.pi * 0.5, color=C_LORA, stroke_width=3)
                           .move_arc_center_to(ant.get_top() + 1.5 * m.RIGHT + 0.3 * m.UP).rotate(np.pi * 0.75, about_point=ant.get_top() + 1.5 * m.RIGHT + 0.3 * m.UP) for k in range(3)])
        flag = label("RxDone → read 29 bytes from the radio's FIFO", 22, YELLOW).move_to([0, -1.25, 0])
        self.line(
            "When a full packet has arrived and its radio checksum passes, the chip [flags Rx Done,] and the Jetson [reads the 29 bytes] out over S P I.",
            m.AnimationGroup(m.LaggedStart(*[m.Create(r) for r in rings], lag_ratio=0.2), m.Indicate(rad, color=YELLOW, scale_factor=1.05)),
            m.AnimationGroup(m.FadeIn(flag), m.LaggedStart(*[m.ShowPassingFlash(l.copy().set_stroke(YELLOW, 6), time_width=0.5, run_time=1.0) for l in spi], lag_ratio=0.1)),
        )
        self.clear_all(0.7)

        fmt = mono("struct.unpack('<B4sBfBfBfBBBBHHB', data)", 26, TEAL).move_to([0, 3.0, 0])
        rows = [("header", "0xFF  priority", RED), ("node", "FLD1", INK), ("L1 raw · score", "473.2 cm · 94", BLUE), ("L2 raw · score", "0.62 · 99", C_ANALOG),
                ("L3 raw · score", "1008.2 hPa · 88", TEAL), ("combined", "94", YELLOW), ("CRC", "0x65B7  ✓", PURPLE)]
        tbl = m.VGroup()
        for i, (a, b, c) in enumerate(rows):
            r_ = m.VGroup(label(a, 24, DIM), label(b, 26, c))
            r_[0].move_to([-2.6, 2.1 - i * 0.6, 0]).align_to([-1.2, 0, 0], m.RIGHT)
            r_[1].move_to([0.8, 2.1 - i * 0.6, 0]).align_to([-0.6, 0, 0], m.LEFT)
            tbl.add(r_)
        self.line(
            "Python unpacks them with [exactly the same layout] the E S P thirty two used, byte by byte, [checks the CRC,] and the reading is safely home.",
            m.Write(fmt),
            m.LaggedStart(*[m.FadeIn(r_, shift=0.15 * m.RIGHT) for r_ in tbl], lag_ratio=0.15),
        )
        self.clear_all(0.7)

        # recap
        recap = m.VGroup(
            m.MathTex(r"+17\ \text{dBm} \xrightarrow{\ -99\ \text{dB}\ } -82\ \text{dBm}", font_size=34, color=BLUE),
            m.MathTex(r"\text{chirps: } 2^7 = 128 \text{ starts} \to 7 \text{ bits},\ \ 1.024\ \text{ms}", font_size=34, color=C_LORA),
            m.MathTex(r"\text{dechirp + FFT: } +21\ \text{dB} \Rightarrow \text{decodes below the noise}", font_size=34, color=YELLOW),
            m.MathTex(r"\text{whole packet} \approx 67\ \text{ms on air}", font_size=34, color=ORANGE),
            m.MathTex(r"\text{CRC-16} = \texttt{0x65B7}\ \checkmark", font_size=34, color=PURPLE),
        ).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.32).move_to([0, 0.5, 0])
        self.line(
            "So: fifty milliwatts, [99 decibels of loss,] [chirps that carry seven bits each,] [a 21 decibel trick to hear below the noise,] "
            "[67 milliseconds on air,] and [a checksum] that proves every byte arrived intact.",
            m.FadeIn(recap[0], shift=0.2 * m.RIGHT),
            m.FadeIn(recap[1], shift=0.2 * m.RIGHT),
            m.FadeIn(recap[2], shift=0.2 * m.RIGHT),
            m.FadeIn(recap[3], shift=0.2 * m.RIGHT),
            m.FadeIn(recap[4], shift=0.2 * m.RIGHT),
        )
        self.clear_all(0.7)

        # bridge to part 4: a tiny tree
        q = m.VGroup(
            m.RoundedRectangle(width=3.2, height=0.75, corner_radius=0.12, stroke_color=TEAL, stroke_width=2.5).move_to([0, 2.2, 0]),
            m.RoundedRectangle(width=2.6, height=0.75, corner_radius=0.12, stroke_color=TEAL, stroke_width=2.5).move_to([-2.8, 0.5, 0]),
            m.RoundedRectangle(width=2.6, height=0.75, corner_radius=0.12, stroke_color=TEAL, stroke_width=2.5).move_to([2.8, 0.5, 0]))
        qt = m.VGroup(label("rain > 0.5 ?", 22, INK).move_to(q[0]), label("level falling?", 22, INK).move_to(q[1]), label("pressure low?", 22, INK).move_to(q[2]))
        edges = m.VGroup(m.Line(q[0].get_bottom(), q[1].get_top(), color=DIM), m.Line(q[0].get_bottom(), q[2].get_top(), color=DIM))
        leaves = m.VGroup(label("FLOOD", 22, RED).move_to([-3.9, -1.0, 0]), label("safe", 22, GREEN).move_to([-1.7, -1.0, 0]),
                          label("watch", 22, ORANGE).move_to([1.7, -1.0, 0]), label("FLOOD", 22, RED).move_to([3.9, -1.0, 0]))
        le = m.VGroup(*[m.Line(q[1 if i < 2 else 2].get_bottom(), l_.get_top() + 0.1 * m.UP, color=DIM) for i, l_ in enumerate(leaves)])
        self.line(
            "The hub now holds fresh numbers from every node. In part four, we'll see how [a Random Forest,] "
            "hundreds of simple yes or no questions, [turns them into a verdict.]",
            m.AnimationGroup(m.FadeIn(q), m.FadeIn(qt), m.Create(edges)),
            m.AnimationGroup(m.Create(le), m.LaggedStart(*[m.FadeIn(l_) for l_ in leaves], lag_ratio=0.15)),
        )
        self.clear_all(0.7)

        t1 = serif("Disaster Sentinel", 54)
        t2 = label("Part 3 · How 29 bytes cross the mountains", 28, C_LORA)
        t3 = label("Next — Part 4 · How a forest of questions makes a decision", 24, DIM)
        card = m.VGroup(t1, t2, t3).arrange(m.DOWN, buff=0.35)
        bar = m.Line(m.LEFT, m.RIGHT, color=C_LORA, stroke_width=2)
        bar.width = t1.width + 0.6
        bar.next_to(t1, m.DOWN, buff=0.15)
        self.play(m.FadeIn(t1, shift=0.2 * m.UP), m.Create(bar), run_time=1.0)
        self.play(m.FadeIn(t2), run_time=0.6)
        self.play(m.FadeIn(t3), run_time=0.6)
        self.wait(2.5)
        self.play(m.FadeOut(m.VGroup(card, bar)), run_time=1.2)
        self.wait(0.4)
