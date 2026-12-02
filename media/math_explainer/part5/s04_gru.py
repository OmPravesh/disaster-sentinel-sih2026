"""Part 5 · Scene 4 — the GRU equations (PyTorch's form), the blend, real gate values and parameter count."""
import json
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from common import *

D = json.loads((pathlib.Path(__file__).resolve().parent / "gru_data.json").read_text())


class GRUMath(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        eq = m.VGroup(
            m.MathTex(r"\mathbf{r} = \sigma\big(W_r\mathbf{x}_t + U_r\mathbf{h}_{t-1} + \mathbf{b}_r\big)", font_size=38, color=ORANGE),
            m.MathTex(r"\mathbf{z} = \sigma\big(W_z\mathbf{x}_t + U_z\mathbf{h}_{t-1} + \mathbf{b}_z\big)", font_size=38, color=PINK),
            m.MathTex(r"\mathbf{n} = \tanh\big(W_n\mathbf{x}_t + \mathbf{r}\odot(U_n\mathbf{h}_{t-1}) + \mathbf{b}_n\big)", font_size=38, color=TEAL),
            m.MathTex(r"\mathbf{h}_t = (1-\mathbf{z})\odot\mathbf{n} + \mathbf{z}\odot\mathbf{h}_{t-1}", font_size=44, color=YELLOW),
        ).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.42).move_to([-1.2, 0.75, 0])
        tags = m.VGroup(label("reset gate", 26, ORANGE), label("update gate", 26, PINK), label("candidate", 26, TEAL), label("new memory", 26, YELLOW))
        for t, e in zip(tags, eq):
            t.next_to(e, m.RIGHT, buff=0.4).align_to([4.6, 0, 0], m.LEFT)
        self.line(
            "Here's one step of a G R U, written exactly as the project's PyTorch model computes it. First, [the reset gate,] r. "
            "It's a sigmoid, so each of its 64 values is between zero and one: it decides [how much of the old memory to use,] when imagining something new.",
            m.AnimationGroup(m.Write(eq[0]), m.FadeIn(tags[0])),
            m.Indicate(eq[0], color=ORANGE, scale_factor=1.03),
        )
        self.line(
            "Then [the update gate,] z. It decides how much of the old memory to keep.",
            m.AnimationGroup(m.Write(eq[1]), m.FadeIn(tags[1])),
        )
        self.line(
            "The candidate, n, is a fresh idea, built from the new input, [and the reset part of the old memory,] squashed by tanh.",
            m.AnimationGroup(m.Write(eq[2]), m.FadeIn(tags[2])),
        )
        self.line(
            "Finally, the new memory is a blend: [one minus z of the new idea, plus z of the old memory.]",
            m.AnimationGroup(m.Write(eq[3]), m.FadeIn(tags[3])),
        )
        self.play(m.VGroup(eq, tags).animate.scale(0.75).move_to([0, 2.3, 0]), run_time=0.8)

        nl = m.NumberLine(x_range=[0, 1, 0.25], length=8.0, color=DIM).move_to([0, -0.9, 0])
        ln = m.VGroup(m.Dot(nl.n2p(0), color=TEAL, radius=0.1), m.MathTex(r"\mathbf{n}\ \text{(new)}", font_size=30, color=TEAL).next_to(nl.n2p(0), m.DOWN, buff=0.25))
        lh = m.VGroup(m.Dot(nl.n2p(1), color=BLUE, radius=0.1), m.MathTex(r"\mathbf{h}_{t-1}\ \text{(old)}", font_size=30, color=BLUE).next_to(nl.n2p(1), m.DOWN, buff=0.25))
        z = m.ValueTracker(0.5)
        pt = m.always_redraw(lambda: m.Dot(nl.n2p(z.get_value()), color=YELLOW, radius=0.13))
        zr = m.always_redraw(lambda: m.MathTex(f"z = {z.get_value():.2f}", font_size=34, color=PINK).next_to(nl.n2p(z.get_value()), m.UP, buff=0.3))
        self.add(nl, ln, lh, pt, zr)
        self.line(
            "Picture it as a slider. When z is [near one,] the GRU remembers. [Near zero,] it rewrites its memory with the new idea.",
            z.animate(run_time=1.4).set_value(0.95),
            z.animate(run_time=1.6).set_value(0.05),
        )
        zm = np.mean(D["ours"]["z_mean_l0"])
        real = label(f"trained flood GRU · first layer · average z ≈ {zm:.2f}", 24, PINK).move_to([0, -2.1, 0])
        self.line(
            "In the trained flood model, the first layer's update gate sits at [about 0.4 on average.] Each step keeps around forty percent of the old memory, "
            "and takes sixty percent new.",
            m.AnimationGroup(z.animate(run_time=1.4).set_value(zm), m.FadeIn(real)),
        )
        self.clear_all(0.7)

        sizes = m.VGroup(
            m.MathTex(r"W:\ 192\times 6 \qquad U:\ 192\times 64", font_size=40),
            label("three gates × 64 units = 192 rows", 22, DIM),
            m.MathTex(r"2\ \text{GRU layers} + \text{two small heads} = 45\,382 \ \text{learned numbers}", font_size=38, color=YELLOW),
        ).arrange(m.DOWN, buff=0.4).move_to([0, 0.7, 0])
        self.line(
            "The flood model stacks [two GRU layers] of 64 units. The first layer's input weights form [a 192 by 6 matrix:] three gates of 64. "
            "Counting everything, the model holds [45,382 numbers,] all learned in training.",
            m.Wait(0.1),
            m.AnimationGroup(m.Write(sizes[0]), m.FadeIn(sizes[1])),
            m.Write(sizes[2]),
        )
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
