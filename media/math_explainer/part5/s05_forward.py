"""Part 5 · Scene 5 — our river through the real GRU: min-max scaling, the input matrix, the hidden state step by step."""
import json
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from common import *

D = json.loads((pathlib.Path(__file__).resolve().parent / "gru_data.json").read_text())
NAMES = ["level", "rain total", "rain rate", "pressure", "temp.", "humidity"]


class Forward(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        f = m.MathTex(r"x' = \frac{x - \min}{\max - \min}", font_size=46).move_to([0, 2.3, 0])
        ex = m.MathTex(r"\text{level: } \frac{5.38 - 0.5}{18.5 - 0.5} = 0.27", font_size=40, color=BLUE).move_to([0, 0.7, 0])
        ex2 = label("the range the model saw in training: 0.5 m to 18.5 m", 22, DIM).move_to([0, -0.4, 0])
        self.line(
            "First, every reading is [scaled to between zero and one,] using the range the model saw in training. "
            "Our level of 5.38 metres becomes [0.27.]",
            m.Write(f),
            m.AnimationGroup(m.Write(ex), m.FadeIn(ex2)),
        )
        self.clear_all(0.7)

        rows = np.array(D["ours"]["rows"])
        CS = 0.4
        grid = m.VGroup()
        for i in range(10):
            for j in range(6):
                v = float(rows[i, j])
                col = colormap(np.array([v]), ["#10202c", "#1f6f8b", "#58C4DD", "#F4D35E"])[0]
                sq = m.Square(CS, stroke_color=BG, stroke_width=1.5, fill_color=m.rgb_to_color(col[:3]), fill_opacity=1)
                sq.move_to([-4.5 + j * CS, 2.0 - i * CS, 0])
                grid.add(sq)
        heads = m.VGroup(*[label(n, 18, DIM).rotate(np.pi / 2).next_to(grid[j], m.UP, buff=0.1) for j, n in enumerate(NAMES)])
        tlab = m.VGroup(label("−90 min", 24, DIM).next_to(grid[0], m.LEFT, buff=0.15), label("now", 24, DIM).next_to(grid[54], m.LEFT, buff=0.15))
        cap = m.VGroup()
        self.line(
            "Our last ten readings, ten minutes apart, form a grid: [ten rows, six columns.] "
            "Watch the level column brighten, and the pressure column darken, as the storm builds.",
            m.AnimationGroup(m.LaggedStart(*[m.FadeIn(s, scale=0.6) for s in grid], lag_ratio=0.01, run_time=1.6), m.FadeIn(heads), m.FadeIn(tlab), m.FadeIn(cap)),
        )

        hseq = np.array(D["ours"]["h_seq"])
        HW = 0.105
        def strip(k):
            g = m.VGroup()
            for u in range(64):
                v = float(np.clip((hseq[k, u] + 1) / 2, 0, 1))
                col = colormap(np.array([v]), ["#2b6cb0", "#0b0e13", "#F28DB2"])[0]
                g.add(m.Rectangle(width=HW, height=0.7, stroke_width=0, fill_color=m.rgb_to_color(col[:3]), fill_opacity=1).move_to([-0.6 + u * HW, 0.6, 0]))
            return g

        hlab = label("hidden state h (layer 2) · 64 numbers", 20, PINK).move_to([2.7, 1.35, 0])
        scale = m.VGroup(label("−1", 18, BLUE), label("0", 18, DIM), label("+1", 18, PINK)).arrange(m.RIGHT, buff=0.6).move_to([2.7, -0.1, 0])
        cur = strip(0)
        stepl = m.ValueTracker(1)
        step_t = m.always_redraw(lambda: label(f"step {int(round(stepl.get_value()))} / 10", 24, INK).move_to([2.7, 2.2, 0]))
        hi = m.always_redraw(lambda: m.SurroundingRectangle(m.VGroup(*grid[6 * (int(round(stepl.get_value())) - 1): 6 * int(round(stepl.get_value()))]), color=YELLOW, buff=0.03, stroke_width=3))
        self.add(step_t, hi)
        anims = []
        for k in range(1, 10):
            anims.append(m.AnimationGroup(stepl.animate(run_time=0.01).set_value(k + 1), m.Transform(cur, strip(k), run_time=0.45)))
        self.line(
            "The rows go in [one at a time,] oldest first. After each one, the GRU updates [its 64-number memory.] "
            "Here's the real hidden state of the second layer, step by step.",
            m.AnimationGroup(m.FadeIn(cur), m.FadeIn(hlab), m.FadeIn(scale)),
            m.Succession(*anims, m.Wait(0.2)),
        )
        note = label("each stripe is one learned feature of the storm", 22, DIM).move_to([2.7, -1.0, 0])
        self.line(
            "Nobody told it what each number means. [It invented these features itself,] during training.",
            m.FadeIn(note, shift=0.15 * m.UP),
        )
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
