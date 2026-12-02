"""Part 3 · Scene 6 — the packet on air: preamble, sync word 0xF3, start marker, coded data; airtime and data rate."""
import math
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from common import *

SF, BW, PL, CR, NPRE = 7, 125e3, 29, 1, 8
TSYM = 2**SF / BW
NPAY = 8 + max(math.ceil((8 * PL - 4 * SF + 28 + 16 * 1 - 20 * 0) / (4 * SF)) * (CR + 4), 0)  # explicit header, CRC on
assert NPAY == 53


class OnAir(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        X0, X1 = -6.1, 6.1
        total = NPRE + 2 + 2.25 + NPAY
        u = (X1 - X0) / total
        Y0, H = -0.4, 1.6
        frame = m.Rectangle(width=X1 - X0, height=H, stroke_color=FAINT, stroke_width=1.5).move_to([(X0 + X1) / 2, Y0 + H / 2, 0])
        tl = m.VGroup()
        fl = label("frequency ↑  ·  time →", 18, DIM).next_to(frame, m.DOWN, buff=0.12).align_to(frame, m.RIGHT)

        def up(i, k, col, w=4):
            x = X0 + i * u
            y0 = Y0 + H * k / 128
            tw = 1 - k / 128
            g = m.VGroup(m.Line([x, y0, 0], [x + tw * u, Y0 + H, 0], color=col, stroke_width=w))
            if k:
                g.add(m.Line([x + tw * u, Y0, 0], [x + u, y0, 0], color=col, stroke_width=w))
            return g

        def down(i, frac, col):
            x = X0 + i * u
            return m.Line([x, Y0 + H, 0], [x + frac * u, Y0 + H * (1 - frac), 0], color=col, stroke_width=4)

        pre = m.VGroup(*[up(i, 0, BLUE) for i in range(NPRE)])
        sync = m.VGroup(up(NPRE, 120, PINK), up(NPRE + 1, 24, PINK))
        sfd = m.VGroup(down(NPRE + 2, 1, ORANGE), down(NPRE + 3, 1, ORANGE), down(NPRE + 4, 0.25, ORANGE))
        rng = np.random.default_rng(9)
        base = NPRE + 4.25
        data = m.VGroup(*[up(base + j, int(rng.integers(0, 128)), YELLOW if j >= 8 else TEAL, 2) for j in range(NPAY)])
        self.play(m.Create(frame), m.FadeIn(tl), m.FadeIn(fl), run_time=0.8)

        legend_items = []

        def tag(grp, txt, col, side=m.UP):
            br = m.Brace(grp, side, buff=0.08, color=col)
            item = m.VGroup(m.Square(0.22, fill_color=col, fill_opacity=1, stroke_width=0), label(txt, 20, col)).arrange(m.RIGHT, buff=0.12)
            legend_items.append(item)
            return m.VGroup(br, item)

        def place_legend():
            row = m.VGroup(*legend_items).arrange(m.RIGHT, buff=0.45)
            row.move_to([0, Y0 - 0.75, 0])
            return row

        t_pre = tag(pre, "preamble (8)", BLUE)
        t_sync = tag(sync, "sync 0xF3 (2)", PINK, m.DOWN)
        t_sfd = tag(sfd, "start (2.25)", ORANGE)
        t_hdr = tag(data[:8], "header", TEAL, m.DOWN)
        t_pay = tag(data[8:], "29 bytes + checks (45)", YELLOW)
        place_legend()
        self.line(
            "Here's the whole packet, as it leaves the antenna. First, [eight identical chirps:] the preamble. "
            "They wake the receiver up, and let it lock onto the timing.",
            m.AnimationGroup(m.LaggedStart(*[m.Create(c) for c in pre], lag_ratio=0.15, run_time=1.6), m.FadeIn(t_pre)),
        )
        self.line(
            "Then [two chirps that spell the sync word, hex F 3.] It's this network's private signature: a LoRa radio set to a different sync word simply ignores us.",
            m.AnimationGroup(m.Create(sync), m.FadeIn(t_sync)),
        )
        self.line(
            "Two and a quarter [falling chirps] mark the start of the data.",
            m.AnimationGroup(m.Create(sfd), m.FadeIn(t_sfd)),
        )
        cr = m.MathTex(r"\text{coding rate } \tfrac45:\ \ 4 \text{ data bits} \to 5 \text{ bits sent}", font_size=32).move_to([0, -2.05, 0])
        self.line(
            "Then the data: a small header with the length, and our 29 bytes. Every four bits get [one extra check bit,] that's coding rate four fifths, "
            "and the radio adds [its own checksum] on top.",
            m.AnimationGroup(m.LaggedStart(*[m.Create(c) for c in data], lag_ratio=0.02, run_time=2.4), m.FadeIn(t_hdr), m.FadeIn(t_pay), m.Write(cr)),
            m.Indicate(t_pay, color=YELLOW, scale_factor=1.05),
        )
        self.play(m.FadeOut(cr), run_time=0.4)

        # airtime
        f1 = m.MathTex(r"T_{\text{pre}} = (8 + 4.25)\times 1.024\ \text{ms} = 12.5\ \text{ms}", font_size=32, color=BLUE)
        f2 = m.MathTex(r"n_{\text{data}} = 8 + \left\lceil \tfrac{8\cdot 29 - 4\cdot 7 + 28 + 16}{4\cdot 7} \right\rceil \times 5 = 53", font_size=32, color=YELLOW)
        f3 = m.MathTex(r"T_{\text{air}} = (12.25 + 53)\times 1.024\ \text{ms} \approx 67\ \text{ms}", font_size=36, color=INK)
        fs = m.VGroup(f1, f2, f3).arrange(m.DOWN, buff=0.22).move_to([0, -1.85, 0])
        self.play(m.VGroup(frame, tl, fl, pre, sync, sfd, data, t_pre, t_sync, t_sfd, t_hdr, t_pay).animate.shift(1.4 * m.UP), run_time=0.8)
        self.line(
            "Counting it up: [the preamble is 12.25 chirps.] The data needs [53 chirps.] "
            "[65 and a quarter chirps, at 1.024 milliseconds each: about 67 milliseconds on air.]",
            m.Write(f1),
            m.Write(f2),
            m.Write(f3),
        )
        self.clear_all(0.7)

        rate = m.MathTex(r"R = SF\cdot\frac{BW}{2^{SF}}\cdot CR = 7 \cdot \frac{125\,000}{128}\cdot\frac45 \approx 5\,470\ \text{bit/s}", font_size=40).move_to([0, 2.3, 0])
        modem = label("slower than a 1990s dial-up modem — on purpose", 24, DIM).next_to(rate, m.DOWN, buff=0.3)
        self.line(
            "That's a data rate of [seven bits, times 125,000 over 128, times four fifths: about 5.5 kilobits per second.] "
            "[Slower than a 1990s dial-up modem.] On purpose: slow and steady is what crosses mountains.",
            m.Write(rate),
            m.FadeIn(modem),
        )
        tl2 = m.NumberLine(x_range=[0, 3.5, 0.5], length=10.5, color=DIM).move_to([0, -0.5, 0])
        tl2n = m.VGroup(*[label(f"{v:g} s", 18, DIM).next_to(tl2.n2p(v), m.DOWN, buff=0.15) for v in np.arange(0, 3.51, 0.5)])
        burst = m.Rectangle(width=tl2.n2p(0.0668)[0] - tl2.n2p(0)[0], height=0.6, stroke_width=0, fill_color=C_LORA, fill_opacity=0.9).move_to(tl2.n2p(0.0334) + 0.35 * m.UP)
        duty = m.MathTex(r"\frac{67\ \text{ms}}{3.5\ \text{s}} \approx 1.9\%\ \text{ on air} \qquad \frac{67\ \text{ms}}{1.5\ \text{s}} \approx 4.5\%\ \text{(priority)}", font_size=32).move_to([0, -1.75, 0])
        self.play(m.Create(tl2), m.FadeIn(tl2n), run_time=0.7)
        self.line(
            "Sending every 3.5 seconds, the radio is on air [less than two percent of the time.] Even in priority mode, every 1.5 seconds, [it's about four and a half percent.]",
            m.AnimationGroup(m.GrowFromEdge(burst, m.LEFT), m.Write(duty)),
            m.Indicate(duty, color=YELLOW, scale_factor=1.04),
        )
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
