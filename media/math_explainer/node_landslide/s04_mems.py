"""Node SLD2 · Scene 4 — inside the accelerometer: a tiny mass on springs, comb capacitors, Hooke's law."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from nodes_common import *

PIV = np.array([-2.6, 0.2, 0])
FINGERS = [-1.0, -0.5, 0.0, 0.5, 1.0]


def state(theta_deg=0.0, dx=0.0):
    """The sensor drawn level around PIV, the mass shifted by dx, then the whole thing tilted."""
    fw, fh = 5.6, 3.2
    frame = m.Rectangle(width=fw, height=fh, stroke_color=DIM, stroke_width=3).move_to(PIV)
    mass = m.Rectangle(width=2.2, height=1.0, stroke_color=INK, stroke_width=2, fill_color="#9aa3ad", fill_opacity=1).move_to(PIV + [dx, -0.45, 0])
    mt = mass.get_top()[1]
    moving = m.VGroup(*[m.Line([PIV[0] + x + dx, mt, 0], [PIV[0] + x + dx, mt + 1.15, 0], color="#9aa3ad", stroke_width=6) for x in FINGERS])
    top = PIV[1] + fh / 2
    fixed = m.VGroup(*[m.Line([PIV[0] + x + 0.24, top, 0], [PIV[0] + x + 0.24, top - 1.2, 0], color=YELLOW, stroke_width=6) for x in FINGERS])
    my = PIV[1] - 0.45
    sl = zigzag([PIV[0] - fw / 2, my, 0], [mass.get_left()[0], my, 0], n=7, amp=0.16, color=GREEN, sw=3)
    sr = zigzag([mass.get_right()[0], my, 0], [PIV[0] + fw / 2, my, 0], n=7, amp=0.16, color=GREEN, sw=3)
    g = m.VGroup(frame, fixed, sl, sr, mass, moving)
    g.rotate(-theta_deg * m.DEGREES, about_point=PIV)
    return g


class Mems(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        head = label("inside the MPU-6050 · one axis of the accelerometer", 24, DIM).move_to([0, 3.25, 0])
        s0 = state()
        frame, fixed, sl, sr, mass, moving = s0
        mass_l = label("proof mass", 20, INK).move_to(mass)
        spr_l = label("springs", 20, GREEN).next_to(sl, m.DOWN, buff=0.25)
        self.play(m.FadeIn(head), m.Create(frame), run_time=0.7)
        self.line(
            "So how can a chip feel gravity? Inside the M P U sixty fifty, carved out of silicon, is [a tiny weight, called a proof mass,] "
            "[hanging on springs,] all smaller than a grain of sand.",
            m.AnimationGroup(m.FadeIn(mass), m.FadeIn(mass_l)),
            m.AnimationGroup(m.Create(sl), m.Create(sr), m.FadeIn(spr_l)),
        )
        comb_l = label("comb capacitor", 20, YELLOW).next_to(fixed, m.UP, buff=0.12)
        gy = PIV[1] + 1.15
        gap = m.VGroup(m.DoubleArrow([PIV[0] + 0.02, gy, 0], [PIV[0] + 0.22, gy, 0], buff=0, color=YELLOW, stroke_width=2, tip_length=0.08),
                       m.MathTex("d", font_size=26, color=YELLOW).move_to([PIV[0] + 0.12, gy - 0.3, 0]))
        cap = m.MathTex(r"C = \frac{\varepsilon A}{d}", font_size=44).move_to([3.9, 2.0, 0])
        cap_n = label("smaller gap d → bigger C", 22, YELLOW).next_to(cap, m.DOWN, buff=0.25)
        self.line(
            "Fingers on the mass sit between [fixed fingers] on the frame, a couple of micrometres apart. Each pair is a little capacitor, "
            "and [its capacitance depends on the gap:] squeeze the gap, and the capacitance goes up.",
            m.AnimationGroup(m.LaggedStart(*[m.Create(f) for f in moving], lag_ratio=0.1), m.LaggedStart(*[m.Create(f) for f in fixed], lag_ratio=0.1), m.FadeIn(comb_l)),
            m.AnimationGroup(m.Write(cap), m.FadeIn(cap_n), m.FadeIn(gap)),
        )
        hooke = m.MathTex(r"k\,x = m\,a \ \Rightarrow\ x = \frac{m}{k}\,a", font_size=40, color=GREEN).move_to([3.9, 0.2, 0])
        tilted = state(20, 0.16)
        self.play(m.FadeOut(mass_l), m.FadeOut(spr_l), m.FadeOut(comb_l), m.FadeOut(gap), run_time=0.5)
        self.line(
            "Now tilt the chip. Part of gravity now pulls [along the springs,] so the mass slides until the spring force balances it. "
            "That's [Hooke's law:] the shift is proportional to the acceleration.",
            m.Transform(s0, tilted, run_time=2.4),
            m.Write(hooke),
        )
        chain = m.MathTex(r"a \ \to\ x \ \to\ \Delta C \ \to\ \text{number}", font_size=38, color=YELLOW).move_to([3.9, -1.2, 0])
        self.line(
            "The shift changes the gaps, the gaps change the capacitance, and a circuit inside the chip measures that change, "
            "turning it into [a number for the acceleration.]",
            m.Write(chain),
        )
        self.play(m.Transform(s0, state(0, 0), run_time=1.2))
        three = label("three of these, at right angles: x, y and z", 22, DIM).move_to([3.9, -2.2, 0])
        rest = m.VGroup(label("lying still and level:", 22, INK), m.MathTex(r"(a_x,\ a_y,\ a_z) = (0,\ 0,\ 1\,g)", font_size=36, color=YELLOW)).arrange(m.DOWN, buff=0.15).move_to([0, 0, 0])
        self.line(
            "There are [three of these,] one for each direction. And here's the subtle part: even sitting perfectly still, "
            "the springs must hold the mass up against gravity, so a level chip reads [one g, straight up the z axis.]",
            m.FadeIn(three),
            m.AnimationGroup(*[m.FadeOut(x) for x in (s0, cap, cap_n, hooke, chain, three)], m.FadeIn(rest, shift=0.15 * m.UP), run_time=1.2),
        )
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
