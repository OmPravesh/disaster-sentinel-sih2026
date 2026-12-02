"""Part 3 · Scene 3 — inverse-square spreading in 3D, free-space path loss, and the link budget."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from common import *


class PathLoss(Narrated, m.ThreeDScene):
    def construct(self):
        self.setup_look()
        self.set_camera_orientation(phi=68 * m.DEGREES, theta=-60 * m.DEGREES, zoom=0.9)
        right = np.array([np.cos(30 * m.DEGREES), np.sin(30 * m.DEGREES), 0])
        self.camera.frame_center = 3.0 * right

        src = m.Sphere(radius=0.09, resolution=(10, 10), fill_color=C_LORA, color=C_LORA, checkerboard_colors=False)
        r = m.ValueTracker(0.2)

        def shell(rad, op=0.16, col=BLUE):
            return m.Sphere(radius=rad, resolution=(28, 28), fill_color=col, color=col, checkerboard_colors=False, fill_opacity=op, stroke_width=0)

        bubble = m.always_redraw(lambda: shell(r.get_value()))
        self.add(src, bubble)
        self.begin_ambient_camera_rotation(rate=0.02)
        self.line(
            "Imagine the radio's power spreading out [as a growing sphere.] All fifty milliwatts are smeared over the sphere's surface.",
            r.animate(run_time=3.0, rate_func=m.smooth).set_value(1.2),
        )

        # windows of 1 "m²" on the shells at r and 2r
        def window(rad, col):
            s = 0.32
            c = np.array([0, -rad, 0])
            pts = [c + np.array([dx, 0, dz]) for dx, dz in [(-s, -s), (s, -s), (s, s), (-s, s)]]
            return m.Polygon(*pts, fill_color=col, fill_opacity=0.85, stroke_color=col, stroke_width=2)

        area = m.MathTex(r"A = 4\pi r^2", font_size=46).move_to([4.4, 2.6, 0])
        self.pin(area)
        w1 = window(1.2, YELLOW)
        self.line(
            "A sphere's surface is [four pi r squared.] Take [one square of that surface,] like the face of an antenna.",
            m.Write(area),
            m.FadeIn(w1),
        )
        outer = shell(2.4, 0.1, PURPLE)
        w2 = window(2.4, ORANGE)
        quarter = m.MathTex(r"2r \ \Rightarrow\ 4\times \text{area} \ \Rightarrow\ \tfrac14 \text{ power per square}", font_size=34).move_to([3.7, 1.55, 0])
        self.pin(quarter)
        self.line(
            "[Double the distance,] and the same power covers four times the area. [Only a quarter] lands on each square.",
            m.AnimationGroup(m.FadeIn(outer), m.FadeIn(w2)),
            m.Write(quarter),
        )
        six = m.MathTex(r"10\log_{10}\tfrac14 \approx -6\ \text{dB per doubling}", font_size=36, color=YELLOW).move_to([3.7, 0.6, 0])
        self.pin(six)
        self.line(
            "In decibels, a quarter is minus 6. So [every time the distance doubles, the signal drops by 6 dB.]",
            m.Write(six),
        )
        fspl = m.MathTex(r"\text{FSPL} = 20\log_{10} d_{\text{km}} + 20\log_{10} f_{\text{MHz}} + 32.44", font_size=34).move_to([3.0, -0.55, 0])
        self.pin(fspl)
        self.line(
            "Add in how an antenna catches energy at this wavelength, and you get [the free-space path loss formula.]",
            m.Write(fspl),
        )
        calc = m.MathTex(r"= 13.98 + 52.73 + 32.44 \approx 99\ \text{dB}", font_size=36, color=YELLOW).move_to([3.0, -1.4, 0])
        self.pin(calc)
        self.line(
            "At five kilometres and 433 megahertz: [twenty log of five, plus twenty log of 433, plus 32.44.] [About 99 dB.]",
            m.Indicate(fspl, color=YELLOW, scale_factor=1.04),
            m.Write(calc),
        )
        self.stop_ambient_camera_rotation()
        self.clear_all(0.8)

        # ── the link budget ladder (pinned 2D) ──────────────────────────────
        ax = m.NumberLine(x_range=[-130, 20, 10], length=5.0, rotation=np.pi / 2, color=DIM, include_numbers=False).move_to([-3.6, 0.75, 0])
        nums = m.VGroup(*[label(str(v), 18, DIM).next_to(ax.n2p(v), m.LEFT, buff=0.15) for v in range(-120, 21, 20)])
        unit = label("dBm", 20, DIM).next_to(ax, m.UP, buff=0.15)
        Y = lambda v: ax.n2p(v)[1]

        def level(v, txt, col, x0=-3.6, x1=2.0, dashed=False):
            L = (m.DashedLine if dashed else m.Line)([x0, Y(v), 0], [x1, Y(v), 0], color=col, stroke_width=3)
            t = label(txt, 22, col).next_to([x1, Y(v), 0], m.RIGHT, buff=0.15)
            return m.VGroup(L, t)

        tx = level(17, "sent: +17 dBm", C_LORA)
        rx = level(-82, "arrives: −82 dBm", BLUE)
        drop = m.Arrow([-1.6, Y(17), 0], [-1.6, Y(-82), 0], buff=0.05, color=ORANGE, stroke_width=4, max_tip_length_to_length_ratio=0.06)
        drop_l = label("−99 dB path loss", 22, ORANGE).next_to(drop, m.RIGHT, buff=0.12)
        grp = m.VGroup(ax, nums, unit, tx, rx, drop, drop_l)
        self.pin(grp)
        self.play(m.Create(ax), m.FadeIn(nums), m.FadeIn(unit), run_time=0.8)
        self.line(
            "So 17 dBm goes in, [99 dB is lost on the way,] and about [minus 82 dBm] arrives.",
            m.AnimationGroup(m.FadeIn(tx), m.GrowArrow(drop), m.FadeIn(drop_l)),
            m.FadeIn(rx),
        )
        sens = level(-123, "LoRa can still decode: −123 dBm", PURPLE)
        margin = m.BraceBetweenPoints([0.4, Y(-82), 0], [0.4, Y(-123), 0], direction=m.RIGHT, color=YELLOW)
        margin_l = label("41 dB margin  ≈ ×12 000", 22, YELLOW).next_to(margin, m.RIGHT, buff=0.1)
        self.pin(sens, margin, margin_l)
        self.line(
            "The radio can still decode signals down to [minus 123 dBm.] That leaves [a 41 dB margin:] the signal could be more than ten thousand times weaker, and still be heard. "
            "Hills, trees and rain eat into that margin. That's why it has to be big.",
            m.FadeIn(sens),
            m.AnimationGroup(m.GrowFromCenter(margin), m.FadeIn(margin_l)),
        )
        rng = np.random.default_rng(2)
        hiss = m.VMobject(stroke_color=DIM, stroke_width=1.5).set_points_as_corners(
            [[x, Y(-117) + 0.06 * rng.standard_normal(), 0] for x in np.linspace(-3.6, 2.0, 140)])
        noise_l = label("noise floor ≈ −117 dBm", 22, DIM).next_to([2.0, Y(-117), 0], m.RIGHT, buff=0.15).shift(0.12 * m.UP)
        nf = m.MathTex(r"-174 + 10\log_{10}(125\,000) + 6 \approx -117", font_size=28, color=DIM).move_to([3.4, 2.35, 0])
        self.pin(hiss, noise_l, nf)
        self.remove(sens[1])
        sens2 = label("−123 dBm", 22, PURPLE).next_to([2.0, Y(-123), 0], m.RIGHT, buff=0.15).shift(0.12 * m.DOWN)
        self.pin(sens2)
        self.add(sens2)
        self.line(
            "But look at [the noise floor:] the random hiss every receiver hears in a 125 kilohertz channel, about minus 117. "
            "[Minus 123 is below the noise.] How can a radio hear something quieter than its own hiss? That's the trick of LoRa.",
            m.AnimationGroup(m.Create(hiss), m.FadeIn(noise_l), m.Write(nf)),
            m.Indicate(sens2, color=PURPLE, scale_factor=1.3),
        )
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
