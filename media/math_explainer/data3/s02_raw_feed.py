"""Real data · Part 3 · Scene 2 — where the river data comes from, the 5,000-row download trap, and a gallery of
real faults in the raw feed (every snippet is a real stretch of readings from realdata.json)."""
import sys, pathlib, itertools
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from data_common import *

ROOT = HERE.parents[1]
RAW = R["flood"]["raw"]
STATIONS = R["map"]["stations"]
FA = R["flood"]["faults"]
assert len(STATIONS) == 7 and RAW["rows"] == 276904 and round(RAW["rows"] / 1000) == 277
assert RAW["first"][:4] == "2023" and RAW["last"][:4] == "2026"
DL = (ROOT / "ai" / "downloaders" / "download_cwc_levels.py").read_text()
assert "A full 5,000-row page means rows were cut off" in DL and "SEASON = ((5, 1), (10, 31))" in DL


def series(k):
    return np.array(FA[k]["t_h"], float), np.array([np.nan if x is None else x for x in FA[k]["v"]], float)


S = {k: series(k) for k in ("no_data", "zero", "battery_volts", "whole_metres", "stuck", "datum_jump", "dam_peaking")}
assert np.nanmax(S["no_data"][1]) == 99999.99 and np.nanmin(S["zero"][1]) == 0.0
assert np.nanmin(S["battery_volts"][1]) == 13.8 and np.nanmedian(S["battery_volts"][1]) > 2000
assert sum(RAW["battery_like"].values()) == 100 and len(RAW["battery_like"]) == 6
assert np.all(np.nanmax(S["whole_metres"][1]) % 1 == 0) and set(np.unique(S["whole_metres"][1][~np.isnan(S["whole_metres"][1])])) == {2224.0, 2225.0}
T1, V1 = S["stuck"]
runs, i = [], 0
for _, g in itertools.groupby(V1):
    n = len(list(g)); runs.append(T1[i + n - 1] - T1[i]); i += n
assert max(runs) >= 24
assert round(np.nanmax(np.abs(np.diff(S["datum_jump"][1]))), -1) == 200
assert round(np.nanmin(S["dam_peaking"][1])) == 535 and round(np.nanmax(S["dam_peaking"][1])) == 540


def spark(t, v, x, y, w=2.5, h=1.05, col=C_RIVER):
    """Real readings scaled into a w × h box centred at (x, y); NaN leaves a gap."""
    xs = x - w / 2 + w * (t - t[0]) / (t[-1] - t[0])
    lo, hi = np.nanmin(v), np.nanmax(v)
    ys = y - h / 2 + h * (v - lo) / (hi - lo)
    g, cur = m.VGroup(), []
    for px, py in zip(xs, ys):
        if np.isnan(py):
            if len(cur) > 1:
                g.add(m.VMobject(stroke_color=col, stroke_width=2.5).set_points_as_corners(cur))
            cur = []
        else:
            cur.append(np.array([px, py, 0.0]))
    if len(cur) > 1:
        g.add(m.VMobject(stroke_color=col, stroke_width=2.5).set_points_as_corners(cur))
    frame = m.RoundedRectangle(width=w + 0.3, height=h + 0.35, corner_radius=0.1, stroke_color=FAINT, stroke_width=2).move_to([x, y, 0])
    return m.VGroup(frame, g)


def panel(k, title, where, x, y):
    p = spark(*S[k], x, y)
    return m.VGroup(p, label(title, 20, INK).next_to(p, m.UP, buff=0.12), label(where, 16, DIM).next_to(p, m.DOWN, buff=0.1))


def card(lines, col, w=4.6):
    t = m.VGroup(*[label(s, 24 if i == 0 else 20, col if i == 0 else DIM) for i, s in enumerate(lines)]).arrange(m.DOWN, buff=0.1)
    box = m.RoundedRectangle(width=max(w, t.width + 0.5), height=t.height + 0.5, corner_radius=0.14, stroke_color=col, stroke_width=2.5, fill_color=CHIP, fill_opacity=1)
    return m.VGroup(box, t.move_to(box))


