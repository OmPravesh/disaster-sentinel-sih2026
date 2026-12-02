"""Part 5 · Scene 1 — the forest saw a moment; the hub needs memory."""
import json
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from common import *

D = json.loads((pathlib.Path(__file__).resolve().parent / "gru_data.json").read_text())


class Intro(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        ax0 = m.Axes(x_range=[0, 90, 10], y_range=[4.5, 6.0, 0.5], x_length=7.6, y_length=3.4,
                     axis_config={"color": DIM, "stroke_width": 2, "include_tip": False},
                     y_axis_config={"include_numbers": True, "font_size": 24, "decimal_number_config": {"num_decimal_places": 1}, "numbers_to_exclude": [4.5]}).move_to([-1.3, 0.5, 0])
        xnums = m.VGroup(*[label(str(t), 22, DIM).next_to(ax0.c2p(t + 90, 4.5), m.DOWN, buff=0.15) for t in range(-90, 1, 30)])

        class _Ax:
            c2p = staticmethod(lambda t, d: ax0.c2p(t + 90, d))
            x_axis = ax0.x_axis
            y_axis = ax0.y_axis
        ax = _Ax()
        xl = label("minutes ago", 20, DIM).next_to(ax.x_axis, m.DOWN, buff=0.45)
        yl = label("distance to water (m)", 20, DIM).next_to(ax.y_axis.get_top(), m.UP, buff=0.15).shift(0.8 * m.RIGHT)
        ts = np.arange(-90, 1, 10)
        dots = m.VGroup(*[m.Dot(ax.c2p(t, d), radius=0.08, color=BLUE) for t, d in zip(ts, D["dist"])])
        line = m.VMobject(stroke_color=BLUE, stroke_width=3).set_points_as_corners([ax.c2p(t, d) for t, d in zip(ts, D["dist"])])
        self.play(m.Create(ax0), m.FadeIn(xnums), m.FadeIn(xl), m.FadeIn(yl), run_time=1.0)
        self.add(dots[-1])
        ring = m.Circle(radius=0.25, color=TEAL, stroke_width=3).move_to(dots[-1])
        self.line(
            "In part four, the forest judged [a single moment,] and called the river safe. But over the last ninety minutes, "
            "the river was [rising, faster and faster.]",
            m.AnimationGroup(m.GrowFromCenter(dots[-1]), m.Create(ring)),
            m.AnimationGroup(m.LaggedStart(*[m.GrowFromCenter(d) for d in dots[:-1]], lag_ratio=0.1), m.Create(line, run_time=2.0)),
        )
        arr = m.Arrow(ax.c2p(0, D["dist"][-1]), ax.c2p(0, D["dist"][-1]) + np.array([1.0, -0.25, 0]), buff=0.15, color=PINK, stroke_width=4)
        q = label("what comes next?", 24, PINK).next_to(arr.get_end(), m.RIGHT, buff=0.1)
        self.line(
            "To see where it's heading, the hub needs [memory:] a model that reads the last readings in order, and asks: [what comes next?]",
            m.Indicate(line, color=YELLOW, scale_factor=1.0),
            m.AnimationGroup(m.FadeIn(q), m.GrowArrow(arr)),
        )
        self.clear_all(0.7)
        card = section_title("PART 5", "How a network learns to see the future", color=PINK).move_to(m.ORIGIN)
        self.play(m.FadeIn(card, shift=0.2 * m.UP), run_time=1.2)
        self.wait(1.4)
        self.play(m.FadeOut(card), run_time=0.8)
        self.wait(0.3)
