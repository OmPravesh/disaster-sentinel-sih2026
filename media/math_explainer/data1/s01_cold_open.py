"""Real data · Part 1 · Scene 1 — cold open: the satellite that went quiet, the fires it saw, and the series roadmap."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from data_common import *

ORBIT_R = 2.0 * (EARTH_KM + 824) / EARTH_KM  # true scale: 824 km above an Earth 2 units in radius
PLANE = np.radians(35.0)  # the orbit's plane passes over both poles at this longitude
F = R["fire"]
assert F["total"] == 173954 and min(F["per_year"]) == "2012" and max(F["per_year"]) == "2025"


def orbit_point(t):
    return ORBIT_R * (np.cos(t) * np.array([np.cos(PLANE), np.sin(PLANE), 0]) + np.sin(t) * np.array([0, 0, 1.0]))


class ColdOpen(Narrated, m.ThreeDScene):
    def construct(self):
        self.setup_look()
        cam = self.camera
        self.set_camera_orientation(phi=74 * DEG, theta=-20 * DEG, zoom=0.92)
        earth = globe(2.0)
        ring = m.ParametricFunction(orbit_point, t_range=[0, 2 * np.pi], color=YELLOW, stroke_width=2, stroke_opacity=0.55)
        sat = satellite_3d(0.9)
        angle = [0.35]

        def fly(mob, dt):
            angle[0] += 0.42 * dt
            mob.move_to(orbit_point(angle[0]))

        sat.move_to(orbit_point(angle[0]))
        sat.add_updater(fly)
        self.add(earth)
        self.begin_ambient_camera_rotation(rate=0.06)
        self.play(m.FadeIn(earth), m.Create(ring), m.FadeIn(sat), run_time=1.8)

        name = label("Suomi NPP", 34, INK)
        quiet = label("last data:  2 November 2026", 24, DIM)
        head = m.VGroup(name, quiet).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.15).to_corner(m.UL, buff=0.6)
        self.pin(head)
        self.line("On the second of November, 2026, a satellite called [Suomi N P P] went quiet.",
                  m.AnimationGroup(m.FadeIn(name, shift=0.15 * m.DOWN), m.FadeIn(quiet)))
        facts = m.VGroup(label("launched 2011", 24, INK), label("824 km up", 24, YELLOW), label("14 laps a day", 24, YELLOW)) \
            .arrange(m.DOWN, aligned_edge=m.RIGHT, buff=0.18).to_corner(m.UR, buff=0.6)
        self.pin(facts)
        self.line("For fifteen years, it had circled the Earth [eight hundred and twenty-four kilometres up,] [fourteen times a day.]",
                  m.AnimationGroup(m.FadeIn(facts[0]), m.FadeIn(facts[1])), m.FadeIn(facts[2]))

        # fly down to Uttarakhand
        self.stop_ambient_camera_rotation()
        outline = globe_outline()
        fires = sphere_quads(R["map"]["fire_points"], 0.03, 2.003, C_FIRE)
        self.play(m.FadeOut(head), m.FadeOut(facts), m.FadeOut(ring), m.FadeOut(sat), run_time=0.8)
        sat.clear_updaters()
        self.move_camera(phi=(90 - LAT0) * DEG, theta=LON0 * DEG, zoom=1.6, run_time=2.4)
        self.line("Twice a day, it passed over [Uttarakhand,] a mountain state in the north of India, "
                  "[looking for one thing in particular: fire.]",
                  m.AnimationGroup(m.Create(outline), cam.zoom_tracker.animate(run_time=3.0).set_value(46)),
                  m.Wait(0.1))
        count = m.ValueTracker(0)
        num = m.DecimalNumber(0, num_decimal_places=0, group_with_commas=True, font_size=56, color=C_FIRE)
        num.add_updater(lambda d: d.set_value(count.get_value()))
        tag = m.VGroup(num, label("fire detections, 2012 – 2025", 26, INK)).arrange(m.DOWN, buff=0.12).to_corner(m.UL, buff=0.55)
        uk = label("Uttarakhand", 28, YELLOW).to_corner(m.DR, buff=0.6).shift(0.55 * m.UP)
        self.pin(tag, uk)
        self.line("Between 2012 and 2025, it flagged [nearly a hundred and seventy-four thousand fire detections] here: "
                  "places where something was burning.",
                  m.AnimationGroup(m.FadeIn(tag), m.FadeIn(uk), m.Create(fires, run_time=4.0),
                                   count.animate(run_time=4.0, rate_func=m.linear).set_value(F["total"])))
        model = m.VGroup(label("every one went into", 26, YELLOW), label("this project's fire model", 26, YELLOW)) \
            .arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.1).to_corner(m.DL, buff=0.6).shift(1.0 * m.UP)
        self.pin(model)
        self.line("Every one of them is in the data that [trained this project's fire model.]", m.FadeIn(model, shift=0.1 * m.UP))

        # back out: the satellite's job is done
        self.play(m.FadeOut(tag), m.FadeOut(model), m.FadeOut(uk), run_time=0.6)
        self.move_camera(zoom=0.92, run_time=1.6)
        self.move_camera(phi=112 * DEG, theta=235 * DEG, run_time=2.2)  # look up at the South Pacific
        ring2 = m.ParametricFunction(orbit_point, t_range=[0, 2 * np.pi], color=YELLOW, stroke_width=2, stroke_opacity=0.55)
        sat.move_to(orbit_point(np.pi))
        # from the equator at 145°W, spiralling south and down to the surface (2.26 → 2.0 units)
        down = m.ParametricFunction(lambda t: orbit_point(np.pi + 0.7 * t) * (1 - 0.115 * t), t_range=[0, 1], color=RED, stroke_width=3)
        self.add(ring2)
        dec = label("December 2026:  lowered, to re-enter over the South Pacific", 24, RED).to_edge(m.UP, buff=0.55)
        self.pin(dec)
        self.line("Its work is done. In December 2026, engineers began [lowering its orbit,] so that it will "
                  "[fall back into the atmosphere over the empty South Pacific.]",
                  m.AnimationGroup(m.FadeIn(sat), m.FadeIn(dec)),
                  m.AnimationGroup(m.Create(down), m.MoveAlongPath(sat, down), ring2.animate.set_stroke(opacity=0.15)))
        self.play(m.FadeOut(sat, scale=0.3), run_time=0.6)

        # the question and the roadmap
        shade = m.FullScreenRectangle(fill_color=BG, fill_opacity=0.84, stroke_width=0)
        self.pin(shade)
        q1 = label("How can a satellite 824 km away", 32, INK)
        q2 = label("spot a fire far smaller than one of its pixels?", 32, INK)
        q = m.VGroup(q1, q2).arrange(m.DOWN, buff=0.2).move_to([0, 0.4, 0])
        self.pin(q)
        self.play(m.FadeOut(dec), m.FadeIn(shade), run_time=0.8)
        self.line("So how can a satellite, eight hundred kilometres away, [spot a fire far smaller than one of its own pixels?]",
                  m.FadeIn(q, shift=0.15 * m.UP))
        self.play(m.FadeOut(q), run_time=0.5)

        parts = [("Part 1", "How satellites see the Earth", YELLOW), ("Part 2", "The real data, and why it beats made-up data", C_RIVER),
                 ("Part 3", "Cleaning and preparing it", C_SLIDE), ("Part 4", "Training, results, the good and the bad", C_FIRE)]
        rows = m.VGroup()
        for n, t, c in parts:
            rows.add(m.VGroup(label(n, 26, c), label(t, 26, INK)).arrange(m.RIGHT, buff=0.45))
        rows.arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.38).move_to([0, 0.35, 0])
        top = label("this series: the real data behind our models", 26, DIM).next_to(rows, m.UP, buff=0.55)
        self.pin(rows, top)
        self.line("This series follows the real data behind our models: [where it comes from,] [what's in it,] "
                  "[how we cleaned it,] and [how well our models learned from it,] the good and the bad.",
                  m.AnimationGroup(m.FadeIn(top), m.FadeIn(rows[0], shift=0.1 * m.RIGHT)),
                  m.FadeIn(rows[1], shift=0.1 * m.RIGHT), m.FadeIn(rows[2], shift=0.1 * m.RIGHT), m.FadeIn(rows[3], shift=0.1 * m.RIGHT))
        hl = m.SurroundingRectangle(rows[0], color=YELLOW, buff=0.15, corner_radius=0.1, stroke_width=3)
        self.pin(hl)
        self.line("And to understand the satellite, we have to start more than three hundred years ago, "
                  "[with a cannon on top of a mountain.]",
                  m.AnimationGroup(m.Create(hl), m.VGroup(*rows[1:]).animate.set_opacity(0.2)))
        card = section_title("REAL DATA · PART 1", "How satellites see the Earth").move_to(m.ORIGIN)
        self.pin(card)
        self.play(m.FadeOut(rows), m.FadeOut(top), m.FadeOut(hl), run_time=0.8)
        self.play(m.FadeIn(card, shift=0.2 * m.UP), run_time=1.2)
        self.wait(1.6)
        self.clear_all(1.0)
        self.wait(0.3)
