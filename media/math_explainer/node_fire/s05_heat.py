"""Node FIR3 · Scene 5 — feeling the heat: BME280 oversampling, the IIR filter, the heat score, sanity checks."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from nodes_common import *


class Heat(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        cfg = m.VGroup(mono("bme.setSampling(NORMAL,", 22, TEAL), mono("  temp  × 2,  pressure × 16,  humidity × 1,", 22, INK),
                       mono("  FILTER_X16,  standby 500 ms)", 22, INK)).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.12).move_to([0, 2.5, 0])
        self.line(
            "The third layer is heat, from the same B M E two eighty. But the fire node [sets it up more carefully,] with two kinds of smoothing.",
            m.FadeIn(cfg, shift=0.15 * m.DOWN),
        )
        ov = m.MathTex(r"\text{oversample}\times 16:\ \ \sigma \to \frac{\sigma}{\sqrt{16}} = \frac{\sigma}{4}", font_size=40, color=YELLOW).move_to([0, 1.0, 0])
        self.line(
            "First, [oversampling.] The sensor measures pressure sixteen times and averages them. As we saw with the rain sensor, "
            "averaging n readings shrinks the noise by the square root of n: [four times less noise.]",
            m.Indicate(cfg[1], color=YELLOW),
            m.Write(ov),
        )
        self.clear_all(0.7)

        ax = m.Axes(x_range=[0, 80, 10], y_range=[25, 55, 10], x_length=8.6, y_length=3.4,
                    axis_config={"color": DIM, "stroke_width": 2, "include_tip": False},
                    x_axis_config={"include_numbers": True, "font_size": 22}, y_axis_config={"include_numbers": True, "font_size": 22}).move_to([-1.2, 0.6, 0])
        xl = label("sample number", 20, DIM).next_to(ax.x_axis, m.DOWN, buff=0.4)
        yl = label("temperature (°C)", 20, DIM).next_to(ax.y_axis.get_top(), m.UP, buff=0.15).shift(0.6 * m.RIGHT)
        x = np.where(np.arange(81) < 10, 30.0, 50.0)
        y = np.zeros(81)
        y[0] = 30
        for n in range(1, 81):
            y[n] = y[n - 1] + (x[n] - y[n - 1]) / 16
        raw = m.VMobject(stroke_color=RED, stroke_width=3).set_points_as_corners([ax.c2p(i, v) for i, v in enumerate(x)])
        filt = m.VMobject(stroke_color=TEAL, stroke_width=4).set_points_as_corners([ax.c2p(i, v) for i, v in enumerate(y)])
        rl = label("sudden heat", 20, RED).next_to(ax.c2p(14, 50), m.UP, buff=0.1)
        fl = label("filtered", 20, TEAL).next_to(ax.c2p(50, y[50]), m.DOWN, buff=0.2)
        eq = m.MathTex(r"y_n = y_{n-1} + \frac{x_n - y_{n-1}}{16}", font_size=36, color=TEAL).move_to([4.25, 2.6, 0])
        self.play(m.Create(ax), m.FadeIn(xl), m.FadeIn(yl), run_time=0.8)
        self.line(
            "Second, [a smoothing filter.] Each new reading only moves the output [one sixteenth of the way] towards the new value.",
            m.AnimationGroup(m.Create(raw), m.FadeIn(rl)),
            m.AnimationGroup(m.Write(eq), m.Create(filt, run_time=2.4), m.FadeIn(fl)),
        )
        k63 = 26
        mk = m.VGroup(m.DashedLine(ax.c2p(k63, 25), ax.c2p(k63, y[k63]), color=YELLOW, stroke_width=2), m.Dot(ax.c2p(k63, y[k63]), color=YELLOW, radius=0.07))
        t63 = m.MathTex(r"1 - \left(\tfrac{15}{16}\right)^{16} \approx 64\%", font_size=32, color=YELLOW).move_to([4.25, 1.4, 0])
        why = label("one hot gust can't fool it · a real fire keeps pushing", 20, DIM).move_to([3.0, -2.0, 0])
        self.line(
            "After sixteen samples, it has covered about [64 percent] of a sudden jump. A single hot gust gets smoothed away, "
            "but [a real fire keeps pushing,] and the filtered temperature climbs.",
            m.AnimationGroup(m.Create(mk), m.Write(t63)),
            m.FadeIn(why),
        )
        self.clear_all(0.7)

        nl = m.NumberLine(x_range=[20, 80, 10], length=9.0, color=DIM, include_numbers=True, font_size=22).move_to([0, 1.5, 0])
        ul = label("°C", 20, DIM).next_to(nl, m.RIGHT, buff=0.2)
        z0 = m.VGroup(m.Line(nl.n2p(20), nl.n2p(30), color=GREEN, stroke_width=10), m.Line(nl.n2p(30), nl.n2p(70), color=ORANGE, stroke_width=10),
                      m.Line(nl.n2p(70), nl.n2p(80), color=RED, stroke_width=10)).shift(0.22 * m.UP)
        zl = m.VGroup(label("score 0", 20, GREEN).next_to(z0[0], m.UP, buff=0.12), label("rises linearly", 20, ORANGE).next_to(z0[1], m.UP, buff=0.12),
                      label("score 1", 20, RED).next_to(z0[2], m.UP, buff=0.12))
        form = m.MathTex(r"L_3 = \operatorname{clip}\!\left(\frac{T - 30}{40},\ 0,\ 1\right)", font_size=40, tex_to_color_map={"T": RED}).move_to([0, -0.2, 0])
        ex = m.MathTex(r"T = 50\,^\circ\text{C}:\ \ \frac{50 - 30}{40} = 0.5", font_size=38, color=YELLOW).move_to([0, -1.2, 0])
        self.play(m.Create(nl), m.FadeIn(ul), run_time=0.7)
        self.line(
            "The heat score is simple: zero up to [30 degrees,] rising steadily to one [at 70.] At [50 degrees,] near a fire, it's one half.",
            m.AnimationGroup(m.Create(z0[0]), m.FadeIn(zl[0]), m.Write(form)),
            m.AnimationGroup(m.Create(z0[1]), m.Create(z0[2]), m.FadeIn(zl[1]), m.FadeIn(zl[2])),
            m.Write(ex),
        )
        sane = label("sanity filter: keep −20…85 °C and 800…1100 hPa · if no sensor: 26.5 °C, 990 hPa · BMP280 accepted as a backup", 18, DIM).move_to([0, -2.0, 0])
        self.line(
            "The firmware also [throws away impossible readings,] and if the weather sensor is missing, it can fall back to [a cheaper cousin,] the B M P two eighty, which has no humidity.",
            m.FadeIn(sane),
            m.Indicate(sane, color=YELLOW, scale_factor=1.03),
        )
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
