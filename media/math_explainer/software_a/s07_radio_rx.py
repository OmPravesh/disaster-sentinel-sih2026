"""Software A · Scene 6 — the Jetson talks to its SX1278 over SPI: write/read framing, set-up registers, the
433 MHz frequency maths, waiting for RxDone, reading the 29 bytes from the FIFO."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from soft_common import *

FRF = int(433e6 * 2**19 / 32e6)  # 7094272 = 0x6C4000


class RadioRx(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        head = label("Python talking to the radio chip over SPI", 26, C_SPI).move_to([0, 3.0, 0])
        w = m.VGroup(label("write", 24, ORANGE), bit_cells("10000001", size=0.42, color=ORANGE), bit_cells("10001101", size=0.42, color=INK)).arrange(m.RIGHT, buff=0.35).move_to([0, 1.7, 0])
        wl = m.VGroup(label("address 0x01, top bit = 1", 18, ORANGE).next_to(w[1], m.DOWN, buff=0.12), label("value 0x8D", 18, DIM).next_to(w[2], m.DOWN, buff=0.12))
        r = m.VGroup(label("read", 24, TEAL), bit_cells("00010010", size=0.42, color=TEAL), bit_cells("01000000", size=0.42, color=YELLOW)).arrange(m.RIGHT, buff=0.35).move_to([0, -0.2, 0])
        rl = m.VGroup(label("address 0x12, top bit = 0", 18, TEAL).next_to(r[1], m.DOWN, buff=0.12), label("the chip answers here", 18, YELLOW).next_to(r[2], m.DOWN, buff=0.12))
        code = m.VGroup(mono("spi.xfer2([addr | 0x80, value])   # write", 20, ORANGE), mono("spi.xfer2([addr & 0x7F, 0x00])[1] # read", 20, TEAL)).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.12).move_to([0, -2.0, 0])
        self.play(m.FadeIn(head), run_time=0.5)
        self.line(
            "The Jetson talks to its LoRa chip exactly like the nodes did: over S P I, two bytes at a time. To [write,] it sends a register address with its top bit set to one, "
            "then the value.",
            m.AnimationGroup(m.FadeIn(w), m.FadeIn(wl)),
        )
        self.line(
            "To [read,] it sends the address with the top bit zero, and [the chip fills in the second byte] with the answer. "
            "In Python, that's [one line each.]",
            m.AnimationGroup(m.FadeIn(r[0]), m.FadeIn(r[1]), m.FadeIn(rl[0])),
            m.AnimationGroup(m.FadeIn(r[2]), m.FadeIn(rl[1])),
            m.FadeIn(code, shift=0.15 * m.UP),
        )
        self.clear_all(0.7)

        # 0x8D bit meaning
        cells = bit_cells("10001101", size=0.6, color=INK).move_to([0, 2.45, 0])
        brs = m.VGroup(m.Brace(cells[0], m.DOWN, buff=0.08, color=C_LORA), m.Brace(cells[4], m.DOWN, buff=0.08, color=TEAL), m.Brace(m.VGroup(*cells[5:]), m.DOWN, buff=0.08, color=YELLOW))
        bls = m.VGroup(label("LoRa mode", 20, C_LORA).next_to(brs[0], m.DOWN, buff=0.08), label("433 MHz band", 20, TEAL).next_to(brs[1], m.DOWN, buff=0.5),
                       label("101 = keep receiving", 20, YELLOW).next_to(brs[2], m.DOWN, buff=0.08))
        ttl = mono("register 0x01 ← 0x8D", 26, ORANGE).next_to(cells, m.UP, buff=0.3)
        self.line(
            "The most important setting is [register one, the mode.] Hex eight D, in binary, says: [use LoRa,] [use the low-frequency band] for four thirty-three megahertz, "
            "and [keep listening, forever.]",
            m.AnimationGroup(m.FadeIn(ttl), m.FadeIn(cells)),
            m.AnimationGroup(m.FadeIn(brs[0]), m.FadeIn(bls[0])),
            m.AnimationGroup(m.FadeIn(brs[1]), m.FadeIn(bls[1])),
            m.AnimationGroup(m.FadeIn(brs[2]), m.FadeIn(bls[2])),
        )
        frq = m.MathTex(r"F_{RF} = \frac{433\,000\,000 \times 2^{19}}{32\,000\,000} = 7\,094\,272 = \texttt{0x6C4000}", font_size=36).move_to([0, -0.15, 0])
        frq2 = m.VGroup(label("written into registers 0x06 · 0x07 · 0x08 as", 20, DIM), mono("6C  40  00", 24, YELLOW)).arrange(m.RIGHT, buff=0.3).move_to([0, -1.0, 0])
        step = label("one step = 32 MHz ÷ 2¹⁹ ≈ 61 Hz, so the radio can be tuned very finely", 20, DIM).move_to([0, -1.6, 0])
        self.line(
            "Then the frequency. The chip's crystal ticks at thirty-two megahertz, and its tuner moves in [steps of about sixty-one hertz.]",
            m.FadeIn(step),
        )
        self.line(
            "Four thirty-three megahertz is [about seven million and ninety-four thousand steps,] [written as three bytes: six C, four zero, zero zero.]",
            m.Write(frq),
            m.FadeIn(frq2),
        )
        self.clear_all(0.7)

        others = m.VGroup(*[m.VGroup(mono(a, 22, ORANGE), label(b, 22, INK)).arrange(m.RIGHT, buff=0.45) for a, b in
                            [("0x1D ← 0x72", "bandwidth 125 kHz · coding rate 4/5"), ("0x1E ← 0x74", "spreading factor 7 · check the radio CRC"),
                             ("0x39 ← 0xF3", "sync word: only listen to our network"), ("0x40 ← 0x00", "DIO0 pin = 'packet received'")]]
                         ).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.28).move_to([0, 1.5, 0])
        match = label("these must match the nodes exactly, or the Jetson hears nothing", 22, YELLOW).move_to([0, -0.6, 0])
        self.line(
            "A few more registers set [the same bandwidth, coding rate and spreading factor] the nodes use, and [a sync word,] hex F three, "
            "so the Jetson ignores other LoRa networks nearby. Get any of these wrong, and [the Jetson hears nothing.]",
            m.LaggedStart(*[m.FadeIn(o, shift=0.1 * m.RIGHT) for o in others[:2]], lag_ratio=0.3),
            m.LaggedStart(*[m.FadeIn(o, shift=0.1 * m.RIGHT) for o in others[2:]], lag_ratio=0.3),
            m.FadeIn(match),
        )
        self.clear_all(0.7)

        # receiving loop
        steps = [("every 10 ms: is the DIO0 pin high?", C_SPI), ("read flags 0x12: RxDone (0x40)?", TEAL), ("CRC error flag (0x20)? → throw it away", RED),
                 ("length 0x13 = 29 · point the FIFO at 0x10", ORANGE), ("read 29 bytes from 0x00 in one burst", YELLOW), ("clear flags · keep listening", DIM)]
        bxs = m.VGroup(*[box(t, col=c_, w=6.8, h=0.62, size=20) for t, c_ in steps]).arrange(m.DOWN, buff=0.16).move_to([-1.9, 0.55, 0])
        arr = m.VGroup(*[m.Arrow(bxs[i].get_bottom(), bxs[i + 1].get_top(), buff=0.02, color=FAINT, stroke_width=2, max_tip_length_to_length_ratio=0.5) for i in range(5)])
        fifo = m.VGroup(label("FIFO memory inside the chip", 18, DIM), packet_cells(["FF", "53", "4C", "44", "32", "…", "68", "E6", "0D"], {0: RED}, y=0)).arrange(m.DOWN, buff=0.15).move_to([4.3, 0.6, 0])
        self.line(
            "Now the receiving loop. Every ten milliseconds, the program checks [the DIO0 pin,] the chip's doorbell. When it rings, it [reads the flag register] to confirm a packet arrived, "
            "and [throws the packet away if the radio's own check failed.]",
            m.FadeIn(bxs[0], shift=0.1 * m.DOWN),
            m.AnimationGroup(m.GrowArrow(arr[0]), m.FadeIn(bxs[1], shift=0.1 * m.DOWN)),
            m.AnimationGroup(m.GrowArrow(arr[1]), m.FadeIn(bxs[2], shift=0.1 * m.DOWN)),
        )
        self.line(
            "Then it asks the length, twenty-nine, points at the start of the packet in the chip's memory, and [pulls all twenty-nine bytes in one burst.] "
            "Finally it [clears the flags and keeps listening.]",
            m.AnimationGroup(m.GrowArrow(arr[2]), m.FadeIn(bxs[3], shift=0.1 * m.DOWN), m.GrowArrow(arr[3]), m.FadeIn(bxs[4], shift=0.1 * m.DOWN), m.FadeIn(fifo)),
            m.AnimationGroup(m.GrowArrow(arr[4]), m.FadeIn(bxs[5], shift=0.1 * m.DOWN)),
        )
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
