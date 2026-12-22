"""Real data · Part 2 · Scene 6 — the fire data: years, months, the 14 squares, the 29,456 rows, and one square through two seasons."""
import sys, pathlib, datetime as dt
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from data_common import *

F = R["fire"]
YEARS = [str(y) for y in range(2012, 2026)]
PER_YEAR = [F["per_year"][y] for y in YEARS]
MONTHS = F["per_month"]
assert sum(PER_YEAR) == F["total"] == 173954 and max(PER_YEAR) == F["per_year"]["2016"] == 25945 and min(PER_YEAR) == F["per_year"]["2013"] == 3635
assert round(25945 / 3635) == 7
assert round(100 * (MONTHS[3] + MONTHS[4]) / F["total"]) == 61 and sum(MONTHS[6:9]) == 176
assert F["rows_total"] == 29456 == 14 * 2104 and F["fire_rows"] == 8920 and round(10 * 8920 / 29456) == 3
CELLS = R["map"]["fire_cells"]
assert len(CELLS) == 14 and max(c[2] for c in CELLS) == 18341 and [c for c in CELLS if c[2] == 18341][0][:2] == [29.75, 79.25]

S16, S13 = F["season_strips"]["2016"], F["season_strips"]["2013"]


def by_month(s, key):
    d0 = dt.date.fromisoformat(s["first"])
    mon = np.array([(d0 + dt.timedelta(days=i)).month for i in range(len(s["fire"]))])
    v = np.array(s[key], float)
    return {mo: v[mon == mo] for mo in range(2, 7)}, mon


F16, MON16 = by_month(S16, "fire")
F13, MON13 = by_month(S13, "fire")
R16, _ = by_month(S16, "rain_mm")
R13, _ = by_month(S13, "rain_mm")
assert sum(S16["fire"]) == 81 and sum(S13["fire"]) == 35 and F16[2].sum() == 18 and F13[5].sum() == 27
assert round(R16[2].sum()) == 38 and round(R13[2].sum()) == 116
RH16 = np.array(S16["rhmin_pct"])
FIRE16 = np.array(S16["fire"]) == 1
assert round(RH16[FIRE16].mean()) == 36 and round(RH16[~FIRE16].mean()) == 54


def strip(s, y, x0=-5.2, w=10.4):
    n = len(s["fire"])
    cw = w / n
    cells = m.VGroup(*[m.Rectangle(width=cw * 0.82, height=0.5, stroke_width=0, fill_color=C_FIRE if f else FAINT, fill_opacity=1 if f else 0.55)
                       .move_to([x0 + cw * (i + 0.5), y, 0]) for i, f in enumerate(s["fire"])])
    d0 = dt.date.fromisoformat(s["first"])
    ticks = m.VGroup()
    for mo, name in zip(range(2, 7), ("Feb", "Mar", "Apr", "May", "Jun")):
        i = (dt.date(d0.year, mo, 1) - d0).days
        ticks.add(m.Line([x0 + cw * i, y - 0.32, 0], [x0 + cw * i, y - 0.42, 0], color=DIM, stroke_width=2),
                  label(name, 18, DIM).move_to([x0 + cw * (i + 14), y - 0.5, 0]))
    return m.VGroup(cells, ticks)


