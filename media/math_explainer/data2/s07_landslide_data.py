"""Real data · Part 2 · Scene 7 — the landslide data: rain-triggered events, years, months, and how fuzzy a news-based catalog is."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from data_common import *

L = R["landslide"]
YRS = [str(y) for y in range(2007, 2017)]
PER_YEAR = [L["uk_per_year"][y] for y in YRS]
PER_MONTH = L["uk_per_month"]
TRIG = L["uk_trigger"]
ACC = L["uk_accuracy"]
assert L["india_events"] == 934 and L["uk_events"] == 131 == sum(PER_YEAR) == sum(PER_MONTH) == sum(TRIG.values()) == sum(ACC.values())
assert max(PER_YEAR) == L["uk_per_year"]["2013"] == 38 and sum(PER_MONTH[5:9]) == 123
assert ACC["exact"] == 1 and ACC["10km"] + ACC["25km"] == 60
assert TRIG == {"downpour": 77, "rain": 27, "continuous_rain": 24, "monsoon": 3}


def news(col=C_SLIDE):
    page = m.Rectangle(width=0.8, height=1.0, stroke_color=col, stroke_width=2.5, fill_color=CHIP, fill_opacity=1)
    lines = m.VGroup(*[m.Line([-0.28, 0.3 - 0.15 * i, 0], [0.28 if i else 0.1, 0.3 - 0.15 * i, 0], color=col if i == 0 else DIM, stroke_width=3 if i == 0 else 1.8)
                       for i in range(5)])
    return m.VGroup(page, lines)


class LandslideData(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        head = label("NASA Global Landslide Catalog, 2007 – 2016", 26, C_SLIDE).move_to([0, 3.1, 0])
        trig = m.VGroup(*[label(f"{k.replace('_', ' ')}: {v}", 22, INK) for k, v in TRIG.items()]).arrange(m.RIGHT, buff=0.5).move_to([0, 1.9, 0])
        trig_t = label("we kept only landslides triggered by rain", 22, DIM).next_to(trig, m.UP, buff=0.2)
        india = m.VGroup(label("934", 64, C_SLIDE), label("across India", 24, INK)).arrange(m.DOWN, buff=0.1).move_to([-2.6, -0.2, 0])
        uk = m.VGroup(label("131", 64, YELLOW), label("in Uttarakhand", 24, INK)).arrange(m.DOWN, buff=0.1).move_to([2.6, -0.2, 0])
        arr = m.Arrow(india.get_right(), uk.get_left(), buff=0.4, color=DIM, stroke_width=3)
        self.play(m.FadeIn(head), run_time=0.6)
        self.line("Last, the landslides. We kept only those [triggered by rain:] [nine hundred and thirty-four across India,] "
                  "[a hundred and thirty-one in Uttarakhand.]",
                  m.AnimationGroup(m.FadeIn(trig_t), m.LaggedStart(*[m.FadeIn(t, shift=0.1 * m.UP) for t in trig], lag_ratio=0.2)),
                  m.FadeIn(india, shift=0.1 * m.UP), m.AnimationGroup(m.GrowArrow(arr), m.FadeIn(uk, shift=0.1 * m.UP)))
        self.clear_all(0.6)

        yc = bar_chart(PER_YEAR, YRS, -5.0, -1.0, 10.0, 3.4, C_SLIDE, size=20)
        yv = m.VGroup(*[label(str(v), 20, DIM).next_to(b, m.UP, buff=0.08) for v, b in zip(PER_YEAR, yc[0])])
        yh = label("landslides in Uttarakhand, per year", 26, INK).move_to([0, 3.1, 0])
        k13 = label("2013: the year of the Kedarnath disaster", 22, YELLOW).move_to([0, -2.1, 0])
        self.line("[Year by year, they jump around,] with the most in 2013, [the year of the Kedarnath disaster.]",
                  m.AnimationGroup(m.FadeIn(yh), m.Create(yc[2]), m.FadeIn(yc[1]), m.LaggedStart(*[m.GrowFromEdge(b, m.DOWN) for b in yc[0]], lag_ratio=0.08), m.FadeIn(yv)),
                  m.AnimationGroup(yc[0][6].animate.set_fill(YELLOW), m.FadeIn(k13)))
        self.clear_all(0.6)
        mc = bar_chart(PER_MONTH, ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], -5.0, -1.0, 10.0, 3.4, C_SLIDE, size=20)
        mv = m.VGroup(*[label(str(v), 20, DIM).next_to(b, m.UP, buff=0.08) for v, b in zip(PER_MONTH, mc[0]) if v])
        mh = label("the same landslides, by month", 26, INK).move_to([0, 3.1, 0])
        box = m.SurroundingRectangle(m.VGroup(*mc[0][5:9], *mc[1][5:9], *mv[3:7]), color=C_RIVER, buff=0.12)
        bl = label("June – September: 123 of 131", 22, C_RIVER).move_to([0, -2.1, 0])
        self.play(m.FadeIn(mh), m.Create(mc[2]), m.FadeIn(mc[1]), m.LaggedStart(*[m.GrowFromEdge(b, m.DOWN) for b in mc[0]], lag_ratio=0.05), m.FadeIn(mv), run_time=1.2)
        self.line("And by month, it's all about the monsoon: [June to September hold a hundred and twenty-three of them.]",
                  m.AnimationGroup(m.Create(box), m.FadeIn(bl)))
        self.clear_all(0.6)

        # how precisely is each one placed?
        c0 = np.array([-2.2, 0.0, 0])
        rings = [("25km", 25, 35), ("10km", 10, 25), ("5km", 5, 49), ("1km", 1, 21)]
        circles = m.VGroup(*[m.Circle(radius=0.11 * km, stroke_color=C_SLIDE, stroke_width=2.5, fill_color=C_SLIDE, fill_opacity=0.06 + 0.04 * i).move_to(c0)
                             for i, (_, km, _) in enumerate(rings)])
        dot = m.Dot(c0, radius=0.05, color=YELLOW)
        radius = m.Line(c0, c0 + [0.11 * 25 * np.cos(0.6), 0.11 * 25 * np.sin(0.6), 0], color=DIM, stroke_width=2)
        rl = label("25 km", 20, DIM).move_to(c0 + 2.0 * np.array([np.cos(0.6), np.sin(0.6), 0]) + 0.45 * np.array([-np.sin(0.6), np.cos(0.6), 0]))
        lh = label("how precisely is each landslide placed?", 26, INK).move_to([0, 3.15, 0])
        rows = m.VGroup(label("exact spot: 1", 24, YELLOW), label("within 1 km: 21", 24, INK), label("within 5 km: 49", 24, INK),
                        label("within 10 km: 25", 24, C_SLIDE), label("within 25 km: 35", 24, C_SLIDE)).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.22).move_to([3.4, 0.0, 0])
        self.play(m.FadeIn(lh), run_time=0.5)
        self.line("Built from news reports, the list is fuzzy. [Only one landslide has an exact location.] "
                  "[Sixty are placed only to within ten or twenty-five kilometres.]",
                  m.AnimationGroup(m.FadeIn(dot, scale=2), m.FadeIn(rows[0]), m.FadeIn(circles[3]), m.FadeIn(rows[1]), m.FadeIn(circles[2]), m.FadeIn(rows[2])),
                  m.AnimationGroup(m.FadeIn(circles[1]), m.FadeIn(circles[0]), m.FadeIn(rows[3]), m.FadeIn(rows[4]), m.Create(radius), m.FadeIn(rl)))
        self.clear_all(0.6)

        # what never makes the news
        hill = m.Polygon([-6.0, -1.8, 0], [-3.6, 1.4, 0], [-1.2, -1.8, 0], stroke_width=0, fill_color="#4a3f35", fill_opacity=1)
        hill2 = m.Polygon([1.2, -1.8, 0], [3.6, 1.4, 0], [6.0, -1.8, 0], stroke_width=0, fill_color="#4a3f35", fill_opacity=1)
        road = m.Line([1.4, -1.5, 0], [5.8, -1.5, 0], color=GOLD, stroke_width=5)
        houses = m.VGroup(*[m.Square(side_length=0.35, stroke_width=0, fill_color=INK, fill_opacity=0.9).move_to([x, -1.2, 0]) for x in (4.4, 4.9)])
        slide_a = m.Polygon([-4.4, 0.4, 0], [-3.6, 0.6, 0], [-3.0, -1.8, 0], [-4.6, -1.8, 0], stroke_width=0, fill_color=C_SLIDE, fill_opacity=0.85)
        slide_b = m.Polygon([2.6, 0.2, 0], [3.4, 0.5, 0], [3.9, -1.8, 0], [2.4, -1.8, 0], stroke_width=0, fill_color=C_SLIDE, fill_opacity=0.85)
        paper = news().scale(0.9).move_to([3.6, 2.4, 0])
        q = label("?", 56, DIM).move_to([-3.6, 2.4, 0])
        tl = label("a road, a village: in the news", 22, INK).move_to([3.6, -2.3, 0])
        tr = label("an empty hillside: maybe never reported", 22, DIM).move_to([-3.6, -2.3, 0])
        self.play(m.FadeIn(hill), m.FadeIn(hill2), m.FadeIn(road), m.FadeIn(houses), run_time=0.7)
        self.line("And it only knows about landslides [that someone reported.] A slide on an empty hillside, with no road and no village, "
                  "[may never make the news.]",
                  m.AnimationGroup(m.FadeIn(slide_b, shift=0.2 * m.DOWN), m.FadeIn(paper, shift=0.1 * m.DOWN), m.FadeIn(tl)),
                  m.AnimationGroup(m.FadeIn(slide_a, shift=0.2 * m.DOWN), m.FadeIn(q), m.FadeIn(tr)))
        self.clear_all(0.6)
        sm = m.VGroup(label("landslide data: small and fuzzy", 32, C_SLIDE),
                      label("131 events, against 173,954 fire detections", 26, INK)).arrange(m.DOWN, buff=0.3).move_to([0, 0.7, 0])
        self.line("So our landslide data is [small and fuzzy:] [a hundred and thirty-one events,] against nearly a hundred and seventy-four thousand fire detections.",
                  m.FadeIn(sm[0], shift=0.1 * m.UP), m.FadeIn(sm[1], shift=0.1 * m.UP))
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
