"""Real data · Part 3 · Scene 1 — cold open: Richardson's 1922 hand forecast, its absurd 145 hPa answer, and
Peter Lynch's finding that unbalanced starting data, not the method, was to blame.
Sources: Lynch, The Emergence of Numerical Weather Prediction (2006); maths.ucd.ie/~plynch; Met Office history pages."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from data_common import *

FORECAST_HPA, TIP_HPA, NORMAL_HPA = 145, 870, 1013  # Richardson's 6-hour tendency; Typhoon Tip 1979; standard sea-level air
assert NORMAL_HPA - TIP_HPA == 143 < FORECAST_HPA


def ambulance():
    body = m.RoundedRectangle(width=2.0, height=1.0, corner_radius=0.08, stroke_width=0, fill_color="#d9d4c7", fill_opacity=1)
    cab = m.RoundedRectangle(width=0.75, height=0.7, corner_radius=0.08, stroke_width=0, fill_color="#bdb6a6", fill_opacity=1)
    cab.next_to(body, m.RIGHT, buff=0).align_to(body, m.DOWN)
    window = m.Rectangle(width=0.32, height=0.26, stroke_width=0, fill_color="#5c6b78", fill_opacity=1).move_to(cab.get_center() + [0.14, 0.12, 0])
    cross = m.VGroup(m.Rectangle(width=0.5, height=0.15, stroke_width=0, fill_color=RED, fill_opacity=1),
                     m.Rectangle(width=0.15, height=0.5, stroke_width=0, fill_color=RED, fill_opacity=1)).move_to(body)
    wheels = m.VGroup(*[m.Circle(radius=0.2, stroke_color=INK, stroke_width=2, fill_color="#1c1c1c", fill_opacity=1).move_to(p)
                        for p in (body.get_corner(m.DL) + [0.45, 0, 0], cab.get_corner(m.DR) + [-0.3, 0, 0])])
    return m.VGroup(body, cab, window, cross, wheels)


def chip(text, col, w=3.6):
    t = label(text, 24, col)
    box = m.RoundedRectangle(width=max(w, t.width + 0.4), height=0.95, corner_radius=0.12, stroke_color=col, stroke_width=2.5, fill_color=CHIP, fill_opacity=1)
    return m.VGroup(box, t.move_to(box))


def calendar():
    page = m.RoundedRectangle(width=2.0, height=2.2, corner_radius=0.1, stroke_width=0, fill_color=INK, fill_opacity=1)
    top = m.Rectangle(width=2.0, height=0.55, stroke_width=0, fill_color=RED, fill_opacity=1).align_to(page, m.UP)
    return m.VGroup(page, top, label("MAY 1910", 22, INK).move_to(top), label("20", 72, BG).move_to(page.get_center() + [0, -0.25, 0]))


def clock(r=0.55):
    face = m.Circle(radius=r, stroke_color=INK, stroke_width=3)
    ticks = m.VGroup(*[m.Line([0.82 * r * np.cos(a), 0.82 * r * np.sin(a), 0], [r * np.cos(a), r * np.sin(a), 0], color=DIM, stroke_width=2)
                       for a in np.arange(12) * np.pi / 6])
    hands = m.VGroup(m.Line([0, 0, 0], [0, 0.4 * r, 0], color=INK, stroke_width=4), m.Line([0, 0, 0], [0, -0.75 * r, 0], color=YELLOW, stroke_width=3))
    return m.VGroup(face, ticks, hands)


class Richardson(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        year = m.VGroup(label("1916", 44, YELLOW), label("the First World War", 22, DIM)).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.08).move_to([-4.9, 2.7, 0])
        road = m.Line([-6.4, -1.75, 0], [6.4, -1.75, 0], color=FAINT, stroke_width=3)
        who = m.VGroup(label("Lewis Fry Richardson", 34, INK), label("English scientist", 22, DIM), label("refused to fight", 24, YELLOW)) \
            .arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.12).move_to([3.0, 1.9, 0])
        self.line("[In 1916,] in the middle of the First World War, [an English scientist named Lewis Fry Richardson refused to fight.]",
                  m.AnimationGroup(m.FadeIn(year, shift=0.1 * m.DOWN), m.Create(road)), m.FadeIn(who, shift=0.1 * m.UP))
        amb = ambulance().move_to([-2.4, -1.03, 0])
        unit = label("Friends' Ambulance Unit, France", 22, DIM).next_to(amb, m.UP, buff=0.3)
        quaker = label("a Quaker", 22, DIM).next_to(who, m.DOWN, buff=0.12, aligned_edge=m.LEFT)
        self.line("He was a Quaker, so instead [he drove an ambulance in France,] carrying wounded soldiers back from the front.",
                  m.AnimationGroup(m.FadeIn(amb, shift=2.0 * m.RIGHT), m.FadeIn(unit), m.FadeIn(quaker)))
        self.clear_all(0.6)

        q = label("could you predict the weather with arithmetic?", 32, INK).move_to([0, 2.5, 0])
        steps = m.VGroup(chip("measure the air now", C_WEATHER), chip("apply the laws of physics", YELLOW), chip("calculate the air later", GREEN)) \
            .arrange(m.RIGHT, buff=0.7).move_to([0, 0.3, 0])
        arrows = m.VGroup(*[m.Arrow(steps[i].get_right(), steps[i + 1].get_left(), buff=0.1, color=DIM, stroke_width=3) for i in range(2)])
        self.line("Between trips, he worked on a wild idea: [could you predict the weather with arithmetic?]", m.FadeIn(q, shift=0.1 * m.DOWN))
        self.line("[Measure the air today,] [apply the laws of physics,] and [calculate what it will do next.]",
                  m.FadeIn(steps[0], shift=0.1 * m.UP), m.AnimationGroup(m.GrowArrow(arrows[0]), m.FadeIn(steps[1], shift=0.1 * m.UP)),
                  m.AnimationGroup(m.GrowArrow(arrows[1]), m.FadeIn(steps[2], shift=0.1 * m.UP)))
        self.clear_all(0.6)

        cal = calendar().move_to([-4.3, 0.7, 0])
        cal_t = m.VGroup(label("one real day,", 22, INK), label("measured in unusual detail", 22, DIM), label("over Europe", 22, DIM)) \
            .arrange(m.DOWN, buff=0.06).next_to(cal, m.DOWN, buff=0.3)
        self.line("He tested it on one real day: [the twentieth of May, 1910,] when unusually detailed measurements of the air over Europe had been made.",
                  m.AnimationGroup(m.FadeIn(cal, shift=0.1 * m.UP), m.FadeIn(cal_t)))
        sheets = m.VGroup(*[m.Rectangle(width=1.7, height=0.075, stroke_color="#8f8a7c", stroke_width=1, fill_color="#e8e2d0", fill_opacity=1)
                            for k in range(36)])
        sheets.arrange(m.UP, buff=0.0).move_to([0.2, -0.25, 0], aligned_edge=m.DOWN)
        for k, s in enumerate(sheets):
            s.shift([0.05 * np.sin(1.7 * k), 0, 0])
        weeks = label("about 6 weeks of work by hand", 24, YELLOW).next_to(sheets, m.DOWN, buff=0.25)
        clk = clock().move_to([4.3, 1.2, 0])
        hrs = label("to see 6 hours ahead", 24, INK).next_to(clk, m.DOWN, buff=0.3)
        self.line("Working by hand, [it took him about six weeks] [to forecast just six hours ahead.]",
                  m.AnimationGroup(m.LaggedStart(*[m.FadeIn(s, shift=0.15 * m.DOWN) for s in sheets], lag_ratio=0.08), m.FadeIn(weeks)),
                  m.AnimationGroup(m.FadeIn(clk), m.FadeIn(hrs)))
        self.clear_all(0.6)

        # how wrong: three bars on one hPa scale
        k = 7.6 / 150
        head = label("change in air pressure (hectopascals)", 26, INK).move_to([0, 3.0, 0])
        rows = []
        for i, (txt, v, col, val) in enumerate([("Richardson's forecast for the next 6 hours", FORECAST_HPA, RED, "+145"),
                                                ("normal air vs the strongest typhoon ever measured (Tip, 1979)", NORMAL_HPA - TIP_HPA, ORANGE, "143"),
                                                ("what the barometers really showed", 0.6, GREEN, "almost none")]):
            y = 1.55 - 1.45 * i
            bar = m.Rectangle(width=max(0.05, k * v), height=0.42, stroke_width=0, fill_color=col, fill_opacity=0.9)
            bar.move_to([-5.6 + bar.width / 2, y - 0.25, 0])
            rows.append(m.VGroup(label(txt, 22, DIM).move_to([-5.6, y + 0.22, 0], aligned_edge=m.LEFT), bar,
                                 label(val, 24, col).next_to(bar, m.RIGHT, buff=0.2)))
        self.play(m.FadeIn(head), run_time=0.5)
        self.line("And the answer was absurd: [the air pressure would rise by a hundred and forty-five hectopascals in six hours.]",
                  m.AnimationGroup(m.FadeIn(rows[0][0]), m.GrowFromEdge(rows[0][1], m.LEFT), m.FadeIn(rows[0][2])))
        self.line("That's more than the gap between normal air and [the strongest typhoon ever measured.] [In reality, the pressure barely moved.]",
                  m.AnimationGroup(m.FadeIn(rows[1][0]), m.GrowFromEdge(rows[1][1], m.LEFT), m.FadeIn(rows[1][2])),
                  m.AnimationGroup(m.FadeIn(rows[2][0]), m.FadeIn(rows[2][1]), m.FadeIn(rows[2][2])))
        self.wait(0.8)
        self.clear_all(0.6)

        # what went wrong: the starting data
        lynch = m.VGroup(label("Peter Lynch", 32, INK), label("rebuilt the calculation (book, 2006)", 22, DIM)).arrange(m.DOWN, buff=0.1).move_to([0, 2.75, 0])
        self.line("For decades, it looked as if the method itself had failed. [Then the meteorologist Peter Lynch rebuilt the whole calculation.]",
                  m.FadeIn(lynch, shift=0.1 * m.DOWN))
        rng = np.random.default_rng(3)
        xs = np.linspace(-5.6, 0.6, 70)
        base = 0.45 * np.sin(0.75 * xs) + 0.15 * np.sin(2.1 * xs)
        noisy = base + rng.normal(0, 0.22, len(xs))
        smooth = np.convolve(np.pad(noisy, 6, mode="edge"), np.ones(13) / 13, mode="valid")
        jag = m.VMobject(stroke_color=RED, stroke_width=3).set_points_as_corners([[x, y - 0.25, 0] for x, y in zip(xs, noisy)])
        calm = m.VMobject(stroke_color=GREEN, stroke_width=3).set_points_as_corners([[x, y - 0.25, 0] for x, y in zip(xs, smooth)])
        ok = label("the method: sound", 26, GREEN).move_to([-2.5, 1.45, 0])
        jl = label("starting data: small errors, out of balance", 22, RED).move_to([-2.5, -1.45, 0])
        cl = label("starting data, smoothed into balance first", 22, GREEN).move_to([-2.5, -1.45, 0])
        sketch = label("(a sketch of the idea)", 18, DIM).next_to(jl, m.DOWN, buff=0.12)
        arrow = m.Arrow([1.0, -0.25, 0], [2.4, -0.25, 0], buff=0, color=DIM, stroke_width=3)
        bad = m.VGroup(label("+145 hPa", 40, RED), label("in 6 hours", 22, DIM)).arrange(m.DOWN, buff=0.1).move_to([4.4, -0.25, 0])
        good = m.VGroup(label("under 1 hPa", 40, GREEN), label("in 6 hours", 22, DIM)).arrange(m.DOWN, buff=0.1).move_to([4.4, -0.25, 0])
        self.line("[The method was sound.] The trouble was the starting data: [small errors that knocked it out of balance.]",
                  m.FadeIn(ok, shift=0.1 * m.UP),
                  m.AnimationGroup(m.Create(jag), m.FadeIn(jl), m.FadeIn(sketch), m.GrowArrow(arrow), m.FadeIn(bad)))
        self.line("[Smooth the starting data first,] and the same calculation gives [a change of less than one hectopascal: just what the barometers showed.]",
                  m.AnimationGroup(m.Transform(jag, calm), m.FadeOut(jl), m.FadeIn(cl)),
                  m.AnimationGroup(m.FadeOut(bad, shift=0.2 * m.UP), m.FadeIn(good, shift=0.2 * m.UP)))
        self.wait(0.8)
        self.clear_all(0.6)

        lesson = label("a good model fed messy data gives nonsense", 32, INK).move_to([0, 0.7, 0])
        so = label("so before training anything, we cleaned our data", 28, GREEN).move_to([0, -0.5, 0])
        self.line("The lesson still holds: [a good model fed messy data gives nonsense.] [So before training anything, we cleaned our data.]",
                  m.FadeIn(lesson, shift=0.1 * m.UP), m.FadeIn(so, shift=0.1 * m.UP))
        self.clear_all(0.8)
        card = section_title("REAL DATA · PART 3", "Cleaning and preparing the data", color=GREEN).move_to(m.ORIGIN)
        card.scale_to_fit_width(min(card.width, 11.5))
        self.play(m.FadeIn(card, shift=0.2 * m.UP), run_time=1.2)
        self.wait(1.6)
        self.clear_all(1.0)
        self.wait(0.3)
