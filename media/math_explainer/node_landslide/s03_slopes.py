"""Node SLD2 · Scene 3 — why slopes fail: a block on a ramp, friction, the factor of safety, and what water does to it."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from nodes_common import *

BETA, PHI = 30, 35
FS0 = np.tan(np.radians(PHI)) / np.tan(np.radians(BETA))  # 1.21


class Slopes(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        b = np.radians(BETA)
        A, B = np.array([-6.2, -2.3, 0]), np.array([0.0, -2.3, 0])
        C = A + np.array([0, 6.2 * np.tan(b), 0])
        ramp = m.Polygon(A, B, C, stroke_color=DIM, stroke_width=2.5, fill_color="#3a3020", fill_opacity=0.9)
        arc = m.Arc(radius=1.0, start_angle=np.pi - b, angle=b, arc_center=B, color=YELLOW, stroke_width=3)
        beta_l = m.MathTex(r"\beta", font_size=34, color=YELLOW).move_to(B + 1.35 * np.array([np.cos(np.pi - b / 2), np.sin(np.pi - b / 2), 0]))
        d = np.array([np.cos(b), -np.sin(b), 0])   # downhill along the surface
        n = np.array([np.sin(b), np.cos(b), 0])    # out of the surface
        P = C + 0.45 * (B - C)
        side = 1.1
        blk = m.Square(side, stroke_color=INK, stroke_width=2.5, fill_color="#6b5a3e", fill_opacity=1).rotate(-b).move_to(P + 0.5 * side * n)
        ctr = blk.get_center()
        self.play(m.FadeIn(ramp), m.Create(arc), m.FadeIn(beta_l), run_time=0.8)
        self.line(
            "To see what this node is watching for, picture [a block of soil on a slope,] tilted at an angle beta.",
            m.FadeIn(blk, shift=0.2 * m.DOWN),
        )
        Wlen = 1.9
        W = m.Arrow(ctr, ctr + Wlen * m.DOWN, buff=0, color=INK, stroke_width=5)
        W_l = m.MathTex("W", font_size=34).next_to(W.get_end(), m.RIGHT, buff=0.15)
        Wd = m.Arrow(ctr, ctr + Wlen * np.sin(b) * d, buff=0, color=RED, stroke_width=5, max_tip_length_to_length_ratio=0.35)
        Wn = m.Arrow(ctr, ctr - Wlen * np.cos(b) * n, buff=0, color=BLUE, stroke_width=5)
        Wd_l = m.MathTex(r"W\sin\beta", font_size=30, color=RED).next_to(Wd.get_end(), m.UR, buff=0.08)
        Wn_l = m.MathTex(r"W\cos\beta", font_size=30, color=BLUE).next_to(Wn.get_end(), m.LEFT, buff=0.15)
        self.line(
            "Gravity pulls it [straight down,] with its weight W. Split that pull in two: [one part drags it along the slope,] W sine beta. "
            "[The other presses it into the slope,] W cosine beta.",
            m.AnimationGroup(m.GrowArrow(W), m.FadeIn(W_l)),
            m.AnimationGroup(m.GrowArrow(Wd), m.FadeIn(Wd_l)),
            m.AnimationGroup(m.GrowArrow(Wn), m.FadeIn(Wn_l)),
        )
        foot = P + 0.25 * side * d
        F = m.Arrow(foot, foot - 1.25 * d, buff=0, color=GREEN, stroke_width=5)
        F_l = label("friction", 22, GREEN).next_to(F.get_end(), m.UP, buff=0.15)
        eqs = m.VGroup(
            m.MathTex(r"\text{driving} = W\sin\beta", font_size=36, tex_to_color_map={r"W\sin\beta": RED}),
            m.MathTex(r"\text{resisting} = (W\cos\beta)\,\tan\varphi", font_size=36, tex_to_color_map={r"(W\cos\beta)": BLUE}),
        ).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.3).move_to([3.6, 2.6, 0])
        self.line(
            "Holding it back is [friction] between the grains. The harder the block is pressed in, the more friction it gets: "
            "[the pressing force, times the tangent of phi,] where phi is the soil's friction angle.",
            m.AnimationGroup(m.GrowArrow(F), m.FadeIn(F_l), m.Write(eqs[0])),
            m.Write(eqs[1]),
        )
        fs = m.MathTex(r"FS = \frac{\text{resisting}}{\text{driving}} = \frac{\tan\varphi}{\tan\beta}", font_size=40).move_to([3.6, 0.9, 0])
        ex = m.MathTex(r"\beta = 30^\circ,\ \varphi = 35^\circ:\quad FS = \frac{0.70}{0.58} = 1.21", font_size=34, color=YELLOW).move_to([3.6, -0.5, 0])
        ok = label("FS > 1 · the slope holds", 24, GREEN).move_to([3.6, -1.4, 0])
        self.line(
            "Engineers divide one by the other and call it [the factor of safety.] The weight cancels out! "
            "For a thirty degree slope of soil with a thirty-five degree friction angle, it's [1.21.] [Bigger than one, so the slope holds.]",
            m.Write(fs),
            m.Write(ex),
            m.FadeIn(ok, shift=0.15 * m.UP),
        )
        self.play(m.FadeOut(m.VGroup(eqs, ex, ok)), fs.animate.move_to([3.6, 2.9, 0]), run_time=0.7)

        # water in the pores
        rng = np.random.default_rng(3)
        pores = m.VGroup(*[m.Dot(ctr + rng.uniform(-0.4, 0.4) * d + rng.uniform(-0.4, 0.4) * n, radius=0.05, color=BLUE) for _ in range(26)])
        U = m.Arrow(P - 0.5 * n, P + 0.75 * n, buff=0, color="#4aa3ff", stroke_width=6)
        U_l = m.MathTex("U", font_size=34, color="#4aa3ff").next_to(U.get_start(), m.DOWN + m.RIGHT, buff=0.08)
        fs2 = m.MathTex(r"FS = \frac{(W\cos\beta - U)\,\tan\varphi}{W\sin\beta}", font_size=40).move_to([3.6, 2.9, 0])
        self.line(
            "Now the rain arrives. Water fills the gaps between the grains, and its pressure [pushes the grains apart,] lifting the block with a force U. "
            "That [cancels part of the pressing force,] so friction weakens.",
            m.LaggedStart(*[m.GrowFromCenter(p_) for p_ in pores], lag_ratio=0.04, run_time=1.6),
            m.AnimationGroup(m.GrowArrow(U), m.FadeIn(U_l), m.ReplacementTransform(fs, fs2)),
        )
        ax = m.Axes(x_range=[0, 0.6, 0.1], y_range=[0, 1.4, 0.5], x_length=5.0, y_length=2.8,
                    axis_config={"color": DIM, "stroke_width": 2, "include_tip": False},
                    x_axis_config={"include_numbers": True, "font_size": 24}, y_axis_config={"include_numbers": True, "font_size": 24}).move_to([3.7, 0.0, 0])
        xl = label("water push  r = U / (W cos β)", 18, DIM).next_to(ax.x_axis, m.DOWN, buff=0.4)
        yl = m.MathTex("FS", font_size=28, color=DIM).next_to(ax.y_axis.get_top(), m.LEFT, buff=0.15)
        one = m.DashedLine(ax.c2p(0, 1), ax.c2p(0.6, 1), color=DIM, stroke_width=2)
        rc = 1 - 1 / FS0
        safe = ax.plot(lambda r: FS0 * (1 - r), x_range=[0, rc], color=GREEN, stroke_width=4)
        fail = ax.plot(lambda r: FS0 * (1 - r), x_range=[rc, 0.6], color=RED, stroke_width=4)
        form = m.MathTex(r"FS = 1.21\,(1 - r)", font_size=32, color=YELLOW).move_to([5.0, 1.75, 0])
        cross = m.VGroup(m.Dot(ax.c2p(rc, 1), color=YELLOW, radius=0.08),
                         label("r = 0.17 · slides", 22, RED).move_to(ax.c2p(0.34, 0.55)))
        self.play(m.Create(ax), m.FadeIn(xl), m.FadeIn(yl), m.Create(one), run_time=0.8)
        self.line(
            "Measure the water push as a fraction r of the pressing force. Then the factor of safety is simply [1.21 times one minus r.] "
            "Once water carries [just seventeen percent] of the load, it drops below one, and [the block slides.]",
            m.AnimationGroup(m.Write(form), m.Create(safe)),
            m.Create(fail),
            m.AnimationGroup(m.FadeIn(cross), m.VGroup(blk, pores, U, U_l, W, W_l, Wd, Wd_l, Wn, Wn_l, F, F_l).animate.shift(0.5 * d)),
        )
        note = label("a textbook model · real soil also has roots and cohesion", 17, DIM).move_to([3.2, -2.35, 0])
        self.play(m.FadeIn(note), run_time=0.6)
        self.wait(0.8)
        self.clear_all(0.7)

        cards = m.VGroup()
        for head, body, col in [("soil water", "how much load\nthe water carries", C_ANALOG), ("air pressure", "is a storm\nbringing more rain?", TEAL),
                                ("tilt", "has the ground\nstarted moving?", C_I2C)]:
            r = m.RoundedRectangle(width=3.6, height=2.0, corner_radius=0.15, stroke_color=col, stroke_width=3)
            t = m.VGroup(label(head, 28, col), label(body, 21, INK)).arrange(m.DOWN, buff=0.25).move_to(r)
            cards.add(m.VGroup(r, t))
        cards.arrange(m.RIGHT, buff=0.5).move_to([0, 0.9, 0])
        top = label("the node can't measure FS directly · it watches three clues", 24, DIM).move_to([0, 2.75, 0])
        self.play(m.FadeIn(top), run_time=0.6)
        self.line(
            "The node can't measure the factor of safety directly. Instead it watches [three clues:] "
            "[how wet the soil is,] [whether a storm is coming,] and the most direct one, [whether the ground has actually started to move.]",
            m.Wait(0.1),
            m.FadeIn(cards[0], shift=0.2 * m.UP),
            m.FadeIn(cards[1], shift=0.2 * m.UP),
            m.FadeIn(cards[2], shift=0.2 * m.UP),
        )
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
