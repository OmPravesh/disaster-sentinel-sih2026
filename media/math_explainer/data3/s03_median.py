"""Real data · Part 3 · Scene 3 — impossible values (0, 99,999.99, empty rows), then readings that only look like
river levels (a 12 V battery's 13.8, two scales mixed at Marchula) and the rolling-median rule that catches them."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from data_common import *

ROOT = HERE.parents[1]
RAW, ST, FA = R["flood"]["raw"], R["flood"]["steps"], R["flood"]["faults"]
NAMES = {s["code"]: s["name"] for s in R["map"]["stations"]}
SENT = sum(d["sentinels"] for d in ST.values())
FAR = {c: d["far_from_daily_median"] for c, d in ST.items()}
assert SENT == 19 and RAW["empty"] == 5586 and sum(FAR.values()) == 962 and FAR["AG6-1364"] == 889
assert sum(RAW["battery_like"].values()) == 100 and len(RAW["battery_like"]) == 6
SRC = (ROOT / "ai" / "train_flood_real.py").read_text()
assert "(lv.level_m > 0) & (lv.level_m < 9999)" in SRC and '.rolling("1D", center=True).median()).abs() < 20' in SRC

B = FA["battery_volts"]
BT, BV = np.array(B["t_h"], float), np.array(B["v"], float)
I = int(np.argmin(BV))
FIVE = BV[I - 2:I + 3]
assert FIVE.tolist() == [2223.38, 2223.38, 13.8, 2223.37, 2223.37]
MEAN, MED = float(FIVE.mean()), float(np.median(FIVE))
assert round(MEAN, 1) == 1781.5 and MED == 2223.37

D = FA["datum_jump"]
DT = np.array(D["t_h"], float)
DV = np.array([np.nan if x is None else x for x in D["v"]], float)
DMED = np.array([np.nanmedian(DV[np.abs(DT - t) <= 12]) for t in DT])  # the same one-day centred median, on this stretch
DKEEP = np.abs(DV - DMED) < 20
assert int(DKEEP.sum()) == 119 and int((~DKEEP & ~np.isnan(DV)).sum()) == 68


def plot(t, v, x, y, w, h, col, lo=None, hi=None, sw=2.5, dots=False):
    lo = np.nanmin(v) if lo is None else lo
    hi = np.nanmax(v) if hi is None else hi
    px = x - w / 2 + w * (t - t[0]) / (t[-1] - t[0])
    py = y - h / 2 + h * (v - lo) / (hi - lo)
    if dots:
        return m.VGroup(*[m.Dot([a, b, 0], radius=0.035, color=col) for a, b in zip(px, py) if not np.isnan(b)])
    return m.VMobject(stroke_color=col, stroke_width=sw).set_points_as_corners([[a, b, 0] for a, b in zip(px, py) if not np.isnan(b)])


def battery():
    body = m.RoundedRectangle(width=1.1, height=0.62, corner_radius=0.08, stroke_color=INK, stroke_width=2.5)
    terms = m.VGroup(*[m.Rectangle(width=0.16, height=0.1, stroke_width=0, fill_color=INK, fill_opacity=1).move_to(body.get_top() + [dx, 0.05, 0])
                       for dx in (-0.3, 0.3)])
    c = body.get_center()
    signs = m.VGroup(m.Line(c + [-0.4, 0, 0], c + [-0.16, 0, 0], color=INK, stroke_width=3), m.Line(c + [-0.28, -0.12, 0], c + [-0.28, 0.12, 0], color=INK, stroke_width=3),
                     m.Line(c + [0.16, 0, 0], c + [0.4, 0, 0], color=INK, stroke_width=3))
    return m.VGroup(body, terms, signs)


class Median(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        vals = m.VGroup(label("0 m", 44, INK), label("99,999.99 m", 44, INK)).arrange(m.DOWN, buff=0.5).move_to([-3.9, 1.0, 0])
        tags = m.VGroup(*[label("= no reading", 22, RED).next_to(v, m.RIGHT, buff=0.3) for v in vals])
        rule = m.VGroup(label("rule 1", 22, GREEN), label("keep only levels between", 24, INK), label("0 and 9,999 metres", 24, INK)) \
            .arrange(m.DOWN, buff=0.1).move_to([3.3, 1.0, 0])
        self.line("The first rule is easy. [A river at zero, or at ninety-nine thousand metres,] [is the feed's way of saying 'no reading'.] [So we drop them.]",
                  m.FadeIn(vals, lag_ratio=0.3), m.AnimationGroup(vals.animate.set_color(RED), m.FadeIn(tags)), m.FadeIn(rule, shift=0.1 * m.LEFT))
        cnt = m.VGroup(label(f"{SENT} impossible readings", 26, RED), label(f"+ {RAW['empty']:,} rows with no number at all", 26, DIM)) \
            .arrange(m.DOWN, buff=0.2).move_to([0, -1.5, 0])
        self.line("[That catches nineteen readings,] [plus five and a half thousand rows that arrived with no number at all.]",
                  m.FadeIn(cnt[0], shift=0.1 * m.UP), m.FadeIn(cnt[1], shift=0.1 * m.UP))
        self.clear_all(0.6)

        # a reading that only looks like a level
        frame = m.RoundedRectangle(width=9.4, height=2.6, corner_radius=0.12, stroke_color=FAINT, stroke_width=2).move_to([-1.2, 1.2, 0])
        trace = plot(BT, BV, -1.2, 1.2, 8.8, 2.0, C_RIVER)
        dip = m.Circle(radius=0.22, color=YELLOW, stroke_width=3).move_to(trace.get_points()[0] * 0 + [-1.2 - 4.4 + 8.8 * (BT[I] - BT[0]) / (BT[-1] - BT[0]), 0.2, 0])
        tl = label("Lambagarh, 12 June 2024: the river sits at 2,223 m", 22, DIM).next_to(frame, m.UP, buff=0.15)
        dl = label("13.8", 26, YELLOW).next_to(dip, m.RIGHT, buff=0.15)
        self.line("Harder are readings that look like numbers. [Here, one reading of thirteen point eight, in a river two thousand metres up.]",
                  m.AnimationGroup(m.FadeIn(frame), m.FadeIn(tl), m.Create(trace, run_time=1.5), m.Create(dip), m.FadeIn(dl)))
        bat = battery().move_to([5.3, 1.25, 0])
        bl = m.VGroup(label("12 – 14.5:", 22, YELLOW), label("100 readings,", 22, INK), label("6 gauges", 22, INK)).arrange(m.DOWN, buff=0.08).next_to(bat, m.DOWN, buff=0.25)
        self.line("[Values between twelve and fourteen and a half turn up a hundred times, at six gauges:] the voltage range of a twelve-volt battery.",
                  m.AnimationGroup(m.FadeIn(bat, shift=0.1 * m.LEFT), m.FadeIn(bl)))
        # mean vs median on the five real readings around it
        boxes = m.VGroup(*[m.VGroup(m.RoundedRectangle(width=1.55, height=0.6, corner_radius=0.08, stroke_color=YELLOW if v < 100 else C_RIVER,
                                                         stroke_width=2, fill_color=CHIP, fill_opacity=1), label(f"{v:,.2f}", 22, YELLOW if v < 100 else INK))
                           for v in FIVE]).arrange(m.RIGHT, buff=0.18).move_to([-1.2, -0.9, 0])
        for b in boxes:
            b[1].move_to(b[0])
        fl = label("five readings in a row, 15 minutes apart", 20, DIM).next_to(boxes, m.UP, buff=0.12)
        mean = m.VGroup(label("average:", 24, DIM), label(f"{MEAN:,.1f}", 28, RED), label("dragged down by one bad value", 20, RED)).arrange(m.RIGHT, buff=0.2)
        med = m.VGroup(label("median:", 24, DIM), label(f"{MED:,.2f}", 28, GREEN), label("the middle value: unmoved", 20, GREEN)).arrange(m.RIGHT, buff=0.2)
        mm = m.VGroup(mean, med).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.2).move_to([-1.2, -2.15, 0])
        self.line("How do you catch it? Take the five readings around it. [Their average is one thousand seven hundred and eighty-one:] one bad value drags it down.",
                  m.AnimationGroup(m.FadeIn(fl), m.FadeIn(boxes, lag_ratio=0.15), m.FadeIn(mean, shift=0.1 * m.UP)))
        self.line("[Their median, the middle value once they're sorted, is two thousand two hundred and twenty-three:] the bad value can't move it.",
                  m.FadeIn(med, shift=0.1 * m.UP))
        self.clear_all(0.6)

        rule2 = m.VGroup(label("rule 2", 22, GREEN), label("drop any reading more than 20 m", 30, INK), label("from the median of the day around it", 30, INK)) \
            .arrange(m.DOWN, buff=0.12).move_to([0, 2.3, 0])
        self.line("So the second rule: [drop any reading more than twenty metres from the median of the day around it.]",
                  m.FadeIn(rule2, shift=0.1 * m.DOWN))
        order = sorted(FAR, key=FAR.get, reverse=True)
        short = {"AG6-1364": "Marchula (1364)", "AG6-1250": "Marchula (1250)", "AG6-1114": "Karnaprayag", "AG6-1259": "Rudraprayag",
                 "AG6-1115": "Lambagarh", "AG6-1111": "Koteshwar", "73DA46AE": "Ukhimath"}
        assert set(short) == set(FAR) and all(NAMES[c].split("_")[0].split(" ")[0].rstrip("13") in short[c] for c in short)
        bars = m.VGroup(*[m.Rectangle(width=max(0.03, 3.2 * FAR[c] / FAR[order[0]]), height=0.3, stroke_width=0, fill_color=C_RIVER, fill_opacity=0.9)
                          .move_to([-3.75, 0.95 - 0.42 * i, 0], aligned_edge=m.LEFT) for i, c in enumerate(order)])
        names = m.VGroup(*[label(short[c], 18, INK).next_to(b, m.LEFT, buff=0.15) for c, b in zip(order, bars)])
        for n_ in names:
            n_.align_to(names[0], m.RIGHT)
        vals = m.VGroup(*[label(f"{FAR[c]:,}", 18, DIM).next_to(b, m.RIGHT, buff=0.12) for c, b in zip(order, bars)])
        tot = label("962 readings dropped", 24, YELLOW).move_to([-3.6, 1.45, 0])
        self.line("[It dropped nine hundred and sixty-two readings,] [eight hundred and eighty-nine of them at one gauge: Marchula.]",
                  m.AnimationGroup(*[m.FadeIn(n_) for n_ in names], m.LaggedStart(*[m.GrowFromEdge(b, m.LEFT) for b in bars], lag_ratio=0.08), *[m.FadeIn(v) for v in vals], m.FadeIn(tot)),
                  m.AnimationGroup(bars[0].animate.set_fill(YELLOW), vals[0].animate.set_color(YELLOW), names[0].animate.set_color(YELLOW)))
        before = plot(DT, DV, 3.6, -0.35, 5.0, 1.5, RED, 560, 800, sw=1.6)
        after = plot(DT, np.where(DKEEP, DV, np.nan), 3.6, -0.35, 5.0, 1.5, C_RIVER, 560, 800, dots=True)
        bf = m.RoundedRectangle(width=5.4, height=2.0, corner_radius=0.1, stroke_color=FAINT, stroke_width=2).move_to([3.6, -0.35, 0])
        bt = label("Marchula, May 2025: two scales, 200 m apart", 20, DIM).next_to(bf, m.UP, buff=0.12)
        at = label("68 of 187 readings dropped here", 20, C_RIVER).next_to(bf, m.DOWN, buff=0.12)
        self.line("There, the readings kept [flipping between two scales two hundred metres apart.] [The median rule keeps the scale most readings agree on.]",
                  m.AnimationGroup(m.FadeIn(bf), m.FadeIn(bt), m.Create(before, run_time=1.5)),
                  m.AnimationGroup(before.animate.set_stroke(opacity=0.25), m.FadeIn(after, lag_ratio=0.01), m.FadeIn(at)))
        self.wait(0.8)
        self.clear_all(0.8)
        self.wait(0.3)
