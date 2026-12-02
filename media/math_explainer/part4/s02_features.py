"""Part 4 · Scene 2 — from packet to features: distance → level, rain → mm/h, and the six inputs."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from common import *

LVL = 18 - (8 / 3) * 4.732   # web/server.py flood_level()


class Features(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        t = label("the forest was trained on water LEVEL, but the node measures DISTANCE", 21, DIM).move_to([0, 3.2, 0])
        ax = m.Axes(x_range=[2, 7, 1], y_range=[0, 14, 2], x_length=6.0, y_length=3.6,
                    axis_config={"color": DIM, "stroke_width": 2, "include_tip": False},
                    x_axis_config={"include_numbers": True, "font_size": 24}, y_axis_config={"include_numbers": True, "font_size": 24}).move_to([-2.6, 0.55, 0])
        xl = label("distance to water (m)", 20, DIM).next_to(ax.x_axis, m.DOWN, buff=0.45)
        yl = label("water level (m)", 20, DIM).next_to(ax.y_axis.get_top(), m.UP, buff=0.15).shift(0.6 * m.RIGHT)
        line = ax.plot(lambda d: 18 - 8 / 3 * d, x_range=[2.2, 6.6], color=TEAL, stroke_width=4)
        f = m.MathTex(r"\text{level} = 18 - \tfrac{8}{3}\,\text{distance}", font_size=38, color=TEAL).move_to([3.5, 2.3, 0])
        self.play(m.FadeIn(t), m.Create(ax), m.FadeIn(xl), m.FadeIn(yl), run_time=1.0)
        self.line(
            "First, a translation. The forest was trained on [the water's level,] but the node measures [distance down to the water.] "
            "So the hub converts one into the other, with [a straight line.]",
            m.Indicate(yl, color=TEAL),
            m.Indicate(xl, color=BLUE),
            m.AnimationGroup(m.Create(line), m.Write(f)),
        )
        pts = m.VGroup()
        for d_, l_, c, txt in [(4.5, 6, ORANGE, "warning"), (3.0, 10, RED, "danger")]:
            pts.add(m.VGroup(m.Dot(ax.c2p(d_, l_), color=c, radius=0.08), m.DashedLine(ax.c2p(d_, 0), ax.c2p(d_, l_), color=c, stroke_width=2),
                             m.DashedLine(ax.c2p(2, l_), ax.c2p(d_, l_), color=c, stroke_width=2), label(txt, 20, c).next_to(ax.c2p(d_, l_), m.UR, buff=0.1)))
        rule = m.MathTex(r"4.5\ \text{m} \to 6\ \text{m}, \qquad 3\ \text{m} \to 10\ \text{m}", font_size=32).move_to([3.5, 1.3, 0])
        self.line(
            "The line is chosen so the limits match: [4.5 metres of distance becomes a 6 metre level,] [and 3 metres becomes 10.]",
            m.AnimationGroup(m.FadeIn(pts[0]), m.Write(rule)),
            m.FadeIn(pts[1]),
        )
        ours = m.VGroup(m.Dot(ax.c2p(4.732, LVL), color=YELLOW, radius=0.1), m.DashedLine(ax.c2p(4.732, 0), ax.c2p(4.732, LVL), color=YELLOW, stroke_width=2.5),
                        m.DashedLine(ax.c2p(2, LVL), ax.c2p(4.732, LVL), color=YELLOW, stroke_width=2.5))
        calc = m.MathTex(r"18 - \tfrac83(4.73) = 5.38\ \text{m}", font_size=38, color=YELLOW).move_to([3.5, 0.1, 0])
        self.line(
            "Our reading, 4.73 metres, becomes [a level of 5.38 metres.]",
            m.AnimationGroup(m.Create(ours), m.Write(calc)),
        )
        self.clear_all(0.7)

        rows = [("water level", "5.38 m", "from the distance", BLUE),
                ("rain intensity", "12.4 mm/h", "0.62 × 20", C_ANALOG),
                ("pressure", "1008.2 hPa", "from the packet", TEAL),
                ("rainfall total", "12.24 mm", "hub's stored value", DIM),
                ("temperature", "31.5 °C", "hub's stored value", DIM),
                ("humidity", "78 %", "hub's stored value", DIM)]
        tbl = m.VGroup()
        for i, (a, b, c, col) in enumerate(rows):
            r_ = m.VGroup(label(a, 26, INK), label(b, 28, col), label(c, 20, DIM))
            r_[0].move_to([-4.2, 2.3 - i * 0.66, 0]).align_to([-2.4, 0, 0], m.RIGHT)
            r_[1].move_to([0, 2.3 - i * 0.66, 0])
            r_[2].move_to([3.6, 2.3 - i * 0.66, 0]).align_to([2.0, 0, 0], m.LEFT)
            tbl.add(r_)
        head = label("six inputs to the forest", 26, TEAL).move_to([0, 3.15, 0])
        self.line(
            "The forest takes [six inputs.] Three come straight from our packet: [level, rain intensity and pressure.] "
            "The other three, [total rainfall, temperature and humidity,] are the hub's latest stored values.",
            m.FadeIn(head),
            m.LaggedStart(*[m.FadeIn(r_, shift=0.15 * m.RIGHT) for r_ in tbl[:3]], lag_ratio=0.25),
            m.LaggedStart(*[m.FadeIn(r_, shift=0.15 * m.RIGHT) for r_ in tbl[3:]], lag_ratio=0.25),
        )
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
