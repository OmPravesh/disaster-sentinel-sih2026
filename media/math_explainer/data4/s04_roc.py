"""Real data · Part 4 · Scene 4 — the ROC curve built from scratch (a sketch: 16 windows, a sliding threshold, one point per
step), what the diagonal, the perfect corner and the area mean, then the real 2026 curves: trend 0.63, the model 0.86."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from data_common import *

TF, ROC = R["train"]["flood"], R["train"]["roc"]
G, T = ROC["flood_gru"], ROC["flood_trend"]
assert (round(G["auc"], 2), round(T["auc"], 2)) == (0.86, 0.63) and G["auc"] == TF["metrics"]["gru"]["rapid_rise_auc"]
assert (TF["test_windows"], TF["test_rises"]) == (42799, 175)
# the sketch: 16 windows' scores
CALM = [0.05, 0.1, 0.14, 0.2, 0.25, 0.31, 0.38, 0.45, 0.52, 0.6, 0.66, 0.8]
RISE = [0.35, 0.7, 0.85, 0.93]
SK = sorted([(s, 0) for s in CALM] + [(s, 1) for s in RISE], key=lambda p: -p[0])
STAIR = [(0.0, 0.0)]
for s, r in SK:
    fa, hit = STAIR[-1]
    STAIR.append((fa + (1 - r) / len(CALM), hit + r / len(RISE)))
SK_AUC = sum(r > c for r in RISE for c in CALM) / (len(RISE) * len(CALM))
assert abs(STAIR[-1][0] - 1) < 1e-9 and abs(STAIR[-1][1] - 1) < 1e-9


class Roc(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        head = label("the warning: a score for every window", 26, PINK).move_to([-6.2, 3.1, 0], aligned_edge=m.LEFT)
        x0, x1, ly = -6.0, -0.6, 1.6
        sx = lambda s: x0 + (x1 - x0) * s
        axis = m.Arrow([x0 - 0.1, ly - 0.3, 0], [x1 + 0.3, ly - 0.3, 0], buff=0, color=DIM, stroke_width=2, tip_length=0.15)
        al = m.VGroup(label("low score", 18, DIM).next_to([x0, ly - 0.3, 0], m.DOWN, buff=0.12),
                      label("high score", 18, DIM).next_to([x1, ly - 0.3, 0], m.DOWN, buff=0.12))
        dots = {s: m.Dot([sx(s), ly, 0], radius=0.1, color=FAINT) for s, _ in SK}
        dg = m.VGroup(*dots.values())
        sk = label("a sketch: 16 windows", 18, DIM).next_to(axis, m.DOWN, buff=0.55).align_to(axis, m.LEFT)
        self.line("[The warning is the model's real job.] [For every window, it gives a score: how likely a rapid rise is.]",
                  m.FadeIn(head), m.AnimationGroup(m.GrowArrow(axis), m.FadeIn(al), m.FadeIn(dg, lag_ratio=0.05), m.FadeIn(sk)))
        reds = m.VGroup(*[m.Dot(dots[s].get_center(), radius=0.1, color=RED) for s in RISE])
        greys = m.VGroup(*[m.Dot(dots[s].get_center(), radius=0.1, color=DIM) for s in CALM])
        key = m.VGroup(m.VGroup(m.Dot(radius=0.08, color=RED), label("a rapid rise followed", 18, RED)).arrange(m.RIGHT, buff=0.12),
                       m.VGroup(m.Dot(radius=0.08, color=DIM), label("it stayed calm", 18, DIM)).arrange(m.RIGHT, buff=0.12)) \
            .arrange(m.RIGHT, buff=0.5).next_to(sk, m.DOWN, buff=0.3).align_to(axis, m.LEFT)
        self.line("[Some windows really were followed by a rapid rise;] [most were not.]",
                  m.AnimationGroup(m.FadeIn(reds), m.FadeIn(key[0])), m.AnimationGroup(m.FadeIn(greys), m.FadeIn(key[1])))
        cut = lambda i: (SK[i][0] + SK[i + 1][0]) / 2 if i + 1 < len(SK) else -0.03
        thr = m.DashedLine([sx(1.0), ly - 0.2, 0], [sx(1.0), ly + 0.4, 0], color=YELLOW, stroke_width=3)  # clear of the axis labels
        tl = label("alarm above this score", 18, YELLOW).next_to(thr, m.UP, buff=0.1)
        self.line("[Pick a threshold, and every window scoring above it raises an alarm.]", m.AnimationGroup(m.Create(thr), m.FadeIn(tl)))
        # the ROC axes
        ox, oy, L = 1.4, -1.9, 3.7
        rp = lambda fa, hit: [ox + L * fa, oy + L * hit, 0]
        rax = m.VGroup(m.Line(rp(0, 0), rp(1, 0), color=DIM, stroke_width=2), m.Line(rp(0, 0), rp(0, 1), color=DIM, stroke_width=2))
        xlab = m.VGroup(label("calm windows that got an alarm", 18, DIM), label("(false alarms)", 18, DIM)).arrange(m.DOWN, buff=0.04) \
            .next_to(rax[0], m.DOWN, buff=0.12)
        ylab = m.VGroup(label("rises that got an alarm", 18, RED), label("(caught)", 18, RED)).arrange(m.DOWN, buff=0.04).rotate(m.PI / 2) \
            .next_to(rax[1], m.LEFT, buff=0.12)
        ticks = m.VGroup(label("all", 16, DIM).next_to(rp(1, 0), m.DOWN, buff=0.08),
                         label("all", 16, DIM).next_to(rp(0, 1), m.LEFT, buff=0.08))
        self.line("[Now slide it down, one window at a time,] [and after each step, plot two things:]",
                  tl.animate.set_opacity(0.0), m.AnimationGroup(m.Create(rax), m.FadeIn(ticks)))
        self.line("[the share of real rises that got an alarm,] [against the share of calm windows that got one by mistake.]",
                  m.FadeIn(ylab), m.FadeIn(xlab))
        pts = [m.Dot(rp(*STAIR[0]), radius=0.06, color=PINK)]
        steps = []
        for i in range(len(SK)):
            p = m.Dot(rp(*STAIR[i + 1]), radius=0.06, color=PINK)
            pts.append(p)
            steps.append(m.AnimationGroup(thr.animate(run_time=0.3).move_to([sx(max(cut(i), -0.03)), ly, 0]), m.FadeIn(p, run_time=0.3)))
        stair = m.VMobject(stroke_color=PINK, stroke_width=3.5).set_points_as_corners([rp(*q) for q in STAIR])
        self.line("[Keep sliding until every window alarms,] [and the points trace out the R O C curve.]",
                  m.AnimationGroup(m.FadeIn(pts[0]), m.Succession(*steps)), m.Create(stair))
        diag = m.DashedLine(rp(0, 0), rp(1, 1), color=DIM, stroke_width=2)
        dl = label("coin toss", 18, DIM).move_to(rp(0.72, 0.5))
        perfect = m.VMobject(stroke_color=GREEN, stroke_width=3).set_points_as_corners([rp(0, 0), rp(0, 1), rp(1, 1)])
        pl = label("perfect", 18, GREEN).next_to(rp(0.3, 1), m.UP, buff=0.1)
        self.line("[A coin toss would follow the diagonal.] [A perfect model would climb straight up the left side, then go across.]",
                  m.AnimationGroup(m.Create(diag), m.FadeIn(dl)), m.AnimationGroup(m.Create(perfect), m.FadeIn(pl)))
        area = m.Polygon(*[rp(*q) for q in STAIR], rp(1, 0), stroke_width=0, fill_color=PINK, fill_opacity=0.22)
        auc = m.VGroup(label("area under the curve", 22, PINK), label("1 = perfect · 0.5 = coin toss", 20, INK)).arrange(m.DOWN, buff=0.1) \
            .move_to([-3.3, -0.85, 0])
        self.line("[The area under the curve sums it up in one number:] [one for perfect, a half for a coin toss.]",
                  m.FadeIn(area), m.FadeIn(auc, shift=0.1 * m.UP))
        mean = label("= the chance a real rise outscores a calm window", 20, YELLOW).next_to(auc, m.DOWN, buff=0.25)
        self.line("[It's also the chance that a real rise scores higher than a calm window picked at random.]",
                  m.FadeIn(mean, shift=0.1 * m.UP))
        self.wait(0.4)
        self.clear_all(0.6)

        # ── the real curves, 2026 ──
        ox, oy, L = -5.2, -2.25, 4.7
        rp = lambda fa, hit: [ox + L * fa, oy + L * hit, 0]
        rax = m.VGroup(m.Line(rp(0, 0), rp(1, 0), color=DIM, stroke_width=2), m.Line(rp(0, 0), rp(0, 1), color=DIM, stroke_width=2))
        xl = label("false alarms (share of calm windows)", 18, DIM).next_to(rax[0], m.DOWN, buff=0.12)
        yl = label("rapid rises caught", 18, DIM).rotate(m.PI / 2).next_to(rax[1], m.LEFT, buff=0.12)
        diag = m.DashedLine(rp(0, 0), rp(1, 1), color=FAINT, stroke_width=2)
        ttl = m.VGroup(label("the real test: 2026", 26, INK),
                       label(f"{TF['test_rises']} rapid rises in {TF['test_windows']:,} windows", 22, DIM)).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.12) \
            .move_to([0.9, 2.3, 0], aligned_edge=m.LEFT)
        self.line("[Now the real test, 2026:] [a hundred and seventy-five rapid rises among nearly forty-three thousand windows.]",
                  m.AnimationGroup(m.Create(rax), m.FadeIn(xl), m.FadeIn(yl), m.Create(diag)), m.FadeIn(ttl, shift=0.1 * m.UP))
        curve = lambda r, col: m.VMobject(stroke_color=col, stroke_width=4).set_points_as_corners([rp(a, b) for a, b in zip(r["fpr"], r["tpr"])])
        ct, cg = curve(T, ORANGE), curve(G, PINK)
        lt = label(f"trend: {T['auc']:.2f}", 30, ORANGE).move_to([0.9, 0.7, 0], aligned_edge=m.LEFT)
        lg = label(f"the model: {G['auc']:.2f}", 30, PINK).move_to([0.9, -0.1, 0], aligned_edge=m.LEFT)
        self.line("['Trend' manages zero point six three.] [The model reaches zero point eight six.]",
                  m.AnimationGroup(m.Create(ct, run_time=1.5), m.FadeIn(lt)), m.AnimationGroup(m.Create(cg, run_time=1.5), m.FadeIn(lg)))
        gap = m.Polygon(*[rp(a, b) for a, b in zip(G["fpr"], G["tpr"])], *[rp(a, b) for a, b in reversed(list(zip(T["fpr"], T["tpr"])))],
                        stroke_width=0, fill_color=PINK, fill_opacity=0.22)
        good = label("far better than a simple rule", 24, GREEN).move_to([0.9, -1.0, 0], aligned_edge=m.LEFT)
        self.line("[On the warning, the model really is far better than a simple rule.]", m.AnimationGroup(m.FadeIn(gap), m.FadeIn(good)))
        self.wait(0.8)
        self.clear_all(0.8)
        self.wait(0.3)
