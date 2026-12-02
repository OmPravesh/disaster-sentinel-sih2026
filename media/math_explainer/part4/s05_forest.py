"""Part 4 · Scene 5 — from one tree to a forest: overfitting, bootstrap samples (1 - 1/e), random features."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common import *
from toy import toy_data, grow, forest_map

COL = [GREEN, ORANGE, RED]
ROOTS = [("rainfall total", 32), ("water level", 24), ("rain intensity", 19), ("pressure", 10), ("temperature", 8), ("humidity", 7)]  # real: first question of each of the 100 trees


class Forest(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        X, y = toy_data()

        def plane(cx):
            ax = m.Axes(x_range=[0, 12, 4], y_range=[0, 300, 100], x_length=5.2, y_length=3.7,
                        axis_config={"color": DIM, "stroke_width": 2, "include_tip": False},
                        x_axis_config={"include_numbers": True, "font_size": 24}, y_axis_config={"include_numbers": True, "font_size": 24}).move_to([cx, 0.2, 0])
            return ax

        def regions(ax, cells, op=0.4):
            g = m.VGroup()
            for x0, x1, y0, y1, c in cells:
                a, b = ax.c2p(max(x0, 0), y0), ax.c2p(min(x1, 12), y1)
                g.add(m.Rectangle(width=b[0] - a[0], height=b[1] - a[1], stroke_width=0, fill_color=COL[c], fill_opacity=op).move_to((a + b) / 2))
            return g

        a1, a2 = plane(-3.2), plane(3.2)
        deep_leaves, _ = grow(X, y, 0, 30, box=(0.0, 12.0, 0.0, 300.0))
        r1 = regions(a1, deep_leaves)
        d1 = m.VGroup(*[m.Dot(a1.c2p(*p), radius=0.04, color=COL[c]) for p, c in zip(X, y)])
        t1 = label("one deep tree", 24, INK).next_to(a1, m.UP, buff=0.2)
        toy = label("toy data", 20, YELLOW).move_to([0, 3.35, 0])
        self.play(m.Create(a1), m.FadeIn(d1), m.FadeIn(t1), m.FadeIn(toy), run_time=0.8)
        self.line(
            "But a single deep tree has a problem. Grow it until every box is pure, and it starts [memorising noise:] tiny boxes, around single odd dots.",
            m.FadeIn(r1, run_time=1.6),
        )
        cells = forest_map(X, y, n_trees=40)
        r2 = regions(a2, cells, 0.45)
        d2 = m.VGroup(*[m.Dot(a2.c2p(*p), radius=0.04, color=COL[c]) for p, c in zip(X, y)])
        t2 = label("forest of 40 trees, voting", 24, TEAL).next_to(a2, m.UP, buff=0.2)
        self.line(
            "A random forest fixes this with [a crowd.] Grow many trees, each a little different, and [let them vote.] The jitter averages out.",
            m.AnimationGroup(m.Create(a2), m.FadeIn(d2), m.FadeIn(t2)),
            m.FadeIn(r2, run_time=1.6),
        )
        self.clear_all(0.7)

        # bootstrap
        title = label("bootstrap sample: draw n times, with replacement", 26, TEAL).move_to([0, 3.2, 0])
        balls = m.VGroup(*[m.VGroup(m.Circle(0.28, color=BLUE, fill_opacity=0.25, stroke_width=2), mono(str(i + 1), 22)) for i in range(10)]).arrange(m.RIGHT, buff=0.22).move_to([0, 2.0, 0])
        rng = np.random.default_rng(4)
        draws = rng.integers(0, 10, 10)
        picks = m.VGroup()
        for k, d in enumerate(draws):
            c = balls[d].copy().scale(0.8).move_to([-4.05 + 0.9 * k, 0.6, 0])
            picks.add(c)
        never = sorted(set(range(10)) - set(draws.tolist()))
        self.play(m.FadeIn(title), m.FadeIn(balls), run_time=0.8)
        self.line(
            "How do the trees become different? First, each tree trains on [a bootstrap sample:] examples drawn at random, with replacement. "
            "[Some get picked twice. Some, not at all.]",
            m.LaggedStart(*[m.TransformFromCopy(balls[d], picks[k]) for k, d in enumerate(draws)], lag_ratio=0.2, run_time=2.4),
            m.AnimationGroup(*[balls[i].animate.set_opacity(0.25) for i in never]),
        )
        f1 = m.MathTex(r"P(\text{never drawn}) = \left(1 - \tfrac{1}{n}\right)^{n} \ \xrightarrow{\ n\to\infty\ }\ \tfrac{1}{e} \approx 0.368", font_size=40).move_to([0, -0.6, 0])
        f2 = m.MathTex(r"\Rightarrow\ \text{each tree sees} \approx 1 - \tfrac1e = 63.2\%", font_size=38, color=YELLOW).move_to([0, -1.55, 0])
        self.line(
            "The chance one example is never drawn is [one minus one over n, to the power n.] For large n, that's [one over e: about 37 percent.] "
            "So each tree sees about [63 percent] of the examples.",
            m.Write(f1),
            m.Indicate(f1, color=YELLOW, scale_factor=1.03),
            m.Write(f2),
        )
        self.clear_all(0.7)
        real = m.VGroup(label("real flood forest · tree 0", 26, TEAL),
                        m.MathTex(r"\frac{7\,585 \text{ different examples}}{12\,000 \text{ draws}} = 63.2\%", font_size=46, color=YELLOW)).arrange(m.DOWN, buff=0.45).move_to([0, 0.6, 0])
        self.line(
            "In the real forest, tree zero saw [7,585 different examples, out of 12,000 draws: 63.2 percent.] Exactly as the maths predicts.",
            m.AnimationGroup(m.FadeIn(real[0]), m.Write(real[1])),
        )
        self.clear_all(0.7)

        # random features
        head = m.MathTex(r"\text{each split tries only } \sqrt{6} \approx 2 \text{ of the 6 inputs}", font_size=38).move_to([0, 3.1, 0])
        bars = m.VGroup()
        for i, (name, cnt) in enumerate(ROOTS):
            r_ = m.Rectangle(width=cnt * 0.2, height=0.42, stroke_width=0, fill_color=TEAL, fill_opacity=0.8)
            r_.move_to([-1.6, 2.0 - i * 0.62, 0]).align_to([-1.6, 0, 0], m.LEFT)
            bars.add(m.VGroup(r_, label(name, 22, INK).next_to([-1.75, r_.get_y(), 0], m.LEFT, buff=0.0), label(str(cnt), 22, TEAL).next_to(r_, m.RIGHT, buff=0.15)))
        cap = label("first question asked by each of the 100 real trees", 20, DIM).move_to([0, -1.85, 0])
        self.line(
            "Second, at every split, a tree may only look at [a random few inputs:] the square root of six, about two. "
            "So the trees ask [different first questions.] Here's what the hundred real trees ask first.",
            m.Write(head),
            m.AnimationGroup(m.LaggedStart(*[m.GrowFromEdge(b[0], m.LEFT) for b in bars], lag_ratio=0.15), *[m.FadeIn(b[1:]) for b in bars], m.FadeIn(cap)),
        )
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
