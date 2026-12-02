"""Part 2 · Scene 1 — why fixed thresholds fail, and the five-step recipe."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from common import *


class Intro(Narrated, m.Scene):
    def construct(self):
        self.setup_look()

        # recap: the five numbers
        entries = [("distance", r"473.2\ \text{cm}", BLUE), ("rain", r"0.62", C_ANALOG), ("pressure", r"1008.2\ \text{hPa}", TEAL),
                   ("humidity", r"81\%", BLUE), ("temperature", r"25.0\,^\circ\text{C}", RED)]
        vals = m.VGroup(*[m.MathTex(v, font_size=38, color=c) for _, v, c in entries]).arrange(m.DOWN, buff=0.3)
        br = m.VGroup(m.Line(vals.get_corner(m.UL) + [-0.3, 0.15, 0], vals.get_corner(m.DL) + [-0.3, -0.15, 0], color=INK, stroke_width=3),
                      m.Line(vals.get_corner(m.UR) + [0.3, 0.15, 0], vals.get_corner(m.DR) + [0.3, -0.15, 0], color=INK, stroke_width=3))
        names = m.VGroup(*[label(n, 22, DIM).next_to(br[1], m.RIGHT, buff=0.35).set_y(v.get_y()) for (n, _, _), v in zip(entries, vals)])
        xl = m.MathTex(r"\mathbf{x}_t =", font_size=46).next_to(br[0], m.LEFT, buff=0.2)
        vec = m.VGroup(xl, br, vals, names).move_to(0.3 * m.UP)
        self.line(
            "In part one, the flood node turned the world into five numbers: "
            "[distance to the water, rain, pressure, humidity and temperature.]",
            m.AnimationGroup(m.Write(xl), m.Create(br), m.LaggedStart(*[m.AnimationGroup(m.FadeIn(v, shift=0.2 * m.LEFT), m.FadeIn(n)) for v, n in zip(vals, names)], lag_ratio=0.2)),
        )
        q = label("is something wrong?", 40, YELLOW).move_to(0.3 * m.UP)
        self.line("Now it has to decide: [is something wrong?]", m.AnimationGroup(m.FadeOut(vec, shift=0.3 * m.UP), m.FadeIn(q, shift=0.3 * m.UP)))
        card = section_title("PART 2", "How a machine notices something is wrong").move_to(m.ORIGIN)
        self.play(m.FadeOut(q), run_time=0.5)
        self.play(m.FadeIn(card, shift=0.2 * m.UP), run_time=1.2)
        self.wait(1.4)
        self.play(m.FadeOut(card), run_time=0.8)

        # two rivers, one fixed rule
        def river(y, normal, name):
            nl = m.NumberLine(x_range=[2, 7, 1], length=8.0, color=DIM, include_numbers=True, font_size=22).move_to([0.6, y, 0])
            band = m.Line(nl.n2p(normal - 0.35), nl.n2p(normal + 0.35), color=TEAL, stroke_width=14, stroke_opacity=0.55)
            tag = label(name, 24, INK).next_to(nl, m.LEFT, buff=0.35)
            nor = label("normal", 18, TEAL).next_to(band, m.UP, buff=0.28)
            return m.VGroup(nl, band, tag, nor), nl

        ga, nla = river(1.4, 6.0, "valley river")
        gb, nlb = river(-1.1, 4.0, "deep gorge")
        unit = label("distance from sensor to water (m)", 20, DIM).move_to([0.6, 3.2, 0])
        rule = m.DashedLine(nla.n2p(4.5) + 0.75 * m.UP, nlb.n2p(4.5) + 0.75 * m.DOWN, color=ORANGE, stroke_width=3)
        rule_l = label("fixed rule: warn below 4.5 m", 22, ORANGE).next_to(rule.get_end(), m.RIGHT, buff=0.15)
        self.line(
            "The simplest idea is a fixed rule: warn when the water is closer than 4.5 metres. But [rivers are different.]",
            m.AnimationGroup(m.FadeIn(unit), m.FadeIn(ga), m.FadeIn(gb), m.Create(rule), m.FadeIn(rule_l)),
        )
        da = m.Dot(nla.n2p(6.0), color=YELLOW, radius=0.11)
        db = m.Dot(nlb.n2p(4.0), color=YELLOW, radius=0.11)
        silent = label("silent… until it's almost too late", 20, RED).next_to(nla.n2p(5.9), m.UP, buff=0.75)
        wolf = label("alarm every single day", 20, RED).next_to(nlb.n2p(3.2), m.DOWN, buff=0.75)
        self.add(da, db)
        self.line(
            "[In this valley,] the water normally sits six metres down, so the rule stays silent until it's almost too late. "
            "[In a deep gorge,] it normally sits at four metres, so the same rule would cry wolf, every single day.",
            m.AnimationGroup(da.animate(run_time=3.0, rate_func=m.there_and_back).move_to(nla.n2p(4.7)), m.FadeIn(silent)),
            m.AnimationGroup(m.Wiggle(db, scale_value=1.6), m.FadeIn(wolf)),
        )
        self.clear_all(0.8)

        q2 = m.MathTex(r"\text{how surprising is this reading?}", font_size=48, color=YELLOW)
        self.line(
            "So instead, each node [learns what normal looks like,] for its own river, and asks one question: "
            "[how surprising is this reading?]",
            m.Wait(0.1),
            m.Write(q2),
        )
        self.play(m.FadeOut(q2), run_time=0.6)

        steps = [("1", "learn normal", r"\mu,\ \sigma", TEAL), ("2", "measure surprise", r"z", YELLOW), ("3", "squash to 0–1", r"\text{sigmoid}", ORANGE),
                 ("4", "combine 3 layers", r"\textstyle\sum w_i L_i", PINK), ("5", "decide & send", r"\texttt{0xFF}", RED)]
        cards = m.VGroup()
        for n, t, f, c in steps:
            box = m.RoundedRectangle(width=2.2, height=1.9, corner_radius=0.14, stroke_color=c, stroke_width=2.5, fill_color=BG, fill_opacity=1)
            inner = m.VGroup(label(n, 34, c), label(t, 20, INK), m.MathTex(f, font_size=38, color=c)).arrange(m.DOWN, buff=0.18).move_to(box)
            cards.add(m.VGroup(box, inner))
        cards.arrange(m.RIGHT, buff=0.3).move_to(0.3 * m.UP)
        self.line(
            "Here's the recipe, [in five steps.]",
            m.LaggedStart(*[m.FadeIn(c, shift=0.2 * m.UP) for c in cards], lag_ratio=0.18, run_time=2.4),
        )
        self.wait(0.8)
        self.clear_all(0.8)
        self.wait(0.3)
