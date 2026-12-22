"""Real data · Part 3 · Scene 8 — preparing the fire and landslide rows: UTC → IST (more than half of all detections
sit on the night pass), half-degree forest squares, one row per square per day; landslides on quarter-degree squares,
a month of rain behind every row, and no "no" day within three days of a catalogued landslide."""
import sys, pathlib
import datetime as dt
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from data_common import *

ROOT = HERE.parents[1]
FI, LS = R["fire"], R["landslide"]
FSRC = (ROOT / "ai" / "train_fire_real.py").read_text()
DSRC = (ROOT / "ai" / "downloaders" / "download_fire_events.py").read_text()
LSRC = (ROOT / "ai" / "train_landslide_real.py").read_text()
assert 'pd.Timedelta(hours=5, minutes=30)' in FSRC and "(1 Feb - 30 Jun)" in FSRC
assert "n >= 20" in DSRC and "600 <= e <= 3500" in DSRC and "int(float(x) // 0.5) * 0.5 + 0.25" in DSRC
assert "for k in range(-3, 4)" in LSRC and "for i in range(31, len(w)):" in LSRC
assert "return round(float(x) * 4) / 4  # ERA5 grid is 0.25 degrees" in (ROOT / "ai" / "downloaders" / "download_landslide_events.py").read_text()
HOUR = FI["hour_ist"]
NIGHT = sum(HOUR[0:6])
assert sum(HOUR) == FI["total"] == 173954 and NIGHT == 93147 and NIGHT / FI["total"] > 0.5 and sum(HOUR[4:12]) == 0
SAMPLE = FI["sample"][0]  # lat, lon, date (UTC), time_utc, confidence, frp
T_UTC = dt.datetime.fromisoformat(SAMPLE[2]) + dt.timedelta(hours=int(SAMPLE[3]) // 100, minutes=int(SAMPLE[3]) % 100)
T_IST = T_UTC + dt.timedelta(hours=5, minutes=30)
assert T_IST.date() > T_UTC.date()  # a night detection: the Indian date is the next day
CELLS = R["map"]["fire_cells"]
ROWS = FI["rows"]
assert len(CELLS) == 14 and FI["rows_total"] == ROWS["train"] + ROWS["test"] == 29456 and FI["fire_rows"] == 8920
assert round(10 * FI["fire_rows"] / FI["rows_total"]) == 3
LROWS = LS["rows"]
assert LS["uk_events"] == 131 and LROWS["landslides"] == 125 and LROWS["train"] + LROWS["test"] == 3032 and round(3032 / 125) == 24
LCELLS = sorted({(round(la * 4) / 4, round(lo * 4) / 4) for la, lo, _ in R["map"]["landslides"]})
assert len(LCELLS) == 39
assert 45 < 0.5 * 111.2 * np.cos(np.radians(30)) < 0.5 * 111.2 < 60  # a half-degree square: 48 km wide, 56 km tall: "about 50 km"


def square(la, lo, half, sc, cen, col, op):
    pts = [uk_xy(la + a, lo + b, sc, cen) for a, b in ((-half, -half), (-half, half), (half, half), (half, -half))]
    return m.Polygon(*pts, stroke_color=col, stroke_width=1.5, fill_color=col, fill_opacity=op)


class Rows(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        # ── fires: by the clock ──
        x0, bw = -5.4, 0.45
        hmax = max(HOUR)
        bars = m.VGroup(*[m.Rectangle(width=bw * 0.8, height=max(0.01, 2.0 * n / hmax), stroke_width=0, fill_color=C_FIRE, fill_opacity=0.85)
                          .move_to([x0 + bw * h, 0.55, 0], aligned_edge=m.DOWN) for h, n in enumerate(HOUR)])
        axis = m.Line([x0 - 0.3, 0.55, 0], [x0 + bw * 23 + 0.3, 0.55, 0], color=DIM, stroke_width=2)
        ticks = m.VGroup(*[label(f"{h:02d}:00", 18, DIM).move_to([x0 + bw * h, 0.3, 0]) for h in (0, 6, 12, 18)])
        title = label("fire detections by hour of the day, Indian time", 22, DIM).move_to([0, 3.2, 0])
        self.line("[Fires first. Here is when the satellite saw them, by Indian time:] "
                  "[two passes a day, around half past one at night and half past one in the afternoon.]",
                  m.AnimationGroup(m.FadeIn(title), m.Create(axis), m.FadeIn(ticks), m.LaggedStart(*[m.GrowFromEdge(b, m.DOWN) for b in bars], lag_ratio=0.03)),
                  m.AnimationGroup(*[m.Indicate(bars[h], color=YELLOW) for h in (1, 2, 12, 13, 14)]))  # one by one: each bar is promised by its own grow
        log = m.VGroup(label("the satellite's log:", 20, DIM), label(f"{T_UTC.day} {T_UTC:%B %Y}, {T_UTC:%H:%M} UTC", 24, INK)).arrange(m.RIGHT, buff=0.25)
        ist = m.VGroup(label("in India:", 20, DIM), label(f"{T_IST.day} {T_IST:%B %Y}, {T_IST:%H:%M}", 24, YELLOW)).arrange(m.RIGHT, buff=0.25)
        conv = m.VGroup(log, ist).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.45).move_to([1.6, -0.75, 0])
        arr = m.Arrow(log.get_left() + [-0.35, 0, 0], ist.get_left() + [-0.35, 0, 0], path_arc=1.2, buff=0.05, color=YELLOW, stroke_width=3)
        plus = label("+5 h 30 min", 18, YELLOW).next_to(arr, m.LEFT, buff=0.1)
        self.line("[But the satellite stamps its times in universal time, five and a half hours behind India.] "
                  "[So one real night-time fire is logged on the day before.]",
                  m.FadeIn(log, shift=0.1 * m.UP), m.AnimationGroup(m.Create(arr), m.FadeIn(plus), m.FadeIn(ist, shift=0.1 * m.UP)))
        night = m.VGroup(*bars[0:6]).copy().set_fill(YELLOW, opacity=1.0)  # the bars are already fire-red
        wrong = label(f"{NIGHT:,} detections: the wrong day, unless converted", 22, YELLOW).move_to([0, -2.15, 0])
        self.line("[Without converting the clock,] [more than half of all detections, ninety-three thousand, would land on the wrong day.]",
                  m.FadeIn(night), m.FadeIn(wrong, shift=0.1 * m.UP))
        self.wait(0.5)
        self.clear_all(0.6)

        # ── fires: half-degree forest squares, one row per square per day ──
        sc, cen = 1.45, (-3.6, 0.35)
        outline = uk_outline(sc, cen, color=INK, width=2)
        grid = m.VGroup(*[square(la + 0.25, lo + 0.25, 0.25, sc, cen, FAINT, 0.0) for la in np.arange(28.5, 31.5, 0.5) for lo in np.arange(77.5, 81.0, 0.5)])
        kept = m.VGroup(*[square(la, lo, 0.25, sc, cen, C_FIRE, 0.55) for la, lo, _ in CELLS])
        gl = m.VGroup(label("half-degree squares,", 22, INK), label("about 50 km across", 22, INK)).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.08) \
            .move_to([0.6, 2.3, 0], aligned_edge=m.LEFT)
        kl = m.VGroup(label("kept: 600 – 3,500 m up,", 22, C_FIRE), label("and 20 or more fires", 22, C_FIRE), label(f"{len(CELLS)} squares", 26, C_FIRE)) \
            .arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.08).move_to([0.6, 0.85, 0], aligned_edge=m.LEFT)
        self.line("[Next, the map was cut into half-degree squares, about fifty kilometres across.]",
                  m.AnimationGroup(m.FadeIn(outline), m.FadeIn(grid, lag_ratio=0.01), m.FadeIn(gl)))
        self.line("[We kept the squares six hundred to three and a half thousand metres up that burned at least twenty times: fourteen of them.]",
                  m.AnimationGroup(m.FadeIn(kept, lag_ratio=0.08), m.FadeIn(kl)))
        cols = ["square", "date", "11 weather numbers", "fire seen?"]
        cells_ = m.VGroup(*[m.VGroup(m.Rectangle(width=w, height=0.5, stroke_color=DIM, stroke_width=1.5), label(t, 18, YELLOW if k == 3 else INK))
                            for k, (t, w) in enumerate(zip(cols, (1.1, 1.0, 2.3, 1.4)))]).arrange(m.RIGHT, buff=0)
        for c in cells_:
            c[1].move_to(c[0])
        row = cells_.move_to([3.15, -0.45, 0])
        season = label("one row per square per day, 1 February – 30 June", 20, DIM).next_to(row, m.UP, buff=0.15)
        tally = label(f"{FI['rows_total']:,} rows · {FI['fire_rows']:,} with fire: 3 in 10", 22, C_FIRE).next_to(row, m.DOWN, buff=0.3)
        self.line("[Then one row for every square and every day from February to June,] [answering one question: did the satellite see fire there that day?]",
                  m.AnimationGroup(m.FadeIn(row[:3]), m.FadeIn(season)), m.AnimationGroup(m.FadeIn(row[3]), m.FadeIn(tally)))
        self.wait(0.4)
        self.clear_all(0.6)

        # ── landslides: quarter-degree squares, a month of rain, careful "no" days ──
        out2 = uk_outline(sc, cen, color=INK, width=2)
        lsq = m.VGroup(*[square(la, lo, 0.125, sc, cen, C_SLIDE, 0.6) for la, lo in LCELLS])
        ll = m.VGroup(label("quarter-degree squares", 22, INK), label(f"{LS['uk_events']} landslides", 22, C_SLIDE),
                      label(f"→ {LROWS['landslides']} landslide days", 22, C_SLIDE)).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.1) \
            .move_to([0.6, 2.2, 0], aligned_edge=m.LEFT)
        self.line("[Landslides use smaller squares, a quarter of a degree across.]",
                  m.AnimationGroup(m.FadeIn(out2), m.FadeIn(lsq, lag_ratio=0.03), m.FadeIn(ll[0])))
        self.line("[A hundred and thirty-one landslides became a hundred and twenty-five landslide days,] since some hit the same square on the same day.",
                  m.FadeIn(ll[1:], shift=0.1 * m.UP))
        days = m.VGroup(*[m.Square(0.17, stroke_width=0, fill_color=C_WEATHER, fill_opacity=0.35 if k < 31 else 0.95) for k in range(32)]) \
            .arrange(m.RIGHT, buff=0.035).move_to([3.1, 0.55, 0])
        today = label("today", 18, C_WEATHER).next_to(days[-1], m.UP, buff=0.1).align_to(days, m.RIGHT)
        back = m.Brace(days[:31], m.DOWN, color=DIM)
        bl = m.VGroup(label("the month before: rain over 1, 3, 7, 15, 30 days,", 18, DIM), label("and yesterday's soil moisture", 18, DIM)) \
            .arrange(m.DOWN, buff=0.06).next_to(back, m.DOWN, buff=0.08)
        self.line("[Every row looks back a whole month,] [because a hillside remembers weeks of rain, not just today's.]",
                  m.AnimationGroup(m.FadeIn(days, lag_ratio=0.03), m.FadeIn(today)), m.AnimationGroup(m.GrowFromCenter(back), m.FadeIn(bl)))
        cal = m.VGroup(*[m.VGroup(m.Square(0.5, stroke_color=DIM, stroke_width=1.5, fill_color=RED if k == 4 else (FAINT if abs(k - 4) <= 3 else CHIP),
                                           fill_opacity=0.9 if k == 4 else (0.6 if abs(k - 4) <= 3 else 1.0)),
                                 label("0" if k == 4 else f"{k - 4:+d}".replace("-", "−"), 20, INK)) for k in range(9)]).arrange(m.RIGHT, buff=0.06).move_to([3.1, -1.05, 0])
        for c in cal:
            c[1].move_to(c[0])
        cl = label("a catalogued landslide; 3 days either side: never a 'no' day", 18, DIM).next_to(cal, m.DOWN, buff=0.1)
        self.line("[A day counts as 'no landslide' only if none was catalogued in that square within three days,] [because catalogue dates can be off.]",
                  m.FadeIn(cal, lag_ratio=0.05), m.FadeIn(cl))
        fin = label(f"{LROWS['train'] + LROWS['test']:,} rows · {LROWS['landslides']} with a landslide: 1 in 24", 22, C_SLIDE).move_to([2.2, -2.05, 0])
        self.line("[That left three thousand and thirty-two rows, a hundred and twenty-five with a landslide: about one in twenty-four.]",
                  m.FadeIn(fin, shift=0.1 * m.UP))
        self.wait(0.8)
        self.clear_all(0.8)
        self.wait(0.3)
