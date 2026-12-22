"""Real data · Part 2 · Scene 1 — cold open: the nilometer (measure, then predict), and a river that never existed."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from data_common import *

STONE, STONE_D = "#6b6257", "#3d3832"
CUBIT = 0.36            # screen units per cubit on the column
BASE_Y, BASE_C = -1.8, 9  # the column's lowest mark is 9 cubits


def cy(c):
    return BASE_Y + (c - BASE_C) * CUBIT


def wheat(x, y, s=1.0):
    stalk = m.Line([x, y, 0], [x, y + 0.9 * s, 0], color=GOLD, stroke_width=3)
    grains = m.VGroup(*[m.Ellipse(width=0.12 * s, height=0.22 * s, stroke_width=0, fill_color=GOLD, fill_opacity=1)
                        .move_to([x + side * 0.08 * s, y + (0.45 + 0.14 * k) * s, 0]).rotate(-side * 0.5)
                        for k in range(4) for side in (-1, 1)])
    return m.VGroup(stalk, grains)


def coins(x, y):
    return m.VGroup(*[m.Ellipse(width=0.62, height=0.2, stroke_color="#8a6d2b", stroke_width=2, fill_color=GOLD, fill_opacity=1).move_to([x, y + 0.11 * k, 0])
                      for k in range(5)])


class Nilometer(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        title = label("the Nile", 30, C_RIVER).move_to([0, 3.1, 0])
        river = m.VGroup(*[m.FunctionGraph(lambda x, k=k: 0.9 - 0.35 * k + 0.12 * np.sin(1.3 * x + k), x_range=[-6.2, 6.2], color=C_RIVER, stroke_width=3)
                           for k in range(4)])
        rise = m.Arrow([5.3, -1.0, 0], [5.3, 1.2, 0], buff=0, color=YELLOW, stroke_width=4)
        self.line("[For thousands of years,] the people of Egypt measured one number that decided whether they would eat: "
                  "[the height of the Nile.]",
                  m.AnimationGroup(m.FadeIn(title), m.Create(river, lag_ratio=0.2)),
                  m.AnimationGroup(river.animate.shift(0.7 * m.UP), m.GrowArrow(rise)))
        self.play(m.FadeOut(river), m.FadeOut(title), m.FadeOut(rise), run_time=0.6)

        # a nilometer in cross-section: stone walls, a staircase, the marked column, the water
        wall_l = m.Rectangle(width=0.6, height=5.0, stroke_width=0, fill_color=STONE_D, fill_opacity=1).move_to([-3.7, 0.25, 0])
        wall_r = m.Rectangle(width=0.6, height=5.0, stroke_width=0, fill_color=STONE_D, fill_opacity=1).move_to([0.3, 0.25, 0])
        floor = m.Rectangle(width=4.6, height=0.3, stroke_width=0, fill_color=STONE_D, fill_opacity=1).move_to([-1.7, -2.4, 0])
        stair_pts = [[-3.4, 2.75, 0]]
        for k in range(9):
            y = 2.75 - k * 0.5
            stair_pts += [[-3.4 + 0.18 * (k + 1), y, 0], [-3.4 + 0.18 * (k + 1), y - 0.5, 0]]
        stair_pts += [[-3.4, -2.25, 0]]
        stairs = m.Polygon(*stair_pts, stroke_width=0, fill_color=STONE, fill_opacity=1)
        column = m.Rectangle(width=0.32, height=4.55, stroke_color="#d9d2c3", stroke_width=1.5, fill_color="#bdb5a4", fill_opacity=1).move_to([-1.4, 0.03, 0])
        ticks = m.VGroup(*[m.Line([-1.56, cy(c), 0], [-1.24, cy(c), 0], color=STONE_D, stroke_width=2) for c in range(9, 22)])
        m.VGroup(wall_l, wall_r, floor, stairs, column).shift(0.25 * m.UP)
        nums = m.VGroup(*[label(str(c), 18, INK).move_to([-0.85, cy(c) + 0.14, 0]) for c in range(10, 21, 2)])  # sit above their mark

        def water_at(c):
            return m.Rectangle(width=3.4, height=cy(c) - (BASE_Y - 0.2), stroke_width=0, fill_color="#1d5f9c", fill_opacity=0.75) \
                .move_to([-1.7, (cy(c) + BASE_Y - 0.2) / 2, 0])

        water = water_at(9.7)
        shaft = m.VGroup(wall_l, wall_r, floor, stairs, column, ticks, nums)
        place = m.VGroup(label("the nilometer on Roda Island, Cairo", 24, INK), label("built in the year 861", 24, YELLOW)) \
            .arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.12).move_to([3.6, 2.6, 0])
        self.line("They built nilometers: [staircases and marked columns, going down into the river.] "
                  "This one, on Roda Island in Cairo, [dates from the year 861.]",
                  m.AnimationGroup(m.FadeIn(water), m.FadeIn(shaft)), m.FadeIn(place, shift=0.1 * m.UP))
        unit = label("cubits (a forearm, about half a metre)", 20, DIM).move_to([-1.7, 3.4, 0])
        rules = [(12, "12 cubits: hunger", RED), (14, "14 cubits: joy", YELLOW), (16, "16 cubits: plenty", GREEN)]
        rows = m.VGroup(*[m.VGroup(m.DashedLine([-0.5, cy(c), 0], [1.1, cy(c), 0], color=col, stroke_width=2),
                                   label(t, 24, col).move_to([2.6, cy(c), 0])) for c, t, col in rules])
        pliny = label("as the Roman writer Pliny recorded", 20, DIM).move_to([3.6, 1.95, 0])
        self.line("Each year the flood climbed the column. The Roman writer Pliny recorded the rule: "
                  "[twelve cubits meant hunger,] [fourteen meant joy,] [sixteen meant plenty.]",
                  m.AnimationGroup(m.FadeIn(unit), m.FadeIn(pliny), m.Transform(water, water_at(12)), m.FadeIn(rows[0])),
                  m.AnimationGroup(m.Transform(water, water_at(14)), m.FadeIn(rows[1])),
                  m.AnimationGroup(m.Transform(water, water_at(16)), m.FadeIn(rows[2])))
        self.clear_all(0.7)

        # read, predict, tax
        col_icon = m.VGroup(m.Rectangle(width=0.3, height=1.6, stroke_color="#d9d2c3", stroke_width=1.5, fill_color="#bdb5a4", fill_opacity=1),
                            *[m.Line([-0.15, -0.6 + 0.3 * k, 0], [0.15, -0.6 + 0.3 * k, 0], color=STONE_D, stroke_width=2) for k in range(5)]).move_to([-4.2, 0.6, 0])
        grain = m.VGroup(*[wheat(x, -0.1, 0.9) for x in (-0.35, 0, 0.35)]).move_to([0, 0.6, 0])
        money = coins(4.2, 0.3)
        steps = m.VGroup(label("read the column", 24, INK).next_to(col_icon, m.DOWN, buff=0.35),
                         label("predict the harvest", 24, INK).next_to(grain, m.DOWN, buff=0.35),
                         label("set the taxes", 24, INK).next_to(money, m.DOWN, buff=0.35))
        steps[2].align_to(steps[1], m.UP)
        a1 = m.Arrow(col_icon.get_right(), grain.get_left(), buff=0.5, color=DIM, stroke_width=3)
        a2 = m.Arrow(grain.get_right(), money.get_left(), buff=0.5, color=DIM, stroke_width=3)
        self.line("So officials [read the column,] [predicted the harvest,] [and set the taxes.]",
                  m.AnimationGroup(m.FadeIn(col_icon), m.FadeIn(steps[0])),
                  m.AnimationGroup(m.GrowArrow(a1), m.FadeIn(grain), m.FadeIn(steps[1])),
                  m.AnimationGroup(m.GrowArrow(a2), m.FadeIn(money), m.FadeIn(steps[2])))
        idea = label("measure, then predict: the oldest kind of data science", 30, YELLOW).move_to([0, 2.7, 0])
        self.line("[Measure, then predict:] the oldest kind of data science.", m.FadeIn(idea, shift=0.1 * m.DOWN))
        self.clear_all(0.7)
        warn = m.VGroup(label("a prediction is only as good", 34, INK), label("as the data behind it", 34, INK)).arrange(m.DOWN, buff=0.18).move_to([0, 0.9, 0])
        fake = label("our first flood model learned from a river that never existed", 28, C_SYN).move_to([0, -0.6, 0])
        self.line("But [a prediction is only as good as the data behind it.] And at first, this project's flood model learned from "
                  "[a river that never existed.]",
                  m.FadeIn(warn, shift=0.1 * m.UP), m.FadeIn(fake, shift=0.1 * m.UP))
        self.clear_all(0.8)
        card = section_title("REAL DATA · PART 2", "Why real data beats made-up data", color=C_RIVER).move_to(m.ORIGIN)
        card.scale_to_fit_width(min(card.width, 11.5))
        self.play(m.FadeIn(card, shift=0.2 * m.UP), run_time=1.2)
        self.wait(1.6)
        self.clear_all(1.0)
        self.wait(0.3)