class FireData(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        yc = bar_chart(PER_YEAR, YEARS, -5.6, -1.2, 11.2, 3.6, C_FIRE, size=18)
        head = label("fire detections in Uttarakhand, per year", 26, INK).move_to([0, 3.1, 0])
        self.line("Now the fires. Here are all hundred and seventy-four thousand detections, [year by year.]",
                  m.AnimationGroup(m.FadeIn(head), m.Create(yc[2]), m.FadeIn(yc[1]), m.LaggedStart(*[m.GrowFromEdge(b, m.DOWN) for b in yc[0]], lag_ratio=0.06)))
        hi = label("25,945", 22, YELLOW).next_to(yc[0][4], m.UP, buff=0.1)
        lo = label("3,635", 22, YELLOW).next_to(yc[0][1], m.UP, buff=0.1)
        self.line("[The busiest year was 2016,] with almost twenty-six thousand. [The quietest, 2013, had just over three and a half thousand:] about a seventh as many.",
                  m.AnimationGroup(yc[0][4].animate.set_fill(YELLOW), m.FadeIn(hi)), m.AnimationGroup(yc[0][1].animate.set_fill(YELLOW), m.FadeIn(lo)))
        self.clear_all(0.6)

        mc = bar_chart(MONTHS, ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], -5.0, -1.2, 10.0, 3.6, C_FIRE, size=20)
        mhead = label("the same detections, by month", 26, INK).move_to([0, 3.1, 0])
        self.play(m.FadeIn(mhead), m.Create(mc[2]), m.FadeIn(mc[1]), m.LaggedStart(*[m.GrowFromEdge(b, m.DOWN) for b in mc[0]], lag_ratio=0.05), run_time=1.2)
        am = label("April + May: 6 in 10", 24, YELLOW).next_to(m.VGroup(mc[0][3], mc[0][4]), m.UP, buff=0.15)
        mon = m.SurroundingRectangle(m.VGroup(mc[0][6], mc[0][7], mc[0][8], mc[1][6], mc[1][8]), color=C_RIVER, buff=0.1)
        ml = label("monsoon: 176 in all", 22, C_RIVER).next_to(mon, m.UP, buff=0.15)
        self.line("By month, [April and May hold six in every ten detections,] [and the monsoon months almost none.]",
                  m.FadeIn(am, shift=0.1 * m.UP), m.AnimationGroup(m.Create(mon), m.FadeIn(ml)))
        season = m.SurroundingRectangle(m.VGroup(*mc[0][1:6], *mc[1][1:6]), color=YELLOW, buff=0.12)
        sl = label("the fire season the model watches: February – June", 22, YELLOW).move_to([0, -2.35, 0])
        self.line("So our fire model watches the fire season, [February to June.]",
                  m.AnimationGroup(m.FadeOut(am), m.FadeOut(mon), m.FadeOut(ml), m.Create(season), m.FadeIn(sl)))
        self.clear_all(0.6)

        # the 14 squares
        sc, cen = 1.55, np.array([-3.1, 0.25, 0])
        outline = uk_outline(sc, cen, color=INK, width=2)
        top = max(c[2] for c in CELLS)
        squares = m.VGroup()
        for la, lo_, n in CELLS:
            pts = [uk_xy(la + a, lo_ + b, sc, cen) for a, b in ((-0.25, -0.25), (-0.25, 0.25), (0.25, 0.25), (0.25, -0.25))]
            k = np.sqrt(n / top)
            squares.add(m.Polygon(*pts, stroke_color=BG, stroke_width=2, fill_color=m.interpolate_color(m.ManimColor("#3b1d1a"), m.ManimColor(C_FIRE), k), fill_opacity=0.85))
        sq_t = m.VGroup(label("14 squares, half a degree each", 26, INK), label("about 50 km across", 22, DIM)).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.1).move_to([3.1, 2.4, 0])
        self.line("[It works in fourteen squares of half a degree,] about fifty kilometres across: [the brighter the square, the more fires it has seen.]",
                  m.AnimationGroup(m.Create(outline), m.FadeIn(sq_t), m.FadeIn(squares, lag_ratio=0.08)),
                  m.Indicate(squares, color=YELLOW, scale_factor=1.02))
        eq = m.VGroup(label("14 squares × 2,104 days", 26, INK), label("(14 seasons, February – June)", 20, DIM),
                      label("= 29,456 rows", 32, YELLOW)).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.15).move_to([3.1, 0.45, 0])
        self.line("One row for each square on each day of fourteen seasons: [twenty-nine thousand four hundred and fifty-six rows.]",
                  m.FadeIn(eq, shift=0.1 * m.UP))
        waffle = m.VGroup(*[m.Square(side_length=0.36, stroke_width=0, fill_color=C_FIRE if i < 3 else FAINT, fill_opacity=0.95) for i in range(10)]) \
            .arrange(m.RIGHT, buff=0.08).move_to([3.1, -1.25, 0])
        wt = label("8,920 rows with a fire: about 3 days in 10", 22, C_FIRE).next_to(waffle, m.DOWN, buff=0.2)
        self.line("[On eight thousand nine hundred and twenty of them, the satellite saw fire:] about three days in ten.",
                  m.AnimationGroup(m.FadeIn(waffle, lag_ratio=0.1), m.FadeIn(wt)))
        self.clear_all(0.6)

        # one square, two seasons
        title = m.VGroup(label("one square in the Kumaon hills, around Ranikhet", 26, INK), label("the busiest of the 14: 18,341 detections", 20, DIM)) \
            .arrange(m.DOWN, buff=0.08).move_to([0, 3.05, 0])
        s16, s13 = strip(S16, 1.25), strip(S13, -0.75)
        t16 = label("2016: fire on 81 days", 24, C_FIRE).next_to(s16, m.UP, buff=0.15).align_to(s16, m.LEFT)
        t13 = label("2013: fire on 35 days", 24, C_FIRE).next_to(s13, m.UP, buff=0.15).align_to(s13, m.LEFT)
        self.play(m.FadeIn(title), m.FadeIn(s16[1]), m.FadeIn(s13[1]), m.FadeIn(s16[0].copy().set_fill(FAINT)), run_time=0.8)
        self.line("Here's that brightest square, through two fire seasons. [In 2016, it burned on eighty-one days, from February on.]",
                  m.AnimationGroup(m.FadeIn(s16[0], lag_ratio=0.01), m.FadeIn(t16)))
        self.line("[In 2013, on only thirty-five, most of them in May.]", m.AnimationGroup(m.FadeIn(s13[0], lag_ratio=0.01), m.FadeIn(t13)))
        feb16 = label("February rain: 38 mm", 22, C_WEATHER).move_to([3.6, 1.95, 0])
        feb13 = label("February rain: 116 mm", 22, C_WEATHER).move_to([3.6, -0.05, 0])
        self.line("One clue: [February 2013 brought a hundred and sixteen millimetres of rain.] [February 2016, just thirty-eight.]",
                  m.FadeIn(feb13, shift=0.1 * m.UP), m.FadeIn(feb16, shift=0.1 * m.UP))
        rh = m.VGroup(label("lowest humidity of the day, 2016:", 22, DIM),
                      m.VGroup(label("fire days 36%", 28, C_FIRE), label("other days 54%", 28, C_WEATHER)).arrange(m.RIGHT, buff=0.8)) \
            .arrange(m.DOWN, buff=0.15).move_to([0, -2.2, 0])
        self.line("And on the days it burned, [the air was much drier.] That's what the fire model learns: [weather in, chance of fire out.]",
                  m.FadeIn(rh, shift=0.1 * m.UP), m.Circumscribe(rh[1], color=YELLOW))
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
