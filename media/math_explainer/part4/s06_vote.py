"""Part 4 · Scene 6 — 100 real trees vote on our packet (97 Safe, 3 Warning), and the real feature importances."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from common import *

WARN = {16, 58, 92}   # trees that vote Warning for our packet (models/flood_model.joblib)
IMPORTANCE = [("rainfall total", 45.3), ("water level", 31.9), ("rain intensity", 12.9), ("pressure", 3.4), ("temperature", 3.3), ("humidity", 3.3)]


class Vote(Narrated, m.ThreeDScene):
    def construct(self):
        self.setup_look()
        self.set_camera_orientation(phi=58 * m.DEGREES, theta=-62 * m.DEGREES, zoom=1.0)
        right = np.array([np.cos(28 * m.DEGREES), np.sin(28 * m.DEGREES), 0])
        self.camera.frame_center = 1.95 * right + np.array([0, 0, 0.3])

        trees, crowns = m.Group(), []
        for i in range(100):
            r, c = divmod(i, 10)
            x, yv = -2.7 + 0.6 * c, -2.7 + 0.6 * r
            trunk = m.Cylinder(radius=0.04, height=0.28, direction=m.OUT, fill_color="#6b4f35", color="#6b4f35", checkerboard_colors=False, resolution=(6, 1)).move_to([x, yv, 0.14])
            crown = m.Sphere(radius=0.22, resolution=(8, 8), fill_color="#56605a", color="#56605a", checkerboard_colors=False).move_to([x, yv, 0.46])
            trees.add(m.Group(trunk, crown))
            crowns.append(crown)
        ground = box3d([6.2, 6.2, 0.04], "#141a1f", center=(0, 0, -0.02))
        self.play(m.FadeIn(ground), m.LaggedStart(*[m.FadeIn(t, shift=0.2 * m.OUT) for t in trees], lag_ratio=0.01, run_time=2.0))
        self.begin_ambient_camera_rotation(rate=0.012)

        pkt = m.Sphere(radius=0.16, resolution=(12, 12), fill_color=YELLOW, color=YELLOW, checkerboard_colors=False).move_to([0, 0, 3.6])
        drops = [m.Sphere(radius=0.06, resolution=(6, 6), fill_color=YELLOW, color=YELLOW, checkerboard_colors=False).move_to([0, 0, 3.6]) for _ in range(100)]
        self.line(
            "Now the real thing: one hundred trees. Our packet [drops into every one of them,] all at once.",
            m.Succession(m.FadeIn(pkt, run_time=0.4),
                         m.AnimationGroup(m.FadeOut(pkt, run_time=0.5),
                                          *[m.Succession(m.FadeIn(d, run_time=0.05), d.animate(run_time=1.1, rate_func=m.rush_into).move_to(crowns[i].get_center() + 0.3 * m.OUT), m.FadeOut(d, run_time=0.1))
                                            for i, d in enumerate(drops)])),
        )
        tally = m.VGroup(*[m.VGroup(label(t, 28, c), m.Integer(0, font_size=40, color=c)).arrange(m.RIGHT, buff=0.3) for t, c in [("safe", GREEN), ("warning", ORANGE), ("hazardous", RED)]])
        tally.arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.3).move_to([4.6, 2.0, 0])
        for row in tally:
            row[1].next_to(row[0], m.RIGHT, buff=0.3).align_to([6.0, 0, 0], m.RIGHT)
        self.pin(tally)
        safe_t, warn_t = m.ValueTracker(0), m.ValueTracker(0)
        tally[0][1].add_updater(lambda mob: mob.set_value(int(round(safe_t.get_value()))))
        tally[1][1].add_updater(lambda mob: mob.set_value(int(round(warn_t.get_value()))))
        order = list(range(100))
        safe_anims = [crowns[i].animate.set_fill(GREEN).set_color(GREEN) for i in order if i not in WARN]
        warn_anims = [crowns[i].animate.set_fill(ORANGE).set_color(ORANGE) for i in sorted(WARN)]
        ids = label("trees 16, 58 and 92", 22, ORANGE).next_to(tally, m.DOWN, buff=0.35).align_to(tally, m.LEFT)
        self.pin(ids)
        self.line(
            "Each tree follows its own questions down to a leaf, and casts [one vote.] [Ninety-seven trees say safe.] "
            "[Three say warning:] trees sixteen, fifty-eight and ninety-two.",
            m.FadeIn(tally),
            m.AnimationGroup(m.LaggedStart(*safe_anims, lag_ratio=0.02, run_time=2.5), safe_t.animate(run_time=2.5).set_value(97)),
            m.AnimationGroup(m.LaggedStart(*warn_anims, lag_ratio=0.3, run_time=1.2), warn_t.animate(run_time=1.2).set_value(3), m.FadeIn(ids)),
        )
        prob = m.MathTex(r"P(\text{class}) = \frac{\text{votes}}{100}", font_size=36).move_to([4.4, -0.3, 0])
        probs = m.MathTex(r"0.97\ \text{safe},\ \ 0.03\ \text{warning},\ \ 0\ \text{hazardous}", font_size=30, color=GREEN).move_to([3.6, -1.1, 0])
        self.pin(prob, probs)
        self.line(
            "The forest's answer is the share of the votes: [97 percent safe, 3 percent warning, zero hazardous.] [Verdict: safe.]",
            m.AnimationGroup(m.Write(prob), m.Write(probs)),
            m.Indicate(tally[0], color=GREEN, scale_factor=1.15),
        )
        q = label("1,028 yes / no questions in total", 24, YELLOW).move_to([3.6, -1.9, 0])
        self.pin(q)
        self.line("Altogether, that took [1,028 yes or no questions,] answered in the blink of an eye.", m.FadeIn(q, shift=0.15 * m.UP))
        self.stop_ambient_camera_rotation()
        self.clear_all(0.8)

        # feature importance
        head = label("which inputs matter most?  (mean decrease in impurity)", 26, TEAL)
        self.pin(head)
        head.move_to([0, 3.1, 0])
        bars = m.VGroup()
        for i, (name, v) in enumerate(IMPORTANCE):
            r_ = m.Rectangle(width=v * 0.12, height=0.45, stroke_width=0, fill_color=TEAL if i < 3 else FAINT, fill_opacity=0.9)
            r_.move_to([0, 2.0 - i * 0.66, 0]).align_to([-1.6, 0, 0], m.LEFT)
            bars.add(m.VGroup(r_, label(name, 24, INK).next_to([-1.8, r_.get_y(), 0], m.LEFT, buff=0.0), label(f"{v:.0f}%" if v >= 10 else f"{v:.1f}%", 24, TEAL if i < 3 else DIM).next_to(r_, m.RIGHT, buff=0.15)))
        self.pin(bars)
        self.line(
            "Which inputs matter most? Add up how much each one reduced the impurity, across every split in every tree. "
            "[Total rainfall wins, with 45 percent,] [then water level, 32,] [then rain intensity, 13.] [Pressure, temperature and humidity barely matter.]",
            m.AnimationGroup(m.FadeIn(head), m.GrowFromEdge(bars[0][0], m.LEFT), m.FadeIn(bars[0][1:])),
            m.AnimationGroup(m.GrowFromEdge(bars[1][0], m.LEFT), m.FadeIn(bars[1][1:])),
            m.AnimationGroup(m.GrowFromEdge(bars[2][0], m.LEFT), m.FadeIn(bars[2][1:])),
            m.LaggedStart(*[m.AnimationGroup(m.GrowFromEdge(b[0], m.LEFT), m.FadeIn(b[1:])) for b in bars[3:]], lag_ratio=0.2),
        )
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
