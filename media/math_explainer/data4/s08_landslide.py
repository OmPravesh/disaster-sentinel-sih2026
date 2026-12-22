"""Real data · Part 4 · Scene 8 — the landslide model: a weighted sum of 9 numbers squeezed into a chance (the real
weights), tested on 2014-2016 against the 3-day rain rule (0.71 vs 0.64; trees 0.67), 10 of 36 landslides caught vs 7,
and the honest problems: a news-based catalogue with rough locations, almost no dry-season rows, overlapping totals."""
import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from data_common import *

ROOT = HERE.parents[1]
SRC = (ROOT / "ai" / "train_landslide_real.py").read_text()
assert "train 2007-2013, test 2014-2016" in SRC and "top = order[: max(1, int(0.05 * len(p)))]" in SRC
assert '"rule_3day_rain": evaluate(yt, test.rain_3d_mm.values + test.rain_today_mm.values)' in SRC
assert "NASA Global Landslide Catalog" in SRC
LS = R["landslide"]
LM = LS["metrics"]
RULE, LOG, TREES = LM["rule_3day_rain"], LM["logistic"], LM["boosted_trees"]
assert (round(RULE["roc_auc"], 2), round(LOG["roc_auc"], 2), round(TREES["roc_auc"], 2)) == (0.64, 0.71, 0.67)
N = LS["rows"]["test"]
SLIDES = round(N * LS["test_rate_pct"] / 100)
TOP = int(0.05 * N)
CAUGHT = {k: round(LM[k]["landslides_warned_pct_top5"] / 100 * SLIDES) for k in ("logistic", "rule_3day_rain")}
assert (N, SLIDES, TOP, CAUGHT["logistic"], CAUGHT["rule_3day_rain"]) == (958, 36, 47, 10, 7)
ACC = LS["uk_accuracy"]
ROUGH = ACC["5km"] + ACC["10km"] + ACC["25km"]
assert sum(ACC.values()) == LS["uk_events"] == 131 and ROUGH == 109
DRY = sum(LS["months_of_rows"][:4])
assert DRY == 42 and LS["months_of_rows"][6] > 1000
W = LS["coef"]
assert list(W) == LS["features"] and W["rain_7d_mm"] < 0 and W["rain_30d_mm"] < 0
NAMES = {"rain_today_mm": "rain today", "rain_1d_mm": "rain yesterday", "rain_3d_mm": "rain, last 3 days",
         "rain_7d_mm": "rain, last 7 days", "rain_15d_mm": "rain, last 15 days", "rain_30d_mm": "rain, last 30 days",
         "soil_0_7cm": "soil wetness, 0–7 cm", "soil_7_28cm": "soil wetness, 7–28 cm", "soil_28_100cm": "soil wetness, 28–100 cm"}


