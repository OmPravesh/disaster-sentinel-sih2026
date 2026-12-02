"""Part 2 · Scene 6 — three layer scores as a point in a cube; the weighted vote as a plane."""
import itertools
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from common import *

W = np.array([0.5, 0.3, 0.2])
SIZE = 3.4
OFF = -SIZE / 2 * np.ones(3)


def P(p):
    return OFF + SIZE * np.asarray(p, float)


def plane_poly(c, w=W):
    """Polygon where w·p = c cuts the unit cube, as scene points (or None)."""
    pts = []
    verts = list(itertools.product([0, 1], repeat=3))
    for a, b in itertools.combinations(verts, 2):
        a, b = np.array(a, float), np.array(b, float)
        if np.abs(a - b).sum() != 1:
            continue
        fa, fb = w @ a - c, w @ b - c
        if fa == fb:
            continue
        t = fa / (fa - fb)
        if 0 <= t <= 1:
            pts.append(a + t * (b - a))
    if len(pts) < 3:
        return None
    pts = np.unique(np.round(pts, 6), axis=0)
    cen = pts.mean(0)
    n = w / np.linalg.norm(w)
    u = np.cross(n, [0, 0, 1.0])
    u /= np.linalg.norm(u)
    v = np.cross(n, u)
    ang = np.arctan2((pts - cen) @ v, (pts - cen) @ u)
    return [P(p) for p in pts[np.argsort(ang)]]


