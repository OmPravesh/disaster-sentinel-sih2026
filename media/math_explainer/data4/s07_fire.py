"""Real data · Part 4 · Scene 7 — the fire model: 11 weather numbers per forest square and day, 200 small boosted trees,
tested on 2022-2025 against the fire calendar (0.81 vs 0.71; ~8 in 10 of its top-tenth days burned vs ~half), what it
leans on (shuffle test), and its limits: yesterday's fires would help but there is no live feed; Feb-June only."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from data_common import *

ROOT = HERE.parents[1]
SRC = (ROOT / "ai" / "train_fire_real.py").read_text()
assert "HistGradientBoostingClassifier(max_depth=4, max_iter=200," in SRC and "train 2012-2021, test 2022 onwards" in SRC
assert 'weather_only = [k for k in fitted if "+yesterday" not in k]' in SRC
assert "if not 2 <= today.month <= 6:" in (ROOT / "web" / "server.py").read_text()
assert "VIIRS S-NPP starts Jan 2012" in (ROOT / "ai" / "downloaders" / "download_fire_events.py").read_text()
FI = R["fire"]
FM = FI["metrics"]
assert len(FI["features"]) == 11 and FI["rows"]["test"] == 8414 and round(FI["test_rate_pct"] / 100 * 3) == 1  # about a third
CAL, TREES, PLUS = FM["calendar"], FM["boosted_trees"], FM["boosted_trees+yesterday"]
assert (round(CAL["roc_auc"], 2), round(TREES["roc_auc"], 2), round(PLUS["roc_auc"], 2)) == (0.71, 0.81, 0.86)
TOP = int(0.1 * FI["rows"]["test"])
FIRE_DAYS = round(FI["rows"]["test"] * FI["test_rate_pct"] / 100)
BURNED = {k: round(FM[k]["fire_days_warned_pct_top10"] / 100 * FIRE_DAYS) for k in ("calendar", "boosted_trees")}
assert (TOP, FIRE_DAYS, BURNED["boosted_trees"], BURNED["calendar"]) == (841, 2871, 695, 448)
assert round(10 * BURNED["boosted_trees"] / TOP) == 8 and round(10 * BURNED["calendar"] / TOP) == 5
IMP = sorted(FI["importance"].items(), key=lambda kv: -kv[1])
assert [k for k, _ in IMP[:2]] == ["rhmin_pct", "vpd_max_kpa"] and FI["importance"]["tmax_c"] <= 0.002
MONTHS = FI["per_month"]
SEASON = sum(MONTHS[1:6]) / sum(MONTHS)
assert round(10 * SEASON) == 8  # Feb-June: more than 8 in 10 of all detections
NAMES = {"tmax_c": "hottest temperature", "rhmin_pct": "lowest humidity", "wind_max_kmh": "strongest wind",
         "vpd_max_kpa": "how thirsty the air is", "rain_today_mm": "rain today", "rain_7d_mm": "rain, last 7 days",
         "rain_30d_mm": "rain, last 30 days", "dry_days": "days since rain", "soil_0_7cm": "topsoil wetness",
         "season_sin": "time of year (1)", "season_cos": "time of year (2)"}
assert set(NAMES) == set(FI["features"])


def mini(at, s=0.22, col=PINK):
    at = np.array(at)
    top, l, r = at + [0, s, 0], at + [-s, -0.6 * s, 0], at + [s, -0.6 * s, 0]
    return m.VGroup(m.Line(top, l, color=col, stroke_width=2), m.Line(top, r, color=col, stroke_width=2),
                    *[m.Dot(p, radius=0.045, color=col) for p in (top, l, r)])


class Fire(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        head = label("the fire model", 30, PINK).move_to([-6.2, 3.15, 0], aligned_edge=m.LEFT)
        feats = ["hottest temperature", "lowest humidity", "strongest wind", "how thirsty the air is", "rain today",
                 "rain, last 7 days", "rain, last 30 days", "days since rain", "topsoil wetness", "time of year (2 numbers)"]
        col = m.VGroup(*[label(f, 20, TEAL) for f in feats]).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.14).move_to([-4.2, 0.2, 0])
        brace = m.Brace(col, m.RIGHT, color=DIM)
        bl = label("11 numbers: one forest\nsquare, one day", 20, DIM).next_to(brace, m.RIGHT, buff=0.15)
        self.line("[Now the fire model.] [For one forest square on one day, it reads eleven numbers: heat, humidity, wind, rain, soil and the time of year.]",
                  m.FadeIn(head), m.AnimationGroup(m.FadeIn(col, lag_ratio=0.08), m.GrowFromCenter(brace), m.FadeIn(bl)))
        arr = m.Arrow([0.9, 0.2, 0], [2.6, 0.2, 0], buff=0, color=DIM, stroke_width=3)
        out = m.VGroup(label("the chance a satellite", 22, RED), label("sees a fire there that day", 22, RED)).arrange(m.DOWN, buff=0.06) \
            .next_to(arr, m.RIGHT, buff=0.2)
        self.line("[Out comes the chance that a satellite sees a fire there that day.]", m.AnimationGroup(m.GrowArrow(arr), m.FadeIn(out)))
        self.wait(0.3)
        self.clear_all(0.6)

        # ── many small trees ──
        def node(t, at, col=INK):
            txt = label(t, 20, col)
            box = m.RoundedRectangle(width=txt.get_width() + 0.4, height=0.6, corner_radius=0.12, stroke_color=col, stroke_width=2)
            return m.VGroup(box, txt).move_to(at)
        root = node("air humidity below 30%?", [0, 2.0, 0])
        no_leaf = node("score − 0.3", [-3.2, 0.5, 0], BLUE)
        rain = node("rain in 30 days below 20 mm?", [2.4, 0.5, 0])
        y_leaf, n_leaf = node("score + 0.4", [0.9, -1.0, 0], RED), node("score + 0.1", [3.9, -1.0, 0], ORANGE)
        edge = lambda a, b, t: m.VGroup(m.Line(a.get_bottom(), b.get_top(), color=DIM, stroke_width=2),
                                        label(t, 26, DIM).move_to((a.get_bottom() + b.get_top()) / 2 + [0.45 if b.get_x() > a.get_x() else -0.45, 0.18, 0]))
        e1, e2, e3, e4 = edge(root, rain, "yes"), edge(root, no_leaf, "no"), edge(rain, y_leaf, "yes"), edge(rain, n_leaf, "no")
        sk = label("a sketch: one small tree", 18, DIM).move_to([-4.4, -1.6, 0])
        self.line("[It's built from two hundred small decision trees.] [Each asks a few yes-or-no questions, like: is the air drier than thirty percent?]",
                  m.AnimationGroup(m.FadeIn(root), m.FadeIn(sk)),
                  m.AnimationGroup(m.Create(e1), m.Create(e2), m.FadeIn(rain), m.FadeIn(no_leaf), m.Create(e3), m.Create(e4), m.FadeIn(y_leaf), m.FadeIn(n_leaf),
                                   lag_ratio=0.12))
        self.wait(0.3)
        self.clear_all(0.6)
        trees = [mini([-5.1 + 1.05 * k, 1.2, 0]) for k in range(9)]
        plus = [label("+", 24, DIM).move_to([-5.1 + 1.05 * k + 0.52, 1.15, 0]) for k in range(8)]
        dots = label("…  200 trees", 24, PINK).next_to(trees[-1], m.RIGHT, buff=0.35)
        t1 = label("a rough first guess", 20, DIM).next_to(trees[0], m.DOWN, buff=0.3)
        fixes = label("each new tree fixes what the earlier ones still get wrong", 22, INK).move_to([0, -0.4, 0])
        self.line("[The first tree makes a rough guess.] [Each new tree is trained to fix the mistakes the earlier ones still make.]",
                  m.AnimationGroup(m.FadeIn(trees[0]), m.FadeIn(t1)),
                  m.AnimationGroup(m.LaggedStart(*[m.FadeIn(m.VGroup(p, t)) for p, t in zip(plus, trees[1:])], lag_ratio=0.25), m.FadeIn(fixes)))
        total = label("add them all up: the score", 24, PINK).move_to([0, -1.4, 0])
        self.line("[Add all two hundred together, and you get the score.]", m.AnimationGroup(m.FadeIn(dots), m.FadeIn(total, shift=0.1 * m.UP)))
        self.wait(0.3)
        self.clear_all(0.6)

        # ── the test ──
        ttl = label("the test: 2022 – 2025, years it never saw", 26, INK).move_to([0, 3.05, 0])
        sub = label(f"{FI['rows']['test']:,} square-days · a fire on {FI['test_rate_pct']:.0f}% of them", 22, DIM).next_to(ttl, m.DOWN, buff=0.15)
        self.line("[Tested on 2022 to 2025, years it never saw:] [eight thousand four hundred square-days, with a fire on about a third of them.]",
                  m.FadeIn(ttl), m.FadeIn(sub))
        bx0, BW = -3.9, 2.6
        aw = lambda a: BW * (a - 0.5) / 0.5
        rows = {}
        for k, (nm, c, y, a) in enumerate((("fire calendar", INK, 1.35, CAL["roc_auc"]), ("the trees", PINK, 0.55, TREES["roc_auc"]))):
            bar = m.Rectangle(width=aw(a), height=0.42, stroke_width=0, fill_color=c, fill_opacity=0.85).move_to([bx0, y, 0], aligned_edge=m.LEFT)
            rows[nm] = m.VGroup(label(nm, 22, c).move_to([-6.3, y, 0], aligned_edge=m.LEFT), bar, label(f"{a:.2f}", 22, c).next_to(bar, m.RIGHT, buff=0.12))
        scale = m.VGroup(m.Line([bx0, -0.05, 0], [bx0 + BW, -0.05, 0], color=FAINT, stroke_width=2),
                         label("0.5 coin toss", 16, DIM).next_to([bx0, -0.05, 0], m.DOWN, buff=0.1),
                         label("1 perfect", 16, DIM).next_to([bx0 + BW, -0.05, 0], m.DOWN, buff=0.1))
        rh = label("ROC score", 20, DIM).move_to([-6.3, 2.05, 0], aligned_edge=m.LEFT)
        cal_note = label("calendar: how often this square burned\non this date in earlier years", 18, DIM).move_to([-6.3, -1.2, 0], aligned_edge=m.LEFT)
        self.line("[The rule to beat is the fire calendar: how often this square burned on this date in earlier years.]",
                  m.AnimationGroup(m.FadeIn(rh), m.FadeIn(rows["fire calendar"][0]), m.FadeIn(cal_note), m.FadeIn(scale)))
        self.line("[On the R O C score, the calendar gets zero point seven one;] [the trees, zero point eight one.]",
                  m.AnimationGroup(m.GrowFromEdge(rows["fire calendar"][1], m.LEFT), m.FadeIn(rows["fire calendar"][2])),
                  m.AnimationGroup(m.FadeIn(rows["the trees"][0]), m.GrowFromEdge(rows["the trees"][1], m.LEFT), m.FadeIn(rows["the trees"][2])))
        px0 = 1.2
        sq = lambda y, n, c: m.VGroup(*[m.Square(0.38, stroke_color=c, stroke_width=2, fill_color=RED, fill_opacity=0.85 if k < n else 0)
                                        .move_to([px0 + 0.19 + 0.47 * k, y, 0]) for k in range(10)])
        ph = label(f"its {TOP} riskiest square-days: did they burn?", 20, DIM).move_to([px0, 2.05, 0], aligned_edge=m.LEFT)
        tl = label(f"the trees: {BURNED['boosted_trees']} burned · about 8 in 10", 20, PINK).move_to([px0, 1.3, 0], aligned_edge=m.LEFT)
        ts = sq(0.8, round(10 * BURNED["boosted_trees"] / TOP), PINK)
        cl = label(f"the calendar: {BURNED['calendar']} burned · about half", 20, INK).move_to([px0, 0.05, 0], aligned_edge=m.LEFT)
        cs = sq(-0.45, round(10 * BURNED["calendar"] / TOP), INK)
        self.line("[Or ask each for its most dangerous tenth of square-days.] [About eight in ten of the trees' picks really burned;] [for the calendar, about half.]",
                  m.FadeIn(ph), m.AnimationGroup(m.FadeIn(tl), m.FadeIn(ts, lag_ratio=0.1)), m.AnimationGroup(m.FadeIn(cl), m.FadeIn(cs, lag_ratio=0.1)))
        self.wait(0.4)
        self.clear_all(0.6)

        # ── what it leans on ──
        ttl = label("shuffle one input: how much does the score drop?", 24, INK).move_to([0, 3.1, 0])
        ix, IW = -1.0, 5.6
        bars = m.VGroup()
        for k, (f, v) in enumerate(IMP):
            y = 2.35 - 0.43 * k
            c = YELLOW if f in ("rhmin_pct", "vpd_max_kpa") else (RED if f == "tmax_c" else TEAL)
            b = m.Rectangle(width=max(0.03, IW * v / IMP[0][1]), height=0.3, stroke_width=0, fill_color=c, fill_opacity=0.85).move_to([ix, y, 0], aligned_edge=m.LEFT)
            bars.add(m.VGroup(label(NAMES[f], 18, c).next_to([ix, y, 0], m.LEFT, buff=0.15), b, label(f"{v:.3f}", 16, c).next_to(b, m.RIGHT, buff=0.1)))
        self.line("[What does it lean on?] [Shuffle one input at a time, and watch how far the score drops.]",
                  m.FadeIn(ttl), m.LaggedStart(*[m.FadeIn(b, shift=0.1 * m.RIGHT) for b in bars], lag_ratio=0.08))
        thirsty = m.VGroup(label("how thirsty the air is:", 20, YELLOW), label("how hard it pulls water out of leaves", 20, YELLOW)) \
            .arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.06).move_to([1.7, 0.85, 0], aligned_edge=m.LEFT)  # beside the short bars
        self.line("[Most of all: low humidity, and how thirsty the air is,] [meaning how hard it pulls water out of leaves and dead grass.]",
                  m.AnimationGroup(m.Indicate(bars[0][0], color=YELLOW), m.Indicate(bars[1][0], color=YELLOW)), m.FadeIn(thirsty))
        tk = [k for k, (f, _) in enumerate(IMP) if f == "tmax_c"][0]
        tnote = label("once humidity and thirst are known", 18, RED).next_to(bars[tk], m.RIGHT, buff=0.3)
        self.line("[Temperature on its own adds little, once the model knows those two.]",
                  m.AnimationGroup(m.Indicate(bars[tk][0], color=RED), m.FadeIn(tnote)))
        self.wait(0.4)
        self.clear_all(0.6)

        # ── limits ──
        a = m.VGroup(label("weather only", 22, PINK), label(f"{TREES['roc_auc']:.2f}", 56, PINK)).arrange(m.DOWN, buff=0.1).move_to([-4.2, 1.9, 0])
        b = m.VGroup(label("+ yesterday's fires", 22, GREEN), label(f"{PLUS['roc_auc']:.2f}", 56, GREEN)).arrange(m.DOWN, buff=0.1).move_to([-0.6, 1.9, 0])
        self.line("[One more number would help a lot: yesterday's fires.] [With it, the score climbs to zero point eight six.]",
                  m.FadeIn(a), m.FadeIn(b, shift=0.1 * m.LEFT))
        nofeed = m.VGroup(label("but the app has no live fire feed,", 20, RED), label("so it runs the weather-only model", 20, RED)) \
            .arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.06).move_to([1.6, 1.9, 0], aligned_edge=m.LEFT)
        self.line("[But the app has no live fire feed, so it runs the weather-only model.]", m.FadeIn(nofeed, shift=0.1 * m.UP))
        sats = m.VGroup(label("a feed could come from NOAA-20 and NOAA-21,", 20, YELLOW),
                        label("which carry the same VIIRS instrument as Suomi NPP", 20, YELLOW)).arrange(m.DOWN, buff=0.06).move_to([0, 0.45, 0])
        self.line("[A feed could come from the two satellites that replaced Suomi N P P,] [which carry the same instrument.]",
                  m.FadeIn(sats[0]), m.FadeIn(sats[1]))
        mx0, MW, my = -5.4, 0.9, -2.25
        mh = max(MONTHS)
        mb = m.VGroup()
        for k, v in enumerate(MONTHS):
            c = RED if 1 <= k <= 5 else FAINT
            mb.add(m.VGroup(m.Rectangle(width=0.6, height=max(0.03, 1.6 * v / mh), stroke_width=0, fill_color=c, fill_opacity=0.85)
                            .move_to([mx0 + MW * k, my, 0], aligned_edge=m.DOWN),
                            label("JFMAMJJASOND"[k], 18, DIM).next_to([mx0 + MW * k, my, 0], m.DOWN, buff=0.1)))
        ml = m.VGroup(label("fires seen, by month", 20, DIM),
                      label(f"Feb – June: {100 * SEASON:.0f}%, the only months it knows", 20, RED)).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.08) \
            .move_to([mx0 + MW * 6.6, my + 1.0, 0], aligned_edge=m.LEFT)
        self.line("[And it only knows the fire season, February to June.] [Outside it, the app shows no fire danger at all, rather than a guess.]",
                  m.AnimationGroup(m.FadeIn(mb, lag_ratio=0.06), m.FadeIn(ml[0])), m.FadeIn(ml[1]))
        self.wait(0.8)
        self.clear_all(0.8)
        self.wait(0.3)
