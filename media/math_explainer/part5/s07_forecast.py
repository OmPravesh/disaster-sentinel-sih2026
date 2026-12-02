"""Part 5 · Scene 7 — the forecast: five steps ahead, breach risk, lead time, and the cloudburst contrast (real model outputs)."""
import json
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from common import *

D = json.loads((pathlib.Path(__file__).resolve().parent / "gru_data.json").read_text())


class Forecast(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        ax0 = m.Axes(x_range=[0, 150, 10], y_range=[3.8, 5.8, 0.5], x_length=10.6, y_length=3.8,
                     axis_config={"color": DIM, "stroke_width": 2, "include_tip": False},
                     y_axis_config={"include_numbers": True, "font_size": 24, "numbers_to_exclude": [3.8], "decimal_number_config": {"num_decimal_places": 1}}).move_to([0.25, 0.55, 0])
        xnums = m.VGroup(*[label(f"{t:+d}" if t else "0", 22, DIM).next_to(ax0.c2p(t + 100, 3.8), m.DOWN, buff=0.15) for t in range(-100, 51, 25)])

        class _Ax:
            c2p = staticmethod(lambda t, d: ax0.c2p(t + 100, d))
            x_axis = ax0.x_axis
            y_axis = ax0.y_axis
        ax = _Ax()
        xl = label("minutes from now", 20, DIM).next_to(ax.x_axis, m.DOWN, buff=0.4)
        yl = label("distance to water (m)", 20, DIM).next_to(ax.y_axis.get_top(), m.UP, buff=0.15).shift(0.8 * m.RIGHT)
        now = m.DashedLine(ax.c2p(0, 3.8), ax.c2p(0, 5.8), color=FAINT, stroke_width=2)
        warn = m.DashedLine(ax.c2p(-100, 4.5), ax.c2p(50, 4.5), color=ORANGE, stroke_width=2.5)
        wl = label("warning 4.5 m", 20, ORANGE).next_to(ax.c2p(-100, 4.5), m.DOWN, buff=0.08).shift(0.95 * m.RIGHT)
        ts = np.arange(-90, 1, 10)
        past = m.VMobject(stroke_color=BLUE, stroke_width=3.5).set_points_as_corners([ax.c2p(t, d) for t, d in zip(ts, D["dist"])])
        pdots = m.VGroup(*[m.Dot(ax.c2p(t, d), color=BLUE, radius=0.06) for t, d in zip(ts, D["dist"])])
        self.add(ax0, xnums, xl, yl, now, warn, wl, past, pdots)
        self.play(m.FadeIn(m.VGroup(ax0, xnums, xl, yl, now, warn, wl, past, pdots)), run_time=0.9)

        def fut(key, col):
            ys = D[key]["future_dist"]
            pts = [ax.c2p(0, D["dist"][-1])] + [ax.c2p(10 * (i + 1), y) for i, y in enumerate(ys)]
            line = m.DashedVMobject(m.VMobject().set_points_as_corners(pts), num_dashes=24).set_stroke(col, 3.5)
            dots = m.VGroup(*[m.Dot(p, color=col, radius=0.07) for p in pts[1:]])
            return line, dots

        heads = label("two heads read the final memory:  5 future levels  ·  1 risk", 22, PINK).move_to([0, 3.35, 0])
        l1, d1 = fut("ours", PINK)
        self.line(
            "From the final memory, two small heads make the prediction. The first outputs [five future levels:] ten, twenty, thirty, forty and fifty minutes ahead, "
            "which the hub turns back into distances.",
            m.AnimationGroup(m.FadeIn(heads), m.Create(l1, run_time=1.6), m.LaggedStart(*[m.GrowFromCenter(d) for d in d1], lag_ratio=0.2)),
        )
        end_l = label(f"+50 min: {D['ours']['future_dist'][-1]:.2f} m", 20, PINK).next_to(d1[-1], m.UP, buff=0.5).shift(0.5 * m.LEFT)
        self.line(
            "For our river, the GRU expects the water to [keep rising,] reaching 4.53 metres in fifty minutes: [just short of the warning line.] "
            "Its first step even dips slightly. Forecasts are never perfect.",
            m.Indicate(l1, color=PINK, scale_factor=1.0),
            m.FadeIn(end_l),
        )
        risk = m.MathTex(r"P(\ge 8\ \text{m in 50 min}) = 0.05", font_size=30, color=PINK).move_to([4.4, 2.15, 0])
        self.line(
            "The second head is a sigmoid: the chance the level passes eight metres, a distance of 3.75, within the next fifty minutes. "
            "It says [five percent.]",
            m.Write(risk),
        )
        self.play(m.FadeOut(risk), run_time=0.4)
        l2, d2 = fut("cloudburst", RED)
        cross = m.Dot(ax.c2p(20, D["cloudburst"]["future_dist"][1]), color=YELLOW, radius=0.11)
        cl = label("crosses at +20 min", 20, RED).move_to(ax.c2p(32, 4.05))
        cbl = label("cloudburst: 58 mm/h · 985 hPa", 20, RED).move_to([4.45, 1.7, 0])
        self.line(
            "Now the same rise, during [a cloudburst:] rain at 58 millimetres an hour, and pressure down at 985. "
            "This time the forecast falls faster, [crossing the warning line in twenty minutes.]",
            m.AnimationGroup(m.FadeIn(cbl), m.Create(l2, run_time=1.6), m.LaggedStart(*[m.GrowFromCenter(d) for d in d2], lag_ratio=0.2)),
            m.AnimationGroup(m.GrowFromCenter(cross), m.FadeIn(cl)),
        )
        lead = m.MathTex(r"\text{lead time} = (\text{first step past the line} + 1)\times 10\ \text{min} = 20\ \text{min}", font_size=28, color=YELLOW).move_to([0.4, -2.2, 0])
        self.line(
            "The hub turns that into a lead time: the first predicted step past the line, times ten minutes. [Surge projected in twenty minutes.]",
            m.Write(lead),
        )
        self.clear_all(0.7)
        why = m.VGroup(label("training storms:  25–75 mm/h of rain,  pressure below 994 hPa", 26, INK),
                       label("our storm:  12.4 mm/h,  1008 hPa", 26, PINK),
                       label("a model knows what its data taught it", 30, YELLOW)).arrange(m.DOWN, buff=0.45).move_to([0, 0.6, 0])
        self.line(
            "Why so different? Its training storms all came with [heavy rain and low pressure.] Our storm is milder, so it expects [a gentler rise.] "
            "Once again: [a model knows what its data taught it.]",
            m.FadeIn(why[0], shift=0.15 * m.UP),
            m.FadeIn(why[1], shift=0.15 * m.UP),
            m.FadeIn(why[2], shift=0.15 * m.UP),
        )
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