class ThreeLayers(Narrated, m.ThreeDScene):
    def construct(self):
        self.setup_look()
        self.set_camera_orientation(phi=66 * m.DEGREES, theta=-50 * m.DEGREES, zoom=0.85)
        right = np.array([np.cos(48 * m.DEGREES), np.sin(48 * m.DEGREES), 0])
        self.camera.frame_center = 2.9 * right + np.array([0, 0, -0.45])

        # cube frame and axes
        edges = m.VGroup()
        for a, b in itertools.combinations(list(itertools.product([0, 1], repeat=3)), 2):
            if sum(abs(i - j) for i, j in zip(a, b)) == 1:
                on_axis = sum(a) == 0 or sum(b) == 0
                edges.add(m.Line(P(a), P(b), color=DIM if on_axis else FAINT, stroke_width=3 if on_axis else 1.5))
        ax_lbl = [billboard(self, label(t, 24, c), P(p)) for t, c, p in
                  [("L₁ water", BLUE, (1.3, -0.12, -0.12)), ("L₂ rain", C_ANALOG, (0, 1.2, 0)), ("L₃ weather", TEAL, (0, 0, 1.15))]]
        ones = [billboard(self, m.MathTex("1", font_size=28, color=DIM), P(p)) for p in [(1, -0.08, -0.06), (-0.08, 1, -0.06), (-0.08, -0.06, 1)]]
        zero = billboard(self, m.MathTex("0", font_size=28, color=DIM), P((-0.06, -0.06, -0.06)))

        pt = m.Sphere(center=P((0.94, 0.99, 0.88)), radius=0.11, resolution=(14, 14), fill_color=YELLOW, color=YELLOW, checkerboard_colors=False)
        drops = m.VGroup(m.DashedLine(P((0.94, 0.99, 0.88)), P((0.94, 0.99, 0)), color=YELLOW, stroke_width=2),
                         m.DashedLine(P((0.94, 0.99, 0)), P((0.94, 0, 0)), color=BLUE, stroke_width=2),
                         m.DashedLine(P((0.94, 0.99, 0)), P((0, 0.99, 0)), color=C_ANALOG, stroke_width=2))
        scores = m.VGroup(m.MathTex(r"L_1 = 0.94", font_size=34, color=BLUE), m.MathTex(r"L_2 = 0.99", font_size=34, color=C_ANALOG),
                          m.MathTex(r"L_3 = 0.88", font_size=34, color=TEAL)).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.22).move_to([4.6, 2.2, 0])
        self.pin(scores)
        self.play(m.Create(edges), *[m.FadeIn(x) for x in ax_lbl + ones + [zero]], run_time=1.4)
        self.begin_ambient_camera_rotation(rate=0.005)
        self.line(
            "Now we have three layer scores: [water, 0.94,] [rain, 0.99,] [and weather, 0.88.] Think of them as [a point in a cube,] one axis per layer.",
            m.FadeIn(scores[0], shift=0.2 * m.LEFT),
            m.FadeIn(scores[1], shift=0.2 * m.LEFT),
            m.FadeIn(scores[2], shift=0.2 * m.LEFT),
            m.AnimationGroup(m.GrowFromCenter(pt), m.Create(drops)),
        )

        vote = m.MathTex(r"S = 0.5\,L_1 + 0.3\,L_2 + 0.2\,L_3", font_size=38).move_to([3.7, 0.55, 0])
        why = label("water = most direct evidence", 20, DIM).next_to(vote, m.DOWN, buff=0.2)
        self.pin(vote, why)
        self.line(
            "The node combines them with [a weighted vote:] half for the water, which is [the most direct evidence,] "
            "thirty percent for the rain, and twenty percent for the weather.",
            m.Write(vote),
            m.FadeIn(why),
        )

        # level sets: planes of equal score
        c_t = m.ValueTracker(0.15)

        def plane():
            poly = plane_poly(c_t.get_value())
            if poly is None:
                return m.VGroup()
            col = RED if c_t.get_value() >= 0.7 else ORANGE
            return m.Polygon(*poly, stroke_color=col, stroke_width=2.5, fill_color=col, fill_opacity=0.28)

        pl = m.always_redraw(plane)
        sread = m.always_redraw(lambda: m.MathTex(f"S = {c_t.get_value():.2f}", font_size=36, color=RED if c_t.get_value() >= 0.7 else ORANGE).move_to([3.7, -0.75, 0]))
        self.pin(sread)
        self.add(pl, sread)
        self.line(
            "Every point with the same score lies on [a flat plane,] tilted through the cube. [The alarm line, S equals 0.7,] is one such plane.",
            c_t.animate(run_time=3.0, rate_func=m.smooth).set_value(0.9),
            c_t.animate(run_time=1.6, rate_func=m.smooth).set_value(0.7),
        )
        calc = m.MathTex(r"0.5(0.94) + 0.3(0.99) + 0.2(0.88) = 0.94", font_size=32, color=YELLOW).move_to([3.4, -1.55, 0])
        self.pin(calc)
        self.line(
            "Our point: [0.5 times 0.94, plus 0.3 times 0.99, plus 0.2 times 0.88, which is 0.94.] [Well past the plane.]",
            m.Write(calc),
            m.Indicate(pt, color=RED, scale_factor=1.6),
        )

        # a false alarm
        q = m.Sphere(center=P((0.05, 0.99, 0.12)), radius=0.11, resolution=(14, 14), fill_color=C_ANALOG, color=C_ANALOG, checkerboard_colors=False)
        qtag = billboard(self, label("splashed rain sensor", 20, C_ANALOG), P((0.05, 0.99, 0.35)))
        qcalc = m.MathTex(r"0.5(0.05) + 0.3(0.99) + 0.2(0.12) = 0.35", font_size=32, color=C_ANALOG).move_to([3.4, -2.2, 0])
        self.pin(qcalc)
        self.line(
            "Now imagine [a false alarm:] someone splashes the rain sensor. Rain jumps to 0.99, but the river and the weather are calm. "
            "The score is only [0.35.] Below the plane. No alarm.",
            m.AnimationGroup(m.GrowFromCenter(q), m.FadeIn(qtag)),
            m.Write(qcalc),
        )
        corner = m.Sphere(center=P((1, 0, 0)), radius=0.09, resolution=(12, 12), fill_color=BLUE, color=BLUE, checkerboard_colors=False)
        ctag = billboard(self, m.MathTex(r"S = 0.5", font_size=30, color=BLUE), P((1, 0, 0.18)))
        self.line(
            "That's the point of three layers. [Even a perfect score from one sensor alone, can't reach the line.] The layers have to agree.",
            m.AnimationGroup(m.GrowFromCenter(corner), m.FadeIn(ctag)),
        )
        conf = m.MathTex(r"\#\{L_i > 0.5\} = 3,\ \ S \ge 0.75 \ \Rightarrow\ \text{HIGH confidence}", font_size=30, color=RED).move_to([0.2, 3.3, 0])
        self.pin(conf)
        self.line(
            "The firmware also counts how many layers are above one half. [All three, with a score above 0.75,] is labelled a high-confidence event.",
            m.Write(conf),
        )
        self.wait(0.5)
        self.stop_ambient_camera_rotation()
        self.clear_all(0.9)
        self.wait(0.3)
