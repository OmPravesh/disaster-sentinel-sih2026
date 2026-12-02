"""Node SLD2 · Scene 5 — tilt in 3D: the chip's axes, gravity split three ways, and tilt = atan2(√(ax²+ay²), |az|)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from nodes_common import *

TH = 14.0 * m.DEGREES
K = np.array([0.590, -0.807, 0.0])  # tilt axis chosen so the example reads ax 0.195 g, ay 0.143 g (raw 800, 585, 3973)
K = K / np.linalg.norm(K)


class Tilt3D(Narrated, m.ThreeDScene):
    def construct(self):
        self.setup_look()
        theta = -55 * m.DEGREES
        self.set_camera_orientation(phi=66 * m.DEGREES, theta=theta, zoom=0.9)
        right = np.array([-np.sin(theta), np.cos(theta), 0.0])
        self.camera.frame_center = 3.4 * right + np.array([0, 0, 1.1])

        chip = mpu_module((0, 0, 0)).scale(4.2)
        L = 2.7
        axes = m.Group(m.Arrow3D([0, 0, 0.1], [L, 0, 0.1], color=RED), m.Arrow3D([0, 0, 0.1], [0, L, 0.1], color=GREEN), m.Arrow3D([0, 0, 0.1], [0, 0, L + 0.1], color=BLUE))
        body = m.Group(chip, axes)
        th = m.ValueTracker(0.0)

        def tip(v, extra=0.35):
            return lambda: m.rotation_matrix(th.get_value(), K) @ (np.array(v, float) * (L + extra) + [0, 0, 0.1])

        tx = billboard(self, m.MathTex("x", font_size=40, color=RED), tip([1, 0, 0]))
        ty = billboard(self, m.MathTex("y", font_size=40, color=GREEN), tip([0, 1, 0]))
        tz = billboard(self, m.MathTex("z", font_size=40, color=BLUE), tip([0, 0, 1]))
        self.line(
            "Here's the chip, with its three directions: [x,] [y,] [and z,] straight out of the board.",
            m.AnimationGroup(m.FadeIn(chip, shift=0.2 * m.OUT), m.GrowFromPoint(axes[0], m.ORIGIN), m.FadeIn(tx)),
            m.AnimationGroup(m.GrowFromPoint(axes[1], m.ORIGIN), m.FadeIn(ty)),
            m.AnimationGroup(m.GrowFromPoint(axes[2], m.ORIGIN), m.FadeIn(tz)),
        )
        up = m.Arrow3D([0, 0, 0.1], [0, 0, 3.6], color=YELLOW)
        upl = billboard(self, label("what it feels: 1 g", 22, YELLOW), (0, 0, 4.0))
        r0 = m.VGroup(label("reading", 22, DIM), m.MathTex(r"a_x = 0.000\,g", font_size=36, color=RED), m.MathTex(r"a_y = 0.000\,g", font_size=36, color=GREEN),
                      m.MathTex(r"a_z = 1.000\,g", font_size=36, color=BLUE)).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.18).move_to([4.4, 2.0, 0])
        r1 = m.VGroup(label("reading", 22, DIM), m.MathTex(r"a_x = 0.195\,g", font_size=36, color=RED), m.MathTex(r"a_y = 0.143\,g", font_size=36, color=GREEN),
                      m.MathTex(r"a_z = 0.970\,g", font_size=36, color=BLUE)).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.18).move_to([4.4, 2.0, 0])
        self.pin(r0)
        self.line(
            "Level, it feels one g along z, and [nothing along x or y.]",
            m.AnimationGroup(m.GrowFromPoint(up, m.ORIGIN), m.FadeIn(upl), m.FadeIn(r0)),
        )
        self.begin_ambient_camera_rotation(rate=0.01)
        self.line(
            "[Now let the slope push it over] by fourteen degrees. Gravity hasn't changed, it still points straight down. "
            "But from the chip's point of view, [gravity has leaked sideways,] into x and y.",
            m.AnimationGroup(th.animate(run_time=2.6, rate_func=m.smooth).set_value(TH),
                             m.Rotate(body, TH, axis=K, about_point=m.ORIGIN, run_time=2.6, rate_func=m.smooth)),
            m.AnimationGroup(*[m.ReplacementTransform(r0[i], r1[i]) for i in range(4)]),
        )
        self.pin(r1)
        arc = m.ParametricFunction(lambda t: m.rotation_matrix(t, K) @ np.array([0, 0, 1.9]), t_range=[0, TH], color=YELLOW, stroke_width=4)
        arc_l = billboard(self, m.MathTex(r"\theta", font_size=40, color=YELLOW), m.rotation_matrix(TH / 2, K) @ np.array([0, 0, 2.3]))
        self.play(m.Create(arc), m.FadeIn(arc_l), run_time=0.8)
        h = m.MathTex(r"h = \sqrt{a_x^2 + a_y^2} = 0.242\,g", font_size=34, color=ORANGE).move_to([4.2, -0.1, 0])
        tf = m.MathTex(r"\theta = \operatorname{atan2}\!\left(h,\ |a_z|\right)", font_size=38, color=YELLOW).move_to([4.2, -1.0, 0])
        tv = m.MathTex(r"= \operatorname{atan2}(0.242,\ 0.970) = 14.0^\circ", font_size=34, color=YELLOW).move_to([4.2, -1.8, 0])
        self.pin(h, tf, tv)
        self.line(
            "Add up the sideways part with Pythagoras: [the square root of a x squared plus a y squared,] 0.242 g. "
            "The tilt is the angle whose tangent is [sideways over vertical:] the arc-tangent of 0.242 over 0.970. [Fourteen degrees.]",
            m.Write(h),
            m.Write(tf),
            m.Write(tv),
        )
        self.stop_ambient_camera_rotation()
        self.clear_all(0.8)

        # why atan2 and not arccos
        self.set_camera_orientation(phi=0, theta=-90 * m.DEGREES, zoom=1.0)
        self.camera.frame_center = np.array([0.0, 0.0, 0.0])
        ax = m.Axes(x_range=[0, 20, 5], y_range=[0, 0.4, 0.1], x_length=7.0, y_length=3.2,
                    axis_config={"color": DIM, "stroke_width": 2, "include_tip": False},
                    x_axis_config={"include_numbers": True, "font_size": 24}, y_axis_config={"include_numbers": True, "font_size": 24}).move_to([-1.8, 0.4, 0])
        xl = label("tilt (degrees)", 20, DIM).next_to(ax.x_axis, m.DOWN, buff=0.4)
        yl = label("change in the reading (g)", 20, DIM).next_to(ax.y_axis.get_top(), m.UP, buff=0.15).shift(0.9 * m.RIGHT)
        side = ax.plot(lambda d: np.sin(np.radians(d)), x_range=[0, 20], color=ORANGE, stroke_width=4)
        vert = ax.plot(lambda d: 1 - np.cos(np.radians(d)), x_range=[0, 20], color=BLUE, stroke_width=4)
        sl = label("sideways part · sin θ", 20, ORANGE).next_to(ax.c2p(20, np.sin(np.radians(20))), m.LEFT, buff=0.2).shift(0.25 * m.UP)
        vl = label("vertical part · 1 − cos θ", 20, BLUE).next_to(ax.c2p(20, 1 - np.cos(np.radians(20))), m.UP, buff=0.15).shift(0.8 * m.LEFT)
        at2 = m.VGroup(label("at 2°:", 22, INK), m.MathTex(r"\sin 2^\circ = 0.035", font_size=32, color=ORANGE),
                       m.MathTex(r"1 - \cos 2^\circ = 0.0006", font_size=32, color=BLUE)).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.2).move_to([4.4, 1.2, 0])
        res = m.VGroup(label("one ADC count = 1/4096 g", 20, DIM), m.MathTex(r"\approx 0.014^\circ \text{ of tilt near level}", font_size=30, color=YELLOW)).arrange(m.DOWN, buff=0.12).move_to([4.4, -0.6, 0])
        self.play(m.Create(ax), m.FadeIn(xl), m.FadeIn(yl), run_time=0.8)
        self.line(
            "Why use the sideways part, rather than just how much z has dropped? Because near level, [the sideways part changes fast,] "
            "while [the vertical part barely moves.] [At two degrees, the sideways part has changed about sixty times more.]",
            m.AnimationGroup(m.Create(side), m.FadeIn(sl)),
            m.AnimationGroup(m.Create(vert), m.FadeIn(vl)),
            m.FadeIn(at2, shift=0.15 * m.LEFT),
        )
        self.line(
            "So even tiny leans show up. With this chip's settings, one step of the reading is [about one seventieth of a degree.] "
            "And the absolute value of a z means it works [even if the box is mounted upside down.]",
            m.FadeIn(res, shift=0.15 * m.UP),
            m.FadeIn(m.MathTex(r"|a_z|\ \text{ignores the sign}", font_size=32, color=YELLOW).move_to([4.4, -1.8, 0])),
        )
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
