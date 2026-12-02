"""Software A · Scene 1 — four nodes, radio waves, the Jetson hub, and a laptop showing the dashboard."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from soft_common import *


class ColdOpen(Narrated, m.ThreeDScene):
    def construct(self):
        self.setup_look()
        self.set_camera_orientation(phi=62 * m.DEGREES, theta=-100 * m.DEGREES, zoom=0.88)
        self.camera.frame_center = np.array([0.0, 0.6, 0.6])
        floor = m.Square(15, stroke_width=0, fill_color="#10141a", fill_opacity=1)
        nodes = m.Group()
        spots = [(-5.0, 3.2, "FLD1", BLUE), (-1.7, 4.2, "SLD2", ORANGE), (1.7, 4.2, "FIR3", RED), (5.0, 3.2, "POL4", PURPLE)]
        tags = []
        for x, y, name, col in spots:
            pole = m.Line3D([x, y, 0], [x, y, 1.0], thickness=0.03, color="#cfd6df")
            head = box3d([0.32, 0.24, 0.24], "#c9ced6", center=(x, y, 1.08))
            led = sphere([x, y, 1.27], 0.08, col)
            nodes.add(m.Group(pole, head, led))
            tags.append(billboard(self, label(name, 24, col), (x, y, 1.85)))
        hub = jetson_3d((0.0, -0.4, 0.0)).scale(0.8)
        hub_t = billboard(self, label("Jetson Orin Nano · the hub", 24, GREEN), (0.0, -0.4, 1.35))
        lap = laptop_3d((4.3, -2.6, 0.0)).scale(0.7)
        lap_t = billboard(self, label("your laptop", 24, BLUE), (4.3, -2.6, 2.0))
        self.add(floor)
        self.line(
            "Over the last episodes, we followed the hardware: [four nodes] that sense the world, and [a radio] that carries 29 bytes across the hills.",
            m.LaggedStart(*[m.FadeIn(n, shift=0.3 * m.OUT) for n in nodes], *[m.FadeIn(t) for t in tags], lag_ratio=0.1, run_time=2.0),
            m.LaggedStart(*[m.Flash(n[2].get_center(), color=YELLOW, flash_radius=0.4) for n in nodes], lag_ratio=0.2),
        )
        self.begin_ambient_camera_rotation(rate=0.012)
        self.line(
            "This episode is about everything that happens [after the radio:] the software. Every packet lands on [one small computer,] the hub.",
            m.LaggedStart(*[m.ShowPassingFlash(m.Line(np.array([x, y, 1.1]), np.array([0, -0.4, 0.6]), color=col, stroke_width=8), time_width=0.5, run_time=1.4)
                            for x, y, _, col in spots], lag_ratio=0.15),
            m.AnimationGroup(m.FadeIn(hub, shift=0.3 * m.OUT), m.FadeIn(hub_t)),
        )
        link = m.DashedLine([0.8, -0.8, 0.5], [3.7, -2.3, 0.6], color=BLUE, stroke_width=4)
        self.line(
            "And from that hub, the results reach [your laptop's browser,] as a live dashboard, over Wi-Fi.",
            m.AnimationGroup(m.FadeIn(lap, shift=0.3 * m.OUT), m.FadeIn(lap_t), m.Create(link)),
        )
        self.line(
            "In part A: [what the Jetson is,] [how Linux runs our programs,] [how the laptop talks to it,] including S S H, "
            "and [how radio bytes become data.] In part B: the web server, the A P I, and the dashboard itself.",
            m.Indicate(hub_t, color=GREEN, scale_factor=1.1),
            m.Wait(0.1), m.Indicate(lap_t, color=BLUE, scale_factor=1.1), m.Wait(0.1),
        )
        self.stop_ambient_camera_rotation()
        shade = m.FullScreenRectangle(fill_color=BG, fill_opacity=0.85, stroke_width=0)
        card = section_title("THE SOFTWARE · PART A", "From radio waves to a web server", color=GREEN).move_to(m.ORIGIN)
        self.pin(shade, card)
        self.play(m.FadeIn(shade), m.FadeIn(card, shift=0.2 * m.UP), run_time=1.2)
        self.wait(1.6)
        self.clear_all(1.0)
        self.wait(0.3)
