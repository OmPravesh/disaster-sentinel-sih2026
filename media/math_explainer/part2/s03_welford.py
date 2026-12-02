"""Part 2 · Scene 3 — Welford's online algorithm: mean and sigma with three numbers of memory."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from common import *


class Welford(Narrated, m.Scene):
    def construct(self):
        self.setup_look()

        # ── the memory problem ──────────────────────────────────────────────
        calc = m.MathTex(r"\frac{48 \times 3600\ \text{s}}{3.5\ \text{s}} \approx 49\,371 \ \text{readings}", font_size=40).move_to([0, 2.5, 0])
        self.line(
            "But there's a problem. In 48 hours, at one reading every 3.5 seconds, that's [almost 50,000 readings,] for each of five channels.",
            m.Write(calc),
        )
        full = m.Rectangle(width=9.64, height=0.7, stroke_width=0, fill_color=RED, fill_opacity=0.75).move_to([0, 0.8, 0]).align_to([-4.82, 0, 0], m.LEFT)
        ram = m.Rectangle(width=5.2, height=0.7, stroke_color=GREEN, stroke_width=3).move_to([0, 0.8, 0]).align_to([-4.82, 0, 0], m.LEFT)
        l_full = m.MathTex(r"49\,371 \times 5 \times 4\ \text{bytes} \approx 964\ \text{KB}", font_size=32, color=RED).next_to(full, m.UP, buff=0.15).align_to(full, m.RIGHT)
        l_ram = label("ESP32 RAM: 520 KB, for everything", 22, GREEN).next_to(ram, m.DOWN, buff=0.15).align_to(ram, m.LEFT)
        self.line(
            "Stored as numbers, that's about [960 kilobytes.] The E S P thirty two has only [520 kilobytes] of memory, for everything.",
            m.AnimationGroup(m.GrowFromEdge(full, m.LEFT), m.FadeIn(l_full)),
            m.AnimationGroup(m.Create(ram), m.FadeIn(l_ram)),
        )
        self.clear_all(0.7)

        # ── three registers ─────────────────────────────────────────────────
        title = label("Welford's algorithm", 34, TEAL).to_edge(m.UP, buff=0.45)
        regs = m.VGroup()
        for name, col in [("n", INK), (r"\mu", YELLOW), (r"M_2", ORANGE)]:
            box = m.RoundedRectangle(width=1.9, height=1.0, corner_radius=0.1, stroke_color=col, stroke_width=2.5, fill_opacity=0)
            regs.add(m.VGroup(m.MathTex(name, font_size=38, color=col).next_to(box, m.UP, buff=0.12), box))
        regs.arrange(m.RIGHT, buff=0.45).move_to([-2.95, 1.0, 0])
        vals = [m.MathTex("0", font_size=40).move_to(r[1]) for r in regs]
        sub = label("count · running mean · sum of squared differences", 18, DIM).next_to(regs, m.DOWN, buff=0.25)
        self.line(
            "The trick is [Welford's algorithm.] Instead of keeping every reading, it keeps just [three numbers:] how many readings so far, "
            "the running mean, and a running sum of squared differences, called M two.",
            m.FadeIn(title, shift=0.2 * m.DOWN),
            m.AnimationGroup(m.LaggedStart(*[m.FadeIn(r, shift=0.2 * m.UP) for r in regs], lag_ratio=0.2), *[m.FadeIn(v) for v in vals], m.FadeIn(sub)),
        )

        rules = m.VGroup(
            m.MathTex(r"n \leftarrow n + 1", font_size=36),
            m.MathTex(r"\delta = x - \mu", font_size=36),
            m.MathTex(r"\mu \leftarrow \mu + \frac{\delta}{n}", font_size=36, color=YELLOW),
            m.MathTex(r"\delta' = x - \mu", font_size=36),
            m.MathTex(r"M_2 \leftarrow M_2 + \delta\,\delta'", font_size=36, color=ORANGE),
        ).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.22).move_to([3.7, 0.55, 0])
        rbox = m.SurroundingRectangle(rules, color=FAINT, buff=0.25, corner_radius=0.1)
        rl = label("for each new reading x", 20, DIM).next_to(rbox, m.UP, buff=0.12)
        self.line(
            "When a new reading x arrives: [first, count it.] [Then, nudge the mean toward x,] by the difference, divided by n.",
            m.AnimationGroup(m.Create(rbox), m.FadeIn(rl), m.Write(rules[0])),
            m.AnimationGroup(m.Write(rules[1]), m.Write(rules[2])),
        )
        self.line(
            "[Then update M two,] using the difference before, and after, the nudge.",
            m.AnimationGroup(m.Write(rules[3]), m.Write(rules[4])),
        )

        # worked example
        stream = [520, 530, 510]
        steps = [("1", "520", "0"), ("2", "525", "50"), ("3", "520", "200")]
        detail = [r"\delta = 520,\ \ \delta' = 0", r"\delta = 10,\ \ \delta' = 5", r"\delta = -15,\ \ \delta' = -10"]
        incoming = [m.MathTex(str(v), font_size=44, color=BLUE).move_to([-2.95, 3.0, 0]) for v in stream]
        det = m.MathTex(detail[0], font_size=30, color=DIM).move_to([-2.95, -0.95, 0])

        def step_anim(i):
            nv = [m.MathTex(s, font_size=40, color=c).move_to(r[1]) for s, r, c in zip(steps[i], regs, [INK, YELLOW, ORANGE])]
            d_new = m.MathTex(detail[i], font_size=30, color=DIM).move_to(det)
            first = m.FadeIn(incoming[i], shift=0.3 * m.DOWN, run_time=0.4)
            drop = incoming[i].animate(run_time=0.6).move_to(regs[1][1]).set_opacity(0)
            update = m.AnimationGroup(*[m.Transform(vals[j], nv[j]) for j in range(3)], m.Transform(det, d_new) if i else m.FadeIn(det), run_time=0.7)
            return m.Succession(first, drop, update)

        self.line(
            "Let's try it with three readings: [520,] [530,] [and 510.]",
            step_anim(0), step_anim(1), step_anim(2),
        )
        fin = m.MathTex(r"\sigma^2 = \frac{M_2}{n-1} = \frac{200}{2} = 100", font_size=38, color=ORANGE).move_to([-3.0, -1.8, 0])
        fin2 = m.MathTex(r"\sigma = \sqrt{100} = 10", font_size=38, color=ORANGE).next_to(fin, m.RIGHT, buff=0.6)
        self.line(
            "At the end, the variance is M two over n minus one: [200 over 2, which is 100.] And sigma is the square root: [10.] "
            "Exactly what we'd get by storing every reading, but using [only three numbers of memory.]",
            m.Write(fin),
            m.Write(fin2),
            m.Indicate(regs, color=TEAL, scale_factor=1.06),
        )
        self.clear_all(0.8)

        # every channel, and its rate
        chans = ["distance", "rain", "pressure", "humidity", "temperature"]
        grid = m.VGroup()
        for c in chans:
            row = m.VGroup(label(c, 22, INK))
            for nm, col in [("n", INK), (r"\mu", YELLOW), (r"M_2", ORANGE)]:
                row.add(m.MathTex(nm, font_size=34, color=col))
            for nm, col in [(r"\mu_{\Delta}", YELLOW), (r"M_{2,\Delta}", ORANGE)]:
                row.add(m.MathTex(nm, font_size=34, color=col))
            grid.add(row)
        for r_i, row in enumerate(grid):
            for c_i, item in enumerate(row):
                item.move_to([-4.4 + (0 if c_i == 0 else 1.2 + 1.35 * c_i), 1.9 - r_i * 0.72, 0])
        head1 = label("the value", 22, DIM).move_to([-0.5, 2.65, 0])
        head2 = label("how fast it changes", 22, DIM).move_to([2.9, 2.65, 0])
        sep = m.DashedLine([1.55, 2.4, 0], [1.55, -1.3, 0], color=FAINT)
        self.line(
            "The node keeps these for [every channel,] and also for [how fast each one changes.] We'll need that in a moment.",
            m.AnimationGroup(m.FadeIn(head1), m.LaggedStart(*[m.FadeIn(m.VGroup(*r[:4])) for r in grid], lag_ratio=0.15)),
            m.AnimationGroup(m.Create(sep), m.FadeIn(head2), m.LaggedStart(*[m.FadeIn(m.VGroup(*r[4:])) for r in grid], lag_ratio=0.15)),
        )
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
