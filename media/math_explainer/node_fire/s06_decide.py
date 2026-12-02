"""Node FIR3 · Scene 6 — one decision: the weighted vote, the sunlight test, report rate, the real packet, battery, the hub."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from nodes_common import *

# computed with float32 exactly as main.cpp does (flame N=900, gas N=2600, 50 °C, battery N=2300, seq 412)
PKT = "FF 46 49 52 33 02 00 00 60 3F 57 33 33 33 3F 46 00 00 48 42 32 4A 03 3A 9C 01 A0 54 0D".split()


class Decide(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        no_base = m.VGroup(label("no 48-hour baseline here", 30, INK), label("fire is never 'normal' · fixed scales instead of z-scores", 22, DIM)).arrange(m.DOWN, buff=0.15).move_to([0, 2.7, 0])
        self.line(
            "Unlike the flood node, the fire node [doesn't learn a baseline.] A forest is never normally on fire, so each sensor gets [a fixed scale] instead.",
            m.FadeIn(no_base[0]),
            m.FadeIn(no_base[1]),
        )
        vote = m.MathTex(r"S = 0.5\,L_1 + 0.3\,L_2 + 0.2\,L_3", font_size=46).move_to([0, 1.4, 0])
        names = label("flame · smoke · heat", 22, DIM).next_to(vote, m.DOWN, buff=0.2)
        calc = m.MathTex(r"0.5(0.875) + 0.3(0.70) + 0.2(0.5) = 0.7475", font_size=40, color=YELLOW).move_to([0, -0.1, 0])
        verdict = m.MathTex(r"0.7475 \ge 0.70 \ \Rightarrow\ \text{priority packet } \texttt{0xFF}", font_size=36, color=RED).move_to([0, -1.1, 0])
        self.line(
            "The three scores are combined [with the same weights as the flood node:] half for flame, thirty percent for smoke, twenty for heat. "
            "With our readings, that's [0.7475.] Above 0.7, so [this becomes a priority packet.]",
            m.AnimationGroup(m.Write(vote), m.FadeIn(names)),
            m.Write(calc),
            m.Write(verdict),
        )
        self.clear_all(0.7)

        cases = m.VGroup(
            m.VGroup(label("sunbeam on the flame sensor", 24, YELLOW), m.MathTex(r"0.5(1.0) + 0.3(0) + 0.2(0) = 0.50", font_size=34), label("not enough on its own", 20, GREEN)),
            m.VGroup(label("real fire: flame + smoke + heat", 24, RED), m.MathTex(r"0.5(0.875) + 0.3(0.70) + 0.2(0.5) = 0.75", font_size=34), label("alarm", 20, RED)),
        )
        for c in cases:
            c.arrange(m.DOWN, buff=0.18)
        cases.arrange(m.RIGHT, buff=1.0).move_to([0, 0.8, 0])
        self.line(
            "Remember the sunbeam? Even a perfect flame score, with no smoke and no heat, adds up to [only 0.5.] Below the line. "
            "It takes [flame, smoke and heat together] to raise the alarm.",
            m.FadeIn(cases[0], shift=0.15 * m.UP),
            m.FadeIn(cases[1], shift=0.15 * m.UP),
        )
        self.clear_all(0.7)

        tl = m.NumberLine(x_range=[0, 15, 1], length=9.0, color=DIM).move_to([1.4, -0.3, 0])
        tn = m.VGroup(*[label(str(v), 20, DIM).next_to(tl.n2p(v), m.DOWN, buff=0.15) for v in range(0, 16, 3)])
        rows = []
        for y, step, txt, col in [(2.2, 5, "normal: every 5 s", GREEN), (1.5, 4, "S ≥ 0.5: every 4 s", ORANGE), (0.8, 3, "S ≥ 0.7: every 3 s", RED)]:
            d = m.VGroup(*[m.Dot(tl.n2p(t) + (y + 0.3) * m.UP, color=col, radius=0.09) for t in range(0, 16, step)])
            rows.append((d, label(txt, 22, col).move_to([-4.6, y + 0.3 - 0.3, 0])))
        tlab = label("seconds", 20, DIM).next_to(tl, m.DOWN, buff=0.5)
        rf = label("and the rate flag is set to 3 whenever S > 0.6", 20, DIM).move_to([0, -1.9, 0])
        self.play(m.Create(tl), m.FadeIn(tn), m.FadeIn(tlab), run_time=0.7)
        self.line(
            "The worse it looks, the faster it reports: every [five seconds] normally, every [four] once the score passes one half, and every [three] in priority mode.",
            m.AnimationGroup(m.FadeIn(rows[0][1]), m.LaggedStart(*[m.GrowFromCenter(d) for d in rows[0][0]], lag_ratio=0.1)),
            m.AnimationGroup(m.FadeIn(rows[1][1]), m.LaggedStart(*[m.GrowFromCenter(d) for d in rows[1][0]], lag_ratio=0.1)),
            m.AnimationGroup(m.FadeIn(rows[2][1]), m.LaggedStart(*[m.GrowFromCenter(d) for d in rows[2][0]], lag_ratio=0.1), m.FadeIn(rf)),
        )
        self.clear_all(0.7)

        cells = packet_cells(PKT, {0: RED, 26: PURPLE, 27: PURPLE})
        braces = packet_braces(cells)
        title = label("the FIR3 packet · same 29-byte layout as the flood node", 24, INK).move_to([0, 2.7, 0])
        self.play(m.FadeIn(title), m.LaggedStart(*[m.FadeIn(c) for c in cells], lag_ratio=0.03), run_time=1.4)
        trunc = m.MathTex(r"\lfloor 0.875 \times 100 \rfloor = 87,\quad \lfloor 0.7475\times 100\rfloor = 74", font_size=34, color=YELLOW).move_to([0, -1.2, 0])
        self.line(
            "The packet has [the same 29-byte layout] as the flood node's. One small difference: here the scores are [cut off, not rounded,] "
            "so 0.875 travels as 87, and 0.7475 as 74.",
            m.LaggedStart(*[m.FadeIn(b_) for b_ in braces], lag_ratio=0.05, run_time=1.4),
            m.AnimationGroup(m.Write(trunc), m.Indicate(cells[10][1], color=YELLOW, scale_factor=1.5), m.Indicate(cells[21][1], color=YELLOW, scale_factor=1.5)),
        )
        bat = m.MathTex(r"\text{battery: } \tfrac{2300}{4095}\times 3300 \times 2 = 3707\ \text{mV} \ \to\ \tfrac{3707 - 3000}{1200} = 58\%", font_size=30).move_to([0, -2.05, 0])
        self.line(
            "The battery byte uses [another voltage divider:] two equal resistors halve the battery voltage, so the firmware doubles it back. 3.7 volts is [58 percent.]",
            m.Indicate(cells[23][1], color=YELLOW, scale_factor=1.5),
            m.Write(bat),
        )
        self.clear_all(0.7)

        hub = m.VGroup(label("at the hub", 28, GREEN),
                       m.MathTex(r"\text{smoke score} \times 5000 \to \text{TVOC (ppb)}:\quad 0.70 \to 3500\ \text{ppb}", font_size=34),
                       label("hard limits: warning at 1,500 ppb · hazardous at 5,000 ppb", 22, ORANGE)).arrange(m.DOWN, buff=0.35).move_to([0, 0.7, 0])
        self.line(
            "At the hub, the smoke score is turned into [a gas level in parts per billion,] times five thousand. Ours becomes 3,500, "
            "[past the hub's warning limit] of 1,500.",
            m.AnimationGroup(m.FadeIn(hub[0]), m.Write(hub[1])),
            m.FadeIn(hub[2], shift=0.15 * m.UP),
        )
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
