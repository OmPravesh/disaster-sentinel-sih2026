"""Part 1 · Scene 7 — SPI: four wires, chip select, the shift-register ring, tuning to 433 MHz."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from common import *


class SPI(Narrated, m.Scene):
    def construct(self):
        self.setup_look()

        # ── four wires ──────────────────────────────────────────────────────
        esp = chip2d("ESP32", 2.2, 3.4, color=YELLOW, sub="controller").move_to([-5.0, 0.3, 0])
        rad = chip2d("SX1278", 2.2, 3.4, color=C_SPI, sub="LoRa radio").move_to([5.0, 0.3, 0])
        names = [("SCK", "clock", "GPIO 18", 1.6, 1), ("MOSI", "data out", "GPIO 23", 0.75, 1), ("MISO", "data in", "GPIO 19", -0.1, -1), ("CS", "chip select", "GPIO 5", -0.95, 1)]
        wires, tags = m.VGroup(), m.VGroup()
        xl, xr = esp.get_right()[0], rad.get_left()[0]
        for n, what, pin, y, direction in names:
            if direction > 0:
                w = m.Arrow([xl, y, 0], [xr, y, 0], buff=0.05, color=C_SPI, stroke_width=4, max_tip_length_to_length_ratio=0.03)
            else:
                w = m.Arrow([xr, y, 0], [xl, y, 0], buff=0.05, color=C_SPI, stroke_width=4, max_tip_length_to_length_ratio=0.03)
            t = m.VGroup(label(n, 24, INK, weight=m.BOLD), label(what, 20, DIM), label(pin, 18, C_SPI)).arrange(m.RIGHT, buff=0.25).next_to(w, m.UP, buff=0.06)
            wires.add(w)
            tags.add(t)
        self.play(m.FadeIn(esp), m.FadeIn(rad), run_time=0.8)
        self.line(
            "The LoRa radio needs more speed, so it uses S P I: [the serial peripheral interface.]",
            m.Indicate(rad, color=C_SPI, scale_factor=1.05),
        )
        self.line(
            "S P I uses four wires. [A clock, S C K.] [Data out of the chip, M O S I.] [Data back in, M I S O.] "
            "And [chip select,] which picks who we're talking to.",
            *[m.AnimationGroup(m.GrowArrow(w), m.FadeIn(t, shift=0.1 * m.UP)) for w, t in zip(wires, tags)],
        )
        cs_hi = m.MathTex(r"\text{CS} = 1 \;\text{(idle)}", font_size=30, color=DIM).move_to([0, -2.0, 0])
        cs_lo = m.MathTex(r"\text{CS} = 0 \;\text{(selected)}", font_size=30, color=YELLOW).move_to([0, -2.0, 0])
        self.add(cs_hi)
        self.line(
            "To begin, chip select is [pulled low.] Now, the radio is listening.",
            m.AnimationGroup(m.Transform(cs_hi, cs_lo), wires[3].animate.set_color(YELLOW), rad[0].animate.set_stroke(YELLOW, 4)),
        )
        self.clear_all(0.8)

        # ── the shift-register ring ─────────────────────────────────────────
        xs = np.linspace(-3.15, 3.15, 8)
        YT, YB = 1.25, -1.2
        ring_pos = [np.array([x, YT, 0]) for x in xs] + [np.array([x, YB, 0]) for x in xs[::-1]]
        cells = m.VGroup(*[m.Square(0.72, stroke_color=YELLOW if i < 8 else C_SPI, stroke_width=2.5, fill_color=CHIP, fill_opacity=1).move_to(p) for i, p in enumerate(ring_pos)])
        loop_r = m.VGroup(m.Line([3.6, YT, 0], [4.3, YT, 0], color=DIM, stroke_width=3), m.Line([4.3, YT, 0], [4.3, YB, 0], color=DIM, stroke_width=3),
                          m.Arrow([4.3, YB, 0], [3.55, YB, 0], buff=0, color=DIM, stroke_width=3, max_tip_length_to_length_ratio=0.3))
        loop_l = m.VGroup(m.Line([-3.6, YB, 0], [-4.3, YB, 0], color=DIM, stroke_width=3), m.Line([-4.3, YB, 0], [-4.3, YT, 0], color=DIM, stroke_width=3),
                          m.Arrow([-4.3, YT, 0], [-3.55, YT, 0], buff=0, color=DIM, stroke_width=3, max_tip_length_to_length_ratio=0.3))
        l_mosi = label("MOSI", 22, C_SPI).next_to(loop_r[1], m.RIGHT, buff=0.12)
        l_miso = label("MISO", 22, C_SPI).next_to(loop_l[1], m.LEFT, buff=0.12)
        t_esp = label("ESP32 shift register", 22, YELLOW).next_to(cells[0:8], m.UP, buff=0.2)
        t_rad = label("radio shift register", 22, C_SPI).next_to(cells[8:16], m.DOWN, buff=0.2)
        m_bits, r_bits = "10110010", "01101001"
        bitmobs = []
        for i in range(16):
            b = m_bits[i] if i < 8 else r_bits[i - 8]
            bitmobs.append(mono(b, 34, YELLOW if i < 8 else C_SPI).move_to(ring_pos[i]))
        bits = m.VGroup(*bitmobs)
        self.line(
            "Here's the beautiful part. Inside both chips is [an eight bit shift register,] and the two are wired into [a ring.]",
            m.AnimationGroup(m.FadeIn(cells), m.FadeIn(bits), m.FadeIn(t_esp), m.FadeIn(t_rad)),
            m.AnimationGroup(m.Create(loop_r), m.Create(loop_l), m.FadeIn(l_mosi), m.FadeIn(l_miso)),
        )

        tick = m.ValueTracker(0)
        clock_lbl = m.always_redraw(lambda: label(f"SCK tick {int(round(tick.get_value()))} / 8", 24, INK).move_to([0, 2.65, 0]))
        self.add(clock_lbl)
        slot = list(range(16))  # slot[k] = ring position of bit k

        def shift_once(rt=0.5):
            anims = []
            for k in range(16):
                nxt = (slot[k] + 1) % 16
                wrap = (slot[k] == 7) or (slot[k] == 15)
                anims.append(bitmobs[k].animate(path_arc=-np.pi / 2 if wrap else 0).move_to(ring_pos[nxt]))
                slot[k] = nxt
            return m.AnimationGroup(*anims, tick.animate.increment_value(1), run_time=rt)

        self.line(
            "On each clock tick, [one bit leaves the E S P thirty two and enters the radio,] and at the same moment, "
            "[one bit leaves the radio, and comes back.]",
            shift_once(1.0),
            m.Indicate(bitmobs[15], color=C_SPI, scale_factor=1.4),
        )
        self.line(
            "After [eight ticks,] the two bytes have completely swapped places. Sending and receiving happen together. This is called [full duplex.]",
            m.Succession(*[shift_once(0.5) for _ in range(7)]),
            m.AnimationGroup(m.Indicate(m.VGroup(*bitmobs[:8]), color=YELLOW, scale_factor=1.15), m.Indicate(m.VGroup(*bitmobs[8:]), color=C_SPI, scale_factor=1.15)),
        )
        self.clear_all(0.8)

        # ── a real write: tuning to 433 MHz ─────────────────────────────────
        h = label("tuning the radio to 433 MHz", 30, C_SPI).to_edge(m.UP, buff=0.45)
        step = m.MathTex(r"\text{one step} = \frac{32\,\text{MHz}}{2^{19}} \approx 61.035\,\text{Hz}", font_size=40).move_to([0, 1.9, 0])
        frf = m.MathTex(r"F_{RF} = \frac{433\,000\,000 \times 2^{19}}{32\,000\,000} = 7\,094\,272", font_size=40).move_to([0, 0.65, 0])
        hexv = m.MathTex(r"7\,094\,272 = \texttt{0x6C4000}", font_size=40, color=YELLOW).move_to([0, -0.5, 0])
        self.line(
            "Let's do a real example. To tune the radio to 433 megahertz, the firmware writes [a number called F R F.]",
            m.FadeIn(h, shift=0.2 * m.DOWN),
        )
        self.line(
            "The radio counts frequency in tiny steps: its 32 megahertz crystal, divided by two to the nineteen. [About 61 hertz each.]",
            m.Write(step),
        )
        self.line(
            "So 433 megahertz is [7,094,272 steps.] In hex: [six C, four zero, zero zero.]",
            m.Write(frf),
            m.Write(hexv),
        )
        self.play(*[m.FadeOut(x) for x in [step, frf]], hexv.animate.move_to([0, 2.0, 0]), run_time=0.8)

        frames = m.VGroup()
        for reg, val, nm in [(0x06, 0x6C, "RegFrfMsb"), (0x07, 0x40, "RegFrfMid"), (0x08, 0x00, "RegFrfLsb")]:
            a = mono(f"0x{reg | 0x80:02X}", 30, YELLOW)
            v = mono(f"0x{val:02X}", 30, C_SPI)
            pair = m.VGroup(m.VGroup(m.RoundedRectangle(width=1.6, height=0.75, corner_radius=0.08, stroke_color=YELLOW, stroke_width=2), a),
                            m.VGroup(m.RoundedRectangle(width=1.6, height=0.75, corner_radius=0.08, stroke_color=C_SPI, stroke_width=2), v)).arrange(m.RIGHT, buff=0.15)
            for grp in pair:
                grp[1].move_to(grp[0])
            cap = label(f"0x{reg:02X} {nm}", 18, DIM).next_to(pair, m.DOWN, buff=0.12)
            frames.add(m.VGroup(pair, cap))
        frames.arrange(m.RIGHT, buff=0.7).move_to([0, 0.35, 0])
        bits86 = bit_cells("10000110", size=0.5).move_to([0, -1.55, 0])
        top = m.SurroundingRectangle(bits86[0], color=RED, buff=0.05)
        eq86 = m.MathTex(r"\texttt{0x06} \;|\; \texttt{0x80} = \texttt{0x86}", font_size=34).next_to(bits86, m.RIGHT, buff=0.5)
        wr = label("1 = write", 20, RED).next_to(top, m.LEFT, buff=0.25)
        self.line(
            "Each S P I write is two bytes: [the register's address, with its top bit set to one, to mean write,] then [the value.] "
            "Register six becomes [hex eighty six,] followed by six C.",
            m.AnimationGroup(m.LaggedStart(*[m.FadeIn(f[0][0]) for f in frames], lag_ratio=0.2), m.FadeIn(bits86), m.Create(top), m.FadeIn(wr)),
            m.LaggedStart(*[m.AnimationGroup(m.FadeIn(f[0][1]), m.FadeIn(f[1])) for f in frames], lag_ratio=0.2),
            m.Write(eq86),
        )
        self.line(
            "No addresses on the bus. No acknowledgements. Just a clock, running at [millions of bits per second.] Simple, and fast.",
            m.Indicate(frames, color=C_SPI, scale_factor=1.04),
        )
        self.clear_all(0.8)

        # ── I2C vs SPI ──────────────────────────────────────────────────────
        rows = [("", "I²C", "SPI"), ("wires", "2", "4"), ("who's talking?", "7-bit address", "chip-select wire"),
                ("confirmation", "ACK bit", "none"), ("speed here", "100 kHz", "≈ 8 MHz"), ("direction", "one way at a time", "both ways at once")]
        tbl = m.VGroup()
        for r_i, (a, b, c) in enumerate(rows):
            col = [DIM, C_I2C, C_SPI] if r_i else [DIM, C_I2C, C_SPI]
            sz = 30 if r_i == 0 else 24
            tbl.add(m.VGroup(label(a, sz, col[0]), label(b, sz, col[1]), label(c, sz, col[2])))
        for r_i, row in enumerate(tbl):
            row[0].move_to([-3.6, 2.3 - r_i * 0.78, 0])
            row[1].move_to([0.0, 2.3 - r_i * 0.78, 0])
            row[2].move_to([3.8, 2.3 - r_i * 0.78, 0])
        sep = m.Line([-5.2, 1.92, 0], [5.4, 1.92, 0], color=FAINT, stroke_width=2)
        self.line(
            "So: [two wires, addresses and acknowledgements,] for the slow sensors. [Four wires, a chip select, and full duplex speed,] for the radio.",
            m.AnimationGroup(m.FadeIn(tbl[0]), m.Create(sep), m.LaggedStart(*[m.AnimationGroup(m.FadeIn(r[0]), m.FadeIn(r[1])) for r in tbl[1:]], lag_ratio=0.2)),
            m.LaggedStart(*[m.FadeIn(r[2], shift=0.1 * m.LEFT) for r in tbl[1:]], lag_ratio=0.2),
        )
        self.wait(0.6)
        self.clear_all(0.8)
        self.wait(0.3)
