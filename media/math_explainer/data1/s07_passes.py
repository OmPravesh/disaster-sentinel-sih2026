"""Real data · Part 1 · Scene 7 — the sun-synchronous orbit: side-by-side swaths, 1:30 crossings, and the two spikes in our real detection hours."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from data_common import *

H = R["fire"]["hour_ist"]
DAY, NIGHT = sum(H[10:18]), sum(H[:6]) + sum(H[20:])
assert DAY == 80807 and NIGHT == 93147 and DAY + NIGHT == R["fire"]["total"]
assert max(range(24), key=lambda h: H[h]) == 13 and H[1] > H[2] > H[0]
LAP_DEG = 101.23 / 1436.07 * 360  # how far the Earth turns in one lap (a sidereal day is 1436 minutes)
SWATH_DEG = 3040 / 111.2          # the 3,040 km view, in degrees of arc
assert round(LAP_DEG, 1) == 25.4 and round(SWATH_DEG, 1) == 27.3

MAP_W, MAP_C = 9.6, np.array([0.0, 0.7, 0])


def mxy(lat, lon):
    return MAP_C + [lon / 360 * MAP_W, lat / 360 * MAP_W, 0]


def swath(lon_c, col=YELLOW):
    lats = np.linspace(-68, 68, 40)
    half = SWATH_DEG / 2 / np.cos(np.radians(lats))
    pts = [mxy(a, lon_c - h) for a, h in zip(lats, half)] + [mxy(a, lon_c + h) for a, h in zip(lats[::-1], half[::-1])]
    band = m.Polygon(*pts, stroke_color=col, stroke_width=1.5, fill_color=col, fill_opacity=0.22)
    track = m.Arrow(mxy(-55, lon_c), mxy(55, lon_c), buff=0, color=col, stroke_width=3, max_tip_length_to_length_ratio=0.05)
    return m.VGroup(band, track)


class Passes(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        tex = land_texture(1024, 512)
        world = m.ImageMobject(tex)
        world.width = MAP_W
        world.move_to(MAP_C)
        frame = m.SurroundingRectangle(world, buff=0, color=FAINT, stroke_width=2)
        s0 = swath(79.0)
        self.play(m.FadeIn(world), m.FadeIn(frame), run_time=1.0)
        self.line("There's one more clever trick, in the orbit itself. Suomi N P P flies [almost over the poles,] while the Earth turns underneath it.",
                  m.Create(s0[1]))
        wid = label("≈ 3,000 km wide", 22, YELLOW).next_to(s0[0], m.UP, buff=0.12)
        nxt = [swath(79.0 - LAP_DEG * i) for i in (1, 2, 3)]
        lap = label("each lap: the Earth turns 25°, so the next pass lands further west", 22, INK).move_to([0, -2.05, 0])
        self.line("Its view is about [three thousand kilometres wide.] And each lap, the Earth turns about twenty-five degrees, "
                  "so [the next pass lands further west,] right beside the last one.",
                  m.AnimationGroup(m.FadeIn(s0[0]), m.FadeIn(wid)),
                  m.AnimationGroup(m.FadeIn(lap), m.LaggedStart(*[m.FadeIn(s, shift=0.2 * m.LEFT) for s in nxt], lag_ratio=0.5)))
        cover = m.Rectangle(width=MAP_W, height=MAP_W / 2 * 136 / 180, stroke_width=0, fill_color=YELLOW, fill_opacity=0.16).move_to(MAP_C)
        full = label("14 laps a day: the whole planet in daylight, and again at night", 22, YELLOW).move_to([0, -2.05, 0])
        self.line("Fourteen laps later, [it has seen the whole planet in daylight,] and the whole planet again, at night.",
                  m.AnimationGroup(m.FadeOut(lap), m.FadeOut(wid), m.FadeIn(cover), m.FadeIn(full)))
        self.clear_all(0.7)

        # sun-synchronous: the orbit's plane keeps the same angle to the Sun all year
        sun = m.VGroup(m.Circle(radius=0.45, stroke_width=0, fill_color=YELLOW, fill_opacity=1),
                       m.Circle(radius=0.62, stroke_color=YELLOW, stroke_width=2, stroke_opacity=0.4)).move_to([-2.2, 0.2, 0])
        path = m.Circle(radius=2.35, stroke_color=FAINT, stroke_width=2).move_to(sun)
        th = m.ValueTracker(-0.5)
        sc = sun.get_center()

        def earth_at():
            a = th.get_value()
            return sc + 2.35 * np.array([np.cos(a), np.sin(a), 0])

        earth = m.always_redraw(lambda: m.Circle(radius=0.22, stroke_color=BLUE, stroke_width=2, fill_color="#173452", fill_opacity=1).move_to(earth_at()))
        to_sun = m.always_redraw(lambda: m.DashedLine(earth_at(), sc + 0.7 * (earth_at() - sc) / 2.35, color=YELLOW, stroke_width=1.5, stroke_opacity=0.6))

        def plane():
            a = th.get_value() + np.radians(68)  # the same angle to the Sun line, wherever the Earth is
            d = np.array([np.cos(a), np.sin(a), 0])
            return m.Line(earth_at() - 0.75 * d, earth_at() + 0.75 * d, color=C_FIRE, stroke_width=4)

        orbit_plane = m.always_redraw(plane)
        notes = m.VGroup(label("the orbit's plane (red) turns", 24, INK), label("about 1° a day = 360° a year,", 24, C_FIRE),
                         label("keeping the same angle to the Sun", 24, INK)).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.15).move_to([3.75, 1.4, 0])
        self.play(m.FadeIn(sun), m.Create(path), run_time=0.8)
        self.add(to_sun, earth, orbit_plane)
        self.line("And here's the clever part. The orbit is tilted just enough that it [slowly turns, about one degree a day,] "
                  "keeping pace with the Earth's yearly trip around the Sun.",
                  m.AnimationGroup(m.FadeIn(notes), th.animate(run_time=6.0, rate_func=m.linear).set_value(-0.5 + 2 * np.pi)))
        cross = m.VGroup(m.VGroup(label("going north:", 26, INK), label("1:30 in the afternoon", 26, YELLOW)).arrange(m.RIGHT, buff=0.2),
                         m.VGroup(label("going south:", 26, INK), label("1:30 at night", 26, BLUE)).arrange(m.RIGHT, buff=0.2)) \
            .arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.2).move_to([3.6, -0.65, 0])
        ss = label("a sun-synchronous orbit", 28, C_FIRE).move_to([3.6, -1.75, 0])
        self.line("So it always crosses the equator at the same local time: [1:30 in the afternoon going north,] and [1:30 at night going south.] "
                  "[That's called a sun-synchronous orbit.]",
                  m.FadeIn(cross[0], shift=0.1 * m.UP), m.FadeIn(cross[1], shift=0.1 * m.UP), m.FadeIn(ss, shift=0.1 * m.UP))
        self.clear_all(0.7)

        # the real detection hours
        chart = bar_chart(H, [f"{h}" for h in range(24)], -5.9, -1.45, 11.8, 3.9, C_FIRE, every=2, size=18)
        hdr = label("all 173,954 detections, by hour of the day (Indian time)", 24, INK).move_to([0, 3.05, 0])
        self.line("Our real data shows this perfectly. Here are all a hundred and seventy-four thousand detections, "
                  "[sorted by the hour they were seen,] in Indian time.",
                  m.AnimationGroup(m.FadeIn(hdr), m.Create(chart[2]), m.FadeIn(chart[1]),
                                   m.LaggedStart(*[m.GrowFromEdge(b, m.DOWN) for b in chart[0]], lag_ratio=0.04)))
        night_box = m.SurroundingRectangle(m.VGroup(*chart[0][0:4]), color=BLUE, buff=0.08, stroke_width=3)
        day_box = m.SurroundingRectangle(m.VGroup(*chart[0][12:15]), color=YELLOW, buff=0.08, stroke_width=3)
        nl = label("night pass", 22, BLUE).next_to(night_box, m.UP, buff=0.12)
        dl = label("day pass", 22, YELLOW).next_to(day_box, m.UP, buff=0.12)
        self.line("[Two spikes, and nothing in between:] [around two at night,] and [around one-thirty in the afternoon.]",
                  m.Indicate(chart[0], color=YELLOW, scale_factor=1.02),
                  m.AnimationGroup(m.Create(night_box), m.FadeIn(nl)), m.AnimationGroup(m.Create(day_box), m.FadeIn(dl)))
        gap = m.Rectangle(width=chart[0][23].get_right()[0] - chart[0][15].get_left()[0] + 0.1, height=1.2, stroke_color=RED, stroke_width=2.5) \
            .move_to([(chart[0][15].get_left()[0] + chart[0][23].get_right()[0]) / 2, -0.75, 0])
        gl = label("a fire here may never be seen", 22, RED).next_to(gap, m.UP, buff=0.12)
        self.line("That's a real limit: a fire that starts at four in the afternoon and dies down before midnight [may never be seen at all.] "
                  "Satellites take snapshots, not videos.",
                  m.AnimationGroup(m.Create(gap), m.FadeIn(gl)))
        tally = m.VGroup(label(f"night: {NIGHT:,}", 28, BLUE), label(f"day: {DAY:,}", 28, YELLOW)).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.2).move_to([4.3, 1.75, 0])
        self.line("And notice: [more detections at night than by day.] At night, no sunlight bounces off the ground at four micrometres, "
                  "so small fires stand out.",
                  m.FadeIn(tally, shift=0.1 * m.UP))
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