class RawFeed(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        sc, cen = 1.55, np.array([-3.4, 0.2, 0])
        outline = uk_outline(sc, cen, color=INK, width=2)
        dots = m.VGroup(*[m.Dot(uk_xy(s["lat"], s["lon"], sc, cen), radius=0.08, color=C_RIVER) for s in STATIONS])
        gl = label("7 river gauges", 24, C_RIVER).next_to(outline, m.DOWN, buff=0.25)
        web = card(["India-WRIS", "Central Water Commission data"], C_RIVER).move_to([3.3, 1.6, 0])
        arr = m.Arrow(outline.get_right() + [0.1, 0.4, 0], web.get_left(), buff=0.2, color=DIM, stroke_width=3)
        self.line("Our river data comes from [seven Central Water Commission gauges in Uttarakhand,] [published on the India-WRIS website.]",
                  m.AnimationGroup(m.Create(outline), m.LaggedStart(*[m.FadeIn(d, scale=2) for d in dots], lag_ratio=0.15), m.FadeIn(gl)),
                  m.AnimationGroup(m.GrowArrow(arr), m.FadeIn(web, shift=0.1 * m.LEFT)))
        facts = m.VGroup(label("a reading every 15 minutes", 24, INK), label("May – October, 2023 – 2026", 24, INK),
                         label(f"{RAW['rows']:,} rows", 32, YELLOW)).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.2).move_to([3.3, -0.6, 0])
        self.line("Each one reports [every fifteen minutes] through the monsoon months. [From 2023 to 2026, that's nearly two hundred and seventy-seven thousand rows.]",
                  m.FadeIn(facts[0], shift=0.1 * m.UP), m.AnimationGroup(m.FadeIn(facts[1], shift=0.1 * m.UP), m.FadeIn(facts[2], shift=0.1 * m.UP)))
        self.clear_all(0.6)

        # the download trap: a full page means rows were cut off
        me = card(["our downloader"], INK, 3.2).move_to([-4.6, 2.3, 0])
        site = card(["India-WRIS"], C_RIVER, 3.2).move_to([4.6, 2.3, 0])
        ask = m.Arrow(me.get_right(), site.get_left(), buff=0.2, color=DIM, stroke_width=3)
        ask_t = label("May 1 – May 20, please", 20, DIM).next_to(ask, m.UP, buff=0.1)
        rows = m.VGroup(*[m.Rectangle(width=0.16, height=0.5, stroke_width=0, fill_color=C_RIVER if i < 20 else FAINT, fill_opacity=0.9 if i < 20 else 0.5)
                          for i in range(29)]).arrange(m.RIGHT, buff=0.06).move_to([0, 0.75, 0])
        cut = m.DashedLine(rows[19].get_right() + [0.03, 0.45, 0], rows[19].get_right() + [0.03, -0.45, 0], color=RED, stroke_width=3)
        sent = label("5,000 rows: the most it will send", 22, C_RIVER).next_to(rows[:20], m.DOWN, buff=0.25)
        lost = label("the rest: dropped, no warning", 22, RED).next_to(rows[20:], m.UP, buff=0.25)
        self.play(m.FadeIn(me), m.FadeIn(site), run_time=0.6)
        self.line("Downloading had its first trap: [the website sends at most five thousand rows per request,] [and quietly drops the rest.]",
                  m.AnimationGroup(m.GrowArrow(ask), m.FadeIn(ask_t), m.LaggedStart(*[m.FadeIn(r) for r in rows[:20]], lag_ratio=0.05), m.FadeIn(sent)),
                  m.AnimationGroup(m.FadeIn(rows[20:]), m.Create(cut), m.FadeIn(lost)))
        halves = m.VGroup(card(["May 1 – May 10", "fits: under 5,000"], GREEN, 3.4), card(["May 11 – May 20", "fits: under 5,000"], GREEN, 3.4)) \
            .arrange(m.RIGHT, buff=0.8).move_to([0, -1.75, 0])
        split = label("full reply? split the dates in two, and ask again", 22, YELLOW).next_to(halves, m.UP, buff=0.25)
        self.line("So whenever a reply came back exactly full, [we split the request in two] [and asked again, until every reply had room.]",
                  m.FadeIn(split, shift=0.1 * m.DOWN), m.FadeIn(halves, lag_ratio=0.3, shift=0.1 * m.UP))
        self.wait(0.4)
        self.clear_all(0.6)

        # the gallery of real faults
        xs, ys = (-4.8, -1.6, 1.6, 4.8), (1.15, -1.25)
        P = [panel("no_data", "99,999.99 m", "Karnaprayag, July 2026", xs[0], ys[0]),
             panel("zero", "exactly 0 m", "Karnaprayag, July 2026", xs[1], ys[0]),
             panel("battery_volts", "13.8 in a river at 2,223 m", "Lambagarh, June 2024", xs[2], ys[0]),
             panel("whole_metres", "whole metres only", "Lambagarh, June 2023", xs[3], ys[0]),
             panel("stuck", "stuck for a whole day", "Karnaprayag, September 2024", xs[0], ys[1]),
             panel("datum_jump", "200 m leaps", "Marchula, May 2025", xs[1], ys[1]),
             panel("dam_peaking", "a dam's daily timetable", "Koteshwar, May 2024", xs[2], ys[1])]
        last = m.VGroup(label("every one is real,", 22, YELLOW), label("from the same feed", 22, YELLOW)).arrange(m.DOWN, buff=0.1).move_to([xs[3], ys[1], 0])
        head = label("what the raw readings look like", 28, INK).move_to([0, 3.15, 0])

        def show(p):
            return m.AnimationGroup(m.FadeIn(p[0][0]), m.Create(p[0][1], run_time=1.2), m.FadeIn(p[1]), m.FadeIn(p[2]))

        self.play(m.FadeIn(head), run_time=0.5)
        self.line("Then we plotted the readings themselves. [A river ninety-nine thousand metres high.] [A river at exactly zero.]",
                  show(P[0]), show(P[1]))
        self.line("[A reading of thirteen point eight in a river two thousand metres up:] very likely the battery's voltage. [Days logged only in whole metres.]",
                  show(P[2]), show(P[3]))
        self.line("[A sensor stuck on one number for a day.] [Levels leaping two hundred metres.] [And a river that rises and falls on a dam's timetable.]",
                  show(P[4]), show(P[5]), show(P[6]))
        self.line("None of these is a real river. [Each one needs its own rule to catch it,] and that's what the rest of this video is about.",
                  m.FadeIn(last, shift=0.1 * m.UP))
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
