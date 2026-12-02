"""Software B · Scene 3 — inside POST /api/telemetry: heartbeat, sensor mapping, the 10-reading window, normalising,
random forest verdict, GRU forecast, hard limits, alarms, history."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from soft_common import *


class Ingest(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        steps = [("1 · heartbeat", "last_seen = now", TEAL), ("2 · name the readings", "l1_raw 14.0 → Slope_Angle", C_JSON),
                 ("3 · rolling window", "keep the recent readings", BLUE), ("4 · random forest", "Safe · Warning · Hazardous", PURPLE),
                 ("5 · GRU forecast", "+10 … +50 minutes", PURPLE), ("6 · hard limits", "slope ≥ 30° warn · ≥ 45° critical", ORANGE),
                 ("7 · alarms + history", "buzzer, strobe, charts", RED)]
        bxs = m.VGroup(*[box(a, b, col=c_, w=4.3, h=0.64, size=19) for a, b, c_ in steps]).arrange(m.DOWN, buff=0.09).move_to([-3.7, 0.65, 0])
        state = terminal(['node_states["SLD2"] = {', '  "connected": true,', '  "last_seen_ago": 0.0,', '  "Slope_Angle": 14.0,', '  "Soil_Saturation": 0.80,',
                          '  "status": "Safe",', '  "forecast": [...5 steps],', '}'], width=5.6, title="server memory", size=20,
                         colors={1: TEAL, 2: TEAL, 3: C_JSON, 4: C_JSON, 5: PURPLE, 6: PURPLE}).move_to([3.2, 0.4, 0])
        self.play(m.FadeIn(state[0]), m.FadeIn(state[1][0]), m.FadeIn(state[1][-1]), m.LaggedStart(*[m.FadeIn(b_) for b_ in bxs], lag_ratio=0.08), run_time=1.2)
        self.line(
            "When the packet arrives at slash A P I slash telemetry, seven things happen in a few milliseconds. First, [a heartbeat:] the server notes the time. "
            "If a node goes quiet for [more than fifteen seconds,] the dashboard marks it disconnected.",
            m.AnimationGroup(m.Indicate(bxs[0], color=TEAL, scale_factor=1.05), m.FadeIn(state[1][1]), m.FadeIn(state[1][2])),
            m.Indicate(state[1][2], color=TEAL, scale_factor=1.08),
        )
        self.line(
            "Second, the anonymous fields get [real names.] For the landslide node, l one raw becomes [the slope angle,] and l two raw becomes the soil saturation.",
            m.Indicate(bxs[1], color=C_JSON, scale_factor=1.05),
            m.AnimationGroup(m.FadeIn(state[1][3]), m.FadeIn(state[1][4])),
        )
        self.clear_all(0.7)

        # rolling window + normalisation
        win_l = label("the last 10 readings, oldest → newest", 22, BLUE).move_to([0, 2.9, 0])
        vals = [11.8, 12.0, 12.3, 12.6, 12.9, 13.2, 13.4, 13.7, 13.9, 14.0]
        cells = m.VGroup(*[m.VGroup(m.Rectangle(width=0.95, height=0.6, stroke_color=BLUE, stroke_width=2, fill_color=CHIP, fill_opacity=1), mono(f"{v:.1f}", 20, INK)) for v in vals])
        for c_ in cells:
            c_[1].move_to(c_[0])
        cells.arrange(m.RIGHT, buff=0.08).move_to([0, 2.15, 0])
        new = m.VGroup(m.Rectangle(width=0.95, height=0.6, stroke_color=YELLOW, stroke_width=2.5, fill_color=CHIP, fill_opacity=1), mono("14.1", 20, YELLOW))
        new[1].move_to(new[0])
        new.next_to(cells, m.RIGHT, buff=0.08)
        self.play(m.FadeIn(win_l), m.LaggedStart(*[m.FadeIn(c_) for c_ in cells], lag_ratio=0.05), run_time=1.0)
        self.line(
            "Third, the reading joins [a rolling window:] the most recent readings, like a short memory. When a new one arrives, [the oldest falls off the end.] "
            "The G R U from part five looks at the last ten.",
            m.Indicate(cells, color=BLUE, scale_factor=1.03),
            m.AnimationGroup(m.FadeIn(new, shift=0.3 * m.LEFT), cells[0].animate.set_opacity(0.15), run_time=1.2),
        )
        norm = m.MathTex(r"x_{\text{scaled}} = \frac{x - x_{\min}}{x_{\max} - x_{\min}}", font_size=40).move_to([-3.0, 0.4, 0])
        nl = m.VGroup(label("every input squeezed into 0 … 1,", 20, DIM), label("using the min and max from training", 20, DIM)).arrange(m.DOWN, buff=0.06).next_to(norm, m.DOWN, buff=0.25)
        rf = box("random forest", "verdict for now: Safe / Warning / Hazardous", col=PURPLE, w=5.6, h=1.0, size=22).move_to([3.3, 0.85, 0])
        gru = box("GRU", "five steps ahead: +10, +20 … +50 minutes", col=PURPLE, w=5.6, h=1.0, size=22).move_to([3.3, -0.45, 0])
        self.line(
            "Before the A I sees them, the numbers are [scaled to between zero and one,] using the smallest and largest values from training. "
            "Then two models run: [the random forest] gives a verdict for right now, and [the G R U] forecasts the next fifty minutes.",
            m.AnimationGroup(m.Write(norm), m.FadeIn(nl)),
            m.FadeIn(rf, shift=0.1 * m.LEFT),
            m.FadeIn(gru, shift=0.1 * m.LEFT),
        )
        cache = label("if nothing changed since the last request, the saved forecast is reused · no wasted work", 19, DIM).move_to([0, -1.55, 0])
        self.play(m.FadeIn(cache), run_time=0.6)
        self.wait(0.6)
        self.clear_all(0.7)

        # hard limits + alarms
        rule = m.VGroup(label("a reading past a hard limit is at least that serious,", 24, ORANGE), label("whatever the model says", 24, ORANGE)).arrange(m.DOWN, buff=0.08).move_to([0, 2.6, 0])
        nlin = m.NumberLine(x_range=[0, 60, 10], length=9.0, color=DIM, include_numbers=True, font_size=22).move_to([0, 1.2, 0])
        zones = m.VGroup(m.Line(nlin.n2p(0), nlin.n2p(30), color=GREEN, stroke_width=10), m.Line(nlin.n2p(30), nlin.n2p(45), color=ORANGE, stroke_width=10),
                         m.Line(nlin.n2p(45), nlin.n2p(60), color=RED, stroke_width=10)).shift(0.22 * m.UP)
        zl = m.VGroup(label("model decides", 18, GREEN).next_to(zones[0], m.UP, buff=0.1), label("at least Warning", 18, ORANGE).next_to(zones[1], m.UP, buff=0.1),
                      label("Hazardous", 18, RED).next_to(zones[2], m.UP, buff=0.1))
        deg = label("slope (°)", 18, DIM).next_to(nlin, m.RIGHT, buff=0.2)
        self.line(
            "Sixth, a safety net. Models can be wrong, so the server also keeps [hard limits.] For the landslide node, [a slope past thirty degrees] is at least a warning, "
            "and [past forty-five,] hazardous, no matter what the model says.",
            m.FadeIn(rule),
            m.AnimationGroup(m.Create(nlin), m.FadeIn(deg), m.Create(zones[0]), m.FadeIn(zl[0]), m.Create(zones[1]), m.FadeIn(zl[1])),
            m.AnimationGroup(m.Create(zones[2]), m.FadeIn(zl[2])),
        )
        last = m.VGroup(box("any node Hazardous?", col=RED, w=3.6, h=0.8, size=22), label("→", 30, DIM), box("buzzer + strobe ON", "Jetson GPIO pins", col=RED, w=3.6, h=0.95, size=22),
                        label("+", 30, DIM), box("history + incident log", "for the charts and alerts page", col=TEAL, w=4.0, h=0.95, size=22)).arrange(m.RIGHT, buff=0.2).move_to([0, -1.2, 0])
        self.line(
            "And finally: if any node is hazardous, [the buzzer and strobe switch on,] and the reading is [added to the history] that the charts draw.",
            m.LaggedStart(*[m.FadeIn(x) for x in last[:3]], lag_ratio=0.3),
            m.LaggedStart(*[m.FadeIn(x) for x in last[3:]], lag_ratio=0.3),
        )
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
