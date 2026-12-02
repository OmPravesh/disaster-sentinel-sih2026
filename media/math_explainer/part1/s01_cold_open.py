"""Part 1 · Scene 1 — cold open: the valley, the four nodes, the series roadmap."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from common import *


def river_x(y):
    return 0.8 * np.sin(0.5 * y + 0.4)


def terrain_z(x, y):
    d = x - river_x(y)
    valley = 2.6 * (1 - np.exp(-(d**2) / 6.0))
    rough = (0.30 * np.sin(1.1 * y + 0.8 * x) + 0.18 * np.cos(2.3 * y - 1.4 * x)
             + 0.10 * np.sin(3.7 * x + 2.9 * y)) * np.clip(np.abs(d) / 2.5, 0, 1)
    peaks = 0.9 * np.exp(-((x + 3.6) ** 2 + (y - 1.2) ** 2) / 1.5) + 1.1 * np.exp(-((x - 3.8) ** 2 + (y + 1.6) ** 2) / 1.8)
    return valley + rough + peaks - 0.25


NODES = [  # name, colour, hazard, (x, y)
    ("FLD1", BLUE, "flood", (1.35, -0.8)),
    ("SLD2", ORANGE, "landslide", (-2.3, 1.6)),
    ("FIR3", RED, "fire", (2.9, 2.2)),
    ("POL4", PURPLE, "air", (-1.6, -2.6)),
]
HUB = (-1.2, 3.6)


class ColdOpen(Narrated, m.ThreeDScene):
    def construct(self):
        self.setup_look()
        self.set_camera_orientation(phi=60 * m.DEGREES, theta=-108 * m.DEGREES, zoom=0.62)

        # terrain coloured by height, as a diorama tile with dark sides
        xs, ys = np.linspace(-5, 5, 140), np.linspace(-4, 4, 120)
        X, Y = np.meshgrid(xs, ys, indexing="ij")
        Z = terrain_z(X, Y)
        pts = np.stack([X, Y, Z], -1)
        h = np.clip((Z + 0.25) / 3.6, 0, 1)
        cols = colormap(h.ravel(), ["#1f3a28", "#2c5234", "#3e5e3a", "#5b6157", "#78808a", "#a7b1bc"])
        land = grid_mesh(pts, cols)
        base = -0.7
        skirts = m.Group()
        for edge in (pts[0], pts[-1], pts[:, 0], pts[:, -1]):
            top = edge
            bot = edge.copy(); bot[:, 2] = base
            skirts.add(grid_mesh(np.stack([top, bot], 1), fill_color="#151a21"))

        # the river: a water sheet, visible only where it lies above the ground
        level = m.ValueTracker(0.05)
        WX, WY = X, Y

        def water_pts():
            return np.stack([WX, WY, np.full_like(WX, level.get_value())], -1)

        def water_paint(mob):
            mob.points = water_pts().reshape(-1, 3)
            depth = level.get_value() - Z
            a = np.clip(depth / 0.06, 0, 1).ravel() * 0.88
            rgba = colormap(np.clip(depth / 1.2, 0, 1).ravel(), ["#5fb4e6", "#1d5f9c"], 1.0)
            rgba[:, 3] = a
            mob.paint = mob.paint.but(fill=rgba)

        water = grid_mesh(water_pts(), fill_color="#2a7fc0")
        water_paint(water)
        water.add_updater(water_paint)
        land = m.Group(land, skirts)

        self.add(land, water)
        self.begin_ambient_camera_rotation(rate=-0.01)

        title = serif("Disaster Sentinel", 54).to_edge(m.UP, buff=0.5)
        sub = label("the maths and machines behind it", 24, DIM).next_to(title, m.DOWN, buff=0.15)
        self.pin(title, sub)

        self.play(m.FadeIn(land), m.FadeIn(water), m.FadeIn(title, shift=0.2 * m.DOWN), m.FadeIn(sub), run_time=1.8)
        self.line(
            "High in the Himalayas, [a river can rise by metres, in a single night.]",
            level.animate(rate_func=m.smooth, run_time=3.5).set_value(0.75),
        )
        self.play(level.animate.set_value(0.12), m.FadeOut(title, shift=0.2 * m.UP), m.FadeOut(sub),
                  run_time=1.6)
        self.move_camera(phi=56 * m.DEGREES, zoom=0.72, run_time=1.5)

        # the four nodes
        node_groups, anims = [], []
        for name, col, hz, (x, y) in NODES:
            z = float(terrain_z(x, y))
            pole = m.Line3D([x, y, z], [x, y, z + 0.9], thickness=0.025, color="#cfd6df")
            head = box3d([0.32, 0.24, 0.22], "#e9edf2", center=(x, y, z + 0.95), roughness=0.4)
            glow = m.Sphere(center=[x, y, z + 1.18], radius=0.09, resolution=(12, 12), fill_color=col, color=col, checkerboard_colors=False)
            tag = billboard(self, label(name, 22, col), (x, y, z + 1.55))
            g = m.Group(pole, head, glow, tag)
            node_groups.append(g)
            anims.append(m.LaggedStart(m.GrowFromPoint(pole, [x, y, z]), m.FadeIn(head), m.GrowFromCenter(glow), m.FadeIn(tag), lag_ratio=0.25))
        self.line(
            "Disaster Sentinel is a network of small, solar powered sensor nodes, that watch for "
            "[floods,] [landslides,] [forest fires,] [and polluted air.]",
            *anims,
        )

        # hub and radio links
        hx, hy = HUB
        hz = float(terrain_z(hx, hy))
        hub = box3d([0.7, 0.5, 0.4], "#3a4250", center=(hx, hy, hz + 0.25), metallic=0.4, roughness=0.35)
        hub_led = m.Sphere(center=[hx, hy, hz + 0.55], radius=0.08, resolution=(10, 10), fill_color=GREEN, color=GREEN, checkerboard_colors=False)
        hub_tag = billboard(self, label("Jetson · AI hub", 22, GREEN), (hx, hy, hz + 1.05))

        arcs = []
        for name, col, hz_, (x, y) in NODES:
            z0 = float(terrain_z(x, y)) + 1.18
            p0, p1 = np.array([x, y, z0]), np.array([hx, hy, hz + 0.55])

            def f(t, p0=p0, p1=p1):
                p = (1 - t) * p0 + t * p1
                return p + np.array([0, 0, 1.4 * np.sin(np.pi * t)])

            arcs.append(m.ParametricFunction(f, t_range=[0, 1], color=C_LORA, stroke_width=2.5, stroke_opacity=0.55))
        flashes = [m.ShowPassingFlash(a.copy().set_stroke(color=YELLOW, width=6, opacity=1), time_width=0.35, run_time=1.6) for a in arcs]
        self.line(
            "Each node sends what it senses [by radio,] to a small [AI computer,] that predicts danger [before it arrives.]",
            m.LaggedStart(*[m.Create(a) for a in arcs], lag_ratio=0.2, run_time=1.6),
            m.AnimationGroup(m.FadeIn(hub, shift=0.3 * m.OUT), m.GrowFromCenter(hub_led), m.FadeIn(hub_tag)),
            m.LaggedStart(*flashes, lag_ratio=0.15),
        )

        # follow one number
        fx, fy = NODES[0][3]
        fz = float(terrain_z(fx, fy))
        num = billboard(self, mono("4.73 m", 30, YELLOW), (fx, fy, fz + 2.15))
        pkt = m.Sphere(center=[fx, fy, fz + 1.18], radius=0.07, resolution=(10, 10), fill_color=YELLOW, color=YELLOW, checkerboard_colors=False)
        p0, p1 = np.array([fx, fy, fz + 1.18]), np.array([hx, hy, hz + 0.55])
        path = m.ParametricFunction(lambda t: (1 - t) * p0 + t * p1 + np.array([0, 0, 1.4 * np.sin(np.pi * t)]), t_range=[0, 1])
        self.line(
            "In this series, we will follow [one single number,] all the way [from the river to the AI,] "
            "and understand every step, and all the maths behind it.",
            m.FadeIn(num, scale=1.4),
            m.Succession(m.FadeIn(pkt), m.MoveAlongPath(pkt, path, run_time=2.4), m.Flash(hub_led.get_center(), color=YELLOW)),
        )

        # roadmap overlay
        self.stop_ambient_camera_rotation()
        shade = m.FullScreenRectangle(fill_color=BG, fill_opacity=0.82, stroke_width=0)
        self.pin(shade)
        names = ["Sensors", "ESP32", "LoRa radio", "Jetson", "Random\nForest", "GRU", "Alert"]
        cols = [C_ANALOG, YELLOW, C_LORA, GREEN, TEAL, PINK, RED]
        boxes = m.VGroup()
        for n, c in zip(names, cols):
            r = m.RoundedRectangle(width=1.45, height=1.0, corner_radius=0.12, stroke_color=c, stroke_width=2.5, fill_color=BG, fill_opacity=1)
            t = label(n, 20, INK).move_to(r)
            boxes.add(m.VGroup(r, t))
        boxes.arrange(m.RIGHT, buff=0.3).move_to(0.4 * m.UP)
        arrows = m.VGroup(*[m.Arrow(boxes[i].get_right(), boxes[i + 1].get_left(), buff=0.04, stroke_width=2.5, color=DIM, max_tip_length_to_length_ratio=0.35) for i in range(len(boxes) - 1)])
        parts = [("Part 1", 0, 1, YELLOW), ("Part 2", 1, 1, ORANGE), ("Part 3", 2, 2, C_LORA), ("Part 4", 3, 4, TEAL), ("Part 5", 5, 6, PINK)]
        braces = m.VGroup()
        for txt, a, b, c in parts:
            grp = m.VGroup(*boxes[a:b + 1])
            br = m.Brace(grp, m.DOWN, buff=0.12, color=c)
            if txt == "Part 1":
                br = m.Brace(m.VGroup(boxes[0], boxes[1]), m.DOWN, buff=0.12, color=c)
            if txt == "Part 2":
                br = m.Brace(boxes[1], m.UP, buff=0.12, color=c)
                tt = label("Part 2", 20, c).next_to(br, m.UP, buff=0.1)
                braces.add(m.VGroup(br, tt))
                continue
            tt = label(txt, 20, c).next_to(br, m.DOWN, buff=0.1)
            braces.add(m.VGroup(br, tt))
        overlay = m.VGroup(boxes, arrows, braces)
        self.pin(overlay)
        self.play(m.FadeIn(shade), run_time=0.8)
        self.play(m.LaggedStart(*[m.FadeIn(b, shift=0.15 * m.UP) for b in boxes], lag_ratio=0.12), m.LaggedStart(*[m.GrowArrow(a) for a in arrows], lag_ratio=0.12), run_time=2.0)
        self.play(m.LaggedStart(*[m.FadeIn(b) for b in braces], lag_ratio=0.2), run_time=1.6)

        hl = m.SurroundingRectangle(m.VGroup(boxes[0], boxes[1]), color=YELLOW, buff=0.14, corner_radius=0.12, stroke_width=3)
        self.pin(hl)
        self.line(
            "[In part one:] how a machine feels the world. How sensors turn [water, rain and air, into electricity,] "
            "and how a tiny chip [turns electricity into numbers.]",
            m.Create(hl),
            m.Indicate(boxes[0][1], color=C_ANALOG, scale_factor=1.3),
            m.Indicate(boxes[1][1], color=YELLOW, scale_factor=1.3),
        )
        others = m.VGroup(*boxes[2:], *arrows[1:], *braces[1:])
        self.play(others.animate.set_opacity(0.15), run_time=0.6)

        card = section_title("PART 1", "How a machine feels the world").move_to(m.ORIGIN)
        self.pin(card)
        self.play(m.FadeOut(overlay), m.FadeOut(hl), run_time=0.8)
        self.play(m.FadeIn(card, shift=0.2 * m.UP), run_time=1.2)
        self.wait(1.6)
        self.play(m.FadeOut(card), m.FadeOut(shade), *[m.FadeOut(x) for x in self.mobjects if x not in (card, shade)], run_time=1.0)
        self.clear()
        self.wait(0.3)
