"""Node SLD2 · Scene 1 — a monsoon slope above a village, the landslide node, and the ground starting to move."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from nodes_common import *


def slope(x, y):
    """A valley side rising towards +y, with gentle ridges."""
    return 3.6 / (1 + np.exp(-(y - 0.2) * 1.35)) - 0.45 + 0.16 * np.sin(1.1 * x + 0.4 * y) + 0.08 * np.cos(2.3 * x - 0.9 * y)


# the block of hillside that will slip: x in LX, y in LY
LX, LY = (-1.0, 1.4), (-0.7, 1.3)
SLIDE = np.array([0.0, -0.95, -0.85])  # downslope


class ColdOpen(Narrated, m.ThreeDScene):
    def construct(self):
        self.setup_look()
        self.set_camera_orientation(phi=70 * m.DEGREES, theta=-148 * m.DEGREES, zoom=0.66)
        xs, ys = np.linspace(-5, 5, 90), np.linspace(-4, 4, 80)
        X, Y = np.meshgrid(xs, ys, indexing="ij")
        Z = slope(X, Y)
        inside = (X > LX[0]) & (X < LX[1]) & (Y > LY[0]) & (Y < LY[1])
        cols = colormap(((Z + 0.4) / 3.4).ravel(), ["#141b0e", "#1a2513", "#213019", "#2a3820"])
        scar = colormap(np.full(inside.sum(), 0.5), ["#3a2618", "#3a2618"])
        cols[inside.ravel()] = scar  # bare soil hidden under the sliding block
        land = grid_mesh(np.stack([X, Y, Z], -1), cols)
        skirts = m.Group()
        pts = np.stack([X, Y, Z], -1)
        for edge in (pts[0], pts[-1], pts[:, 0], pts[:, -1]):
            bot = edge.copy()
            bot[:, 2] = -0.8
            skirts.add(grid_mesh(np.stack([edge, bot], 1), fill_color="#151a21"))
        bx, by = np.linspace(*LX, 22), np.linspace(*LY, 20)
        BX, BY = np.meshgrid(bx, by, indexing="ij")
        block = grid_mesh(np.stack([BX, BY, slope(BX, BY) + 0.02], -1),
                          colormap(((slope(BX, BY) + 0.4) / 3.4).ravel(), ["#141b0e", "#1a2513", "#213019", "#2a3820"]))
        rng = np.random.default_rng(11)
        trees, on_block = m.Group(), m.Group()
        for _ in range(60):
            x, y = rng.uniform(-4.4, 4.4), rng.uniform(-1.2, 3.6)
            z = float(slope(x, y))
            t = m.Group(cyl([x, y, z + 0.1], 0.03, 0.2, "#5a4330", res=6),
                        sphere([x, y, z + 0.34], 0.17, "#1d4426", res=8))
            if LX[0] + 0.1 < x < LX[1] - 0.1 and LY[0] + 0.1 < y < LY[1] - 0.1:
                if abs(x - 0.2) < 0.35 and abs(y - 0.3) < 0.35:
                    continue
                on_block.add(t)
            else:
                trees.add(t)
        # village at the foot of the slope
        houses = m.Group()
        for hx, hy in [(-2.6, -3.0), (-1.6, -3.3), (-0.5, -3.1), (0.7, -3.35), (1.8, -3.05), (2.9, -3.3)]:
            hz = float(slope(hx, hy))
            houses.add(m.Group(box3d([0.42, 0.34, 0.28], "#a8a294", center=(hx, hy, hz + 0.14)),
                               box3d([0.48, 0.4, 0.06], "#9b4a3a", center=(hx, hy, hz + 0.31))))
        self.play(m.FadeIn(land), m.FadeIn(skirts), m.FadeIn(block),
                  m.LaggedStart(*[m.FadeIn(t, shift=0.2 * m.OUT) for t in [*trees, *on_block]], lag_ratio=0.01, run_time=1.6),
                  m.LaggedStart(*[m.FadeIn(h, shift=0.15 * m.OUT) for h in houses], lag_ratio=0.1, run_time=1.2))
        self.begin_ambient_camera_rotation(rate=0.018)

        title = serif("Node SLD2", 50).to_edge(m.UP, buff=0.5)
        sub = label("how a machine feels the ground move", 24, DIM).next_to(title, m.DOWN, buff=0.15)
        self.pin(title, sub)
        drops = m.VGroup()
        for _ in range(90):
            x, y = rng.uniform(-4.5, 4.5), rng.uniform(-3.8, 3.8)
            z0 = rng.uniform(3.2, 5.0)
            drops.add(m.Line([x, y, z0], [x, y, z0 - 0.35], color="#8fb8de", stroke_width=1.6, stroke_opacity=0.7))
        rain = m.AnimationGroup(m.FadeIn(drops), drops.animate(rate_func=m.linear).shift(2.6 * m.IN), run_time=4.0)
        self.line(
            "In the mountains, [the monsoon] pours water onto steep slopes, week after week. "
            "Most of the time the hillside holds. [But sometimes it doesn't.]",
            m.AnimationGroup(m.FadeIn(title), m.FadeIn(sub), rain),
            m.AnimationGroup(m.FadeOut(drops), m.Wait(0.4)),
        )
        nx, ny = 0.2, 0.3
        nz = float(slope(nx, ny))
        base = np.array([nx, ny, nz])
        pole = m.Line3D(base, base + [0, 0, 1.3], thickness=0.04, color="#cfd6df")
        head = box3d([0.44, 0.34, 0.3], "#c9ced6", center=base + [0, 0, 1.38], roughness=0.4)
        glow = sphere(base + [0, 0, 1.66], 0.12, ORANGE)
        node = m.Group(pole, head, glow)
        top = m.ValueTracker(0)
        tg = billboard(self, label("SLD2", 26, ORANGE), lambda: base + top.get_value() * SLIDE + [0, 0, 2.35])
        self.play(m.FadeOut(title), m.FadeOut(sub), run_time=0.6)
        self.line(
            "Disaster Sentinel's landslide node, [S L D two,] is planted right in the slope. "
            "If the ground starts to slide, [it slides with it.]",
            m.AnimationGroup(m.GrowFromPoint(pole, base), m.FadeIn(head), m.GrowFromCenter(glow), m.FadeIn(tg)),
            m.Flash(glow.get_center(), color=ORANGE, flash_radius=0.5),
        )
        moving = m.Group(block, on_block)
        leaned = node.copy().shift(SLIDE).rotate(14 * m.DEGREES, axis=m.RIGHT, about_point=base + SLIDE)
        self.line(
            "And as the block of earth creeps downhill, the node [leans over,] a few degrees at a time. "
            "That lean is exactly [what it's built to feel.]",
            m.AnimationGroup(moving.animate(rate_func=m.smooth).shift(SLIDE), m.Transform(node, leaned, rate_func=m.smooth),
                             top.animate(rate_func=m.smooth).set_value(1.0), run_time=3.2),
            m.Indicate(glow, color=YELLOW, scale_factor=1.6),
        )
        self.line(
            "In this episode we'll open it up: [why slopes fail,] [how a chip feels gravity,] [how a blade measures water in the soil,] "
            "and how three numbers become [one decision.]",
            m.Indicate(glow, color=YELLOW, scale_factor=1.5),
            m.Wait(0.1), m.Wait(0.1), m.Wait(0.1),
        )
        self.stop_ambient_camera_rotation()
        shade = m.FullScreenRectangle(fill_color=BG, fill_opacity=0.85, stroke_width=0)
        card = section_title("NODE SLD2", "How a machine feels the ground move", color=ORANGE).move_to(m.ORIGIN)
        self.pin(shade, card)
        self.play(m.FadeIn(shade), m.FadeIn(card, shift=0.2 * m.UP), run_time=1.2)
        self.wait(1.6)
        self.clear_all(1.0)
        self.wait(0.3)
