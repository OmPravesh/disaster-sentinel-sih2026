"""Real data · Part 1 · Scene 2 — Newton's cannonball: an orbit is falling forever; v = √(GM/r) and 101 minutes a lap; Sputnik."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from data_common import *

C = np.array([-1.6, -0.25, 0])  # the Earth's centre on screen
RE, HILL = 1.9, 0.45           # Earth radius and Newton's (impossibly tall) mountain, in scene units
GM_KM, R_KM, H_KM = 398600.4418, 6371.0, 824.0
V = np.sqrt(GM_KM / (R_KM + H_KM))
T_MIN = 2 * np.pi * (R_KM + H_KM) / V / 60
assert round(V, 2) == 7.44 and round(T_MIN) == 101 and round(1440 / T_MIN, 1) == 14.2


def shot(f, steps=3000):
    """A ball fired sideways from the mountain top at f × circular speed: velocity-Verlet steps until it lands or laps."""
    r0 = RE + HILL
    p, v = np.array([0.0, r0]), np.array([f * np.sqrt(1 / r0), 0.0])
    dt = 2 * np.pi * np.sqrt(r0**3) / steps
    acc = lambda q: -q / np.linalg.norm(q) ** 3
    pts = [p]
    for _ in range(steps):
        vh = v + 0.5 * dt * acc(p)
        p = p + dt * vh
        v = vh + 0.5 * dt * acc(p)
        pts.append(p)
        if np.linalg.norm(p) < RE:
            break
    return m.VMobject().set_points_smoothly([C + [x, y, 0] for x, y in pts[::10] + [pts[-1]]])


class Orbits(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        earth = earth_disc(RE, 25.0, 79.0).move_to(C)
        peak = C + [0, RE + HILL, 0]
        hill = m.Polygon(C + [-0.55, RE - 0.12, 0], peak + [0, -0.02, 0], C + [0.55, RE - 0.12, 0],
                         stroke_color="#8b9389", stroke_width=2, fill_color="#5b6157", fill_opacity=1)
        cannon = m.VGroup(m.Rectangle(width=0.34, height=0.12, stroke_width=0, fill_color="#c9ced6", fill_opacity=1).move_to(peak + [0.1, 0.07, 0]),
                          m.Circle(radius=0.06, stroke_width=0, fill_color=GOLD, fill_opacity=1).move_to(peak + [0.0, 0.03, 0]))
        newton = m.VGroup(label("Isaac Newton's", 24, DIM), label("thought experiment", 24, DIM)).arrange(m.DOWN, buff=0.1).move_to([3.4, 2.6, 0])
        diagram = m.VGroup(earth, hill, cannon)
        self.line("More than three hundred years ago, Isaac Newton imagined [a cannon on top of an impossibly tall mountain,] firing a ball sideways.",
                  m.AnimationGroup(m.FadeIn(earth), m.FadeIn(hill, shift=0.2 * m.UP), m.FadeIn(cannon), m.FadeIn(newton)))

        cols = [DIM, ORANGE, ORANGE]
        paths = [shot(f).set_stroke(c, 3) for f, c in zip((0.45, 0.72, 0.9), cols)]
        balls = [m.Dot(peak + [0.25, 0.07, 0], radius=0.07, color=YELLOW) for _ in range(4)]

        def fire(i):
            return m.AnimationGroup(m.Create(paths[i], rate_func=m.linear), m.MoveAlongPath(balls[i], paths[i], rate_func=m.linear))

        self.line("Fire it gently, and the ball [curves down and lands nearby.] Fire it faster, and it [lands farther away.]",
                  fire(0), fire(1))
        self.line("But the Earth is round. So the faster the ball goes, [the more the ground curves away beneath it.]", fire(2))
        orbit = m.Circle(radius=RE + HILL, stroke_color=YELLOW, stroke_width=3.5).move_to(C).rotate(np.pi / 2, about_point=C).flip(m.UP, about_point=C)
        self.line("At just the right speed, [the ground curves away exactly as fast as the ball falls.] It never lands. [It's in orbit.]",
                  m.AnimationGroup(m.Create(orbit, rate_func=m.linear, run_time=3.0), m.MoveAlongPath(balls[3], orbit, rate_func=m.linear, run_time=3.0)),
                  m.Indicate(orbit, color=YELLOW, scale_factor=1.03))
        idea = m.VGroup(label("an orbit is not floating:", 28, INK), label("it is falling, forever,", 28, YELLOW),
                        label("while moving sideways", 28, INK), label("fast enough to miss the Earth", 28, INK)) \
            .arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.15).move_to([3.6, 0.9, 0])
        self.line("So an orbit isn't floating. [It's falling, forever,] [while moving sideways fast enough to keep missing the Earth.]",
                  m.FadeIn(idea[:2], shift=0.1 * m.UP), m.FadeIn(idea[2:], shift=0.1 * m.UP))
        self.play(m.FadeOut(idea), *[m.FadeOut(x) for x in (*paths, *balls[:3], newton)], run_time=0.7)

        # the maths: gravity supplies exactly the pull a circle needs
        whole = m.VGroup(diagram, orbit, balls[3])
        self.play(whole.animate.scale(0.78).move_to([-3.7, 0.15, 0]), run_time=1.0)
        cc = earth.get_center()
        sat = cc + [orbit.width / 2, 0, 0]  # the ball, a quarter lap on: away from the mountain
        sat_dot = m.Dot(sat, radius=0.08, color=YELLOW)
        g_arrow = m.Arrow(sat, sat + [-0.6, 0, 0], buff=0, color=RED, stroke_width=5, max_tip_length_to_length_ratio=0.3)
        v_arrow = m.Arrow(sat, sat + [0, -0.9, 0], buff=0, color=GREEN, stroke_width=5, max_tip_length_to_length_ratio=0.3)
        r_line = m.DashedLine(cc, sat, color=INK, stroke_width=2)
        r_lab = m.MathTex("r", font_size=32, color=INK).next_to(r_line.get_center(), m.UP, buff=0.08)
        g_lab = label("gravity, towards the centre", 22, RED).move_to([-3.7, 2.75, 0])
        v_lab = label("speed v, sideways", 22, GREEN).next_to(g_lab, m.DOWN, buff=0.12)
        eq1 = m.MathTex(r"\frac{G M m}{r^2}", "=", r"\frac{m v^2}{r}", font_size=40).move_to([2.6, 2.4, 0])
        eq1[0].set_color(RED)
        eq1[2].set_color(GREEN)
        self.line("How fast is just right? Gravity's pull must be exactly the force needed to [bend the path into a circle.]",
                  m.AnimationGroup(m.FadeOut(balls[3]), m.FadeIn(sat_dot), m.GrowArrow(g_arrow), m.GrowArrow(v_arrow), m.FadeIn(g_lab),
                                   m.FadeIn(v_lab), m.Create(r_line), m.FadeIn(r_lab), m.Write(eq1)))
        eq2 = m.MathTex(r"v = \sqrt{\frac{G M}{r}}", font_size=40, color=YELLOW).move_to([2.6, 1.15, 0])
        self.line("Cancel the m on both sides, and solve for the speed: [v is the square root of G M over r.]", m.Write(eq2))
        eq3 = m.MathTex(r"r = 6371 + 824 = 7195\ \text{km}", font_size=34).move_to([2.6, 0.05, 0])
        self.line("For Suomi N P P, r is the Earth's radius, [six thousand three hundred and seventy-one kilometres,] plus its height, [eight hundred and twenty-four.]",
                  m.FadeIn(eq3[0][:6]), m.FadeIn(eq3[0][6:]))
        eq4 = m.MathTex(r"v = \sqrt{\frac{398\,600}{7195}} = 7.44\ \text{km/s}", font_size=34).move_to([2.6, -1.05, 0])
        self.line("For the Earth, G M is three hundred and ninety-eight thousand six hundred. "
                  "So [v is 7.44 kilometres a second,] twenty-two times the speed of sound.",
                  m.Write(eq4))
        eq5 = m.MathTex(r"T = \frac{2\pi r}{v} = 6074\ \text{s} \approx 101\ \text{min}", font_size=34).move_to([2.6, -2.1, 0])
        self.line("One lap is the distance around, two pi r, divided by that speed: [about a hundred and one minutes.] "
                  "That's [fourteen laps every day.]",
                  m.Write(eq5), m.Indicate(eq5, color=YELLOW, scale_factor=1.06))
        self.clear_all(0.8)

        # Sputnik: the idea made real
        ball = m.Circle(radius=0.6, stroke_color=INK, stroke_width=2, fill_color="#c9ced6", fill_opacity=1)
        shine = m.Circle(radius=0.17, stroke_width=0, fill_color=INK, fill_opacity=0.7).move_to(ball.get_center() + [-0.15, 0.15, 0])
        antennas = m.VGroup(*[m.Line(ball.get_center() + 0.57 * np.array([np.cos(a), np.sin(a), 0]),
                                     ball.get_center() + np.array([3.1 * np.cos(a) - 0.5, 1.5 * np.sin(a), 0]), color=INK, stroke_width=2)
                              for a in np.radians([150, 170, 190, 210])])
        sput = m.VGroup(antennas, ball, shine).move_to([-2.4, 0.6, 0])
        name = label("Sputnik 1", 40, INK).move_to([2.6, 1.9, 0])
        facts = m.VGroup(label("4 October 1957", 26, DIM), label("58 cm across, four antennas", 26, DIM), label("one lap every 96 minutes", 26, YELLOW)) \
            .arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.16).next_to(name, m.DOWN, buff=0.35)
        self.line("Newton's idea became real in October 1957, when the Soviet Union launched [Sputnik one:] "
                  "[a polished metal ball, fifty-eight centimetres across, with four long antennas.]",
                  m.AnimationGroup(m.FadeIn(sput, shift=0.3 * m.RIGHT), m.FadeIn(name)), m.FadeIn(facts[:2], shift=0.1 * m.UP))
        beeps = m.VGroup(*[m.Arc(radius=0.85 + 0.32 * i, start_angle=-0.6, angle=1.2, color=RED, stroke_width=3).move_arc_center_to(ball.get_center())
                           for i in range(3)])
        self.line("It circled the Earth [every ninety-six minutes,] [beeping a radio signal] that anyone with a receiver could hear.",
                  m.FadeIn(facts[2], shift=0.1 * m.UP),
                  m.LaggedStart(*[m.ShowPassingFlash(b.copy().set_stroke(width=5), time_width=0.8) for b in beeps], lag_ratio=0.3, run_time=1.6))
        proof = label("it couldn't see anything, but it proved a machine could stay up there", 26, YELLOW).move_to([0, -1.7, 0])
        self.line("It couldn't see anything. But it proved [a machine could stay up there.]", m.FadeIn(proof, shift=0.1 * m.UP))
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
