"""Real data · Part 4 · Scene 5 — choosing an alarm threshold on 2026 (alarms raised against rises caught), the
calibration that turns raw scores into chances (fitted on 2026 itself, the honest catch), and how small the chances are."""
import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from data_common import *

ROOT = HERE.parents[1]
SRC = (ROOT / "ai" / "train_flood_real.py").read_text()
assert '"rise_calibration_fit_on": f"{TEST_YEAR} monsoon"' in SRC and "it is monotonic, so no metric above changes" in SRC
TF = R["train"]["flood"]
AL = {round(100 * a["threshold"]): a for a in TF["alarms"]}
RISES = TF["test_rises"]
assert set(AL) == {1, 2, 5, 10, 20} and all(a["rises"] == RISES == 175 for a in AL.values())
assert (AL[1]["caught"], AL[1]["alarms"]) == (105, 3549) and round(AL[1]["alarms"] / 500) / 2 == 3.5
assert (AL[5]["caught"], AL[5]["alarms"]) == (35, 364) and (AL[20]["caught"], AL[20]["alarms"]) == (5, 31)
A, B = TF["calibration"]
cal = lambda p: 1 / (1 + math.exp(-(A * math.log(p / (1 - p)) + B)))
Q50, Q90, Q99, Q999 = TF["risk_pct_quantiles"]
assert round(1 / (Q50 / 100)) == 800 and Q999 > 16 and Q99 < 10 < TF["example_hit"]["risk_pct"]
assert round(TF["balance"]["rise_weight"]) == 9


