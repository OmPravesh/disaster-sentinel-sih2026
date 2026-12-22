"""Real data · Part 3 · Scene 4 — the other four cleaning rules (whole-metre days, spikes, stuck sensors, jumps),
the 15-minute grid, what the jump rule cost (two real floods), and the whole clean-up as a receipt."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from data_common import *

ROOT = HERE.parents[1]
F = R["flood"]
RAW, ST, FA, RU = F["raw"], F["steps"], F["faults"], F["rules"]
SRC = (ROOT / "ai" / "train_flood_real.py").read_text()
assert "s = s[whole.values < 0.5]" in SRC and "(up.abs() > 1.0) & (down.abs() > 1.0)" in SRC
assert 'transform("size") > 96] = np.nan' in SRC and "MAX_STEP_M = 2.0" in SRC and "STEP_MIN, HIST, AHEAD = 15, 10, 5" in SRC
TOT = {k: sum(d[k] for d in ST.values()) for k in ("sentinels", "far_from_daily_median", "whole_metre_days", "spikes", "stuck", "jumps", "kept_steps")}
RECEIPT = [("rows downloaded", "", RAW["rows"]), ("empty rows", "", -RAW["empty"]), ("impossible: 0 or 99,999.99 m", "rule 1", -TOT["sentinels"]),
           ("far from the day's median", "rule 2", -TOT["far_from_daily_median"]), ("whole-metre days", "rule 3", -TOT["whole_metre_days"]),
           ("spikes", "rule 4", -TOT["spikes"]), ("stuck sensor", "rule 5", -TOT["stuck"]), ("jumps", "rule 6", -TOT["jumps"])]
assert sum(v for *_, v in RECEIPT) == TOT["kept_steps"] == 219897 and round(TOT["kept_steps"] / RAW["rows"] * 5) == 4

SHORT = {"AG6-1115": "Lambagarh", "AG6-1114": "Karnaprayag", "AG6-1364": "Marchula (1364)", "AG6-1259": "Rudraprayag",
         "AG6-1250": "Marchula (1250)", "AG6-1111": "Koteshwar", "73DA46AE": "Ukhimath"}
YEARS = (2023, 2024, 2025, 2026)
WY = {c: {int(y): v for y, v in RU[c]["whole_by_year"].items()} for c in SHORT}
assert TOT["whole_metre_days"] == 50108 and sum(v[0] for c in WY for v in WY[c].values()) == 50108
ALL_2023 = [c for c in SHORT if 2023 in WY[c] and WY[c][2023][0] == WY[c][2023][1] > 0]
assert len(ALL_2023) == 4

WT, WV = np.array(FA["whole_metres"]["t_h"], float), np.array(FA["whole_metres"]["v"], float)
assert FA["whole_metres"]["name"] == "Lambagarh" and FA["whole_metres"]["start"].startswith("2023-06-22") and set(WV) == {2224.0, 2225.0}
NORMAL = FA["battery_volts"]["v"][:4]
assert FA["battery_volts"]["start"].startswith("2024-06-12") and all(abs(v - 2223.37) < 0.02 for v in NORMAL)

SPK = {s["time"]: s["v"] for s in RU["AG6-1115"]["spikes"]}
SPIKE = SPK["2024-10-22 07:00:00"]
assert SPIKE == [2226.95, 2226.95, 2224.95, 2226.94, 2226.95] and TOT["spikes"] == 6 == len(RU["AG6-1115"]["spikes"])

KT, KV = np.array(FA["stuck"]["t_h"], float), np.array(FA["stuck"]["v"], float)
RUNS = RU["AG6-1114"]["stuck_runs"]
assert FA["stuck"]["start"].startswith("2024-09-23") and [r["steps"] for r in RUNS] == [97, 98, 97] and TOT["stuck"] == 292
assert all(r["start"][:7] in ("2024-09", "2024-10") for r in RUNS)

JUMPS = {c: RU[c]["jumps"] for c in SHORT}
assert len(JUMPS["AG6-1111"]) == 30 and TOT["jumps"] == 34 and "AG6-1111" in F["regulated"]
SWITCH, STEP2 = JUMPS["AG6-1364"][0], JUMPS["AG6-1115"][1]
assert round(SWITCH["from"] - SWITCH["to"]) == 202 and round(STEP2["from"] - STEP2["to"], 1) == 2.0
FLOODS = [(JUMPS["AG6-1115"][0], "Lambagarh, 31 July 2024"), (JUMPS["AG6-1250"][0], "Marchula (1250), 1 August 2024")]
for j, _ in FLOODS:
    v = np.array([np.nan if x is None else x for x in j["series"]], float)
    assert j["to"] - j["from"] > 2 and np.nanmean(v[20:44]) - j["from"] > 1.0  # still more than 1 m up, 2 to 8 h later
NJ = F["without_jump_rule"]
assert F["windows"]["rises"] == 879 and NJ["rises"] == 890


def curve(t, v, x, y, w, h, col, lo=None, hi=None, sw=2.5, step=False):
    """Readings scaled into a w × h box centred at (x, y); NaN leaves a gap. Returns the line and the point positions."""
    t, v = np.asarray(t, float), np.asarray(v, float)
    lo = np.nanmin(v) if lo is None else lo
    hi = np.nanmax(v) if hi is None else hi
    px = x - w / 2 + w * (t - t[0]) / (t[-1] - t[0])
    py = y - h / 2 + h * (v - lo) / (hi - lo)
    g, cur = m.VGroup(), []
    for a, b in zip(px, py):
        if np.isnan(b):
            if len(cur) > 1:
                g.add(m.VMobject(stroke_color=col, stroke_width=sw).set_points_as_corners(cur))
            cur = []
            continue
        if step and cur:
            cur.append(np.array([a, cur[-1][1], 0.0]))
        cur.append(np.array([a, b, 0.0]))
    if len(cur) > 1:
        g.add(m.VMobject(stroke_color=col, stroke_width=sw).set_points_as_corners(cur))
    return g, px, py


def frame(x, y, w, h):
    return m.RoundedRectangle(width=w + 0.5, height=h + 0.5, corner_radius=0.1, stroke_color=FAINT, stroke_width=2).move_to([x, y, 0])


def rule(n, lines, x, y):
    t = m.VGroup(label(f"rule {n}", 22, GREEN), *[label(s, 24, INK) for s in lines]).arrange(m.DOWN, buff=0.1)
    box = m.RoundedRectangle(width=t.width + 0.6, height=t.height + 0.45, corner_radius=0.12, stroke_color=GREEN, stroke_width=2,
                             fill_color=CHIP, fill_opacity=1)
    return m.VGroup(box, t.move_to(box)).move_to([x, y, 0])


def cross(at, s=0.16, col=RED):
    return m.VGroup(m.Line(at + np.array([-s, -s, 0]), at + np.array([s, s, 0]), color=col, stroke_width=5),
                    m.Line(at + np.array([-s, s, 0]), at + np.array([s, -s, 0]), color=col, stroke_width=5))


class Rules(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        # ── rule 3: days logged in whole metres ──
        fr = frame(0, 1.05, 9.0, 1.6)
        stair, _, _ = curve(WT, WV, 0, 1.05, 9.0, 1.6, C_RIVER, step=True)
        ylab = m.VGroup(label("2,225 m", 20, DIM).move_to([-5.35, 1.85, 0]), label("2,224 m", 20, DIM).move_to([-5.35, 0.25, 0]))
        title = label("Lambagarh, 22 June 2023: one whole day of readings", 22, DIM).next_to(fr, m.UP, buff=0.15)
        self.line("Next come the days logged in whole metres. [Here the river reads two thousand two hundred and twenty-four or twenty-five, "
                  "and nothing in between.]",
                  m.AnimationGroup(m.FadeIn(fr), m.FadeIn(title), m.FadeIn(ylab), m.Create(stair, run_time=2.0)))
        normal = m.VGroup(label("a normal day, Lambagarh, June 2024:", 22, DIM),
                          label("  ·  ".join(f"{v:,.2f}" for v in NORMAL), 24, INK)).arrange(m.RIGHT, buff=0.3).move_to([0, -0.55, 0])
        r3_ = rule(3, ["half a day's readings are whole metres?", "drop the whole day"], 0, -1.85)
        self.line("[A real river moves by the centimetre,] [so if half a day's readings are whole numbers, we drop the whole day.]",
                  m.FadeIn(normal, shift=0.1 * m.UP), m.FadeIn(r3_, shift=0.1 * m.UP))
        self.wait(0.5)
        self.clear_all(0.6)

        xs, ys, cw = [-1.05, 0.45, 1.95, 3.45], [1.85, 1.4, 0.95, 0.5, 0.05, -0.4, -0.85], 1.3
        vmax = max(v[1] for c in WY for v in WY[c].values())
        heads = m.VGroup(*[label(str(y), 22, DIM).move_to([x, 2.4, 0]) for x, y in zip(xs, YEARS)])
        names = m.VGroup(*[label(SHORT[c], 20, INK).move_to([-2.0, y, 0], aligned_edge=m.RIGHT) for c, y in zip(SHORT, ys)])
        slots, kept, gone, rings = m.VGroup(), m.VGroup(), m.VGroup(), m.VGroup()
        for c, y in zip(SHORT, ys):
            for x, yr in zip(xs, YEARS):
                slot = m.Rectangle(width=cw, height=0.26, stroke_color=FAINT, stroke_width=1.5).move_to([x, y, 0])
                slots.add(slot)
                rem, n = WY[c].get(yr, (0, 0))
                left = x - cw / 2
                if n - rem > 0:
                    kept.add(m.Rectangle(width=cw * (n - rem) / vmax, height=0.26, stroke_width=0, fill_color=GREEN, fill_opacity=0.85)
                             .move_to([left, y, 0], aligned_edge=m.LEFT))
                if rem > 0:
                    gone.add(m.Rectangle(width=cw * rem / vmax, height=0.26, stroke_width=0, fill_color=RED, fill_opacity=0.9)
                             .move_to([left + cw * (n - rem) / vmax, y, 0], aligned_edge=m.LEFT))
                if c in ALL_2023 and yr == 2023:
                    rings.add(m.Rectangle(width=cw + 0.12, height=0.38, stroke_color=YELLOW, stroke_width=3).move_to([x, y, 0]))
        count = label(f"{TOT['whole_metre_days']:,} readings dropped", 26, YELLOW).move_to([0.6, 3.05, 0])
        key = m.VGroup(m.Square(0.2, stroke_width=0, fill_color=GREEN, fill_opacity=0.85), label("kept", 20, DIM),
                       m.Square(0.2, stroke_width=0, fill_color=RED, fill_opacity=0.9), label("dropped: whole-metre days", 20, DIM),
                       label("bar length = readings that year", 20, DIM)).arrange(m.RIGHT, buff=0.15).move_to([0.6, -1.5, 0])
        key[4].shift(0.35 * m.RIGHT)
        self.line("[That removed fifty thousand readings,] [including every reading from 2023 at four of the seven gauges.]",
                  m.AnimationGroup(m.FadeIn(heads), m.FadeIn(names), m.FadeIn(slots), m.FadeIn(kept, lag_ratio=0.03),
                                   m.FadeIn(gone, lag_ratio=0.03), m.FadeIn(count), m.FadeIn(key)),
                  m.Create(rings, lag_ratio=0.2))
        self.wait(0.6)
        self.clear_all(0.6)

        # ── the 15-minute grid ──
        tx = np.linspace(-5.4, 5.4, 13)
        ty = 0.85 + 0.45 * np.sin(np.linspace(0, 3.2, 13))
        miss = {7}
        axis = m.Line([-5.8, -0.2, 0], [5.8, -0.2, 0], color=FAINT, stroke_width=2)
        ticks = m.VGroup(*[m.Line([x, -0.3, 0], [x, -0.1, 0], color=DIM, stroke_width=2) for x in tx])
        dots = m.VGroup(*[m.Dot([x, y, 0], radius=0.07, color=C_RIVER) for k, (x, y) in enumerate(zip(tx, ty)) if k not in miss])
        segs = m.VGroup(*[m.Line([tx[k], ty[k], 0], [tx[k + 1], ty[k + 1], 0], color=C_RIVER, stroke_width=2.5)
                          for k in range(12) if k not in miss and k + 1 not in miss])
        gap = m.VGroup(m.DashedLine([tx[7], -0.1, 0], [tx[7], ty[7], 0], color=YELLOW, stroke_width=2),
                       label("missing: left as a gap", 22, YELLOW).move_to([tx[7], -0.75, 0]))
        brace = m.Brace(m.Line([tx[0], -0.3, 0], [tx[1], -0.3, 0]), m.DOWN, color=DIM)
        every = label("15 minutes", 20, DIM).next_to(brace, m.DOWN, buff=0.08)
        sk = label("a sketch, not real readings", 18, DIM).move_to([0, 2.3, 0])
        self.line("Then every reading goes onto a fifteen-minute grid. [A missing reading leaves a gap you can see,] "
                  "instead of a line quietly joining the dots.",
                  m.AnimationGroup(m.FadeIn(axis), m.FadeIn(ticks), m.FadeIn(brace), m.FadeIn(every), m.FadeIn(sk),
                                   m.FadeIn(dots, lag_ratio=0.1), m.Create(segs, lag_ratio=0.1), m.FadeIn(gap)))
        self.wait(0.3)
        self.clear_all(0.6)

        # ── rule 4: spikes ──
        st = np.arange(5) * 0.25
        sfr = frame(-3.0, 0.9, 5.0, 2.0)
        sline, spx, spy = curve(st, SPIKE, -3.0, 0.9, 5.0, 2.0, C_RIVER)
        sdots = m.VGroup(*[m.Dot([a, b, 0], radius=0.07, color=YELLOW if k == 2 else C_RIVER) for k, (a, b) in enumerate(zip(spx, spy))])
        stitle = label("Lambagarh, 22 October 2024, 15 minutes apart", 20, DIM).next_to(sfr, m.UP, buff=0.15)
        assert round(SPIKE[0] - SPIKE[2], 2) == 2.0
        seq = m.VGroup(*[label(f"{v:,.2f}", 22, YELLOW if k == 1 else INK) for k, v in enumerate(SPIKE[1:4])])  # the dip in yellow
        seq = m.VGroup(seq[0], label("→", 22, DIM), seq[1], label("→", 22, DIM), seq[2]).arrange(m.RIGHT, buff=0.2)
        vals = m.VGroup(seq, label("exactly 2 m down, then straight back", 20, DIM)).arrange(m.DOWN, buff=0.12).next_to(sfr, m.DOWN, buff=0.2)
        self.line("Rule four is for spikes. [Here the river drops exactly two metres for fifteen minutes, then comes straight back.]",
                  m.AnimationGroup(m.FadeIn(sfr), m.FadeIn(stitle), m.Create(sline), m.FadeIn(sdots), m.FadeIn(vals)))
        r4 = rule(4, ["one step more than 1 m out", "and straight back: a spike"], 3.6, 1.2)
        c4 = label("6 found, all at Lambagarh", 24, YELLOW).next_to(r4, m.DOWN, buff=0.35)
        self.line("[If one step is more than a metre out and straight back, it's a spike.] [We found six, all at Lambagarh.]",
                  m.FadeIn(r4, shift=0.1 * m.LEFT), m.FadeIn(c4, shift=0.1 * m.UP))
        self.clear_all(0.6)

        # ── rule 5: stuck sensors ──
        kfr = frame(-2.6, 0.9, 6.4, 1.8)
        kline, kpx, kpy = curve(KT, KV, -2.6, 0.9, 6.4, 1.8, C_RIVER, sw=2)
        i0 = max(range(len(KV)), key=lambda i: next((n for n in range(len(KV) - i) if KV[i + n] != KV[i]), len(KV) - i))
        n0 = next((n for n in range(len(KV) - i0) if KV[i0 + n] != KV[i0]), len(KV) - i0)
        assert KT[i0 + n0 - 1] - KT[i0] >= 24
        flat = m.Line([kpx[i0], kpy[i0], 0], [kpx[i0 + n0 - 1], kpy[i0], 0], color=YELLOW, stroke_width=6)
        fl = label(f"{KV[i0]:.2f} m, unchanged for a day", 20, YELLOW).next_to(kfr, m.DOWN, buff=0.15)
        ktitle = label("Karnaprayag, 23 – 25 September 2024", 20, DIM).next_to(kfr, m.UP, buff=0.15)
        self.line("Rule five is for stuck sensors. [At Karnaprayag the level froze for a whole day,] three times that autumn.",
                  m.AnimationGroup(m.FadeIn(kfr), m.FadeIn(ktitle), m.Create(kline, run_time=1.5), m.Create(flat), m.FadeIn(fl)))
        r5 = rule(5, ["the same value for", "more than a day (96 steps):", "stuck"], 4.0, 1.0)
        c5 = label(f"{TOT['stuck']} steps dropped", 24, YELLOW).next_to(r5, m.DOWN, buff=0.35)
        self.line("[The same value for more than a day, ninety-six steps in a row, means stuck.] [That's two hundred and ninety-two steps gone.]",
                  m.FadeIn(r5, shift=0.1 * m.LEFT), m.FadeIn(c5, shift=0.1 * m.UP))
        self.clear_all(0.6)

        # ── rule 6: jumps, and what it cost ──
        r6 = rule(6, ["more than 2 m in 15 minutes:", "break the series there"], -3.6, 2.6)
        self.line("The last rule: [a change of more than two metres in fifteen minutes] breaks the series at that point.",
                  m.FadeIn(r6, shift=0.1 * m.DOWN))
        rows = [("30", "at the Koteshwar dam", DIM), ("1", "Marchula switched scales", ORANGE), ("1", "a 2 m step at Lambagarh", ORANGE),
                ("2", "look like real floods", C_RIVER)]
        tally = m.VGroup()
        for k, (n, t, col) in enumerate(rows):
            y = 1.15 - 0.48 * k
            tally.add(m.VGroup(label(n, 24, col).move_to([-5.7, y, 0], aligned_edge=m.RIGHT), label(t, 22, col).move_to([-5.4, y, 0], aligned_edge=m.LEFT)))
        head = label(f"{TOT['jumps']} jumps", 26, INK).move_to([-5.7, 1.68, 0], aligned_edge=m.LEFT)
        self.line("[It caught thirty-four jumps.] [Thirty at a dam we set aside anyway,] [one where Marchula switched scales,] "
                  "[and one two-metre step at Lambagarh.]",
                  m.FadeIn(head), m.FadeIn(tally[0], shift=0.1 * m.RIGHT), m.FadeIn(tally[1], shift=0.1 * m.RIGHT), m.FadeIn(tally[2], shift=0.1 * m.RIGHT))
        plots, xs_ = m.VGroup(), m.VGroup()
        for (j, name), y in zip(FLOODS, (1.75, -0.65)):
            v = np.array([np.nan if x is None else x for x in j["series"]], float)
            t = np.arange(len(v)) * 0.25
            fr_ = frame(3.6, y, 4.8, 1.3)
            ln, px, py = curve(t, v, 3.6, y, 4.8, 1.3, C_RIVER)
            tt = label(name, 20, DIM).next_to(fr_, m.UP, buff=0.1)
            up = m.VGroup(label(f"+{j['to'] - j['from']:.1f} m", 24, YELLOW), label("in 15 min", 18, DIM)).arrange(m.DOWN, buff=0.06) \
                .next_to(fr_, m.LEFT, buff=0.2)
            plots.add(m.VGroup(fr_, ln, tt, up))
            xs_.add(cross(np.array([px[12], py[12], 0])))
        self.line("[The other two look like real floods.] [The river leapt, then stayed high for hours,] the way a flood does.",
                  m.FadeIn(tally[3], shift=0.1 * m.RIGHT),
                  m.AnimationGroup(*[m.FadeIn(p[0]) for p in plots], *[m.FadeIn(p[2]) for p in plots], *[m.FadeIn(p[3]) for p in plots],
                                   *[m.Create(p[1], run_time=2.0) for p in plots]))
        cost = m.VGroup(label("rapid rises left to learn from", 22, DIM),
                        m.VGroup(label("with this rule:", 22, INK), label(f"{F['windows']['rises']}", 26, YELLOW)).arrange(m.RIGHT, buff=0.2),
                        m.VGroup(label("without it:", 22, INK), label(f"{NJ['rises']}", 26, C_RIVER)).arrange(m.RIGHT, buff=0.2)) \
            .arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.15).move_to([-5.7, -1.35, 0], aligned_edge=m.LEFT)
        self.line("[The rule cut the moment each one began.] [Without it, we'd have eight hundred and ninety rapid rises to learn from, "
                  "not eight hundred and seventy-nine.]",
                  m.Create(xs_, lag_ratio=0.3), m.FadeIn(cost, shift=0.1 * m.UP))
        price = label("every rule has a price", 26, GREEN).move_to([-3.6, -2.45, 0])
        self.line("[Every rule has a price:] here, eleven real examples, to keep a fake two-hundred-metre drop out of the data.",
                  m.FadeIn(price, shift=0.1 * m.UP))
        self.wait(0.6)
        self.clear_all(0.6)

        # ── the receipt ──
        rec = m.VGroup()
        for k, (what, tag, v) in enumerate(RECEIPT):
            y = 2.95 - 0.47 * k
            rec.add(m.VGroup(label(tag, 20, GREEN).move_to([-4.6, y, 0], aligned_edge=m.LEFT),
                             label(what, 24, INK if k == 0 else DIM).move_to([-3.4, y, 0], aligned_edge=m.LEFT),
                             label(f"{v:,}" if v > 0 else f"− {-v:,}", 24, INK if k == 0 else RED).move_to([3.6, y, 0], aligned_edge=m.RIGHT)))
        bar = m.Line([-4.6, -0.95, 0], [3.6, -0.95, 0], color=DIM, stroke_width=2)
        total = m.VGroup(label("clean 15-minute steps", 26, GREEN).move_to([-3.4, -1.4, 0], aligned_edge=m.LEFT),
                         label(f"{TOT['kept_steps']:,}", 28, GREEN).move_to([3.6, -1.4, 0], aligned_edge=m.RIGHT))
        five = label("about 4 in 5 survived", 24, YELLOW).move_to([0, -2.1, 0])
        self.line("[Here's the whole clean-up, rule by rule.] [Of two hundred and seventy-seven thousand rows, "
                  "about four in five survived as clean fifteen-minute steps.]",
                  m.FadeIn(rec, lag_ratio=0.15), m.AnimationGroup(m.Create(bar), m.FadeIn(total), m.FadeIn(five)))
        self.wait(1.0)
        self.clear_all(0.8)
        self.wait(0.3)
