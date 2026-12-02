"""Part 2 · Scene 2 — learning normal: 48 hours of readings, the bell curve, mean and sigma."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from common import *

MU, SD = 520.0, 30.0


def history(n=480, seed=7):
    rng = np.random.default_rng(seed)
    t = np.linspace(0, 48, n)
    x = 14 * np.sin(2 * np.pi * t / 24 + 0.6) + rng.standard_normal(n) * 24
    x = (x - x.mean()) / x.std(ddof=1) * SD + MU  # exactly mean 520, sigma 30
    return t, x


class Baseline(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        t, x = history()

        # 48-hour time series
        ax = m.Axes(x_range=[0, 48, 6], y_range=[420, 620, 50], x_length=7.8, y_length=3.4,
                    axis_config={"color": DIM, "stroke_width": 2, "include_tip": False},
                    x_axis_config={"include_numbers": True, "font_size": 24}, y_axis_config={"include_numbers": True, "font_size": 24}).move_to([-1.95, 0.95, 0])
        xl = label("hours since the node switched on", 20, DIM).next_to(ax.x_axis, m.DOWN, buff=0.42)
        yl = label("distance (cm)", 20, DIM).next_to(ax.y_axis.get_top(), m.RIGHT, buff=0.2)
        k = m.ValueTracker(2)
        path = m.always_redraw(lambda: m.VMobject(stroke_color=BLUE, stroke_width=2).set_points_as_corners(
            [ax.c2p(t[i], x[i]) for i in range(max(2, int(k.get_value())))]))
        learn = m.always_redraw(lambda: label(f"learning…  {t[min(len(t) - 1, int(k.get_value()))]:.0f} h / 48 h", 22, YELLOW).move_to([-1.95, 3.25, 0]))
        self.play(m.Create(ax), m.FadeIn(xl), m.FadeIn(yl), run_time=1.0)
        self.add(path, learn)
        self.line(
            "For its first 48 hours, the node only listens. It records every reading, and builds a picture of [normal.]",
            k.animate(run_time=5.0, rate_func=m.linear).set_value(len(t)),
        )
        self.remove(learn)

        # histogram on the right, sideways, sharing the y scale
        bins = np.arange(430, 615, 10)
        counts = np.histogram(x, bins=bins)[0]
        scale = 2.6 / counts.max()
        x0 = ax.c2p(48, 0)[0] + 0.5
        frac = m.ValueTracker(0)

        def bars():
            n = int(frac.get_value() * len(x))
            c = np.histogram(x[:n], bins=bins)[0] if n else np.zeros(len(bins) - 1)
            g = m.VGroup()
            for b0, cnt in zip(bins[:-1], c):
                if cnt == 0:
                    continue
                y0, y1 = ax.c2p(0, b0)[1], ax.c2p(0, b0 + 10)[1]
                g.add(m.Rectangle(width=cnt * scale, height=(y1 - y0) * 0.92, stroke_width=0, fill_color=BLUE, fill_opacity=0.55)
                      .move_to([x0 + cnt * scale / 2, (y0 + y1) / 2, 0]))
            return g

        hist = m.always_redraw(bars)
        self.add(hist)
        pdf = lambda v: np.exp(-((v - MU) ** 2) / (2 * SD**2)) / (SD * np.sqrt(2 * np.pi)) * len(x) * 10 * scale
        bell = m.VMobject(stroke_color=TEAL, stroke_width=3.5).set_points_smoothly([[x0 + pdf(v), ax.c2p(0, v)[1], 0] for v in np.linspace(425, 615, 60)])
        self.line(
            "Stack those readings up, and a shape appears: [a bell curve.] Most readings sit near the middle. Big departures are rare.",
            m.AnimationGroup(frac.animate(run_time=3.0).set_value(1.0), m.Succession(m.Wait(2.6), m.Create(bell, run_time=1.4))),
        )

        # the mean
        mu_line = m.DashedLine(ax.c2p(0, MU), [x0 + 2.45, ax.c2p(0, MU)[1], 0], color=YELLOW, stroke_width=3)
        mu_l = m.MathTex(r"\mu = 520", font_size=32, color=YELLOW).next_to(mu_line.get_end(), m.RIGHT, buff=0.12).shift(0.28 * m.DOWN)
        f_mu = m.MathTex(r"\mu = \frac{1}{n}\sum_{i=1}^{n} x_i", font_size=40, color=YELLOW).move_to([-3.3, -2.25, 0])
        self.line(
            "The middle is [the mean, mu:] add all the readings, and divide by how many there are. Here, [520 centimetres.]",
            m.AnimationGroup(m.Create(mu_line), m.Write(f_mu)),
            m.FadeIn(mu_l),
        )

        # sigma
        idx = np.arange(5, len(t), 24)
        devs = m.VGroup(*[m.Line(ax.c2p(t[i], MU), ax.c2p(t[i], x[i]), color=ORANGE, stroke_width=2.5) for i in idx])
        f_sd = m.MathTex(r"\sigma = \sqrt{\frac{1}{n-1}\sum_{i=1}^{n} (x_i-\mu)^2}", font_size=38, color=ORANGE).move_to([2.6, -2.25, 0])
        sd_arrow = m.DoubleArrow([x0 + 2.6, ax.c2p(0, MU)[1], 0], [x0 + 2.6, ax.c2p(0, MU + SD)[1], 0], buff=0, color=ORANGE, stroke_width=3, max_tip_length_to_length_ratio=0.25)
        sd_l = m.MathTex(r"\sigma = 30", font_size=30, color=ORANGE).next_to(sd_arrow, m.RIGHT, buff=0.1).shift(0.18 * m.UP)
        self.line(
            "The spread is [the standard deviation, sigma.] Roughly, the typical distance of a reading from the mean. "
            "Here, [30 centimetres.]",
            m.AnimationGroup(m.LaggedStart(*[m.Create(d) for d in devs], lag_ratio=0.1, run_time=1.6), m.Write(f_sd)),
            m.AnimationGroup(m.GrowFromCenter(sd_arrow), m.FadeIn(sd_l)),
        )
        self.clear_all(0.8)

        # 68-95-99.7
        ax2 = m.Axes(x_range=[-4, 4, 1], y_range=[0, 0.62, 0.1], x_length=10, y_length=4.0,
                     axis_config={"color": DIM, "stroke_width": 2, "include_tip": False}, y_axis_config={"include_ticks": False},
                     x_axis_config={"include_ticks": True}).move_to([0, 0.25, 0])
        ticks = m.VGroup(*[m.MathTex(t_, font_size=26, color=DIM).next_to(ax2.c2p(i, 0), m.DOWN, buff=0.18)
                           for i, t_ in zip(range(-3, 4), [r"\mu-3\sigma", r"\mu-2\sigma", r"\mu-\sigma", r"\mu", r"\mu+\sigma", r"\mu+2\sigma", r"\mu+3\sigma"])])
        phi = lambda z: np.exp(-z * z / 2) / np.sqrt(2 * np.pi)
        curve = ax2.plot(phi, x_range=[-4, 4], color=TEAL, stroke_width=3.5)
        a1 = ax2.get_area(curve, x_range=[-1, 1], color=TEAL, opacity=0.45)
        a2 = ax2.get_area(curve, x_range=[-2, 2], color=TEAL, opacity=0.25)
        a3 = ax2.get_area(curve, x_range=[-3, 3], color=TEAL, opacity=0.12)
        ax2.y_axis.set_opacity(0)

        def span(z, y, txt, op):
            ar = m.DoubleArrow(ax2.c2p(-z, y), ax2.c2p(z, y), buff=0, color=TEAL, stroke_width=3, max_tip_length_to_length_ratio=0.04, stroke_opacity=op)
            return m.VGroup(ar, label(txt, 24, INK).next_to(ax2.c2p(z, y), m.RIGHT, buff=0.15))

        p1, p2, p3 = span(1, 0.45, "68%", 1), span(2, 0.51, "95%", 0.8), span(3, 0.57, "99.7%", 0.6)
        self.play(m.Create(ax2), m.Create(curve), m.FadeIn(ticks), run_time=1.2)
        self.line(
            "For a bell curve, about [68 percent] of readings fall within one sigma of the mean, [95 percent within two,] "
            "and [99.7 percent within three.]",
            m.AnimationGroup(m.FadeIn(a1), m.GrowFromCenter(p1)),
            m.AnimationGroup(m.FadeIn(a2), m.GrowFromCenter(p2)),
            m.AnimationGroup(m.FadeIn(a3), m.GrowFromCenter(p3)),
        )
        ruler = label("σ is a ruler for surprise", 30, YELLOW).move_to([0, 3.35, 0])
        tails = m.VGroup(ax2.get_area(curve, x_range=[2, 4], color=ORANGE, opacity=0.8), ax2.get_area(curve, x_range=[-4, -2], color=ORANGE, opacity=0.8))
        self.line(
            "So sigma becomes [a ruler for surprise.] Two sigmas away happens [about one time in twenty.] Three sigmas, about three times in a thousand.",
            m.FadeIn(ruler, shift=0.2 * m.DOWN),
            m.FadeIn(tails),
        )
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
