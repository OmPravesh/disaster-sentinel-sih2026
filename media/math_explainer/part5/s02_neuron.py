"""Part 5 · Scene 2 — the neuron: weighted sum, bias, sigmoid and tanh, and a layer as W x + b."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from common import *


class Neuron(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        xs = [("0.27", "water level"), ("0.10", "rain intensity"), ("0.59", "pressure")]
        ws = ["2.0", "1.5", "-1.0"]
        ins = m.VGroup()
        for i, (v, n) in enumerate(xs):
            c = m.Circle(0.38, color=BLUE, fill_color=CHIP, fill_opacity=1, stroke_width=2.5).move_to([-5.0, 1.6 - 1.3 * i, 0])
            ins.add(m.VGroup(c, m.MathTex(v, font_size=30).move_to(c), label(n, 18, DIM).next_to(c, m.DOWN, buff=0.08)))
        body = m.Circle(0.6, color=YELLOW, fill_color=CHIP, fill_opacity=1, stroke_width=3).move_to([-1.2, 0.3, 0])
        sig_t = m.MathTex(r"\Sigma", font_size=44, color=YELLOW).move_to(body)
        wires = m.VGroup(*[m.Line(ins[i][0].get_right(), body.get_left() + 0.1 * (1 - i) * m.UP, color=DIM, stroke_width=3) for i in range(3)])
        wl = m.VGroup(*[m.MathTex(rf"w = {w}", font_size=26, color=ORANGE).move_to(wires[i].get_start() + np.array([0.75, 0.42 if i < 2 else -0.42, 0])) for i, w in enumerate(ws)])
        self.play(m.FadeIn(ins), run_time=0.6)
        self.line(
            "Neural networks are built from a tiny unit: [the neuron.] It takes numbers in, [multiplies each one by a weight,] and adds them up, plus a bias.",
            m.AnimationGroup(m.FadeIn(body), m.Write(sig_t)),
            m.AnimationGroup(m.Create(wires), m.FadeIn(wl)),
        )
        calc = m.MathTex(r"2.0(0.27) + 1.5(0.10) - 1.0(0.59) + 0.1 = 0.20", font_size=34).move_to([2.1, 2.7, 0])
        self.line("For example: [two times 0.27, plus 1.5 times 0.10, minus 0.59, plus a bias of 0.1, gives 0.20.]", m.Write(calc))
        act = m.RoundedRectangle(width=1.4, height=1.0, corner_radius=0.12, color=PINK, stroke_width=3).move_to([1.2, 0.3, 0])
        act_t = m.MathTex(r"\sigma", font_size=44, color=PINK).move_to(act)
        a1 = m.Arrow(body.get_right(), act.get_left(), buff=0.1, color=DIM, stroke_width=3)
        outv = m.MathTex(r"\sigma(0.20) = 0.55", font_size=34, color=PINK).move_to([4.2, 0.3, 0])
        a2 = m.Arrow(act.get_right(), outv.get_left(), buff=0.15, color=DIM, stroke_width=3)
        self.line(
            "Then the total passes through [a squashing function,] and that's the neuron's output: [0.55.]",
            m.AnimationGroup(m.GrowArrow(a1), m.Create(act), m.Write(act_t)),
            m.AnimationGroup(m.GrowArrow(a2), m.Write(outv)),
        )
        self.clear_all(0.7)

        def mini(cx, f, lo, hi, col, name, rng):
            ax = m.Axes(x_range=[-5, 5, 5], y_range=[lo, hi, 1], x_length=4.6, y_length=2.6,
                        axis_config={"color": DIM, "stroke_width": 2, "include_tip": False},
                        y_axis_config={"include_numbers": True, "font_size": 24}).move_to([cx, 0.5, 0])
            curve = ax.plot(f, x_range=[-5, 5], color=col, stroke_width=4)
            t = m.VGroup(m.MathTex(name, font_size=40, color=col), label(rng, 22, DIM)).arrange(m.DOWN, buff=0.12).next_to(ax, m.UP, buff=0.2)
            return m.VGroup(ax, curve, t)

        s = mini(-3.2, lambda x: 1 / (1 + np.exp(-x)), 0, 1, PINK, r"\sigma(x) = \frac{1}{1+e^{-x}}", "between 0 and 1 · a dial")
        t = mini(3.2, np.tanh, -1, 1, TEAL, r"\tanh(x)", "between −1 and 1")
        self.line(
            "Two squashers matter today. [The sigmoid,] which we met in part two, outputs between zero and one, like a dial. "
            "And [tanh,] which outputs between minus one and one.",
            m.AnimationGroup(m.Create(s[0]), m.Create(s[1]), m.FadeIn(s[2])),
            m.AnimationGroup(m.Create(t[0]), m.Create(t[1]), m.FadeIn(t[2])),
        )
        self.clear_all(0.7)
        layer = m.MathTex(r"\mathbf{h} = \sigma\big(\, W\,\mathbf{x} + \mathbf{b} \,\big)", font_size=60).move_to([0, 1.0, 0])
        dims = m.MathTex(r"W:\ 64\times 6 \qquad \mathbf{x}:\ 6 \qquad \mathbf{b},\ \mathbf{h}:\ 64", font_size=36, color=DIM).move_to([0, -0.4, 0])
        self.line(
            "Put 64 neurons side by side, and the whole layer becomes [one matrix multiplication:] W times x, plus b. "
            "[Every number in W and b is learned] from data.",
            m.Write(layer),
            m.FadeIn(dims, shift=0.2 * m.UP),
        )
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
