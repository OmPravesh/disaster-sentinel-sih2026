"""Software B · Scene 1 — the JSON arrives at door 5000, and turns into the dashboard on the laptop."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from soft_common import *


class ColdOpen(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        jet = box("Jetson", "web/server.py · door 5000", col=GREEN, w=4.0, h=1.1).move_to([-3.6, 1.8, 0])
        js = terminal(['{ "node_id": "SLD2",', '  "l1_raw": 14.007,', '  "combined_score": 0.76, … }'], width=5.0, title="POST /api/telemetry",
                      colors={0: C_JSON}, size=19).move_to([-3.6, -0.6, 0])
        img = shot("overview_forest_fire", width=6.2).move_to([3.3, 0.3, 0])
        arr = flow_arrow(jet.get_right() + 0.2 * m.DOWN, img.get_left() + 0.6 * m.UP, C_HTTP, sw=4)
        self.line(
            "At the end of part A, a small piece of J S O N [knocked on door five thousand] of the Jetson. "
            "This part is about [what happens next,] and how it becomes [this:] a live dashboard in your browser.",
            m.AnimationGroup(m.FadeIn(jet), m.FadeIn(js, shift=0.15 * m.UP)),
            m.GrowArrow(arr),
            m.FadeIn(img, shift=0.15 * m.LEFT),
        )
        self.clear_all(0.7)
        A = architecture()
        allp = m.VGroup(*A.values()).scale(0.9, about_point=m.ORIGIN).shift(0.12 * m.UP)
        here = ["p2", "laptop", "access", "outputs", "post"]
        for k, v in A.items():
            if k not in here:
                v.set_opacity(0.22)
        tag = label("part B covers the bright parts", 20, YELLOW).move_to([0, -1.95, 0])
        self.play(m.FadeIn(allp), m.FadeIn(tag), run_time=1.0)
        p2c = A["p2"][2]
        self.line(
            "On our architecture map, this part covers the bright pieces: [the web server and its A P I,] [the A I that runs on every packet,] "
            "[the browser on the laptop,] and [the alarms.]",
            m.Indicate(p2c[0], color=YELLOW, scale_factor=1.25),
            m.Indicate(p2c[1], color=YELLOW, scale_factor=1.25),
            m.AnimationGroup(m.Indicate(A["laptop"], color=YELLOW, scale_factor=1.06), m.ShowPassingFlash(A["access"][2].copy().set_stroke(width=7, color=YELLOW), time_width=0.6, run_time=1.2)),
            m.AnimationGroup(m.Indicate(p2c[3], color=YELLOW, scale_factor=1.25), m.Indicate(A["outputs"][1], color=YELLOW, scale_factor=1.1)),
        )
        self.clear_all(0.8)
        card = section_title("THE SOFTWARE · PART B", "From the server to your screen", color=C_HTTP).move_to(m.ORIGIN)
        self.play(m.FadeIn(card, shift=0.2 * m.UP), run_time=1.2)
        self.wait(1.6)
        self.clear_all(1.0)
        self.wait(0.3)
