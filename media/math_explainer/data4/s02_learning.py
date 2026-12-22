"""Real data · Part 4 · Scene 2 — how the flood GRU learns: one window in, five level changes and a rise chance out,
44,806 weights that start random, guess / measure / nudge, 108 nudges a pass, and the 2025 check that picked 14 passes."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from data_common import *

ROOT = HERE.parents[1]
SRC = (ROOT / "ai" / "train_flood_real.py").read_text()
assert "for idx in torch.randperm(len(xt)).split(512):" in SRC and "hidden_dim=64, num_layers=2" in SRC
assert "STEP_MIN, HIST, AHEAD = 15, 10, 5" in SRC and "RISE_M = 0.5" in SRC
TF = R["train"]["flood"]
BAL, VAL = TF["balance"], TF["val_mae"][:25]
WEIGHTS = TF["weights"]
assert WEIGHTS == 44806
PER_PASS = BAL["busy"] + BAL["calm_kept"]
assert -(-PER_PASS // 512) == 108  # nudges in one pass
BEST = TF["best_epoch"]
assert BEST == 14 and round(100 * min(VAL)) == 20 and VAL.index(min(VAL)) + 1 == BEST


class Learning(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        head = label("the flood model", 26, PINK).move_to([-6.2, 3.15, 0], aligned_edge=m.LEFT)
        rows = [BLUE, TEAL, TEAL]
        grid = m.VGroup(*[m.VGroup(*[m.Square(0.27, stroke_width=1, stroke_color=BG, fill_color=c, fill_opacity=0.25 + 0.06 * k)
                                     for k in range(10)]).arrange(m.RIGHT, buff=0.05) for c in rows]).arrange(m.DOWN, buff=0.08)
        grid.move_to([-4.3, 1.1, 0])
        gl = m.VGroup(label("river change", 18, BLUE), label("rain: last hour, last day", 18, TEAL)).arrange(m.RIGHT, buff=0.3) \
            .next_to(grid, m.DOWN, buff=0.2)
        steps = label("10 steps = 2½ hours", 18, DIM).next_to(grid, m.UP, buff=0.15)
        box = m.RoundedRectangle(width=2.2, height=1.6, corner_radius=0.15, stroke_color=PINK, stroke_width=2.5, fill_color=CHIP,
                                 fill_opacity=1).move_to([-0.6, 1.1, 0])
        gru = label("GRU", 34, PINK).move_to(box)
        a_in = m.Arrow(grid.get_right(), box.get_left(), buff=0.15, color=DIM, stroke_width=3)
        self.line("[Start with the flood model.] [It reads one window: two and a half hours of river changes and rain,] "
                  "[and passes it through a network called a G R U.]",
                  m.FadeIn(head), m.AnimationGroup(m.FadeIn(grid, lag_ratio=0.02), m.FadeIn(gl), m.FadeIn(steps)),
                  m.AnimationGroup(m.GrowArrow(a_in), m.FadeIn(box), m.FadeIn(gru)))
        loop = m.Arc(radius=0.35, start_angle=-0.3, angle=m.PI * 1.6, color=PINK, stroke_width=2.5).add_tip(tip_length=0.15) \
            .next_to(box, m.UP, buff=0.05)
        mem = label("memory", 18, PINK).next_to(loop, m.RIGHT, buff=0.1)
        hl = m.SurroundingRectangle(m.VGroup(*[r[0] for r in grid]), color=YELLOW, buff=0.04, stroke_width=2.5)
        self.line("[A G R U reads the ten steps in order,] [carrying a memory of what it has seen from one step to the next.]",
                  m.AnimationGroup(m.FadeIn(hl), m.Succession(*[hl.animate(run_time=0.25).move_to(m.VGroup(*[r[k] for r in grid])) for k in range(1, 10)])),
                  m.AnimationGroup(m.Create(loop), m.FadeIn(mem)))
        # two answers
        bx0 = 2.2
        guess_h = [0.35, 0.5, 0.62, 0.9, 1.0]  # a sketch
        bars = m.VGroup(*[m.Rectangle(width=0.36, height=h, stroke_width=0, fill_color=BLUE, fill_opacity=0.85)
                          .move_to([bx0 + 0.5 * k, 0.55, 0], aligned_edge=m.DOWN) for k, h in enumerate(guess_h)])
        base = m.Line([bx0 - 0.3, 0.55, 0], [bx0 + 2.3, 0.55, 0], color=DIM, stroke_width=2)
        tl = m.VGroup(label("+15", 16, DIM).next_to(bars[0], m.DOWN, buff=0.35), label("+75 min", 16, DIM).next_to(bars[4], m.DOWN, buff=0.35))
        bl = label("river change ahead", 18, BLUE).next_to(base, m.UP, buff=1.35).align_to(base, m.LEFT)
        a_out = m.Arrow(box.get_right(), [bx0 - 0.4, 1.1, 0], buff=0.15, color=DIM, stroke_width=3)
        chance = m.VGroup(label("chance of a rise", 18, PINK), label("of 0.5 m or more", 18, PINK), label("12%", 40, PINK)) \
            .arrange(m.DOWN, buff=0.08).move_to([5.6, 1.1, 0])
        self.line("[Out come two answers:] [how far the river will move at each of the next five steps,] [and the chance it rises half a metre or more.]",
                  m.GrowArrow(a_out), m.AnimationGroup(m.Create(base), m.FadeIn(bars, lag_ratio=0.15), m.FadeIn(tl), m.FadeIn(bl)),
                  m.FadeIn(chance, shift=0.1 * m.LEFT))
        sk = label("a sketch", 18, DIM).move_to([5.6, 0.0, 0])
        self.play(m.FadeIn(sk), run_time=0.4)
        # the weights
        rng = np.random.default_rng(5)
        pal = [BLUE, PINK, TEAL, YELLOW, PURPLE]
        dots = m.VGroup(*[m.Dot(radius=0.05, color=pal[rng.integers(5)]) for _ in range(24 * 6)]).arrange_in_grid(6, 24, buff=0.12)
        dots.move_to([-1.3, -1.3, 0])
        wl = label(f"{WEIGHTS:,} weights", 22, INK).next_to(dots, m.UP, buff=0.18)
        link = m.DashedLine(box.get_bottom(), wl.get_top() + 0.05 * m.UP, color=DIM, stroke_width=1.5)
        junk = m.VGroup(*[m.Rectangle(width=0.36, height=h, stroke_width=0, fill_color=BLUE, fill_opacity=0.85)
                          .move_to([bx0 + 0.5 * k, 0.55, 0], aligned_edge=m.DOWN) for k, h in enumerate([0.9, 0.12, 1.15, 0.3, 0.55])])
        self.line("[Inside, the model is forty-four thousand eight hundred and six numbers, called weights.] "
                  "[They start out random, so its first answers are nonsense.]",
                  m.AnimationGroup(m.FadeIn(dots, lag_ratio=0.003), m.FadeIn(wl), m.Create(link)), m.Transform(bars, junk))
        truth = m.VGroup(*[m.Rectangle(width=0.36, height=h, stroke_color=YELLOW, stroke_width=2.5, fill_opacity=0)
                           .move_to([bx0 + 0.5 * k, 0.55, 0], aligned_edge=m.DOWN) for k, h in enumerate(guess_h)])
        errs = m.VGroup(*[m.Line([bx0 + 0.5 * k + 0.24, 0.55 + a, 0], [bx0 + 0.5 * k + 0.24, 0.55 + b, 0], color=RED, stroke_width=4)
                          for k, (a, b) in enumerate(zip([0.9, 0.12, 1.15, 0.3, 0.55], guess_h))])
        tr_l = m.VGroup(label("what really happened", 16, YELLOW), label("how wrong: the error", 16, RED)).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.06) \
            .next_to(tl, m.DOWN, buff=0.15).align_to(base, m.LEFT)
        self.line("[Learning means: make a guess, and measure how wrong it was.]",
                  m.AnimationGroup(m.FadeIn(truth), m.FadeIn(errs), m.FadeIn(tr_l)))
        nudged = m.VGroup(*[d.copy().set_color(pal[rng.integers(5)]) for d in dots])
        closer = m.VGroup(*[m.Rectangle(width=0.36, height=h, stroke_width=0, fill_color=BLUE, fill_opacity=0.85)
                            .move_to([bx0 + 0.5 * k, 0.55, 0], aligned_edge=m.DOWN) for k, h in enumerate([0.45, 0.42, 0.75, 0.78, 0.92])])
        errs2 = m.VGroup(*[m.Line([bx0 + 0.5 * k + 0.24, 0.55 + a, 0], [bx0 + 0.5 * k + 0.24, 0.55 + b, 0], color=RED, stroke_width=4)
                           for k, (a, b) in enumerate(zip([0.45, 0.42, 0.75, 0.78, 0.92], guess_h))])
        self.line("[Then nudge every weight a tiny step in the direction that makes the error smaller.]",
                  m.AnimationGroup(m.Transform(dots, nudged, lag_ratio=0.002), m.Transform(bars, closer), m.Transform(errs, errs2)))
        cnt = m.VGroup(label("after every 512 windows: a nudge", 20, INK), label(f"{-(-PER_PASS // 512)} nudges: one pass through the data", 20, PINK)) \
            .arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.1).move_to([1.75, -1.55, 0], aligned_edge=m.LEFT)
        self.line("[It does that after every five hundred and twelve windows,] [a hundred and eight times in one pass through the training data.]",
                  m.FadeIn(cnt[0], shift=0.1 * m.UP), m.FadeIn(cnt[1], shift=0.1 * m.UP))
        self.wait(0.4)
        self.clear_all(0.6)

        # ── how many passes: the check on 2025 ──
        ox, oy, W, H = -4.6, -1.7, 8.4, 3.6
        lo, hi = 0.2, 0.24
        px = lambda e: ox + W * (e - 1) / 24
        py = lambda v: oy + H * (v - lo) / (hi - lo)
        ax = m.VGroup(m.Line([ox, oy, 0], [ox + W, oy, 0], color=DIM, stroke_width=2), m.Line([ox, oy, 0], [ox, oy + H, 0], color=DIM, stroke_width=2))
        yt = m.VGroup(*[label(f"{round(100 * v)} cm", 18, DIM).next_to([ox, py(v), 0], m.LEFT, buff=0.12) for v in (0.2, 0.22, 0.24)])
        xt = m.VGroup(*[label(str(e), 18, DIM).next_to([px(e), oy, 0], m.DOWN, buff=0.12) for e in (1, 5, 10, 15, 20, 25)])
        xl = label("passes through the training data", 20, DIM).next_to(xt, m.DOWN, buff=0.12)
        ttl = label("average error on 2025, moving water only", 22, INK).move_to([ox, oy + H + 0.45, 0], aligned_edge=m.LEFT)
        self.line("[After each pass, it's checked on 2025, a year it isn't learning from.]",
                  m.AnimationGroup(m.Create(ax), m.FadeIn(yt), m.FadeIn(xt), m.FadeIn(xl), m.FadeIn(ttl)))
        curve = m.VMobject(stroke_color=BLUE, stroke_width=3.5).set_points_as_corners([[px(e + 1), py(v), 0] for e, v in enumerate(VAL)])
        dots_ = m.VGroup(*[m.Dot([px(e + 1), py(v), 0], radius=0.045, color=BLUE) for e, v in enumerate(VAL)])
        best = m.Dot([px(BEST), py(min(VAL)), 0], radius=0.1, color=YELLOW)
        bl = label(f"lowest: {100 * min(VAL):.1f} cm after {BEST} passes", 20, YELLOW).move_to([px(BEST), py(0.226), 0])
        stem = m.Line(bl.get_bottom() + 0.06 * m.DOWN, best.get_top() + 0.05 * m.UP, color=YELLOW, stroke_width=1.5)
        self.line("[The error on moving water drops fast, then levels off:] [the lowest, about twenty centimetres, came after fourteen passes.]",
                  m.AnimationGroup(m.Create(curve, run_time=2.0), m.FadeIn(dots_, lag_ratio=0.05)),
                  m.AnimationGroup(m.FadeIn(best, scale=1.6), m.FadeIn(stem), m.FadeIn(bl)))
        y_lo, y_hi = oy + 0.12, py(max(VAL[BEST - 1:])) + 0.18  # above the axis labels, around the flat tail
        tail = m.Rectangle(width=px(25) - px(BEST) + 0.3, height=y_hi - y_lo, stroke_color=DIM, stroke_width=1.5) \
            .move_to([(px(BEST) + px(25)) / 2, (y_lo + y_hi) / 2, 0])
        fin = label(f"the final model: 2023 – 2025, {BEST} passes", 24, PINK).move_to([ox + W / 2, oy + H + 0.45, 0]).align_to(ttl, m.LEFT)
        self.line("[More passes stopped helping,] [so the final model learned from all of 2023 to 2025, for exactly fourteen.]",
                  m.Create(tail), m.AnimationGroup(m.FadeOut(ttl), m.FadeIn(fin, shift=0.1 * m.UP)))
        self.wait(0.8)
        self.clear_all(0.8)
        self.wait(0.3)
