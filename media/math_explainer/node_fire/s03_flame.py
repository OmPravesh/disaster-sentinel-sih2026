"""Node FIR3 · Scene 3 — seeing fire: Planck & Wien, the KY-026's infrared band, inverted output, mapping, comparator."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from nodes_common import *

H, C, K = 6.626e-34, 2.998e8, 1.381e-23


def planck(lam_um, T):
    lam = lam_um * 1e-6
    return 1.0 / (lam**5 * (np.exp(H * C / (lam * K * T)) - 1.0))


class Flame(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        # log-wavelength axis: x = log10(λ / µm)
        ax = m.Axes(x_range=[-0.6, 1.3, 0.5], y_range=[0, 1.1, 0.5], x_length=9.4, y_length=3.6,
                    axis_config={"color": DIM, "stroke_width": 2, "include_tip": False, "include_ticks": False}).move_to([0.2, 0.55, 0])
        ticks = m.VGroup(*[label(t, 22, DIM).next_to(ax.c2p(np.log10(v), 0), m.DOWN, buff=0.15) for v, t in [(0.3, "0.3"), (1, "1"), (3, "3"), (10, "10")]])
        xl = label("wavelength (micrometres, log scale)", 20, DIM).next_to(ax.x_axis, m.DOWN, buff=0.5)
        yl = label("brightness (each curve scaled to its peak)", 20, DIM).next_to(ax.y_axis.get_top(), m.UP, buff=0.15).shift(1.5 * m.RIGHT)
        vis = m.Rectangle(width=ax.c2p(np.log10(0.75), 0)[0] - ax.c2p(np.log10(0.38), 0)[0], height=3.6, stroke_width=0, fill_color="#8a7fd9", fill_opacity=0.12)
        vis.move_to([(ax.c2p(np.log10(0.38), 0)[0] + ax.c2p(np.log10(0.75), 0)[0]) / 2, ax.c2p(0, 0.55)[1], 0])
        vis_l = label("visible", 18, "#a99ff0").next_to(vis.get_bottom(), m.UP, buff=0.12)
        self.play(m.Create(ax), m.FadeIn(ticks), m.FadeIn(xl), m.FadeIn(yl), m.FadeIn(vis), m.FadeIn(vis_l), run_time=1.0)

        def curve(T, col):
            xs = np.linspace(-0.6, 1.3, 220)
            ys = planck(10**xs, T)
            ys = ys / ys.max()
            return m.VMobject(stroke_color=col, stroke_width=3.5).set_points_smoothly([ax.c2p(x, y) for x, y in zip(xs, ys)])

        sun, flame, room = curve(5778, YELLOW), curve(1500, ORANGE), curve(300, BLUE)
        law = m.MathTex(r"\lambda_{\text{peak}} = \frac{2898\ \mu\text{m}\cdot\text{K}}{T}", font_size=36).move_to([4.3, 3.2, 0])
        self.line(
            "Everything warm glows. The hotter it is, the shorter the wavelength where it glows brightest. That's [Wien's law:] "
            "the peak wavelength is 2898 micrometre-kelvins, divided by the temperature.",
            m.Write(law),
        )
        pk = lambda T, col, name: m.VGroup(m.Dot(ax.c2p(np.log10(2898 / T), 1.0), color=col, radius=0.07),
                                           label(f"{name} · {2898 / T:.2f} µm", 18, col).next_to(ax.c2p(np.log10(2898 / T), 1.0), m.UP, buff=0.12))
        p_sun, p_flame, p_room = pk(5778, YELLOW, "Sun 5778 K"), pk(1500, ORANGE, "flame 1500 K"), pk(300, BLUE, "room 300 K")
        p_room[1].shift(0.35 * m.RIGHT)
        self.line(
            "[The Sun, at 5,800 kelvin,] peaks right in visible light. [A wood flame, around 1,500 kelvin,] peaks near two micrometres, in the infrared. "
            "[And a room, at 300 kelvin,] glows far out, near ten.",
            m.AnimationGroup(m.Create(sun), m.FadeIn(p_sun)),
            m.AnimationGroup(m.Create(flame), m.FadeIn(p_flame)),
            m.AnimationGroup(m.Create(room), m.FadeIn(p_room)),
        )
        band = m.Rectangle(width=ax.c2p(np.log10(1.1), 0)[0] - ax.c2p(np.log10(0.76), 0)[0], height=ax.c2p(0, 0.82)[1] - ax.c2p(0, 0)[1], stroke_color=RED, stroke_width=2, fill_color=RED, fill_opacity=0.22)
        band.move_to([(ax.c2p(np.log10(0.76), 0)[0] + ax.c2p(np.log10(1.1), 0)[0]) / 2, ax.c2p(0, 0.41)[1], 0])
        band_l = label("KY-026 sees 0.76–1.1 µm", 20, RED).move_to([-3.0, 2.9, 0])
        planck_f = m.MathTex(r"B(\lambda, T) \propto \frac{1}{\lambda^{5}}\,\frac{1}{e^{hc/\lambda k T} - 1}", font_size=30, color=DIM).move_to([4.3, 3.2, 0])
        self.line(
            "The flame sensor looks through [a narrow infrared window,] just past red, from 0.76 to 1.1 micrometres. "
            "A flame pours out light there, while a dark forest at night gives almost none. The full curve is [Planck's law.]",
            m.AnimationGroup(m.FadeIn(band), m.FadeIn(band_l)),
            m.AnimationGroup(m.FadeOut(law), m.Write(planck_f)),
        )
        self.clear_all(0.7)

        # light → transistor → voltage → number
        ir = m.VGroup(*[m.Arrow([-6.0 + 0.0 * k, 1.6 - 0.35 * k, 0], [-3.5, 0.9 - 0.1 * k, 0], buff=0, color=RED, stroke_width=3) for k in range(4)])
        pt = m.VGroup(m.Circle(0.45, color=INK, stroke_width=3, fill_color=CHIP, fill_opacity=1).move_to([-3.0, 0.7, 0]),
                      label("photo-\ntransistor", 18, DIM).move_to([-3.0, -0.2, 0]))
        flow = m.MathTex(r"\text{more IR} \Rightarrow \text{more current} \Rightarrow \text{lower voltage on AO}", font_size=34).move_to([1.6, 2.3, 0])
        self.play(m.FadeIn(pt), run_time=0.6)
        self.line(
            "Inside is [a photo-transistor.] Infrared light frees electrons inside it, so [more light means more current.] "
            "On this module, that current pulls the output down: [more fire, lower voltage.]",
            m.Indicate(pt[0], color=RED),
            m.LaggedStart(*[m.GrowArrow(a) for a in ir], lag_ratio=0.15),
            m.Write(flow),
        )
        nl = m.NumberLine(x_range=[0, 4095, 500], length=9.0, color=DIM).move_to([1.0, 0.6, 0])
        ends = m.VGroup(mono("0", 18, DIM).next_to(nl.n2p(0), m.DOWN, buff=0.25), mono("4095", 18, DIM).next_to(nl.n2p(4095), m.DOWN, buff=0.25))
        t_dark = m.VGroup(mono("~3800–4095", 18, INK), label("no flame", 18, DIM)).arrange(m.DOWN, buff=0.04).next_to(nl.n2p(3950), m.UP, buff=0.15)
        t_fire = m.VGroup(mono("~200–1500", 18, RED), label("flame", 18, RED)).arrange(m.DOWN, buff=0.04).next_to(nl.n2p(850), m.UP, buff=0.15)
        self.play(m.Create(nl), m.FadeIn(ends), run_time=0.7)
        self.line(
            "So on the twelve-bit A D C, a dark, clean scene reads [high, near four thousand,] and a flame drags the reading [down, towards a few hundred.]",
            m.FadeIn(t_dark, shift=0.15 * m.DOWN),
            m.FadeIn(t_fire, shift=0.15 * m.DOWN),
        )
        self.play(*[m.FadeOut(x) for x in (ir, pt, flow)], m.VGroup(nl, ends, t_dark, t_fire).animate.shift(1.0 * m.UP + 1.0 * m.LEFT), run_time=0.8)
        form = m.MathTex(r"L_1 = \operatorname{clip}\!\left(\frac{3700 - N}{3200},\ 0,\ 1\right)", font_size=40, tex_to_color_map={"N": YELLOW}).move_to([0, -0.6, 0])
        ex = m.MathTex(r"N = 900:\ \ \frac{3700 - 900}{3200} = 0.875", font_size=38, color=YELLOW).move_to([0, -1.75, 0])
        self.line(
            "The firmware turns that upside-down reading into a flame score between zero and one: [3700 minus the reading, divided by 3200.] "
            "A reading of 900 gives [0.875.]",
            m.Write(form),
            m.Write(ex),
        )
        self.clear_all(0.7)

        # comparator
        ax2 = m.Axes(x_range=[0, 10, 1], y_range=[0, 4095, 1000], x_length=8.0, y_length=2.6,
                     axis_config={"color": DIM, "stroke_width": 2, "include_tip": False, "include_ticks": False}).move_to([-0.6, 1.4, 0])
        sig = lambda t: 3900 - 3000 / (1 + np.exp(-2.2 * (t - 5)))
        s_curve = ax2.plot(sig, x_range=[0, 10], color=C_ANALOG, stroke_width=3.5)
        thr = m.DashedLine(ax2.c2p(0, 2200), ax2.c2p(10, 2200), color=YELLOW, stroke_width=2.5)
        thr_l = label("threshold set by the blue knob", 18, YELLOW).next_to(ax2.c2p(10, 2200), m.UP, buff=0.08).shift(1.4 * m.LEFT)
        tc = 5 + np.log(3000 / (3900 - 2200) - 1) / (-2.2)
        do = m.VMobject(stroke_color=C_DIGITAL, stroke_width=4).set_points_as_corners([ax2.c2p(0, -800), ax2.c2p(tc, -800), ax2.c2p(tc, -1900), ax2.c2p(10, -1900)])
        do_l = m.VGroup(label("DO", 20, C_DIGITAL).next_to(ax2.c2p(0, -1350), m.LEFT, buff=0.2), label("AO", 20, C_ANALOG).next_to(ax2.c2p(0, 3000), m.LEFT, buff=0.2))
        hl = m.VGroup(label("HIGH", 16, DIM).next_to(ax2.c2p(0.2, -800), m.UP, buff=0.05), label("LOW = flame!", 16, C_DIGITAL).next_to(ax2.c2p(8.4, -1900), m.UP, buff=0.05))
        self.play(m.Create(ax2), run_time=0.6)
        self.line(
            "The module also has [a comparator chip.] It compares the analog signal with a threshold, set by turning the little blue knob, "
            "and flips [the digital pin low] the moment the signal crosses it.",
            m.AnimationGroup(m.Create(s_curve), m.FadeIn(do_l[1]), m.Create(thr), m.FadeIn(thr_l)),
            m.AnimationGroup(m.Create(do), m.FadeIn(do_l[0]), m.FadeIn(hl)),
        )
        rule = m.MathTex(r"\text{DO} = \text{LOW and } N < 3700 \ \Rightarrow\ L_1 \ge 0.5", font_size=36, color=C_DIGITAL).move_to([0, -1.75, 0])
        self.line(
            "If the digital pin says flame, and the analog reading has dropped at all, the firmware [makes sure the flame score is at least one half.] A second opinion, as with the rain sensor.",
            m.Write(rule),
        )
        self.clear_all(0.7)
        warn = m.VGroup(label("but sunlight contains infrared too", 32, YELLOW),
                        label("so the flame sensor alone can't be trusted", 26, INK),
                        label("it gets half the vote, never all of it", 26, DIM)).arrange(m.DOWN, buff=0.35).move_to([0, 0.6, 0])
        self.line(
            "One catch: [sunlight contains infrared too.] A sunbeam through the trees can look like a flame. "
            "That's why this sensor [gets half the vote, never all of it.] We'll see why that matters at the end.",
            m.FadeIn(warn[0], shift=0.2 * m.UP),
            m.AnimationGroup(m.FadeIn(warn[1]), m.FadeIn(warn[2])),
        )
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
