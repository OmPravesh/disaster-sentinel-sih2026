"""Node SLD2 · Scene 8 — the pressure score, the weighted vote, the rain-only test, report rate, the real packet, the hub."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from nodes_common import *

# computed with float32 exactly as main.cpp does (raw accel 800/585/3973 → 14.0067°, soil N=1520 → 80 %, 1001 hPa, battery N=2400, seq 1287)
PKT = "FF 53 4C 44 32 03 63 1B 60 41 50 00 00 A0 42 50 00 40 7A 44 3C 4C 03 48 07 05 68 E6 0D".split()


class Decide(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        nl = m.NumberLine(x_range=[990, 1016, 1], length=9.6, color=DIM, tick_size=0.06).move_to([0, 1.9, 0])
        ul = label("hPa", 22, DIM).next_to(nl, m.RIGHT, buff=0.2)
        std = m.VGroup(m.Line(nl.n2p(1013) + 0.25 * m.DOWN, nl.n2p(1013) + 0.25 * m.UP, color=GREEN, stroke_width=5),
                       label("1013 · sea-level standard", 22, GREEN).next_to(nl.n2p(1013), m.DOWN, buff=0.35))
        drop = m.Line(nl.n2p(1013), nl.n2p(993), color=TEAL, stroke_width=10).shift(0.25 * m.UP)
        drop_l = m.VGroup(label("score rises from 0 to 1 over a 20 hPa drop", 22, TEAL).next_to(drop, m.UP, buff=0.18),
                          mono("993", 22, TEAL).next_to(nl.n2p(993), m.DOWN, buff=0.35))
        self.play(m.Create(nl), m.FadeIn(ul), run_time=0.7)
        self.line(
            "The third clue is [air pressure,] from the B M E two eighty on the second bus. Storms are areas of low pressure, "
            "so the score measures [how far the pressure has fallen] below 1013 hectopascals, the standard pressure at sea level.",
            m.FadeIn(std),
            m.AnimationGroup(m.Create(drop), m.FadeIn(drop_l)),
        )
        l3 = m.MathTex(r"L_3 = \operatorname{clip}\!\left(\frac{1013 - p}{20},\ 0,\ 1\right)", font_size=38, color=TEAL).move_to([0, 0.0, 0])
        ex = m.MathTex(r"p = 1001\ \text{hPa}:\ \ \frac{12}{20} = 0.60", font_size=36, color=YELLOW).move_to([0, -1.0, 0])
        mark = m.VGroup(m.Dot(nl.n2p(1001), color=YELLOW, radius=0.1), mono("1001", 22, YELLOW).next_to(nl.n2p(1001), m.DOWN, buff=0.35))
        san = label("readings outside 300–1200 hPa or −40–85 °C are thrown away", 20, DIM).move_to([0, -1.95, 0])
        self.line(
            "A falling twenty hectopascals takes the score from zero to one. Our storm reads [1001: a score of 0.60.] "
            "And as always, [impossible readings are thrown away.]",
            m.AnimationGroup(m.Write(l3), m.FadeIn(mark), m.Write(ex)),
            m.FadeIn(san),
        )
        self.clear_all(0.7)

        vote = m.MathTex(r"S = 0.5\,L_1 + 0.3\,L_2 + 0.2\,L_3", font_size=46).move_to([0, 2.5, 0])
        names = label("tilt · soil water · air pressure", 22, DIM).next_to(vote, m.DOWN, buff=0.2)
        calc = m.MathTex(r"0.5(0.80) + 0.3(0.80) + 0.2(0.60) = 0.76", font_size=40, color=YELLOW).move_to([0, 0.9, 0])
        verdict = m.MathTex(r"0.76 \ge 0.70 \ \Rightarrow\ \text{priority packet } \texttt{0xFF}", font_size=36, color=RED).move_to([0, -0.1, 0])
        self.line(
            "The three scores meet in [the same weighted vote] as the other nodes. Here, tilt gets half, soil water thirty percent, and pressure twenty. "
            "Our slope scores [0.76.] Above 0.7, so [it's a priority packet.]",
            m.AnimationGroup(m.Write(vote), m.FadeIn(names)),
            m.Write(calc),
            m.Write(verdict),
        )
        self.clear_all(0.7)

        cases = m.VGroup()
        for head, eq, tag, col in [("soaked, not moving", r"0.3(0.8) + 0.2(0.6) = 0.36", "normal", GREEN),
                                   ("leaning 8°", r"0.5(0.4) + 0.36 = 0.56", "elevated", ORANGE),
                                   ("leaning 14°", r"0.5(0.8) + 0.36 = 0.76", "priority", RED)]:
            cases.add(m.VGroup(label(head, 22, INK), m.MathTex(eq, font_size=30), label(tag, 22, col)).arrange(m.DOWN, buff=0.16))
        cases.arrange(m.RIGHT, buff=0.7).move_to([0, 1.9, 0])
        worst = m.VGroup(label("the wettest storm, with no movement at all", 24, YELLOW),
                         m.MathTex(r"0.5(0) + 0.3(1) + 0.2(1) = 0.50 < 0.70", font_size=34), label("only movement can trigger the alarm", 22, INK)).arrange(m.DOWN, buff=0.18).move_to([0, -0.9, 0])
        self.line(
            "Watch how the score grows on our slope. [Soaked but still:] 0.36, nothing unusual. [Leaning eight degrees:] 0.56, the node gets watchful. "
            "[Leaning fourteen:] 0.76, alarm.",
            m.FadeIn(cases[0], shift=0.15 * m.UP),
            m.FadeIn(cases[1], shift=0.15 * m.UP),
            m.FadeIn(cases[2], shift=0.15 * m.UP),
        )
        self.line(
            "And even [the wettest storm imaginable,] with no movement at all, adds up to [only 0.5.] Water raises the node's attention, "
            "but [only real movement] can raise the alarm.",
            m.FadeIn(worst[0], shift=0.15 * m.UP),
            m.Write(worst[1]),
            m.FadeIn(worst[2]),
        )
        self.clear_all(0.7)

        tl = m.NumberLine(x_range=[0, 6, 1], length=9.0, color=DIM).move_to([1.4, -0.3, 0])
        tn = m.VGroup(*[label(str(v), 20, DIM).next_to(tl.n2p(v), m.DOWN, buff=0.15) for v in range(0, 7)])
        rows = []
        for y, step, txt, col in [(2.2, 2.0, "normal: every 2 s", GREEN), (1.5, 1.5, "S ≥ 0.5: every 1.5 s", ORANGE), (0.8, 1.0, "S ≥ 0.7: every 1 s", RED)]:
            d = m.VGroup(*[m.Dot(tl.n2p(t) + y * m.UP, color=col, radius=0.09) for t in np.arange(0, 6.01, step)])
            rows.append((d, label(txt, 22, col).move_to([-4.6, y, 0])))
        tlab = label("seconds", 20, DIM).next_to(tl, m.DOWN, buff=0.5)
        rf = label("rate flag = 3 whenever S > 0.6", 20, DIM).move_to([0, -1.9, 0])
        self.play(m.Create(tl), m.FadeIn(tn), m.FadeIn(tlab), run_time=0.7)
        self.line(
            "Landslides can be fast, so this node is the chattiest of all: [every two seconds] normally, [every second and a half] once the score passes one half, "
            "and [every single second] in priority mode.",
            m.AnimationGroup(m.FadeIn(rows[0][1]), m.LaggedStart(*[m.GrowFromCenter(d) for d in rows[0][0]], lag_ratio=0.1)),
            m.AnimationGroup(m.FadeIn(rows[1][1]), m.LaggedStart(*[m.GrowFromCenter(d) for d in rows[1][0]], lag_ratio=0.1)),
            m.AnimationGroup(m.FadeIn(rows[2][1]), m.LaggedStart(*[m.GrowFromCenter(d) for d in rows[2][0]], lag_ratio=0.1), m.FadeIn(rf)),
        )
        self.clear_all(0.7)

        cells = packet_cells(PKT, {0: RED, 26: PURPLE, 27: PURPLE})
        braces = packet_braces(cells)
        title = label("the SLD2 packet · same 29-byte layout", 24, INK).move_to([0, 2.7, 0])
        self.play(m.FadeIn(title), m.LaggedStart(*[m.FadeIn(c) for c in cells], lag_ratio=0.03), run_time=1.4)
        raws = m.MathTex(r"\text{L1 raw} = 14.0^\circ,\quad \text{L2 raw} = 80.0\,\%,\quad \text{L3 raw} = 1001.0\ \text{hPa}", font_size=32, color=YELLOW).move_to([0, -1.2, 0])
        self.line(
            "[Same 29-byte layout again,] with type three for landslide. The raw values travel as floating-point numbers: [the tilt in degrees, the moisture in percent, and the pressure in hectopascals.]",
            m.LaggedStart(*[m.FadeIn(b_) for b_ in braces], lag_ratio=0.05, run_time=1.4),
            m.AnimationGroup(m.Write(raws), *[m.Indicate(cells[i][1], color=YELLOW, scale_factor=1.4) for i in (6, 7, 8, 9)]),
        )
        tail = m.MathTex(r"\text{scores } 80,\,80,\,60 \ \to\ S = 76 = \texttt{0x4C}\quad \text{battery } 72\%\quad \text{CRC } \texttt{0xE668}", font_size=30).move_to([0, -2.05, 0])
        self.line(
            "Then the scores as whole numbers, [seventy six for the vote,] the rate flag, the battery, a sequence number, and the C R C that [proves nothing was damaged in the air.]",
            m.AnimationGroup(m.Write(tail), m.Indicate(cells[21][1], color=YELLOW, scale_factor=1.5)),
            m.AnimationGroup(m.Indicate(cells[26][1], color=PURPLE, scale_factor=1.5), m.Indicate(cells[27][1], color=PURPLE, scale_factor=1.5)),
        )
        self.clear_all(0.7)

        hub = m.VGroup(label("at the hub", 28, GREEN),
                       label("Slope_Angle = 14.0°      Soil_Saturation = 0.80", 28, INK),
                       label("limits on the lean: warning at 30° · critical at 45°", 22, ORANGE),
                       label("the random forest from part four leans on: slope 35% · soil water 31% · rainfall 29%", 20, DIM)).arrange(m.DOWN, buff=0.35).move_to([0, 0.8, 0])
        self.line(
            "At the hub, the tilt becomes [a slope angle,] and moisture becomes [a saturation fraction.] The hub has its own hard limits, "
            "and a random forest, like the one in part four, that [weighs slope, soil water and rainfall] together.",
            m.AnimationGroup(m.FadeIn(hub[0]), m.Write(hub[1])),
            m.FadeIn(hub[2], shift=0.15 * m.UP),
            m.FadeIn(hub[3], shift=0.15 * m.UP),
        )
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
