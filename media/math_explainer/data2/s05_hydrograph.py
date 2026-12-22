"""Real data · Part 2 · Scene 5 — a real monsoon at Lambagarh (2025): the level, the rain, the rapid rises, and the river's daily rhythm."""
import sys, pathlib, datetime as dt
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from data_common import *

H = R["flood"]["hydrograph"]
T0 = dt.datetime.fromisoformat(H["start"])
assert H["name"] == "Lambagarh" and T0 == dt.datetime(2025, 1, 1)
T, LV = np.array(H["t_h"]), np.array(H["level"], float)
RT, RN, RISE = np.array(H["rain_t_h"]), np.array(H["rain"], float), np.array(H["rise_t_h"])
MAY1 = (dt.datetime(2025, 5, 1) - T0).total_seconds() / 3600
BASE = 2226.0

# daily rain, May 1 – Oct 31
NDAY = 184
RAIN_D = np.zeros(NDAY)
for a, b in zip(RT, RN):
    RAIN_D[int((a - MAY1) // 24)] += b
RISE_DAYS = {int((a - MAY1) // 24) for a in RISE}
WET = int(RAIN_D.argmax())
BIG = [d for d in range(NDAY) if RAIN_D[d] >= 20]
assert len(RISE) == 86 and WET == (dt.date(2025, 8, 14) - dt.date(2025, 5, 1)).days and round(RAIN_D[WET]) == 48 and WET not in RISE_DAYS
assert len(BIG) == 35 and sum(d in RISE_DAYS for d in BIG) == 13
assert round(np.nanmin(LV)) == 2226 and round(np.nanmax(LV) - np.nanmin(LV), 1) == 3.1

# the dry week of 21–27 May
W0 = (dt.datetime(2025, 5, 21) - T0).total_seconds() / 3600
WSEL = (T >= W0) & (T < W0 + 168)
WEEK = LV[WSEL].reshape(7, 24)
W_RAIN = RN[(RT >= W0) & (RT < W0 + 168)].sum()
assert not np.isnan(WEEK).any() and W_RAIN < 20 and round(np.ptp(WEEK, axis=1).mean(), 1) == 0.5
assert np.bincount(WEEK.argmin(1)).argmax() == 10 and np.bincount(WEEK.argmax(1)).argmax() == 22

# average daily swing, month by month (complete days only)
SWING = []
for mo in range(5, 11):
    sw = [np.ptp(LV[(T >= d * 24) & (T < d * 24 + 24)]) for d in range(int(MAY1 // 24), int(MAY1 // 24) + NDAY)
          if (T0 + dt.timedelta(days=d)).month == mo and not np.isnan(LV[(T >= d * 24) & (T < d * 24 + 24)]).any()]
    SWING.append(float(np.mean(sw)))
assert [round(s, 2) for s in SWING] == [0.21, 0.45, 0.88, 0.78, 0.35, 0.03]


def segments(xs, ys, col, sw=2.5):
    """Polyline pieces between gaps (NaN) in the data."""
    g, cur = m.VGroup(), []
    for x, y in zip(xs, ys):
        if np.isnan(y):
            if len(cur) > 1:
                g.add(m.VMobject(stroke_color=col, stroke_width=sw).set_points_as_corners(cur))
            cur = []
        else:
            cur.append(np.array([x, y, 0.0]))
    if len(cur) > 1:
        g.add(m.VMobject(stroke_color=col, stroke_width=sw).set_points_as_corners(cur))
    return g


class Hydrograph(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        ax = m.Axes(x_range=[0, NDAY, 1], y_range=[0, 3.6, 1], x_length=10.2, y_length=3.0,
                    axis_config={"color": DIM, "stroke_width": 2, "include_tip": False, "include_ticks": False}).move_to([0.0, 1.05, 0])
        yn = m.VGroup(*[label(f"{BASE + k:,.0f}", 20, DIM).next_to(ax.c2p(0, k), m.LEFT, buff=0.15) for k in range(4)])
        yl = label("level (m above sea level)", 20, DIM).next_to(ax.c2p(0, 3.6), m.UP, buff=0.12).shift(1.3 * m.RIGHT)
        months = m.VGroup(*[label(t, 20, DIM).move_to([ax.c2p(d + 15, 0)[0], -0.65, 0])
                            for t, d in zip(("May", "Jun", "Jul", "Aug", "Sep", "Oct"), (0, 31, 61, 92, 123, 153))])
        title = label("Lambagarh, on the Alaknanda · monsoon 2025", 26, C_RIVER).move_to([0, 3.25, 0])
        sel = (T >= MAY1) & (T < MAY1 + NDAY * 24)
        xs = [ax.c2p((t - MAY1) / 24, 0)[0] for t in T[sel]]
        ys = [ax.c2p(0, v - BASE)[1] if not np.isnan(v) else np.nan for v in LV[sel]]
        level = segments(xs, ys, C_RIVER)
        rb0, rh = -2.35, 1.2
        bw = ax.c2p(1, 0)[0] - ax.c2p(0, 0)[0]
        rain = m.VGroup(*[m.Rectangle(width=bw * 0.8, height=max(0.005, rh * v / RAIN_D.max()), stroke_width=0, fill_color=C_WEATHER, fill_opacity=0.85)
                          .move_to([ax.c2p(d + 0.5, 0)[0], rb0 + max(0.005, rh * v / RAIN_D.max()) / 2, 0]) for d, v in enumerate(RAIN_D)])
        rl = label("daily rain (mm)", 20, C_WEATHER).move_to([ax.c2p(0, 0)[0], rb0 + rh + 0.05, 0], aligned_edge=m.LEFT)
        self.play(m.Create(ax), m.FadeIn(yn), m.FadeIn(yl), m.FadeIn(months), run_time=0.8)
        self.line("Here's what a real river looks like: [the Alaknanda at Lambagarh, near Badrinath,] [through the 2025 monsoon.]",
                  m.FadeIn(title, shift=0.1 * m.DOWN),
                  m.AnimationGroup(m.Create(level, run_time=3.0), m.FadeIn(rl), m.LaggedStart(*[m.GrowFromEdge(b, m.DOWN) for b in rain], lag_ratio=0.01)))
        lo, hi = np.nanmin(LV), np.nanmax(LV)
        brace = m.Brace(m.Line(ax.c2p(NDAY, lo - BASE), ax.c2p(NDAY, hi - BASE)), m.RIGHT, color=YELLOW)
        bt = label(f"{hi - lo:.1f} m", 24, YELLOW).next_to(brace, m.RIGHT, buff=0.1)
        self.line("Its level is in metres above sea level: [about two thousand two hundred and twenty-six here.] "
                  "[All season, it moved just over three metres.]",
                  m.Indicate(yn, color=YELLOW), m.AnimationGroup(m.GrowFromCenter(brace), m.FadeIn(bt)))
        dots = m.VGroup(*[m.Dot(ax.c2p((a - MAY1) / 24, LV[int(a)] - BASE), radius=0.045, color=RED)
                          for a in RISE if not np.isnan(LV[int(a)])])
        key = label("● rapid rise: +0.5 m within 75 min", 20, RED).move_to([3.4, 2.75, 0])
        self.line("The red dots are rapid rises: [eighty-six hours] when the river climbed half a metre within seventy-five minutes.",
                  m.AnimationGroup(m.LaggedStart(*[m.FadeIn(d, scale=2) for d in dots], lag_ratio=0.03), m.FadeIn(key)))
        wet = rain[WET]
        wl = label("wettest day, 14 August: 48 mm, and no rapid rise", 18, YELLOW).move_to([wet.get_x(), -0.9, 0])
        self.line("Rain matters, but it's no simple rule. [The wettest day, the fourteenth of August, brought no rapid rise at all.]",
                  m.AnimationGroup(wet.animate.set_fill(YELLOW), m.FadeIn(wl)))
        rings = m.VGroup(*[m.Rectangle(width=bw * 1.2, height=rain[d].height + 0.1, stroke_color=RED if d in RISE_DAYS else INK, stroke_width=1.5)
                           .move_to(rain[d]) for d in BIG])
        tally = label("35 days with over 20 mm of rain: only 13 had a rapid rise (red)", 18, INK).move_to([wet.get_x(), -0.9, 0])
        self.line("[Of the thirty-five days with more than twenty millimetres of rain, only thirteen had one.]",
                  m.AnimationGroup(m.FadeOut(wl), m.Create(rings), m.FadeIn(tally)))
        self.clear_all(0.6)

        # a dry week in May: the river breathes
        bx = m.Axes(x_range=[0, 168, 24], y_range=[0, 0.8, 0.2], x_length=10.4, y_length=3.4,
                    axis_config={"color": DIM, "stroke_width": 2, "include_tip": False, "include_ticks": False}).move_to([0.35, 0.6, 0])
        lo_w = 2226.8
        assert WEEK.min() >= lo_w and WEEK.max() <= lo_w + 0.8
        nights = m.VGroup(*[m.Rectangle(width=bx.c2p(12, 0)[0] - bx.c2p(0, 0)[0], height=3.4, stroke_width=0, fill_color=FAINT, fill_opacity=0.35)
                            .move_to([bx.c2p(24 * d + 24, 0)[0], bx.c2p(0, 0.4)[1], 0]) for d in range(6)])  # 18:00 – 06:00
        byn = m.VGroup(*[label(f"{lo_w + k:,.1f}", 20, DIM).next_to(bx.c2p(0, k), m.LEFT, buff=0.15) for k in (0, 0.2, 0.4, 0.6, 0.8)])
        days = m.VGroup(*[label(f"{21 + d} May", 20, DIM).move_to([bx.c2p(24 * d + 12, 0)[0], -1.4, 0]) for d in range(7)])
        head = m.VGroup(label("a dry week in May (21 – 27 May 2025)", 26, C_RIVER), label(f"rain all week: {W_RAIN:.0f} mm", 20, DIM)) \
            .arrange(m.DOWN, buff=0.08).move_to([0, 3.15, 0])
        night_key = label("shaded: night", 18, DIM).move_to([4.8, -1.85, 0])
        wl_line = m.VMobject(stroke_color=C_RIVER, stroke_width=3).set_points_as_corners([bx.c2p(i, v - lo_w) for i, v in enumerate(WEEK.ravel())])
        lows = m.VGroup(*[m.Dot(bx.c2p(24 * d + int(WEEK[d].argmin()), WEEK[d].min() - lo_w), radius=0.07, color=BLUE) for d in range(7)])
        highs = m.VGroup(*[m.Dot(bx.c2p(24 * d + int(WEEK[d].argmax()), WEEK[d].max() - lo_w), radius=0.07, color=YELLOW) for d in range(7)])
        lowk = label("lowest: late morning", 22, BLUE).move_to([-3.4, -1.9, 0])
        highk = label("highest: late at night", 22, YELLOW).move_to([0.6, -1.9, 0])
        self.play(m.FadeIn(head), m.FadeIn(nights), m.Create(bx), m.FadeIn(byn), m.FadeIn(days), m.FadeIn(night_key), run_time=1.0)
        self.line("Now zoom in on a dry week in May. [The river breathes:] [lowest in the late morning,] [highest late at night,] day after day.",
                  m.Create(wl_line, run_time=2.5), m.AnimationGroup(m.FadeIn(lows, lag_ratio=0.15), m.FadeIn(lowk)),
                  m.AnimationGroup(m.FadeIn(highs, lag_ratio=0.15), m.FadeIn(highk)))
        sun = m.VGroup(m.Circle(radius=0.22, stroke_width=0, fill_color=YELLOW, fill_opacity=1),
                       *[m.Line(0.3 * np.array([np.cos(a), np.sin(a), 0]), 0.42 * np.array([np.cos(a), np.sin(a), 0]), color=YELLOW, stroke_width=3)
                         for a in np.linspace(0, 2 * np.pi, 9)[:-1]]).move_to([-5.6, 2.95, 0])
        melt = label("melt by day, water arrives at night", 22, YELLOW).next_to(sun, m.RIGHT, buff=0.25)
        self.line("With almost no rain that week, this is most likely [snow and ice melting in the afternoon sun,] upstream, and reaching the gauge hours later.",
                  m.AnimationGroup(m.FadeOut(head), m.FadeIn(sun, scale=0.5), m.FadeIn(melt)))
        self.clear_all(0.6)

        sw = bar_chart(SWING, ["May", "Jun", "Jul", "Aug", "Sep", "Oct"], -4.2, -1.3, 8.4, 3.6, C_RIVER, size=22, gap=0.35)
        vals = m.VGroup(*[label(f"{v:.2f} m", 22, INK).next_to(b, m.UP, buff=0.1) for v, b in zip(SWING, sw[0])])
        st = label("average daily swing of the river, month by month", 26, INK).move_to([0, 3.1, 0])
        self.line("Month by month, the daily swing grows [as the melting and the monsoon rain build up,] [and by October, it's almost gone.]",
                  m.AnimationGroup(m.FadeIn(st), m.Create(sw[2]), m.FadeIn(sw[1]),
                                   m.LaggedStart(*[m.GrowFromEdge(b, m.DOWN) for b in sw[0][:5]], lag_ratio=0.2), m.FadeIn(vals[:5])),
                  m.AnimationGroup(m.GrowFromEdge(sw[0][5], m.DOWN), m.FadeIn(vals[5].set_color(YELLOW))))
        self.clear_all(0.6)
        end = m.VGroup(label("none of this was in the made-up data", 30, C_SYN),
                       label("a real river has rhythms, surprises and gaps", 30, C_RIVER)).arrange(m.DOWN, buff=0.35).move_to([0, 0.6, 0])
        self.line("None of this was in the made-up data. [A real river has rhythms, surprises and gaps.] Those are what our model has to learn.",
                  m.AnimationGroup(m.FadeIn(end[0]), m.FadeIn(end[1], shift=0.1 * m.UP)))
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
