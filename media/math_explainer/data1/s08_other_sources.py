"""Real data · Part 1 · Scene 8 — the other three sources, honestly: ERA5 reanalysis (via Open-Meteo), CWC river gauges, NASA's news-based landslide catalog."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from data_common import *

L = R["landslide"]
assert L["uk_events"] == 131 and len(R["map"]["landslides"]) == 131 and len(R["map"]["stations"]) == 7
assert min(L["uk_per_year"]) == "2007" and max(L["uk_per_year"]) == "2016"


def card(title, sub, col, icon):
    r = m.RoundedRectangle(width=5.6, height=1.45, corner_radius=0.14, stroke_color=col, stroke_width=2.5, fill_color=CHIP, fill_opacity=1)
    t = m.VGroup(label(title, 26, col), label(sub, 20, DIM)).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.1)
    icon.scale_to_fit_height(0.75)
    if icon.width > 0.95:
        icon.scale_to_fit_width(0.95)
    icon.move_to(r.get_left() + [0.7, 0, 0])
    t.next_to(icon, m.RIGHT, buff=0.35)
    return m.VGroup(r, icon, t)


def cloud(col=TEAL):
    return m.VGroup(*[m.Circle(radius=r, stroke_width=0, fill_color=col, fill_opacity=0.9).move_to([x, y, 0])
                      for r, x, y in ((0.3, -0.3, 0), (0.42, 0.1, 0.15), (0.3, 0.5, 0), (0.28, 0.1, -0.12))])


def gauge_icon(col=BLUE):
    post = m.Rectangle(width=0.12, height=1.0, stroke_width=0, fill_color=INK, fill_opacity=1)
    water = m.VGroup(*[m.FunctionGraph(lambda x, k=k: -0.25 - 0.18 * k + 0.05 * np.sin(6 * x), x_range=[-0.6, 0.6], color=col, stroke_width=3) for k in range(2)])
    return m.VGroup(post, water)


def news_icon(col=ORANGE):
    page = m.Rectangle(width=0.8, height=1.0, stroke_color=col, stroke_width=2.5, fill_color=CHIP, fill_opacity=1)
    lines = m.VGroup(*[m.Line([-0.28, 0.3 - 0.15 * i, 0], [0.28 if i else 0.1, 0.3 - 0.15 * i, 0], color=col if i == 0 else DIM, stroke_width=3 if i == 0 else 1.8)
                       for i in range(5)])
    return m.VGroup(page, lines)


class OtherSources(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        cards = m.VGroup(card("Fires", "satellite: VIIRS on Suomi NPP", C_FIRE, satellite_icon()),
                         card("Weather", "a weather model: ERA5", C_WEATHER, cloud()),
                         card("River levels", "gauges beside the river: CWC", C_RIVER, gauge_icon()),
                         card("Landslides", "news reports: NASA's catalog", C_SLIDE, news_icon()))
        for c, p in zip(cards, ([-3.05, 1.35, 0], [3.05, 1.35, 0], [-3.05, -0.45, 0], [3.05, -0.45, 0])):
            c.move_to(p)
        self.line("Fire is the only data in this project that comes [straight from a satellite.] "
                  "[Our other three sources are different,] and it's worth being honest about how.",
                  m.FadeIn(cards[0], shift=0.1 * m.UP), m.LaggedStart(*[m.FadeIn(c, shift=0.1 * m.UP) for c in cards[1:]], lag_ratio=0.3))
        self.clear_all(0.7)

        # ERA5: a weather model replayed over the past
        era = label("ERA5", 40, C_WEATHER).move_to([-3.3, 2.75, 0])
        who = label("by the European weather centre, ECMWF", 22, DIM).next_to(era, m.DOWN, buff=0.15)
        kinds = m.VGroup(*[label(t, 24, INK) for t in ("rain", "temperature", "humidity", "wind", "soil moisture")]).arrange(m.RIGHT, buff=0.45).move_to([0, 1.35, 0])
        self.line("Weather, meaning [rain, temperature, humidity, wind and soil moisture,] comes from [E R A five,] made by the European weather centre, E C M W F.",
                  m.LaggedStart(*[m.FadeIn(k, shift=0.1 * m.UP) for k in kinds], lag_ratio=0.15), m.AnimationGroup(m.FadeIn(era), m.FadeIn(who)))
        self.play(m.FadeOut(kinds), run_time=0.4)
        model = m.VGroup(m.RoundedRectangle(width=3.0, height=1.2, corner_radius=0.15, stroke_color=C_WEATHER, stroke_width=2.5, fill_color=CHIP, fill_opacity=1),
                         m.VGroup(label("weather model", 24, C_WEATHER), label("replayed over the past", 20, DIM)).arrange(m.DOWN, buff=0.08)).move_to([2.6, 0.3, 0])
        model[1].move_to(model[0])
        obs = m.VGroup(*[label(t, 22, INK) for t in ("satellites", "weather balloons", "ground stations", "aircraft")]).arrange(m.DOWN, aligned_edge=m.RIGHT, buff=0.22).move_to([-2.4, 0.3, 0])
        arrows = m.VGroup(*[m.Arrow(o.get_right(), model[0].get_left(), buff=0.15, stroke_width=2, color=DIM, max_tip_length_to_length_ratio=0.08) for o in obs])
        self.line("It's called a reanalysis: a modern weather model [replayed over the past,] constantly nudged towards "
                  "[millions of real observations:] satellites, weather balloons, ground stations and aircraft.",
                  m.FadeIn(model, shift=0.1 * m.LEFT), m.AnimationGroup(m.LaggedStart(*[m.FadeIn(o) for o in obs], lag_ratio=0.15),
                                                                         m.LaggedStart(*[m.GrowArrow(a) for a in arrows], lag_ratio=0.15)))
        self.play(*[m.FadeOut(x) for x in (model, obs, arrows)], run_time=0.5)

        # the grids, drawn over the real outline
        sc, cen = 1.45, np.array([-2.5, -0.45, 0])
        outline = uk_outline(sc, cen, color=YELLOW, width=2.5)
        lon_lo, lon_hi, lat_lo, lat_hi = 77.5, 81.1, 28.7, 31.5

        def grid(step, col, sw):
            g = m.VGroup()
            for lo in np.arange(lon_lo, lon_hi + 1e-6, step):
                g.add(m.Line(uk_xy(lat_lo, lo, sc, cen), uk_xy(lat_hi, lo, sc, cen), color=col, stroke_width=sw))
            for la in np.arange(lat_lo, lat_hi + 1e-6, step):
                g.add(m.Line(uk_xy(la, lon_lo, sc, cen), uk_xy(la, lon_hi, sc, cen), color=col, stroke_width=sw))
            return g

        g25 = grid(0.25, C_WEATHER, 1.6)
        g10 = grid(0.1, BLUE, 0.8)
        t25 = m.VGroup(label("ERA5", 26, C_WEATHER), label("every hour since 1940", 22, INK), label("squares ≈ 30 km across", 22, INK)) \
            .arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.1).move_to([3.4, 1.0, 0])
        self.line("The result is a complete, gap-free record: [every hour, since 1940,] on a grid of squares about [thirty kilometres] across.",
                  m.AnimationGroup(m.Create(outline), m.FadeIn(t25)), m.Create(g25, run_time=1.5))
        t10 = m.VGroup(label("ERA5-Land", 26, BLUE), label("squares ≈ 9 km across", 22, INK), label("both served free by Open-Meteo", 22, DIM)) \
            .arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.1).move_to([3.4, -0.75, 0])
        self.line("We get it free, through a service called Open-Meteo, which also blends in a sharper land version, "
                  "[E R A five Land,] with squares about [nine kilometres] across.",
                  m.FadeIn(t10), m.Create(g10, run_time=1.5))
        honest = m.VGroup(label("a model's best estimate:", 22, ORANGE), label("a storm smaller than a square", 22, ORANGE),
                          label("can be smoothed away", 22, ORANGE)).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.08).move_to([3.4, -2.05, 0])
        self.line("An honest caveat: [it's a model's best estimate,] not a rain gauge on every hill. A storm smaller than a grid square can be smoothed away.",
                  m.FadeIn(honest, shift=0.1 * m.UP))
        self.clear_all(0.7)

        # river gauges
        bank_l = m.Polygon([-6.0, -2.1, 0], [-6.0, 0.6, 0], [-3.4, 0.6, 0], [-1.6, -2.1, 0], stroke_width=0, fill_color="#4a3f35", fill_opacity=1)
        bank_r = m.Polygon([1.6, -2.1, 0], [3.4, 0.6, 0], [6.0, 0.6, 0], [6.0, -2.1, 0], stroke_width=0, fill_color="#4a3f35", fill_opacity=1)
        lvl = m.ValueTracker(-1.2)

        def water():
            y = lvl.get_value()
            xl = -1.6 - (y + 2.1) * 1.8 / 2.7
            return m.Polygon([xl, y, 0], [-xl, y, 0], [1.6, -2.1, 0], [-1.6, -2.1, 0], stroke_color=C_RIVER, stroke_width=2.5, fill_color="#1d4f7a", fill_opacity=0.9)

        river = m.always_redraw(water)
        post = m.Rectangle(width=0.14, height=2.9, stroke_width=0, fill_color=INK, fill_opacity=1).move_to([3.7, 2.0, 0])
        boxs = m.Rectangle(width=0.7, height=0.5, stroke_color=INK, stroke_width=2, fill_color=CHIP, fill_opacity=1).move_to([3.7, 3.0, 0])
        beam = m.always_redraw(lambda: m.DashedLine([3.25, 2.95, 0], [0.6, lvl.get_value() + 0.02, 0], color=YELLOW, stroke_width=2))
        read = label("water level, in metres above sea level", 22, C_RIVER).move_to([-3.0, 1.75, 0])
        cwc = m.VGroup(label("Central Water Commission (CWC)", 26, C_RIVER), label("a reading every 15 minutes", 22, INK)) \
            .arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.1).move_to([-2.9, 3.05, 0])
        self.add(bank_l, bank_r, river)
        self.play(m.FadeIn(bank_l), m.FadeIn(bank_r), m.FadeIn(river), run_time=0.7)
        self.line("River levels come from India's [Central Water Commission.] Beside the river, a sensor measures [the height of the water surface,] "
                  "[every fifteen minutes.]",
                  m.AnimationGroup(m.FadeIn(cwc[0]), m.FadeIn(post), m.FadeIn(boxs)), m.AnimationGroup(m.Create(beam), m.FadeIn(read)),
                  m.AnimationGroup(m.FadeIn(cwc[1]), lvl.animate(run_time=3.0).set_value(-0.6)))
        up = satellite_icon(0.8).move_to([5.3, 3.1, 0])
        link = m.DashedLine(boxs.get_right(), up.get_left(), color=YELLOW, stroke_width=2)
        self.line("Many such stations [send their readings by satellite,] or by mobile network. So even here, satellites carry the data, though they don't measure it.",
                  m.AnimationGroup(m.FadeIn(up), m.Create(link), m.ShowPassingFlash(link.copy().set_stroke(width=6), time_width=0.5)))
        seven = label("we use 7 gauges in Uttarakhand, 2023 – 2026", 24, YELLOW).move_to([0, -2.45, 0])
        self.line("For this project, we downloaded [seven gauges in Uttarakhand,] from 2023 to 2026.", m.FadeIn(seven, shift=0.1 * m.UP))
        self.clear_all(0.7)

        # NASA's Global Landslide Catalog
        glc = m.VGroup(label("NASA Global Landslide Catalog", 30, C_SLIDE), label("no satellite: built from reports", 22, DIM)) \
            .arrange(m.DOWN, buff=0.12).move_to([0, 3.0, 0])
        self.line("And landslides come from [NASA's Global Landslide Catalog.] No satellite here at all.", m.FadeIn(glc))
        papers = m.VGroup(*[news_icon().scale(1.1).move_to([-5.0 + 0.25 * i, 0.9 - 0.2 * i, 0]) for i in range(3)])
        sc2, cen2 = 1.3, np.array([2.4, -0.15, 0])
        out2 = uk_outline(sc2, cen2, color=INK, width=2)
        dots = m.VGroup(*[m.Dot(uk_xy(a, b, sc2, cen2), radius=0.055, color=C_SLIDE) for a, b, _ in R["map"]["landslides"]])
        a3 = m.Arrow([-3.9, 0.5, 0], [-0.4, 0.2, 0], buff=0.1, color=DIM, stroke_width=3)
        src = m.VGroup(label("newspapers, websites,", 22, INK), label("disaster databases", 22, INK)).arrange(m.DOWN, buff=0.1).move_to([-4.5, -1.1, 0])
        self.line("Since 2007, researchers at NASA have collected landslide reports [from newspapers, websites and disaster databases,] "
                  "[and placed each one on a map.]",
                  m.AnimationGroup(m.LaggedStart(*[m.FadeIn(p, shift=0.1 * m.DOWN) for p in papers], lag_ratio=0.25), m.FadeIn(src)),
                  m.AnimationGroup(m.GrowArrow(a3), m.Create(out2), m.LaggedStart(*[m.FadeIn(d, scale=2) for d in dots], lag_ratio=0.01)))
        cnt = label("131 landslides in Uttarakhand, 2007 – 2016", 24, C_SLIDE).move_to([2.4, -2.3, 0])
        self.line("So it only knows about landslides [someone wrote about,] and only ones [triggered by rain.] In Uttarakhand, that's "
                  "[a hundred and thirty-one landslides.] We'll see in part four what that does to our model.",
                  m.Indicate(papers, color=C_SLIDE, scale_factor=1.08), m.Wait(0.1), m.FadeIn(cnt, shift=0.1 * m.UP))
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
