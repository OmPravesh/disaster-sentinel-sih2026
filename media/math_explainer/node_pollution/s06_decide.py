"""Node POL4 · Scene 6 — two-layer vote, the one-pollutant test, report rate, the real packet, the hub."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from nodes_common import *

# computed with float32 exactly as main.cpp does (MQ-135 N=2048 → AQI 250.06, dust N=2017 → 145.08 µg/m³, battery N=2400, seq 2311)
PKT = "FF 50 4F 4C 34 04 A2 0F 7A 43 50 91 15 11 43 50 00 00 00 00 00 50 03 48 07 09 A7 60 0D".split()


class Decide(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        vote = m.MathTex(r"S = 0.55\,L_1 + 0.45\,L_2", font_size=48).move_to([0, 2.5, 0])
        names = label("gas · dust   (no third layer)", 22, DIM).next_to(vote, m.DOWN, buff=0.2)
        calc = m.MathTex(r"0.55(0.80) + 0.45(0.80) = 0.80", font_size=40, color=YELLOW).move_to([0, 0.9, 0])
        verdict = m.MathTex(r"0.80 \ge 0.70 \ \Rightarrow\ \text{priority packet } \texttt{0xFF}", font_size=36, color=RED).move_to([0, -0.1, 0])
        self.line(
            "This node has only two layers, so the vote is split two ways: [fifty-five percent for gas, forty-five for dust.] "
            "Both our scores are 0.80, so the vote is [0.80,] and [it's a priority packet.]",
            m.AnimationGroup(m.Write(vote), m.FadeIn(names)),
            m.Write(calc),
            m.Write(verdict),
        )
        self.clear_all(0.7)

        cases = m.VGroup()
        for head, eq, tag, col in [("only gas, at its worst", r"0.55(1) + 0.45(0) = 0.55", "elevated, not an alarm", ORANGE),
                                   ("only dust, at its worst", r"0.55(0) + 0.45(1) = 0.45", "normal", GREEN),
                                   ("gas + dust together", r"0.55(0.8) + 0.45(0.8) = 0.80", "alarm", RED)]:
            cases.add(m.VGroup(label(head, 22, INK), m.MathTex(eq, font_size=30), label(tag, 22, col)).arrange(m.DOWN, buff=0.16))
        cases.arrange(m.RIGHT, buff=0.6).move_to([0, 1.4, 0])
        need = m.MathTex(r"\text{with dust maxed out, gas still needs } L_1 \ge \tfrac{0.70 - 0.45}{0.55} \approx 0.45", font_size=30, color=DIM).move_to([0, -0.6, 0])
        self.line(
            "Like the other nodes, one sensor can't raise the alarm alone. [The worst gas reading, with clean air otherwise,] scores 0.55. "
            "[The worst dust on its own,] only 0.45. [It takes both together] to cross 0.7.",
            m.FadeIn(cases[0], shift=0.15 * m.UP),
            m.FadeIn(cases[1], shift=0.15 * m.UP),
            m.AnimationGroup(m.FadeIn(cases[2], shift=0.15 * m.UP), m.FadeIn(need)),
        )
        self.clear_all(0.7)

        tl = m.NumberLine(x_range=[0, 12, 1], length=9.0, color=DIM).move_to([1.4, -0.3, 0])
        tn = m.VGroup(*[label(str(v), 20, DIM).next_to(tl.n2p(v), m.DOWN, buff=0.15) for v in range(0, 13, 2)])
        rows = []
        for y, step, txt, col in [(2.2, 4.0, "normal: every 4 s", GREEN), (1.5, 3.0, "S ≥ 0.5: every 3 s", ORANGE), (0.8, 2.5, "S ≥ 0.7: every 2.5 s", RED)]:
            d = m.VGroup(*[m.Dot(tl.n2p(t) + y * m.UP, color=col, radius=0.09) for t in np.arange(0, 12.01, step)])
            rows.append((d, label(txt, 22, col).move_to([-4.6, y, 0])))
        tlab = label("seconds", 20, DIM).next_to(tl, m.DOWN, buff=0.5)
        self.play(m.Create(tl), m.FadeIn(tn), m.FadeIn(tlab), run_time=0.7)
        self.line(
            "Air changes more slowly than a landslide, so this node is calmer: [every four seconds] normally, [every three] when the score passes one half, "
            "and [every two and a half] in priority mode.",
            m.AnimationGroup(m.FadeIn(rows[0][1]), m.LaggedStart(*[m.GrowFromCenter(d) for d in rows[0][0]], lag_ratio=0.1)),
            m.AnimationGroup(m.FadeIn(rows[1][1]), m.LaggedStart(*[m.GrowFromCenter(d) for d in rows[1][0]], lag_ratio=0.1)),
            m.AnimationGroup(m.FadeIn(rows[2][1]), m.LaggedStart(*[m.GrowFromCenter(d) for d in rows[2][0]], lag_ratio=0.1)),
        )
        self.clear_all(0.7)

        cells = packet_cells(PKT, {0: RED, 26: PURPLE, 27: PURPLE})
        braces = packet_braces(cells)
        title = label("the POL4 packet · same 29-byte layout", 24, INK).move_to([0, 2.7, 0])
        self.play(m.FadeIn(title), m.LaggedStart(*[m.FadeIn(c) for c in cells], lag_ratio=0.03), run_time=1.4)
        zeros = m.VGroup(*[m.SurroundingRectangle(cells[i], color=DIM, buff=0.02, stroke_width=2) for i in range(16, 21)])
        raws = m.MathTex(r"\text{L1 raw} = 250.06\ \text{AQI},\quad \text{L2 raw} = 145.08\ \mu\text{g/m}^3,\quad \text{L3} = 0", font_size=32, color=YELLOW).move_to([0, -1.2, 0])
        self.line(
            "[The same 29-byte packet,] type four for pollution. The third layer's slot is simply [filled with zeros,] so the hub can read every node the same way.",
            m.LaggedStart(*[m.FadeIn(b_) for b_ in braces], lag_ratio=0.05, run_time=1.4),
            m.AnimationGroup(m.Create(zeros), m.Write(raws)),
        )
        tail = m.MathTex(r"\text{scores } 80,\,80,\,0 \ \to\ S = 80 = \texttt{0x50}\quad \text{rate flag } 3\quad \text{CRC } \texttt{0x60A7}", font_size=30).move_to([0, -2.05, 0])
        self.line(
            "The vote travels as [eighty,] the rate flag is three because the score is above 0.6, and [the C R C] seals it.",
            m.AnimationGroup(m.Write(tail), m.Indicate(cells[21][1], color=YELLOW, scale_factor=1.5)),
            m.AnimationGroup(m.Indicate(cells[26][1], color=PURPLE, scale_factor=1.5), m.Indicate(cells[27][1], color=PURPLE, scale_factor=1.5)),
        )
        self.clear_all(0.7)

        hub = m.VGroup(label("at the hub", 28, GREEN),
                       label("pm25 = 145.1 µg/m³      pm10 ≈ 2.2 × pm25 = 319.2      co ≈ AQI ÷ 20 = 12.5", 24, INK),
                       label("hard limits on PM2.5: warning at 60 · hazardous at 150", 22, ORANGE),
                       label("the pm10 and co figures are rough estimates derived from the two sensors", 19, DIM),
                       label("a random forest then sorts the air into safe · warning · hazardous", 20, DIM)).arrange(m.DOWN, buff=0.3).move_to([0, 0.8, 0])
        self.line(
            "At the hub, the dust becomes [a PM two point five reading,] and rough estimates of larger dust and carbon monoxide are worked out from the two sensors. "
            "145 is [past the warning limit of sixty.] And a random forest [sorts the air into safe, warning or hazardous.]",
            m.AnimationGroup(m.FadeIn(hub[0]), m.FadeIn(hub[1]), m.FadeIn(hub[3])),
            m.FadeIn(hub[2], shift=0.15 * m.UP),
            m.FadeIn(hub[4], shift=0.15 * m.UP),
        )
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
