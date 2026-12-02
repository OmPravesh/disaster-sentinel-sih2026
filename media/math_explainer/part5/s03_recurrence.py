"""Part 5 · Scene 3 — recurrence: a hidden state carried through time, and why plain RNN memory fades."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from common import *


class Recurrence(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        net = m.RoundedRectangle(width=2.0, height=1.2, corner_radius=0.14, color=YELLOW, stroke_width=3).move_to([0, 0.6, 0])
        nl = label("network", 24, YELLOW).move_to(net)
        xin = m.MathTex(r"\mathbf{x}_t", font_size=40, color=BLUE).move_to([-3.0, 0.6, 0])
        a_in = m.Arrow(xin.get_right(), net.get_left(), buff=0.15, color=BLUE)
        out = m.MathTex(r"\text{output}", font_size=34).move_to([3.2, 0.6, 0])
        a_out = m.Arrow(net.get_right(), out.get_left(), buff=0.15, color=DIM)
        self.line(
            "A normal network sees one reading at a time. It has [no idea what came before.]",
            m.AnimationGroup(m.FadeIn(net), m.FadeIn(nl), m.FadeIn(xin), m.GrowArrow(a_in), m.GrowArrow(a_out), m.FadeIn(out)),
        )
        loop = m.CurvedArrow(net.get_top() + 0.6 * m.RIGHT, net.get_top() + 0.6 * m.LEFT, angle=np.pi * 1.4, color=PINK, stroke_width=4)
        hl = m.MathTex(r"\mathbf{h}_{t-1}", font_size=34, color=PINK).next_to(loop, m.UP, buff=0.1)
        f = m.MathTex(r"\mathbf{h}_t = \tanh\big(W\mathbf{x}_t + U\mathbf{h}_{t-1} + \mathbf{b}\big)", font_size=44).move_to([0, -1.5, 0])
        self.line(
            "A recurrent network adds [a loop.] At each step, it reads the new input, and also [its own previous state:] "
            "a list of 64 numbers called the hidden state, h.",
            m.Create(loop),
            m.AnimationGroup(m.FadeIn(hl), m.Write(f)),
        )
        self.clear_all(0.7)

        cells = m.VGroup()
        for i in range(10):
            b = m.RoundedRectangle(width=0.82, height=0.82, corner_radius=0.1, color=YELLOW, stroke_width=2.5).move_to([-5.4 + 1.2 * i, 0.9, 0])
            x = m.MathTex(rf"\mathbf{{x}}_{{{i + 1}}}", font_size=26, color=BLUE).next_to(b, m.DOWN, buff=0.45)
            ax_ = m.Arrow(x.get_top(), b.get_bottom(), buff=0.05, color=BLUE, stroke_width=2, max_tip_length_to_length_ratio=0.3)
            cells.add(m.VGroup(b, x, ax_))
        links = m.VGroup(*[m.Arrow(cells[i][0].get_right(), cells[i + 1][0].get_left(), buff=0.03, color=PINK, stroke_width=3, max_tip_length_to_length_ratio=0.35) for i in range(9)])
        tl = label("−90 min  …  now · one reading every 10 minutes", 20, DIM).move_to([0, 2.2, 0])
        self.line(
            "Unroll the loop through time, and you get a chain: [ten steps, ten readings,] and one memory, [passed along] from step to step.",
            m.AnimationGroup(m.LaggedStart(*[m.FadeIn(c, shift=0.1 * m.UP) for c in cells], lag_ratio=0.08), m.FadeIn(tl)),
            m.LaggedStart(*[m.GrowArrow(l_) for l_ in links], lag_ratio=0.1),
        )
        bars = m.VGroup(*[m.Rectangle(width=0.5, height=max(0.02, 1.4 * 0.5**i), stroke_width=0, fill_color=PINK, fill_opacity=0.85)
                          .move_to([-5.4 + 1.2 * i, -1.2, 0], aligned_edge=m.DOWN) for i in range(10)])
        for i, b in enumerate(bars):
            b.align_to([0, -1.85, 0], m.DOWN)
        f2 = m.MathTex(r"0.5^{10} \approx 0.001", font_size=40, color=PINK).move_to([3.6, -0.9, 0])
        bl = label("how much of step 1 survives", 20, DIM).move_to([3.6, -1.5, 0])
        self.line(
            "But plain recurrent networks forget. If each step keeps only half of an old signal, then after ten steps, "
            "[only one part in a thousand] is left.",
            m.AnimationGroup(m.LaggedStart(*[m.GrowFromEdge(b, m.DOWN) for b in bars], lag_ratio=0.12), m.FadeIn(bl), m.Write(f2)),
        )
        gru = label("Gated Recurrent Unit · GRU", 32, YELLOW).move_to([0, -2.45, 0])
        self.line(
            "The fix is to let the network [decide] what to keep, and what to overwrite. That's the gated recurrent unit: [the G R U.]",
            m.Indicate(f2, color=YELLOW),
            m.FadeIn(gru, shift=0.2 * m.UP),
        )
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
