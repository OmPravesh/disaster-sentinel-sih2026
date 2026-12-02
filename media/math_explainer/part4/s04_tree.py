"""Part 4 · Scene 4 — growing a tree: recursive splits on the toy plane, then our packet's real path through tree 0."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common import *
from toy import toy_data, grow

COL = [GREEN, ORANGE, RED]
# our packet's real decision path through tree 0 of models/flood_model.joblib (sklearn 1.9.0)
PATH = [("rainfall total", "12.24", "≤", "69.35"), ("water level", "5.38", "≤", "6.15"), ("water level", "5.38", ">", "5.19"),
        ("water level", "5.38", "≤", "5.81"), ("humidity", "78.0", ">", "49.98"), ("water level", "5.38", "≤", "5.63"),
        ("humidity", "78.0", ">", "52.05"), ("humidity", "78.0", "≤", "80.24"), ("water level", "5.38", ">", "5.20"),
        ("rain intensity", "12.4", ">", "7.62"), ("rainfall total", "12.24", "≤", "60.13"), ("rainfall total", "12.24", "≤", "56.28"),
        ("pressure", "1008.2", "≤", "1026.26")]


class Tree(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        X, y = toy_data()
        ax = m.Axes(x_range=[0, 12, 2], y_range=[0, 300, 100], x_length=7.0, y_length=4.0,
                    axis_config={"color": DIM, "stroke_width": 2, "include_tip": False},
                    x_axis_config={"include_numbers": True, "font_size": 22}, y_axis_config={"include_numbers": True, "font_size": 22}).move_to([-1.6, 0.6, 0])
        xl = label("water level (m)", 20, DIM).next_to(ax.x_axis, m.DOWN, buff=0.42)
        yl = label("rainfall total (mm)", 20, DIM).next_to(ax.y_axis.get_top(), m.UP, buff=0.15)
        toy = label("toy data", 20, YELLOW).move_to([4.8, 3.3, 0])
        dots = m.VGroup(*[m.Dot(ax.c2p(*p), radius=0.05, color=COL[c]) for p, c in zip(X, y)])
        self.add(ax, xl, yl, toy, dots)
        self.play(m.FadeIn(m.VGroup(ax, xl, yl, toy, dots)), run_time=0.8)

        def region(x0, x1, y0, y1, c, op=0.22):
            a, b = ax.c2p(max(x0, 0), y0), ax.c2p(min(x1, 12), y1)
            return m.Rectangle(width=b[0] - a[0], height=b[1] - a[1], stroke_width=0, fill_color=COL[c], fill_opacity=op).move_to((a + b) / 2)

        def split_line(f, t, bx):
            x0, x1, y0, y1 = bx
            if f == 0:
                return m.Line(ax.c2p(t, y0), ax.c2p(t, y1), color=YELLOW, stroke_width=3)
            return m.Line(ax.c2p(max(x0, 0), t), ax.c2p(min(x1, 12), t), color=YELLOW, stroke_width=3)

        stages = []
        for depth in (1, 2, 3):
            leaves, splits = grow(X, y, 0, depth, box=(0.0, 12.0, 0.0, 300.0))
            stages.append((m.VGroup(*[region(*lf) for lf in leaves]), m.VGroup(*[split_line(f, t, bx) for f, t, bx, d in splits])))
        lbl = lambda d: label(f"depth {d}", 26, INK).move_to([4.8, 2.6, 0])
        cur_r, cur_s, cur_l = stages[0][0], stages[0][1], lbl(1)
        l2, l3 = lbl(2), lbl(3)
        self.line(
            "After the first question, the tree [asks again inside each half,] and again, each time choosing the question that best un-mixes the colours.",
            m.AnimationGroup(m.FadeIn(cur_r), m.Create(cur_s), m.FadeIn(cur_l)),
        )
        self.line(
            "With each level, the plane is cut into [smaller boxes,] and every box gets [the colour most of its dots have.]",
            m.AnimationGroup(m.FadeOut(cur_r), m.FadeOut(cur_s), m.FadeOut(cur_l), m.FadeIn(stages[1][0]), m.FadeIn(stages[1][1]), m.FadeIn(l2)),
            m.AnimationGroup(m.FadeOut(stages[1][0]), m.FadeOut(stages[1][1]), m.FadeOut(l2), m.FadeIn(stages[2][0]), m.FadeIn(stages[2][1]), m.FadeIn(l3)),
        )
        p = m.Dot(ax.c2p(5.38, 120), color=YELLOW, radius=0.11)
        pl = m.VGroup(label("new reading", 22, YELLOW).move_to([3.4, ax.c2p(5.38, 120)[1] + 0.9, 0]))
        pl.add(m.Arrow(pl[0].get_left(), p.get_center(), buff=0.15, color=YELLOW, stroke_width=3))
        self.line(
            "To classify [a new reading,] you just drop it in, and see [which box it lands in.]",
            m.AnimationGroup(m.GrowFromCenter(p), m.FadeIn(pl)),
            m.Flash(p, color=YELLOW, flash_radius=0.4),
        )
        self.clear_all(0.7)

        # the real tree
        stats = m.VGroup(label("real flood forest · tree 0", 26, TEAL),
                         label("depth 19–28 across the forest · about 640 leaves per tree", 22, DIM)).arrange(m.DOWN, buff=0.15).move_to([0, 3.15, 0])
        rows = m.VGroup()
        for i, (feat, val, op, thr) in enumerate(PATH):
            col = GREEN if op == "≤" else ORANGE
            r_ = m.VGroup(label(f"{i + 1:>2}", 18, DIM), label(f"{feat}", 20, INK), label(f"{val} {op} {thr}", 20, col)).arrange(m.RIGHT, buff=0.22)
            rows.add(r_)
        left, right = m.VGroup(*rows[:7]), m.VGroup(*rows[7:])
        for col_g, x in ((left, -3.3), (right, 2.9)):
            col_g.arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.2)
            col_g.move_to([x, 0.55, 0])
        leaf = m.VGroup(m.RoundedRectangle(width=4.6, height=0.7, corner_radius=0.12, stroke_color=GREEN, stroke_width=3),
                        label("leaf: Safe  (65 training examples)", 22, GREEN))
        leaf[1].move_to(leaf[0])
        leaf.move_to([2.9, -1.2, 0])
        self.line(
            "The real trees are much deeper. Here's [our packet's actual path] through tree number zero: [thirteen questions,] "
            "about rainfall, level, humidity and pressure, until it reaches [a leaf, labelled safe.]",
            m.FadeIn(stats),
            m.LaggedStart(*[m.FadeIn(r_, shift=0.1 * m.RIGHT) for r_ in rows], lag_ratio=0.12, run_time=3.0),
            m.AnimationGroup(m.Create(leaf[0]), m.FadeIn(leaf[1])),
        )
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
