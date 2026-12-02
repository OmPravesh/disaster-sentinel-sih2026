"""Part 3 · Scene 7 — CRC-16: dividing with XOR, a worked example, and our packet's real checksum."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from common import *

MSG, GEN = "11010011101100", "1011"   # classic example: remainder 100


class CRC(Narrated, m.Scene):
    def construct(self):
        self.setup_look()

        # one flipped bit
        good = bit_cells("01011110", size=0.62).move_to([-2.6, 1.2, 0])
        bad = bit_cells("01011100", size=0.62).move_to([-2.6, -0.4, 0])
        bad[6][0].set_stroke(RED, 4)
        bad[6][1].set_color(RED)
        gl = m.MathTex(r"\texttt{0x5E} = 94", font_size=40, color=BLUE).next_to(good, m.RIGHT, buff=0.6)
        bl = m.MathTex(r"\texttt{0x5C} = 92", font_size=40, color=RED).next_to(bad, m.RIGHT, buff=0.6)
        zap = m.Arrow(good[6].get_bottom(), bad[6].get_top(), buff=0.1, color=RED, stroke_width=4)
        self.play(m.FadeIn(good), m.FadeIn(gl), run_time=0.8)
        self.line(
            "Radio noise can flip a bit. Flip one bit of the water score, and 94 becomes [92.] The hub would never know.",
            m.AnimationGroup(m.GrowArrow(zap), m.FadeIn(bad), m.FadeIn(bl)),
        )
        self.clear_all(0.7)

        idea = m.MathTex(r"\text{packet} \;\div\; \text{fixed number} \;\Rightarrow\; \text{keep the remainder}", font_size=42).move_to([0, 2.4, 0])
        self.line(
            "So the node adds [a checksum,] the C R C. Treat the whole packet as one long binary number, [divide it] by a fixed number, "
            "and send the remainder along with it.",
            m.FadeIn(label("cyclic redundancy check", 26, PURPLE).move_to([0, 3.3, 0])),
            m.Write(idea),
        )
        xor = m.VGroup(*[m.MathTex(t, font_size=36) for t in [r"0 \oplus 0 = 0", r"0 \oplus 1 = 1", r"1 \oplus 0 = 1", r"1 \oplus 1 = 0"]]).arrange(m.DOWN, buff=0.18).move_to([0, 0.3, 0])
        self.line(
            "The division is special. Instead of subtracting, [it uses X O R:] two bits that match give zero, two that differ give one. "
            "[No borrowing, and no carrying.]",
            m.LaggedStart(*[m.FadeIn(x, shift=0.1 * m.LEFT) for x in xor], lag_ratio=0.2),
            m.Indicate(xor[3], color=YELLOW),
        )
        self.clear_all(0.7)

        # worked long division with XOR
        CH = 0.42
        bits = list(MSG + "000")
        x0 = -CH * (len(bits) - 1) / 2
        row = m.VGroup(*[mono(b, 30, INK if i < len(MSG) else DIM).move_to([x0 + i * CH, 1.2, 0]) for i, b in enumerate(bits)])
        msg_l = label("message", 20, DIM).next_to(row[:len(MSG)], m.UP, buff=0.3)
        pad_l = label("+ 3 zeros", 20, DIM).next_to(row[len(MSG):], m.UP, buff=0.3)
        gen = m.VGroup(*[mono(b, 30, PURPLE).move_to([x0 + i * CH, 0.55, 0]) for i, b in enumerate(GEN)])
        gen_l = label("divisor 1011", 22, PURPLE).move_to([0, -0.4, 0])
        self.play(m.FadeIn(row), m.FadeIn(msg_l), run_time=0.8)

        steps = []
        work = bits[:]
        for i in range(len(MSG)):
            if work[i] == "1":
                for j in range(4):
                    work[i + j] = str(int(work[i + j]) ^ int(GEN[j]))
                steps.append((i, work[:]))

        def step_anim(i, state):
            new = [mono(b, 30, (YELLOW if i <= k < i + 4 else (INK if k < len(MSG) else DIM)) if k >= i else FAINT).move_to(row[k]) for k, b in enumerate(state)]
            return m.Succession(gen.animate(run_time=0.35).move_to([x0 + (i + 1.5) * CH, 0.55, 0]),
                                m.AnimationGroup(*[m.Transform(row[k], new[k]) for k in range(len(bits))], run_time=0.35))

        self.line(
            "Here's a small example: divide this message by [one zero one one.] Add three zeros, then [slide the divisor along:] "
            "wherever the leading bit is one, X O R it in.",
            m.AnimationGroup(m.FadeIn(gen), m.FadeIn(gen_l), m.FadeIn(pad_l)),
            m.Succession(*[step_anim(i, st) for i, st in steps]),
        )
        rem = m.SurroundingRectangle(row[len(MSG):], color=YELLOW, buff=0.1)
        rem_l = label("remainder = CRC", 24, YELLOW).next_to(rem, m.DOWN, buff=0.85)
        self.line(
            "What's left at the end is [the remainder: one zero zero.] That's the checksum.",
            m.AnimationGroup(m.FadeOut(gen), m.FadeOut(gen_l), m.Create(rem), m.FadeIn(rem_l)),
        )
        self.clear_all(0.7)

        # the real one
        poly = m.MathTex(r"x^{16} + x^{12} + x^{5} + 1 \;=\; \texttt{0x11021}", font_size=40, color=PURPLE).move_to([0, 2.7, 0])
        init = label("CRC-16/CCITT · starting value 0xFFFF · over the first 26 bytes", 22, DIM).next_to(poly, m.DOWN, buff=0.25)
        PKT = "FF 46 4C 44 31 01 9A 99 EC 43 5E 52 B8 1E 3F 63 CD 0C 7C 44 58 5E 02 60 D2 04 B7 65 0D".split()
        cells = m.VGroup()
        for i, b in enumerate(PKT):
            sq = m.Rectangle(width=0.42, height=0.6, stroke_color=PURPLE if i in (26, 27) else FAINT, stroke_width=2 if i in (26, 27) else 1.2,
                             fill_color=CHIP, fill_opacity=1)
            cells.add(m.VGroup(sq, mono(b, 17, PURPLE if i in (26, 27) else INK).move_to(sq)))
        cells.arrange(m.RIGHT, buff=0.02).move_to([0, 0.75, 0])
        crc_box = m.SurroundingRectangle(m.VGroup(*[c.copy() for c in cells[26:28]]), color=YELLOW, buff=0.06, stroke_width=3)
        crc_l = m.MathTex(r"\text{CRC} = \texttt{0x65B7}\ \ (\text{sent as } \texttt{B7 65})", font_size=34, color=PURPLE).move_to([0, -0.35, 0])
        self.line(
            "The flood node does exactly this, with a 17-bit divisor, [hex one, one, zero, two, one,] starting from hex F F F F. "
            "For our packet, the remainder is [hex 65 B 7.] It rides in the last bytes, [just before the end marker.]",
            m.AnimationGroup(m.Write(poly), m.FadeIn(init)),
            m.AnimationGroup(m.LaggedStart(*[m.FadeIn(c) for c in cells], lag_ratio=0.02), m.Write(crc_l)),
            m.Create(crc_box),
        )
        bad_c = m.VGroup(m.Rectangle(width=0.42, height=0.6, stroke_color=RED, stroke_width=3, fill_color=CHIP, fill_opacity=1), mono("5C", 17, RED)).move_to(cells[10])
        bad_c[1].move_to(bad_c[0])
        chk = m.MathTex(r"\text{hub recomputes: } \texttt{0x25DE} \ne \texttt{0x65B7} \ \Rightarrow\ \text{rejected}", font_size=34, color=RED).move_to([0, -1.25, 0])
        self.line(
            "At the hub, the Jetson repeats the division on the bytes it received. If one bit flipped, 94 to 92, the remainder becomes [hex 25 D E.] "
            "It doesn't match. [The packet is rejected.]",
            m.Transform(cells[10], bad_c),
            m.Write(chk),
        )
        self.clear_all(0.7)

        g = m.VGroup(label("✓ every single-bit error", 28, GREEN), label("✓ every burst of errors up to 16 bits", 28, GREEN),
                     label("random garbage slips through ≈ 1 in 65 536", 26, DIM), label("+ the radio's own CRC: two locks on one door", 26, PURPLE)).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.35).move_to([0, 0.5, 0])
        self.line(
            "A 16-bit CRC catches [every single-bit error,] and [every burst of errors up to 16 bits long.] Random garbage slips through [only about once in 65,536 tries.] "
            "And the radio checks its own CRC as well. [Two locks on the same door.]",
            m.FadeIn(g[0], shift=0.2 * m.RIGHT),
            m.FadeIn(g[1], shift=0.2 * m.RIGHT),
            m.FadeIn(g[2], shift=0.2 * m.RIGHT),
            m.FadeIn(g[3], shift=0.2 * m.RIGHT),
        )
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
