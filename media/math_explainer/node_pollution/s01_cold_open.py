"""Node POL4 · Scene 1 — an industrial valley, chimneys and traffic, smog building up, and the pollution node."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from nodes_common import *


def ground(x, y):
    return 0.12 * np.sin(0.5 * x) * np.cos(0.4 * y) + 0.9 * np.exp(-((y - 3.6) ** 2) / 1.5) - 0.2


class ColdOpen(Narrated, m.ThreeDScene):
    def construct(self):
        self.setup_look()
        self.set_camera_orientation(phi=66 * m.DEGREES, theta=-108 * m.DEGREES, zoom=0.7)
        xs, ys = np.linspace(-5, 5, 60), np.linspace(-4, 4, 50)
        X, Y = np.meshgrid(xs, ys, indexing="ij")
        Z = ground(X, Y)
        land = grid_mesh(np.stack([X, Y, Z], -1), colormap(((Z + 0.3) / 1.3).ravel(), ["#1b1f24", "#23282e", "#2b3036", "#3a3f3a"]))
        skirts = m.Group()
        pts = np.stack([X, Y, Z], -1)
        for edge in (pts[0], pts[-1], pts[:, 0], pts[:, -1]):
            bot = edge.copy()
            bot[:, 2] = -0.7
            skirts.add(grid_mesh(np.stack([edge, bot], 1), fill_color="#151a21"))
        rng = np.random.default_rng(8)
        town = m.Group()
        for _ in range(34):
            x, y = rng.uniform(-4.4, 4.4), rng.uniform(-3.4, 1.6)
            if abs(x - 1.6) < 0.7 and abs(y + 1.9) < 0.7:
                continue
            h = rng.uniform(0.25, 0.9)
            z = float(ground(x, y))
            town.add(box3d([rng.uniform(0.3, 0.55), rng.uniform(0.3, 0.55), h], rng.choice(["#6f7680", "#7d848e", "#5f6670", "#8a8f96"]), center=(x, y, z + h / 2)))
        stacks, tops = m.Group(), []
        for sx, sy in [(-3.2, 0.9), (-2.4, 1.3), (2.9, 1.0)]:
            sz = float(ground(sx, sy))
            stacks.add(m.Group(box3d([0.9, 0.7, 0.5], "#5a5f66", center=(sx, sy, sz + 0.25)), cyl([sx + 0.25, sy, sz + 0.95], 0.1, 1.4, "#9a8f84")))
            tops.append(np.array([sx + 0.25, sy, sz + 1.7]))
        road = m.Line([-5, -2.6, float(ground(0, -2.6)) + 0.02], [5, -2.6, float(ground(0, -2.6)) + 0.02], color="#4a4f57", stroke_width=10)
        cars = m.Group(*[box3d([0.26, 0.14, 0.1], c_, center=(x, -2.6, float(ground(x, -2.6)) + 0.07)) for x, c_ in [(-3.5, RED), (-1.2, "#e9edf2"), (0.6, BLUE), (3.2, YELLOW)]])
        self.play(m.FadeIn(land), m.FadeIn(skirts), m.Create(road),
                  m.LaggedStart(*[m.FadeIn(b, shift=0.2 * m.OUT) for b in town], lag_ratio=0.02, run_time=1.4),
                  m.FadeIn(stacks), m.FadeIn(cars))
        self.begin_ambient_camera_rotation(rate=0.018)

        title = serif("Node POL4", 50).to_edge(m.UP, buff=0.5)
        sub = label("how a machine smells the air", 24, DIM).next_to(title, m.DOWN, buff=0.15)
        self.pin(title, sub)
        puffs = m.Group()
        for t in tops:
            for k in range(6):
                p = sphere(t + [0.15 * k + rng.normal(0, 0.05), rng.normal(0, 0.1), 0.25 * k], 0.12 + 0.05 * k, "#8b8478", res=8)
                p.set_opacity(0.0)
                puffs.add(p)
        haze = m.Group(*[sphere([rng.uniform(-4.2, 4.2), rng.uniform(-0.2, 2.6), rng.uniform(1.3, 2.1)], rng.uniform(0.55, 0.85), "#7a705f", res=16) for _ in range(22)])
        for h_ in haze:
            h_.set_opacity(0.0)
        self.line(
            "In an industrial town, [chimney smoke,] [traffic,] and dust all mix into the air people breathe. "
            "On a still winter day, it can [build into a haze] that hangs over the valley.",
            m.AnimationGroup(m.FadeIn(title), m.FadeIn(sub), m.LaggedStart(*[p.animate(run_time=1.6).set_opacity(0.55) for p in puffs], lag_ratio=0.05)),
            m.AnimationGroup(*[c_.animate(run_time=2.4, rate_func=m.linear).shift(1.2 * m.RIGHT) for c_ in cars]),
            m.LaggedStart(*[h_.animate(run_time=2.4).set_opacity(0.13) for h_ in haze], lag_ratio=0.05),
        )
        nx, ny = 1.6, -1.9
        nz = float(ground(nx, ny))
        base = np.array([nx, ny, nz])
        pole = m.Line3D(base, base + [0, 0, 1.2], thickness=0.04, color="#cfd6df")
        head = box3d([0.44, 0.34, 0.34], "#c9ced6", center=base + [0, 0, 1.3], roughness=0.4)
        scr = box3d([0.3, 0.02, 0.22], "#2fb8c8", center=base + [0, -0.18, 1.32])
        glow = sphere(base + [0, 0, 1.56], 0.11, PURPLE)
        tg = billboard(self, label("POL4", 26, PURPLE), base + [0, 0, 2.25])
        self.play(m.FadeOut(title), m.FadeOut(sub), run_time=0.6)
        self.line(
            "Disaster Sentinel's pollution node, [P O L four,] stands by the road. It has [a tiny colour screen,] "
            "so anyone walking past can see the air quality for themselves.",
            m.AnimationGroup(m.GrowFromPoint(pole, base), m.FadeIn(head), m.GrowFromCenter(glow), m.FadeIn(tg)),
            m.AnimationGroup(m.FadeIn(scr), m.Flash(scr.get_center(), color=TEAL, flash_radius=0.4)),
        )
        self.line(
            "In this episode: [how a hot metal oxide smells gas,] [how a flash of infrared light measures dust,] "
            "[how two chips share one bus,] and how two numbers become [one decision.]",
            m.Indicate(glow, color=YELLOW, scale_factor=1.5),
            m.Wait(0.1), m.Wait(0.1), m.Wait(0.1),
        )
        self.stop_ambient_camera_rotation()
        shade = m.FullScreenRectangle(fill_color=BG, fill_opacity=0.85, stroke_width=0)
        card = section_title("NODE POL4", "How a machine smells the air", color=PURPLE).move_to(m.ORIGIN)
        self.pin(shade, card)
        self.play(m.FadeIn(shade), m.FadeIn(card, shift=0.2 * m.UP), run_time=1.2)
        self.wait(1.6)
        self.clear_all(1.0)
        self.wait(0.3)
