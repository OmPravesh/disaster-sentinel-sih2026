"""Node FIR3 · Scene 1 — a pine hillside, a spark, and the fire node."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from nodes_common import *


def hill(x, y):
    return 2.3 * np.exp(-((x + 0.6) ** 2 + (y - 0.4) ** 2) / 9.0) + 0.18 * np.sin(1.3 * x + 0.7 * y) * np.exp(-(x * x + y * y) / 30) - 0.2


class ColdOpen(Narrated, m.ThreeDScene):
    def construct(self):
        self.setup_look()
        self.set_camera_orientation(phi=62 * m.DEGREES, theta=-112 * m.DEGREES, zoom=0.72)
        xs, ys = np.linspace(-5, 5, 90), np.linspace(-4, 4, 80)
        X, Y = np.meshgrid(xs, ys, indexing="ij")
        Z = hill(X, Y)
        cols = colormap(((Z + 0.2) / 2.6).ravel(), ["#2a2418", "#3a3220", "#4b4a2a", "#5c5a3a"])
        land = grid_mesh(np.stack([X, Y, Z], -1), cols)
        skirts = m.Group()
        pts = np.stack([X, Y, Z], -1)
        for edge in (pts[0], pts[-1], pts[:, 0], pts[:, -1]):
            bot = edge.copy()
            bot[:, 2] = -0.7
            skirts.add(grid_mesh(np.stack([edge, bot], 1), fill_color="#151a21"))
        rng = np.random.default_rng(6)
        trees, crowns, dist = m.Group(), [], []
        spark = np.array([1.6, -1.3])
        for _ in range(70):
            x, y = rng.uniform(-4.4, 4.4), rng.uniform(-3.5, 3.5)
            if abs(x - 2.6) < 0.5 and abs(y + 2.2) < 0.5:
                continue
            z = float(hill(x, y))
            trunk = cyl([x, y, z + 0.12], 0.035, 0.24, "#5a4330", res=6)
            crown = m.Cone(base_radius=0.22, height=0.6, direction=m.OUT, fill_color="#2d5a37", color="#2d5a37", checkerboard_colors=False, resolution=(10, 8)).move_to([x, y, z + 0.52])
            trees.add(m.Group(trunk, crown))
            crowns.append(crown)
            dist.append(np.hypot(x - spark[0], y - spark[1]))
        self.play(m.FadeIn(land), m.FadeIn(skirts), m.LaggedStart(*[m.FadeIn(t, shift=0.2 * m.OUT) for t in trees], lag_ratio=0.01, run_time=1.6))
        self.begin_ambient_camera_rotation(rate=0.02)

        title = serif("Node FIR3", 50).to_edge(m.UP, buff=0.5)
        sub = label("how a machine senses fire", 24, DIM).next_to(title, m.DOWN, buff=0.15)
        self.pin(title, sub)
        sz = float(hill(*spark))
        spark_dot = sphere([spark[0], spark[1], sz + 0.08], 0.07, YELLOW)
        order = np.argsort(dist)
        burn = [m.Succession(m.Wait(0.0), crowns[i].animate(run_time=0.6).set_fill(ORANGE).set_color(ORANGE)) for i in order[:22]]
        burn2 = [crowns[i].animate(run_time=0.6).set_fill(RED).set_color(RED) for i in order[:12]]
        smoke = m.Group(*[sphere([spark[0] + rng.normal(0, 0.5), spark[1] + rng.normal(0, 0.5), sz + 0.9], 0.18 + 0.1 * rng.random(), "#6f747c", res=8) for _ in range(14)])
        for s_ in smoke:
            s_.set_opacity(0.0)
        self.line(
            "In a pine forest, [a single spark] in dry summer needles can become [a wildfire,] within minutes.",
            m.AnimationGroup(m.FadeIn(title), m.FadeIn(sub), m.GrowFromCenter(spark_dot), m.Flash(spark_dot.get_center(), color=YELLOW)),
            m.AnimationGroup(m.LaggedStart(*burn, lag_ratio=0.12, run_time=3.2), m.Succession(m.Wait(1.4), m.LaggedStart(*burn2, lag_ratio=0.1, run_time=2.0)),
                             m.LaggedStart(*[s_.animate(run_time=2.4).set_opacity(0.45).shift(1.4 * m.OUT) for s_ in smoke], lag_ratio=0.12)),
        )
        nx, ny = 2.6, -2.2
        nz = float(hill(nx, ny))
        pole = m.Line3D([nx, ny, nz], [nx, ny, nz + 0.9], thickness=0.025, color="#cfd6df")
        head = box3d([0.32, 0.24, 0.22], "#e9edf2", center=(nx, ny, nz + 0.95), roughness=0.4)
        glow = sphere([nx, ny, nz + 1.18], 0.09, RED)
        tg = billboard(self, label("FIR3", 26, RED), (nx, ny, nz + 2.05))
        self.play(m.FadeOut(title), m.FadeOut(sub), run_time=0.6)
        self.line(
            "Disaster Sentinel's fire node, [F I R three,] stands guard among the trees. It never sees the whole forest. "
            "It has to [feel the fire] from where it stands.",
            m.AnimationGroup(m.GrowFromPoint(pole, [nx, ny, nz]), m.FadeIn(head), m.GrowFromCenter(glow), m.FadeIn(tg)),
            m.Flash(glow.get_center(), color=RED, flash_radius=0.5),
        )
        self.line(
            "In this episode, we'll open it up, the same way we opened the flood node: [how it sees flames,] [how it smells smoke,] "
            "[how it feels the heat,] and how three numbers become [one decision.]",
            m.Indicate(glow, color=YELLOW, scale_factor=1.5),
            m.Wait(0.1), m.Wait(0.1), m.Wait(0.1),
        )
        self.stop_ambient_camera_rotation()
        shade = m.FullScreenRectangle(fill_color=BG, fill_opacity=0.85, stroke_width=0)
        card = section_title("NODE FIR3", "How a machine senses fire", color=RED).move_to(m.ORIGIN)
        self.pin(shade, card)
        self.play(m.FadeIn(shade), m.FadeIn(card, shift=0.2 * m.UP), run_time=1.2)
        self.wait(1.6)
        self.clear_all(1.0)
        self.wait(0.3)