class Alarms(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        q = label("one threshold, one price", 28, PINK).move_to([0, 3.05, 0])
        self.line("[But a curve doesn't warn anyone.] [An alarm needs one threshold, and every choice has a price.]",
                  m.FadeIn(q), m.Indicate(q, color=YELLOW, scale_factor=1.05))
        ys = {1: 1.45, 2: 0.85, 5: 0.25, 10: -0.35, 20: -0.95}
        c1, c2, c3 = -5.9, -4.3, 0.9
        BW = 3.6
        hdr = m.VGroup(label("alarm at", 20, DIM).move_to([c1, 2.2, 0], aligned_edge=m.LEFT),
                       label("alarms raised", 20, DIM).move_to([c2, 2.2, 0], aligned_edge=m.LEFT),
                       label(f"rapid rises caught, of {RISES}", 20, RED).move_to([c3, 2.2, 0], aligned_edge=m.LEFT))
        rows = {}
        for t, y in ys.items():
            a = AL[t]
            th = label(f"{t}%", 24, PINK).move_to([c1, y, 0], aligned_edge=m.LEFT)
            ab = m.Rectangle(width=max(0.04, BW * a["alarms"] / AL[1]["alarms"]), height=0.3, stroke_width=0, fill_color=YELLOW, fill_opacity=0.8) \
                .move_to([c2, y, 0], aligned_edge=m.LEFT)
            an = label(f"{a['alarms']:,}", 20, YELLOW).next_to(ab, m.RIGHT, buff=0.12)
            frame = m.Rectangle(width=BW, height=0.3, stroke_color=FAINT, stroke_width=1.5).move_to([c3, y, 0], aligned_edge=m.LEFT)
            cb = m.Rectangle(width=max(0.04, BW * a["caught"] / RISES), height=0.3, stroke_width=0, fill_color=RED, fill_opacity=0.85) \
                .move_to([c3, y, 0], aligned_edge=m.LEFT)
            cn = label(f"{a['caught']}", 20, RED).next_to(frame, m.RIGHT, buff=0.12)
            rows[t] = m.VGroup(th, ab, an, frame, cb, cn)
        self.line("[In 2026, a hundred and seventy-five windows held a rapid rise.] [Here's what each threshold would have done.]",
                  m.FadeIn(hdr), m.LaggedStart(*[m.FadeIn(rows[t], shift=0.1 * m.RIGHT) for t in ys], lag_ratio=0.2))
        box = lambda t: m.SurroundingRectangle(rows[t], color=PINK, buff=0.1, stroke_width=2)
        b1 = box(1)
        self.line("[Raise the alarm at a one percent chance:] [a hundred and five rises caught, and three and a half thousand alarms.]",
                  m.Create(b1), m.AnimationGroup(m.Indicate(rows[1][2], color=YELLOW), m.Indicate(rows[1][5], color=RED)))
        b5 = box(5)
        self.line("[At five percent: thirty-five caught, and three hundred and sixty-four alarms.]", m.Transform(b1, b5))
        b20 = box(20)
        self.line("[At twenty percent: thirty-one alarms, and only five rises caught.]", m.Transform(b1, b20))
        trade = label("the Pearl Harbor trade, in real numbers", 24, YELLOW).move_to([0, -1.75, 0])
        self.line("[It's the Pearl Harbor trade again, now in real numbers.]", m.AnimationGroup(m.FadeOut(b1), m.FadeIn(trade, shift=0.1 * m.UP)))
        self.wait(0.4)
        self.clear_all(0.6)

        # ── what the percentages mean ──
        ox, oy, L = -5.6, -2.1, 4.2
        cp = lambda raw, c: [ox + L * raw, oy + L * c, 0]
        ax = m.VGroup(m.Line(cp(0, 0), cp(1, 0), color=DIM, stroke_width=2), m.Line(cp(0, 0), cp(0, 1), color=DIM, stroke_width=2))
        xl = label("the model's raw score", 18, DIM).next_to(ax[0], m.DOWN, buff=0.12)
        yl = label("how often a rise followed", 18, DIM).rotate(m.PI / 2).next_to(ax[1], m.LEFT, buff=0.12)
        ticks = m.VGroup(label("1", 22, DIM).next_to(cp(1, 0), m.DOWN, buff=0.08), label("100%", 16, DIM).next_to(cp(0, 1), m.LEFT, buff=0.08))
        diag = m.DashedLine(cp(0, 0), cp(1, 1), color=FAINT, stroke_width=2)
        dl = label("if raw scores were honest", 18, DIM).move_to(cp(0.9, 0.9), aligned_edge=m.RIGHT).shift(0.25 * m.LEFT)  # left of the diagonal's top
        why = m.VGroup(label("training tilted toward the rare rises,", 22, INK), label("so raw scores ran far too high", 22, INK)) \
            .arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.08).move_to([0.0, 2.2, 0], aligned_edge=m.LEFT)
        self.line("[And what do these percentages mean?] [Training was tilted toward the rare rises, so the raw scores came out far too high.]",
                  m.AnimationGroup(m.Create(ax), m.FadeIn(xl), m.FadeIn(yl), m.FadeIn(ticks)), m.AnimationGroup(m.Create(diag), m.FadeIn(dl), m.FadeIn(why)))
        rs = np.linspace(0.005, 0.995, 120)
        curve = m.VMobject(stroke_color=PINK, stroke_width=4).set_points_smoothly([cp(r, cal(r)) for r in rs])
        mid = m.VGroup(m.Dot(cp(0.5, cal(0.5)), radius=0.08, color=YELLOW),
                       label(f"raw 0.5 → {100 * cal(0.5):.0f}%", 20, YELLOW).next_to(cp(0.5, cal(0.5)), m.DOWN + m.RIGHT, buff=0.12))
        fix = label("a small correction: raw score → real chance", 22, PINK).move_to([0.0, 1.2, 0], aligned_edge=m.LEFT)
        self.line("[A small correction maps each raw score to how often rises really followed.]",
                  m.AnimationGroup(m.Create(curve, run_time=1.5), m.FadeIn(fix), m.FadeIn(mid)))
        rank = label("it keeps the order, so the ROC curve doesn't change", 20, DIM).move_to([0.0, 0.6, 0], aligned_edge=m.LEFT)
        self.line("[It never changes which windows rank highest, so the R O C curve stays the same.]", m.FadeIn(rank, shift=0.1 * m.UP))
        catch = m.VGroup(label("but it was fitted on 2026, the test year itself:", 22, RED),
                         label("the percentages need checking on a new monsoon", 22, RED)).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.08) \
            .move_to([0.0, -0.25, 0], aligned_edge=m.LEFT)
        self.line("[But that correction was fitted on 2026 itself,] [so the percentages still need checking on a monsoon the model hasn't seen.]",
                  m.FadeIn(catch[0], shift=0.1 * m.UP), m.FadeIn(catch[1], shift=0.1 * m.UP))
        self.wait(0.4)
        self.clear_all(0.6)

        # ── how small the chances are ──
        lx0, lx1, ly = -5.6, 4.4, 0.7
        lp = lambda pct: lx0 + (lx1 - lx0) * (math.log10(pct) + 2) / 4  # 0.01 % to 100 %, log scale
        axis = m.Line([lx0, ly, 0], [lx1, ly, 0], color=DIM, stroke_width=2)
        tk = m.VGroup(*[m.VGroup(m.Line([lp(v), ly - 0.08, 0], [lp(v), ly + 0.08, 0], color=DIM, stroke_width=2),
                                 label(t, 18, DIM).next_to([lp(v), ly, 0], m.DOWN, buff=0.15))
                        for v, t in ((0.01, "0.01%"), (0.1, "0.1%"), (1, "1%"), (10, "10%"), (100, "100%"))])
        ttl = label("rise chances of all 2026 windows", 22, INK).move_to([0, 2.7, 0])
        spans = m.VGroup(
            m.Line([lp(0.01), ly + 0.45, 0], [lp(Q50), ly + 0.45, 0], color=BLUE, stroke_width=8),
            m.Line([lp(0.01), ly + 1.0, 0], [lp(Q99), ly + 1.0, 0], color=BLUE, stroke_width=8),
            m.Line([lp(0.01), ly + 1.55, 0], [lp(Q999), ly + 1.55, 0], color=BLUE, stroke_width=8))
        sl = m.VGroup(label(f"half of them: below {Q50}%, 1 in 800", 20, BLUE).next_to(spans[0], m.RIGHT, buff=0.2),
                      label(f"99 in 100: below {Q99:.1f}%", 20, BLUE).next_to(spans[1], m.RIGHT, buff=0.2),
                      label(f"999 in 1,000: below {Q999:.1f}%", 20, BLUE).next_to(spans[2], m.RIGHT, buff=0.2))
        self.line("[And they're small numbers.] [Half of all windows score below one in eight hundred;] [only one in a thousand scores above sixteen percent.]",
                  m.AnimationGroup(m.Create(axis), m.FadeIn(tk), m.FadeIn(ttl)),
                  m.AnimationGroup(m.Create(spans[0]), m.FadeIn(sl[0]), m.Create(spans[1]), m.FadeIn(sl[1])),
                  m.AnimationGroup(m.Create(spans[2]), m.FadeIn(sl[2])))
        ten = m.VGroup(m.Triangle(fill_color=PINK, fill_opacity=1, stroke_width=0).scale(0.12).move_to([lp(10), ly - 0.75, 0]),
                       label("10% on the dashboard: a loud warning", 22, PINK).move_to([lp(10), ly - 1.2, 0]).align_to([lx1, 0, 0], m.RIGHT))
        self.line("[So on the dashboard, ten percent is a loud warning, not a quiet one.]", m.FadeIn(ten, shift=0.1 * m.UP))
        self.wait(0.8)
        self.clear_all(0.8)
        self.wait(0.3)