class Landslide(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        head = label("the landslide model", 30, PINK).move_to([-6.2, 3.15, 0], aligned_edge=m.LEFT)
        rows = m.VGroup()
        for k, f in enumerate(LS["features"]):
            y = 2.3 - 0.47 * k
            c = TEAL if f.startswith("rain") else ORANGE
            rows.add(m.VGroup(label(NAMES[f], 20, c).move_to([-6.3, y, 0], aligned_edge=m.LEFT),
                              label(f"× {W[f]:+.2f}", 20, INK).move_to([-2.3, y, 0], aligned_edge=m.LEFT)))
        sig = m.Circle(radius=0.38, stroke_color=PINK, stroke_width=3).move_to([-0.5, 0.4, 0])
        sl = label("+", 40, PINK).move_to(sig)
        links = m.VGroup(*[m.Line(r[1].get_right() + [0.1, 0, 0], sig.get_left(), color=FAINT, stroke_width=1.5) for r in rows])
        self.line("[The landslide model is the simplest of the three.] [It multiplies nine numbers by a weight each,] [and adds them up.]",
                  m.FadeIn(head), m.LaggedStart(*[m.FadeIn(r) for r in rows], lag_ratio=0.08),
                  m.AnimationGroup(m.Create(links), m.FadeIn(sig), m.FadeIn(sl)))
        ox, oy, AW, AH = 1.0, -1.3, 4.8, 3.2
        sx = lambda t: ox + AW * (t + 5) / 10
        ax = m.VGroup(m.Line([ox, oy, 0], [ox + AW, oy, 0], color=DIM, stroke_width=2), m.Line([ox, oy, 0], [ox, oy + AH, 0], color=DIM, stroke_width=2))
        s_curve = m.VMobject(stroke_color=PINK, stroke_width=4).set_points_smoothly([[sx(t), oy + AH / (1 + math.exp(-t)), 0] for t in np.linspace(-5, 5, 60)])
        al = m.VGroup(label("the total", 18, DIM).next_to(ax[0], m.DOWN, buff=0.12),
                      label("chance", 18, DIM).next_to([ox, oy + AH, 0], m.UP, buff=0.1),
                      label("1", 18, DIM).next_to([ox, oy + AH, 0], m.LEFT, buff=0.1), label("0", 18, DIM).next_to([ox, oy, 0], m.LEFT, buff=0.1))
        arr = m.Arrow(sig.get_right(), [ox - 0.1, 0.4, 0], buff=0.1, color=DIM, stroke_width=3)
        self.line("[Then an S-shaped curve squeezes the total into a chance between zero and one.]",
                  m.AnimationGroup(m.GrowArrow(arr), m.Create(ax), m.FadeIn(al), m.Create(s_curve)))
        real = label("these are its real weights", 20, YELLOW).move_to([-4.3, -2.3, 0])
        self.line("[These are its real weights, for rain and soil numbers rescaled to a common size.]", m.FadeIn(real, shift=0.1 * m.UP))
        self.wait(0.3)
        self.clear_all(0.6)

        # ── the test ──
        ttl = label("the test: 2014 – 2016", 26, INK).move_to([0, 3.05, 0])
        sub = label(f"{N} place-days · {SLIDES} with a landslide", 22, DIM).next_to(ttl, m.DOWN, buff=0.15)
        self.line("[Trained on 2007 to 2013, it was tested on 2014 to 2016:] [nine hundred and fifty-eight place-days, thirty-six with a landslide.]",
                  m.FadeIn(ttl), m.FadeIn(sub))
        bx0, BW = -3.4, 2.6
        aw = lambda a: BW * (a - 0.5) / 0.5
        bars = {}
        for nm, c, y, a in (("rain, last 3 days", INK, 1.4, RULE["roc_auc"]), ("weighted sum", PINK, 0.7, LOG["roc_auc"]),
                            ("boosted trees", DIM, 0.0, TREES["roc_auc"])):
            b = m.Rectangle(width=aw(a), height=0.42, stroke_width=0, fill_color=c, fill_opacity=0.85).move_to([bx0, y, 0], aligned_edge=m.LEFT)
            bars[nm] = m.VGroup(label(nm, 20, c).move_to([-6.4, y, 0], aligned_edge=m.LEFT), b, label(f"{a:.2f}", 22, c).next_to(b, m.RIGHT, buff=0.12))
        rh = label("ROC score", 20, DIM).move_to([-6.4, 2.05, 0], aligned_edge=m.LEFT)
        scale = m.VGroup(m.Line([bx0, -0.5, 0], [bx0 + BW, -0.5, 0], color=FAINT, stroke_width=2),
                         label("0.5 coin toss", 16, DIM).next_to([bx0, -0.5, 0], m.DOWN, buff=0.1),
                         label("1 perfect", 16, DIM).next_to([bx0 + BW, -0.5, 0], m.DOWN, buff=0.1))
        self.line("[The rule to beat: the rain over the last three days.] [It scores zero point six four.]",
                  m.AnimationGroup(m.FadeIn(rh), m.FadeIn(bars["rain, last 3 days"][0]), m.FadeIn(scale)),
                  m.AnimationGroup(m.GrowFromEdge(bars["rain, last 3 days"][1], m.LEFT), m.FadeIn(bars["rain, last 3 days"][2])))
        self.line("[The weighted sum: zero point seven one.] [The boosted trees that won for fire: only zero point six seven.]",
                  m.AnimationGroup(m.FadeIn(bars["weighted sum"][0]), m.GrowFromEdge(bars["weighted sum"][1], m.LEFT), m.FadeIn(bars["weighted sum"][2])),
                  m.AnimationGroup(m.FadeIn(bars["boosted trees"][0]), m.GrowFromEdge(bars["boosted trees"][1], m.LEFT), m.FadeIn(bars["boosted trees"][2])))
        simple = label("with so few landslides, simpler won", 20, YELLOW).move_to([-6.4, -1.45, 0], aligned_edge=m.LEFT)
        self.line("[With only a hundred and twenty-five landslide days to learn from, the simpler model won.]", m.FadeIn(simple, shift=0.1 * m.UP))
        px0 = 1.3
        dots = lambda y, n, c: m.VGroup(*[m.Dot([px0 + 0.3 * (k % 18), y - 0.32 * (k // 18), 0], radius=0.1,
                                                color=c if k < n else FAINT) for k in range(SLIDES)])
        ph = label(f"warn on its riskiest 5% ({TOP} days):", 20, DIM).move_to([px0 - 0.1, 2.05, 0], aligned_edge=m.LEFT)
        ll = label(f"weighted sum: {CAUGHT['logistic']} of {SLIDES} landslides caught", 20, PINK).move_to([px0 - 0.1, 1.4, 0], aligned_edge=m.LEFT)
        ld = dots(0.95, CAUGHT["logistic"], PINK)
        rl = label(f"3-day rain: {CAUGHT['rule_3day_rain']} of {SLIDES}", 20, INK).move_to([px0 - 0.1, 0.0, 0], aligned_edge=m.LEFT)
        rd = dots(-0.45, CAUGHT["rule_3day_rain"], INK)
        self.line("[Warn on the riskiest five percent of days, and it catches ten of the thirty-six landslides;] [the rain rule catches seven.]",
                  m.AnimationGroup(m.FadeIn(ph), m.FadeIn(ll), m.FadeIn(ld, lag_ratio=0.02)),
                  m.AnimationGroup(m.FadeIn(rl), m.FadeIn(rd, lag_ratio=0.02)))
        three = label("a real gain, but it's 3 landslides", 22, YELLOW).move_to([px0 - 0.1, -1.6, 0], aligned_edge=m.LEFT)
        self.line("[A real gain, but it's three landslides,] [so it should be treated with care.]",
                  m.FadeIn(three, shift=0.1 * m.UP), m.Indicate(three, color=YELLOW, scale_factor=1.05))
        self.wait(0.4)
        self.clear_all(0.6)

        # ── the honest problems ──
        ph1 = label("1 · the list of landslides is weak", 24, RED).move_to([-6.3, 3.05, 0], aligned_edge=m.LEFT)
        news = label("NASA's catalogue is built largely from news reports", 20, INK).next_to(ph1, m.DOWN, buff=0.2).align_to(ph1, m.LEFT)
        self.line("[The biggest problem is the list of landslides itself.] [It's built largely from news reports.]", m.FadeIn(ph1), m.FadeIn(news))
        keys = [("exact", "exact"), ("1km", "1 km"), ("5km", "5 km"), ("10km", "10 km"), ("25km", "25 km")]
        cx0, CW, cy = -5.6, 1.05, -1.6
        cols = m.VGroup()
        for k, (key, t) in enumerate(keys):
            v = ACC[key]
            c = RED if key in ("5km", "10km", "25km") else BLUE
            b = m.Rectangle(width=0.7, height=max(0.04, 2.4 * v / max(ACC.values())), stroke_width=0, fill_color=c, fill_opacity=0.85) \
                .move_to([cx0 + CW * k, cy, 0], aligned_edge=m.DOWN)
            cols.add(m.VGroup(b, label(str(v), 18, c).next_to(b, m.UP, buff=0.08), label(t, 18, DIM).next_to([cx0 + CW * k, cy, 0], m.DOWN, buff=0.1)))
        cl = label("placed to within…", 18, DIM).move_to([cx0 - 0.4, cy - 0.65, 0], aligned_edge=m.LEFT).shift(0.0 * m.DOWN)
        rough = m.VGroup(label(f"{ROUGH} of {LS['uk_events']}: only to", 20, RED), label("within 5 to 25 km", 20, RED)) \
            .arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.06).move_to([cx0 + CW * 4.8, 0.95, 0], aligned_edge=m.LEFT)
        self.line("[Of a hundred and thirty-one Uttarakhand landslides,] [a hundred and nine are placed only to within five to twenty-five kilometres.]",
                  m.AnimationGroup(m.FadeIn(cols, lag_ratio=0.15), m.FadeIn(cl)), m.FadeIn(rough))
        quiet = label("landslides that hit no road or town rarely make the news", 20, INK).move_to([-6.3, -2.5, 0], aligned_edge=m.LEFT)
        self.line("[And landslides that hit no road or town rarely make the news at all.]", m.FadeIn(quiet, shift=0.1 * m.UP))
        self.wait(0.3)
        self.clear_all(0.6)
        ph2 = label("2 · it has barely seen the dry months", 24, RED).move_to([-6.3, 3.05, 0], aligned_edge=m.LEFT)
        MR = LS["months_of_rows"]
        mx0, MW, my = -5.4, 0.9, -1.6
        mb = m.VGroup(*[m.VGroup(m.Rectangle(width=0.6, height=max(0.03, 3.0 * MR[k] / max(MR)), stroke_width=0, fill_color=RED if k < 4 else TEAL,
                                             fill_opacity=0.85).move_to([mx0 + MW * k, my, 0], aligned_edge=m.DOWN),
                                 label("JFMAMJJASOND"[k], 18, DIM).next_to([mx0 + MW * k, my, 0], m.DOWN, buff=0.1)) for k in range(12)])
        mlab = label("its rows, by month", 18, DIM).move_to([mx0 + MW * 7.6, 1.6, 0], aligned_edge=m.LEFT)
        dry = label(f"January to April: {DRY} rows", 20, RED).move_to([mx0 - 0.3, -0.6, 0], aligned_edge=m.LEFT)
        self.line("[Second: almost all its rows come from the monsoon.] [January to April give it just forty-two, so it has barely seen the dry months.]",
                  m.AnimationGroup(m.FadeIn(ph2), m.FadeIn(mb, lag_ratio=0.06), m.FadeIn(mlab)), m.FadeIn(dry, shift=0.1 * m.UP))
        self.wait(0.3)
        self.clear_all(0.6)
        ph3 = label("3 · the weights can't be read one by one", 24, RED).move_to([-6.3, 3.05, 0], aligned_edge=m.LEFT)
        rain = [f for f in LS["features"] if f.startswith("rain")]
        wl = m.VGroup(*[m.VGroup(label(NAMES[f], 22, TEAL), label(f"× {W[f]:+.2f}", 22, RED if W[f] < 0 else INK)).arrange(m.RIGHT, buff=0.4)
                        for f in rain]).arrange(m.DOWN, aligned_edge=m.RIGHT, buff=0.18).move_to([-3.0, 0.6, 0])
        self.line("[Third: some weights look odd.] [Rain over the last seven and thirty days gets a negative weight.]",
                  m.AnimationGroup(m.FadeIn(ph3), m.FadeIn(wl, lag_ratio=0.1)),
                  m.AnimationGroup(*[m.Create(m.SurroundingRectangle(r[1], color=RED, buff=0.08, stroke_width=2)) for r, f in zip(wl, rain) if W[f] < 0]))
        bx, by, BL = 0.3, 1.9, 4.8
        span = lambda days, y, c: m.VGroup(m.Rectangle(width=BL * days / 30, height=0.26, stroke_width=0, fill_color=c, fill_opacity=0.7)
                                           .move_to([bx + BL, y, 0], aligned_edge=m.RIGHT), label(f"{days} days", 18, c).next_to([bx + BL, y, 0], m.RIGHT, buff=0.1))
        spans = m.VGroup(span(3, by, TEAL), span(7, by - 0.4, TEAL), span(15, by - 0.8, TEAL), span(30, by - 1.2, TEAL))
        tl = label("← earlier          today →", 16, DIM).next_to(spans, m.DOWN, buff=0.15).align_to([bx + BL, 0, 0], m.RIGHT)
        ov = m.VGroup(label("the totals overlap, so the weights", 20, YELLOW), label("trade off against each other", 20, YELLOW)) \
            .arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.06).move_to([bx, -0.9, 0], aligned_edge=m.LEFT)
        self.line("[That's because the totals overlap: the last seven days include the last three.] "
                  "[So the weights trade off, and no single one means much on its own.]",
                  m.AnimationGroup(m.FadeIn(spans, lag_ratio=0.15), m.FadeIn(tl)), m.FadeIn(ov, shift=0.1 * m.UP))
        self.wait(0.8)
        self.clear_all(0.8)
        self.wait(0.3)
