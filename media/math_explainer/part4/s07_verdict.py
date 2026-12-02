"""Part 4 · Scene 7 — the verdict and the twist: snapshot vs trend, what the forest learned, the hub's safety net."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from common import *

# real: P(safe) from models/flood_model.joblib when only the level changes (other inputs as in our packet)
SENS = [(5.4, 0.97), (5.8, 0.95), (6.0, 0.99), (6.2, 1.00), (6.5, 0.99), (7.0, 0.94)]


class Verdict(Narrated, m.Scene):
    def construct(self):
        self.setup_look()

        def card(title, big, sub, col, x):
            box = m.RoundedRectangle(width=4.6, height=2.6, corner_radius=0.16, stroke_color=col, stroke_width=3).move_to([x, 0.7, 0])
            g = m.VGroup(label(title, 24, DIM), label(big, 46, col, weight=m.BOLD), label(sub, 22, INK)).arrange(m.DOWN, buff=0.22).move_to(box)
            return m.VGroup(box, g)

        forest = card("the forest (hub)", "SAFE", "97 of 100 votes", GREEN, -3.0)
        node = card("the node's own maths (part 2)", "PRIORITY", "score 0.94 · header 0xFF", RED, 3.0)
        vs = label("?", 60, YELLOW).move_to([0, 0.7, 0])
        self.line(
            "So the forest says [safe, 97 percent sure.] But in part two, the node itself raised [a priority alarm,] with a score of 0.94. [Who's right?]",
            m.FadeIn(forest, shift=0.2 * m.RIGHT),
            m.FadeIn(node, shift=0.2 * m.LEFT),
            m.FadeIn(vs, scale=1.5),
        )
        forest_s = label("judges this single moment", 24, GREEN).next_to(forest, m.DOWN, buff=0.35)
        node_s = label("compares with its own recent past", 24, RED).next_to(node, m.DOWN, buff=0.35)
        self.line(
            "They're answering different questions. The node compared the river [with its own recent past:] rising three centimetres a minute, far outside normal. "
            "The forest only sees [this single moment,] and at this moment, the water is still below its warning level.",
            m.FadeIn(node_s),
            m.FadeIn(forest_s),
        )
        self.clear_all(0.7)

        ax = m.Axes(x_range=[5, 7.5, 0.5], y_range=[0.8, 1.05, 0.1], x_length=6.4, y_length=3.0,
                    axis_config={"color": DIM, "stroke_width": 2, "include_tip": False},
                    x_axis_config={"include_numbers": True, "font_size": 22, "decimal_number_config": {"num_decimal_places": 1}},
                    y_axis_config={"include_numbers": True, "font_size": 22, "decimal_number_config": {"num_decimal_places": 1}}).move_to([-2.4, 0.6, 0])
        xl = label("water level given to the forest (m)", 20, DIM).next_to(ax.x_axis, m.DOWN, buff=0.4)
        yl = label("P(safe)", 22, GREEN).next_to(ax.y_axis.get_top(), m.UP, buff=0.15)
        warn = m.DashedLine(ax.c2p(6, 0.8), ax.c2p(6, 1.05), color=ORANGE, stroke_width=2.5)
        wl = label("warning level 6 m", 20, ORANGE).next_to(ax.c2p(6, 1.05), m.UP, buff=0.12)
        pts = m.VGroup(*[m.Dot(ax.c2p(a, b), color=GREEN, radius=0.08) for a, b in SENS])
        ln = m.VMobject(stroke_color=GREEN, stroke_width=3).set_points_as_corners([ax.c2p(a, b) for a, b in SENS])
        note = m.VGroup(label("its top input, total rainfall,", 24, INK), label("is not in the packet:", 24, INK),
                        label("the hub supplies 12 mm", 24, YELLOW)).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.15).move_to([3.9, 1.3, 0])
        self.play(m.Create(ax), m.FadeIn(xl), m.FadeIn(yl), m.Create(warn), m.FadeIn(wl), run_time=1.0)
        self.line(
            "There's a second reason. The forest's most important input is total rainfall, and [our packet doesn't carry it,] "
            "so the hub uses its stored value: twelve millimetres.",
            m.FadeIn(note, shift=0.2 * m.LEFT),
        )
        self.line(
            "In the training data, floods came with heavy rain. So with only twelve millimetres, [even a level of seven metres still looks safe] to this forest.",
            m.AnimationGroup(m.Create(ln), m.LaggedStart(*[m.GrowFromCenter(p) for p in pts], lag_ratio=0.2)),
        )
        lesson = label("a model only knows the patterns in its training data", 28, YELLOW).move_to([0, 3.2, 0])
        self.line(
            "That's an important lesson about A I: [a model only knows the patterns in its training data.]",
            m.FadeIn(lesson, shift=0.2 * m.UP),
        )
        self.clear_all(0.7)

        # the hub's safety net
        nl = m.NumberLine(x_range=[2, 7, 0.5], length=10.5, color=DIM).move_to([0, 0.4, 0])
        nums = m.VGroup(*[label(f"{v:g}", 20, DIM).next_to(nl.n2p(v), m.DOWN, buff=0.15) for v in range(2, 8)])
        ul = label("distance from sensor to water (m)", 20, DIM).next_to(nl, m.DOWN, buff=0.6)
        zones = m.VGroup(m.Line(nl.n2p(2), nl.n2p(3), color=RED, stroke_width=12), m.Line(nl.n2p(3), nl.n2p(4.5), color=ORANGE, stroke_width=12),
                         m.Line(nl.n2p(4.5), nl.n2p(7), color=GREEN, stroke_width=12)).shift(0.25 * m.UP)
        zl = m.VGroup(label("Hazardous, always", 22, RED).next_to(zones[0], m.UP, buff=0.15), label("at least Warning", 22, ORANGE).next_to(zones[1], m.UP, buff=0.15),
                      label("the models decide", 22, GREEN).next_to(zones[2], m.UP, buff=0.15))
        ours = m.VGroup(m.Triangle(fill_color=YELLOW, fill_opacity=1, stroke_width=0).scale(0.14).rotate(np.pi).next_to(nl.n2p(4.73), m.UP, buff=0.55),
                        label("4.73 m", 20, YELLOW).next_to(nl.n2p(4.73), m.UP, buff=0.8))
        title = label("the hub's hard limits", 28, INK).move_to([0, 2.8, 0])
        self.play(m.FadeIn(title), m.Create(nl), m.FadeIn(nums), m.FadeIn(ul), run_time=0.8)
        self.line(
            "That's why the hub never trusts a single judge. It has [hard limits:] if the water comes within 4.5 metres of the sensor, "
            "it's [at least a warning.] Within 3 metres, [hazardous,] whatever the forest says.",
            m.AnimationGroup(m.Create(zones[2]), m.FadeIn(zl[2]), m.FadeIn(ours)),
            m.AnimationGroup(m.Create(zones[1]), m.FadeIn(zl[1])),
            m.AnimationGroup(m.Create(zones[0]), m.FadeIn(zl[0])),
        )
        self.clear_all(0.7)

        # bridge to part 5
        ax2 = m.Axes(x_range=[0, 10, 1], y_range=[0, 1, 0.5], x_length=9.0, y_length=3.0,
                     axis_config={"color": DIM, "stroke_width": 2, "include_tip": False, "include_ticks": False}).move_to([0, 0.5, 0])
        past = ax2.plot(lambda t: 0.2 + 0.03 * t + 0.02 * t * t, x_range=[0, 5], color=BLUE, stroke_width=4)
        fut = m.DashedVMobject(ax2.plot(lambda t: 0.2 + 0.03 * t + 0.02 * t * t, x_range=[5, 7.2], color=PINK, stroke_width=4), num_dashes=14)
        now = m.DashedLine(ax2.c2p(5, 0), ax2.c2p(5, 1), color=DIM)
        tl = m.VGroup(label("last readings", 22, BLUE).move_to(ax2.c2p(1.6, 0.85)), label("next hour?", 22, PINK).move_to(ax2.c2p(8.6, 0.85)),
                      label("now", 24, DIM).next_to(ax2.c2p(5, 0), m.DOWN, buff=0.15))
        self.line(
            "And it has [a forecaster] that watches the trend, not just the moment. In part five: how a G R U network remembers the last readings, "
            "and predicts [the next hour.]",
            m.AnimationGroup(m.Create(ax2), m.Create(past), m.Create(now), m.FadeIn(tl[0]), m.FadeIn(tl[2])),
            m.AnimationGroup(m.Create(fut), m.FadeIn(tl[1])),
        )
        self.clear_all(0.7)

        t1 = serif("Disaster Sentinel", 54)
        t2 = label("Part 4 · How a forest of questions makes a decision", 28, TEAL)
        t3 = label("Next — Part 5 · How a network learns to see the future (GRU)", 24, DIM)
        card_ = m.VGroup(t1, t2, t3).arrange(m.DOWN, buff=0.35)
        bar = m.Line(m.LEFT, m.RIGHT, color=TEAL, stroke_width=2)
        bar.width = t1.width + 0.6
        bar.next_to(t1, m.DOWN, buff=0.15)
        self.play(m.FadeIn(t1, shift=0.2 * m.UP), m.Create(bar), run_time=1.0)
        self.play(m.FadeIn(t2), run_time=0.6)
        self.play(m.FadeIn(t3), run_time=0.6)
        self.wait(2.5)
        self.play(m.FadeOut(m.VGroup(card_, bar)), run_time=1.2)
        self.wait(0.4)
