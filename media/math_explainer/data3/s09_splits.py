"""Real data · Part 3 · Scene 9 — why the test must be the future (overlapping windows leak), the time splits of all
three models (flood: choose epochs on 2025, refit 2023-2025, test 2026), the recipe so far, and the end card."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from data_common import *
from nodes_common import end_card

ROOT = HERE.parents[1]
FSRC = (ROOT / "ai" / "train_flood_real.py").read_text()
assert "VAL_YEAR, TEST_YEAR = 2025, 2026" in FSRC and "train(x[tr], y[tr], 25, x[va], y[va])" in FSRC
assert "best_ep = int(np.argmin(hist)) + 1" in FSRC and "train(x[tr | va], y[tr | va], best_ep)" in FSRC
assert "TEST_FROM = 2022" in (ROOT / "ai" / "train_fire_real.py").read_text()
assert "TEST_FROM = 2014" in (ROOT / "ai" / "train_landslide_real.py").read_text()
TF = R["train"]["flood"]
VAL = TF["val_mae"]
assert TF["best_epoch"] == 14 == int(np.argmin(VAL[:25])) + 1 and len(VAL) >= 25
FY = sorted(int(y) for y in R["fire"]["per_year"])
LY = sorted(int(y) for y in R["landslide"]["uk_per_year"])
assert FY == list(range(2012, 2026)) and LY == list(range(2007, 2017))  # no missing years, so every block is one year
WY = sorted(int(y) for y in R["flood"]["windows"]["per_year"])
assert WY == [2023, 2024, 2025, 2026]


def blocks(years, test_from, x0, x1, y, h=0.5, size=18, show=None):
    w = (x1 - x0) / len(years)
    g = m.VGroup()
    for k, yr in enumerate(years):
        col = YELLOW if yr >= test_from else GREEN
        r = m.Rectangle(width=w - 0.06, height=h, stroke_width=0, fill_color=col, fill_opacity=0.8).move_to([x0 + w * (k + 0.5), y, 0])
        t = label(str(yr), size, BG) if (show is None or yr in show) else m.VGroup()
        g.add(m.VGroup(r, t.move_to(r) if len(t) else t))
    return g


class Splits(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        head = label("one last rule: the exam must be the future", 28, GREEN).move_to([0, 3.05, 0])
        self.line("[One last step before training: deciding what the model must never see while it learns.]", m.FadeIn(head, shift=0.1 * m.DOWN))
        rng = np.random.default_rng(3)
        test = set(rng.choice(12, 3, replace=False).tolist())
        stair = m.VGroup(*[m.Rectangle(width=15 * 0.3, height=0.14, stroke_width=0, fill_color=YELLOW if k in test else GREEN, fill_opacity=0.85)
                           .move_to([-5.6 + k * 0.3, 2.25 - k * 0.2, 0], aligned_edge=m.LEFT) for k in range(12)])
        sk = label("a sketch: 12 windows in a row, each one step later", 18, DIM).next_to(stair, m.DOWN, buff=0.2).align_to(stair, m.LEFT)
        legend = m.VGroup(label("random split", 22, INK), label("green: learn from it", 20, GREEN), label("yellow: test on it", 20, YELLOW)) \
            .arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.12).move_to([2.2, 1.8, 0], aligned_edge=m.LEFT)
        k0 = min(k for k in test if k - 1 not in test and k > 0)
        pair = m.SurroundingRectangle(m.VGroup(stair[k0 - 1], stair[k0]), color=RED, buff=0.08)
        twin = label("its neighbour shares 14 of 15 steps", 20, RED).move_to([2.2, 0.35, 0], aligned_edge=m.LEFT)
        self.line("[If we shuffled the windows and held back a random few for testing,] [nearly every test window would have a near-twin the model learned from.]",
                  m.AnimationGroup(m.FadeIn(stair, lag_ratio=0.08), m.FadeIn(sk), m.FadeIn(legend)), m.AnimationGroup(m.Create(pair), m.FadeIn(twin)))
        leak = label("the exam answers, leaked", 26, RED).move_to([2.2, -0.45, 0], aligned_edge=m.LEFT)
        self.line("[The model would ace that test by remembering, not understanding:] like seeing the answers the night before the exam.",
                  m.FadeIn(leak, shift=0.1 * m.UP))
        self.wait(0.4)
        self.clear_all(0.6)

        # ── the flood split ──
        title = label("floods", 24, C_RIVER).move_to([-5.7, 2.05, 0], aligned_edge=m.LEFT)
        yrs = blocks(WY, 2026, -4.2, 5.2, 2.05, h=0.6, size=22)
        for k in (0, 1, 2):
            yrs[k][0].set_fill(FAINT)
            yrs[k][1].set_color(INK)
        tlab = label("the exam: never seen while learning", 20, YELLOW).next_to(yrs[3], m.UP, buff=0.15).align_to(yrs[3], m.RIGHT)
        self.line("[So the split is by time.] [The flood model's exam is the 2026 monsoon,] [which it never sees while learning.]",
                  m.AnimationGroup(m.FadeIn(title), *[m.FadeIn(b) for b in yrs[:3]]), m.FadeIn(yrs[3]), m.FadeIn(tlab, shift=0.1 * m.UP))
        paint = lambda k, col: (yrs[k][0].animate.set_fill(col, opacity=0.8), yrs[k][1].animate.set_color(BG))
        ll = label("learn", 20, GREEN).next_to(m.VGroup(yrs[0], yrs[1]), m.DOWN, buff=0.15)
        cl = label("check", 20, C_RIVER).next_to(yrs[2], m.DOWN, buff=0.15)
        # validation error by pass, from the training log
        ax_x0, ax_y0, ax_w, ax_h = -4.2, -1.75, 6.2, 1.5
        lo, hi = min(VAL[:25]), max(VAL[:25])
        pts = [[ax_x0 + ax_w * k / 24, ax_y0 + ax_h * (v - lo) / (hi - lo), 0] for k, v in enumerate(VAL[:25])]
        curve = m.VMobject(stroke_color=C_RIVER, stroke_width=3).set_points_as_corners(pts)
        axis = m.Line([ax_x0, ax_y0 - 0.1, 0], [ax_x0 + ax_w, ax_y0 - 0.1, 0], color=DIM, stroke_width=2)
        best = m.Dot(pts[TF["best_epoch"] - 1], radius=0.09, color=YELLOW)
        bl = label(f"lowest after {TF['best_epoch']} passes", 20, YELLOW).move_to([pts[TF["best_epoch"] - 1][0], ax_y0 + ax_h * 0.8, 0])
        stem = m.Line(bl.get_bottom() + 0.08 * m.DOWN, best.get_top() + 0.05 * m.UP, color=YELLOW, stroke_width=1.5)
        cap = label("error on 2025, after each pass through the data", 18, DIM).next_to(axis, m.DOWN, buff=0.12)
        self.line("[First it learned from 2023 and 2024, and was checked on 2025 after every pass through the data,] "
                  "[to find how long to train: fourteen passes.]",
                  m.AnimationGroup(*paint(0, GREEN), *paint(1, GREEN), *paint(2, C_RIVER), m.FadeIn(ll), m.FadeIn(cl), m.Create(axis), m.FadeIn(cap), m.Create(curve, run_time=2.0)),
                  m.AnimationGroup(m.FadeIn(best, scale=1.6), m.FadeIn(stem), m.FadeIn(bl)))
        ll2 = label("learn, 14 passes", 20, GREEN).next_to(m.VGroup(yrs[0], yrs[2]), m.DOWN, buff=0.15)
        self.line("[Then it learned again from 2023 to 2025, for fourteen passes,] [and only then sat the 2026 exam.]",
                  m.Succession(m.AnimationGroup(yrs[2][0].animate.set_fill(GREEN, opacity=0.8), m.FadeOut(ll), m.FadeOut(cl)), m.FadeIn(ll2)),
                  m.Indicate(tlab, color=YELLOW))
        self.wait(0.4)
        self.clear_all(0.6)

        # ── fires and landslides ──
        fl = label("fires", 24, C_FIRE).move_to([-5.7, 1.6, 0], aligned_edge=m.LEFT)
        fb = blocks(FY, 2022, -4.2, 5.2, 1.6, size=16, show={2012, 2021, 2022, 2025})
        fn = m.VGroup(label("learn: 2012 – 2021", 20, GREEN), label("test: 2022 – 2025", 20, YELLOW)).arrange(m.RIGHT, buff=1.2).next_to(fb, m.DOWN, buff=0.2)
        sl = label("landslides", 24, C_SLIDE).move_to([-5.7, -0.4, 0], aligned_edge=m.LEFT)
        lb = blocks(LY, 2014, -4.2, 5.2, -0.4, size=16, show={2007, 2013, 2014, 2016})
        ln = m.VGroup(label("learn: 2007 – 2013", 20, GREEN), label("test: 2014 – 2016", 20, YELLOW)).arrange(m.RIGHT, buff=1.2).next_to(lb, m.DOWN, buff=0.2)
        self.line("[Fires and landslides were split the same way:] [learn from the earlier years, and test on the later ones.]",
                  m.AnimationGroup(m.FadeIn(fl), m.FadeIn(fb, lag_ratio=0.05), m.FadeIn(sl), m.FadeIn(lb, lag_ratio=0.05)),
                  m.AnimationGroup(m.FadeIn(fn), m.FadeIn(ln)))
        self.wait(0.4)
        self.clear_all(0.6)

        # ── the recipe ──
        steps = ["impossible values out: 0 and 99,999.99", "faults caught: median, whole metres, spikes, stuck, jumps",
                 "a dam and an hourly gauge set aside", "windows: 2½ h in, 75 min out, changes not heights",
                 "the rare rises weighted up", "the future locked away for the exam"]
        rec = m.VGroup(*[m.VGroup(label("✓", 24, GREEN), label(t, 24, INK)).arrange(m.RIGHT, buff=0.25) for t in steps]) \
            .arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.3).move_to([0, 0.45, 0])
        self.line("[That's the whole preparation:] [toss the impossible, catch the faults, keep what fits, cut windows, weigh the rare, and lock away the future.]",
                  m.FadeIn(rec[0], shift=0.1 * m.RIGHT), m.LaggedStart(*[m.FadeIn(r, shift=0.1 * m.RIGHT) for r in rec[1:]], lag_ratio=0.5))
        self.line("[Next time: we train the models, and take an honest look at what they got right, and wrong.]",
                  m.Indicate(rec[-1], color=YELLOW, scale_factor=1.05))
        self.clear_all(0.8)
        card_, bar = end_card("Real data · Part 3: Cleaning and preparing the data", "Next: Part 4 · Training and results", GREEN)
        self.play(m.FadeIn(card_, shift=0.2 * m.UP), m.Create(bar), run_time=1.2)
        self.wait(2.5)
        self.clear_all(1.0)
        self.wait(0.3)
