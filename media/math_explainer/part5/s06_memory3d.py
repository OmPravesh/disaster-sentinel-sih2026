"""Part 5 · Scene 6 — the GRU's memory as a path: real 64-D hidden states, projected to 3D (PCA), two storms."""
import json
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from common import *

D = json.loads((pathlib.Path(__file__).resolve().parent / "gru_data.json").read_text())
SC = np.array([1.25, 2.0, 5.0])   # display scale per principal axis (the 3rd axis is stretched, and said so on screen)


def path_pts(key):
    return [np.array(p) * SC for p in D[key]["pca3"]]


class Memory3D(Narrated, m.ThreeDScene):
    def construct(self):
        self.setup_look()
        self.set_camera_orientation(phi=66 * m.DEGREES, theta=-48 * m.DEGREES, zoom=1.0)
        right = np.array([np.cos(42 * m.DEGREES), np.sin(42 * m.DEGREES), 0])
        self.camera.frame_center = 1.9 * right + np.array([0, 0, 0.2])

        axes = m.VGroup(*[m.Line3D(-3.6 * v, 3.6 * v, thickness=0.01, color=FAINT) for v in (m.RIGHT, m.UP, m.OUT)])
        head = m.VGroup(label("64 numbers → 3 directions (PCA)", 26, PINK), label(f"these 3 directions hold {sum(D['pca_var']) * 100:.0f}% of the motion · 3rd axis stretched", 18, DIM)).arrange(m.DOWN, buff=0.1).move_to([2.9, 3.15, 0])
        self.pin(head)
        self.play(m.FadeIn(axes), run_time=0.6)
        self.line(
            "Each hidden state is 64 numbers: a single point in 64-dimensional space. We can't draw that, but we can [squash it down to three dimensions,] "
            "keeping almost all of its shape.",
            m.FadeIn(head),
        )
        P = path_pts("ours")
        dots = m.Group(*[m.Sphere(radius=0.08, resolution=(8, 8), fill_color=m.interpolate_color(m.ManimColor(BLUE), m.ManimColor(YELLOW), i / 9),
                                  color=m.interpolate_color(m.ManimColor(BLUE), m.ManimColor(YELLOW), i / 9), checkerboard_colors=False).move_to(p) for i, p in enumerate(P)])
        trail = m.VMobject(stroke_color=YELLOW, stroke_width=4).set_points_smoothly(P)
        t0 = billboard(self, label("90 min ago", 20, BLUE), P[0] + np.array([0, 0, 0.45]))
        t1 = billboard(self, label("now", 22, YELLOW), P[-1] + np.array([0, 0, 0.45]))
        self.begin_ambient_camera_rotation(rate=0.03)
        self.line(
            "Here is our river's memory, step by step: [a path through the space of everything the GRU has learned to notice.]",
            m.AnimationGroup(m.Create(trail, run_time=3.0), m.LaggedStart(*[m.GrowFromCenter(d) for d in dots], lag_ratio=0.2, run_time=3.0), m.FadeIn(t0), m.Succession(m.Wait(2.6), m.FadeIn(t1))),
        )
        Q = path_pts("cloudburst")
        trail2 = m.VMobject(stroke_color=RED, stroke_width=4).set_points_smoothly(Q)
        dots2 = m.Group(*[m.Sphere(radius=0.07, resolution=(8, 8), fill_color=RED, color=RED, checkerboard_colors=False).move_to(q) for q in Q])
        t2 = billboard(self, label("cloudburst", 22, RED), Q[-1] + np.array([0, 0, -0.5]))
        self.line(
            "And here is a cloudburst version of the same rise, with heavy rain and falling pressure. [The same river levels, but a different path through memory.]",
            m.AnimationGroup(m.Create(trail2, run_time=3.0), m.LaggedStart(*[m.GrowFromCenter(d) for d in dots2], lag_ratio=0.2, run_time=3.0), m.Succession(m.Wait(2.6), m.FadeIn(t2))),
        )
        self.line(
            "Where the path ends, the model's memory sums up the whole last ninety minutes. [The forecast is read from that final point.]",
            m.AnimationGroup(m.Indicate(dots[-1], color=YELLOW, scale_factor=1.5), m.Indicate(dots2[-1], color=RED, scale_factor=1.5)),
        )
        self.wait(0.6)
        self.stop_ambient_camera_rotation()
        self.clear_all(0.8)
        self.wait(0.3)
