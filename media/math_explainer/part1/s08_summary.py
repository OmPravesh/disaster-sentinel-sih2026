"""Part 1 · Scene 8 — the node's loop, the 5-number reading, and a bridge to Part 2."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from common import *


class Summary(Narrated, m.Scene):
    def construct(self):
        self.setup_look()

        # ── the loop ────────────────────────────────────────────────────────
        core = chip2d("ESP32", 2.0, 1.3, color=YELLOW).move_to([-2.75, 0.5, 0])
        steps = [("read BME280", "I²C", C_I2C), ("ping river × 5", "digital", C_DIGITAL), ("rain × 12", "analog", C_ANALOG),
                 ("battery", "analog · divider", C_ANALOG), ("maths", "part 2", ORANGE), ("send", "SPI → LoRa", C_SPI)]
        R = 2.0
        nodes = m.VGroup()
        for i, (a, b, c) in enumerate(steps):
            ang = np.pi / 2 - i * 2 * np.pi / len(steps)
            pos = core.get_center() + R * np.array([np.cos(ang) * 1.3, np.sin(ang), 0])
            box = m.RoundedRectangle(width=2.2, height=0.85, corner_radius=0.12, stroke_color=c, stroke_width=2.5, fill_color=BG, fill_opacity=1).move_to(pos)
            txt = m.VGroup(label(a, 20, INK), label(b, 16, c)).arrange(m.DOWN, buff=0.05).move_to(box)
            nodes.add(m.VGroup(box, txt))
        arcs = m.VGroup()
        for i in range(len(nodes)):
            a, b = nodes[i], nodes[(i + 1) % len(nodes)]
            arcs.add(m.CurvedArrow(a.get_center() + 0.0 * m.UP, b.get_center(), angle=-0.55, color=FAINT, stroke_width=2.5).scale(0.5))
        self.play(m.FadeIn(core), run_time=0.6)
        self.line(
            "Let's step back. [Every few seconds,] the flood node runs this loop.",
            m.LaggedStart(*[m.FadeIn(n, scale=0.9) for n in nodes], *[m.Create(a) for a in arcs], lag_ratio=0.12, run_time=2.6),
        )
        dot = m.Dot(nodes[0].get_center(), radius=0.1, color=YELLOW)
        hops = [m.MoveAlongPath(dot, m.ArcBetweenPoints(nodes[i].get_center(), nodes[i + 1].get_center(), angle=-0.55), run_time=0.9) for i in range(len(nodes) - 1)]
        self.add(dot)
        self.add(*nodes)
        self.line(
            "It reads the weather sensor over I squared C, pings the river five times, samples the rain plate twelve times, "
            "and even checks [its own battery,] through another voltage divider. Then it does some maths, and sends the result by radio.",
            m.Succession(*hops),
        )
        self.play(m.FadeOut(dot), run_time=0.3)

        # ── the five numbers ────────────────────────────────────────────────
        entries = [("distance", r"473.2\ \text{cm}", BLUE), ("rain", r"0.62", C_ANALOG), ("pressure", r"1008.2\ \text{hPa}", TEAL),
                   ("humidity", r"81\%", BLUE), ("temperature", r"25.0\,^\circ\text{C}", RED)]
        vals = m.VGroup(*[m.MathTex(v, font_size=36, color=c) for _, v, c in entries]).arrange(m.DOWN, buff=0.28)
        names = m.VGroup(*[label(n, 20, DIM).next_to(v, m.RIGHT, buff=0.5) for (n, _, _), v in zip(entries, vals)])
        x_lbl = m.MathTex(r"\mathbf{x}_t =", font_size=44)
        brackets = m.VGroup(m.Line(vals.get_corner(m.UL) + [-0.25, 0.15, 0], vals.get_corner(m.DL) + [-0.25, -0.15, 0], color=INK, stroke_width=3),
                            m.Line(vals.get_corner(m.UR) + [0.25, 0.15, 0], vals.get_corner(m.DR) + [0.25, -0.15, 0], color=INK, stroke_width=3))
        vec = m.VGroup(vals, names, brackets)
        vec.move_to([3.6, 0.2, 0])
        x_lbl.next_to(brackets[0], m.LEFT, buff=0.2)
        for n_, v_ in zip(names, vals):
            n_.next_to(brackets[1], m.RIGHT, buff=0.3).set_y(v_.get_y())
        self.line(
            "The result is a handful of numbers: [distance to the water, rain intensity, pressure, humidity, and temperature.] "
            "Five numbers that describe this river, [right now.]",
            m.AnimationGroup(m.Create(brackets), m.Write(x_lbl), m.LaggedStart(*[m.AnimationGroup(m.FadeIn(v, shift=0.2 * m.LEFT), m.FadeIn(n)) for v, n in zip(vals, names)], lag_ratio=0.25)),
            m.Indicate(x_lbl, color=YELLOW),
        )
        self.clear_all(0.8)

        # ── is 4.73 m dangerous? ────────────────────────────────────────────
        q = m.MathTex(r"473.2\ \text{cm}\;\; ?", font_size=96, color=BLUE)
        self.line(
            "But a number alone is not a warning. [Is 4.73 metres dangerous?] That depends on what's normal, for this river.",
            m.Write(q),
        )
        self.play(q.animate.scale(0.5).to_edge(m.UP, buff=0.6), run_time=0.8)
        ax = m.Axes(x_range=[300, 650, 50], y_range=[0, 1, 0.5], x_length=9, y_length=2.6,
                    axis_config={"color": DIM, "stroke_width": 2, "include_tip": False}, x_axis_config={"include_numbers": True, "font_size": 24},
                    y_axis_config={"include_ticks": False}).move_to([0, -0.05, 0])
        bell = ax.plot(lambda x: np.exp(-((x - 520) ** 2) / (2 * 30**2)), x_range=[400, 640], color=TEAL, stroke_width=3.5)
        area = ax.get_area(bell, x_range=[400, 640], color=TEAL, opacity=0.18)
        mu = m.DashedLine(ax.c2p(520, 0), ax.c2p(520, 1.0), color=TEAL, stroke_width=2)
        mu_l = m.MathTex(r"\mu", font_size=36, color=TEAL).next_to(ax.c2p(520, 1.0), m.UP, buff=0.08)
        sig = m.DoubleArrow(ax.c2p(520, 0.55), ax.c2p(550, 0.55), buff=0, color=YELLOW, stroke_width=3, max_tip_length_to_length_ratio=0.25)
        sig_l = m.MathTex(r"\sigma", font_size=34, color=YELLOW).next_to(sig, m.UP, buff=0.05)
        now = m.Arrow(ax.c2p(473.2, 0.75), ax.c2p(473.2, 0.05), buff=0, color=BLUE, stroke_width=4)
        now_l = label("today", 20, BLUE).next_to(now, m.UP, buff=0.08)
        z = m.MathTex(r"z = \frac{x - \mu}{\sigma}", font_size=44).move_to([4.6, 1.6, 0])
        xl = label("distance to water (cm), over the last 48 hours", 20, DIM).next_to(ax.x_axis, m.DOWN, buff=0.5)
        self.line(
            "In part two, we'll see how the node learns what normal looks like, using [the mean,] [the standard deviation,] and [the z-score,] "
            "and how it turns surprise into [a single risk score.]",
            m.AnimationGroup(m.Create(ax), m.FadeIn(xl), m.Create(bell), m.FadeIn(area), m.Create(mu), m.FadeIn(mu_l)),
            m.AnimationGroup(m.GrowFromCenter(sig), m.FadeIn(sig_l)),
            m.AnimationGroup(m.GrowArrow(now), m.FadeIn(now_l), m.Write(z)),
            m.Circumscribe(z, color=YELLOW),
        )
        self.wait(0.5)
        self.clear_all(0.8)

        # ── end card ────────────────────────────────────────────────────────
        t1 = serif("Disaster Sentinel", 54)
        t2 = label("Part 1 · How a machine feels the world", 28, YELLOW)
        t3 = label("Next — Part 2 · How a machine notices something is wrong", 24, DIM)
        card = m.VGroup(t1, t2, t3).arrange(m.DOWN, buff=0.35)
        bar = m.Line(m.LEFT, m.RIGHT, color=YELLOW, stroke_width=2)
        bar.width = t1.width + 0.6
        bar.next_to(t1, m.DOWN, buff=0.15)
        self.play(m.FadeIn(t1, shift=0.2 * m.UP), m.Create(bar), run_time=1.0)
        self.play(m.FadeIn(t2), run_time=0.6)
        self.play(m.FadeIn(t3), run_time=0.6)
        self.wait(2.5)
        self.play(m.FadeOut(m.VGroup(card, bar)), run_time=1.2)
        self.wait(0.4)
