"""Real data · Part 1 · Scene 9 — summary: four real sources feeding three models, and what's next."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from data_common import *

assert R["fire"]["total"] == 173954 and R["landslide"]["uk_events"] == 131 and len(R["map"]["stations"]) == 7


def src_box(title, lines, col, x):
    r = m.RoundedRectangle(width=2.85, height=2.3, corner_radius=0.14, stroke_color=col, stroke_width=2.5, fill_color=CHIP, fill_opacity=1)
    body = m.VGroup(label(title, 24, col), *[label(t, 19, INK if i == 0 else DIM) for i, t in enumerate(lines)]).arrange(m.DOWN, buff=0.12)
    body.move_to(r)
    return m.VGroup(r, body).move_to([x, 1.05, 0])


class Summary(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        boxes = m.VGroup(
            src_box("Satellite", ["fires: VIIRS, FIRMS", "2012 – 2025", "173,954 detections"], C_FIRE, -4.65),
            src_box("Weather model", ["ERA5 via Open-Meteo", "hourly, since 1940", "≈ 9 – 30 km squares"], C_WEATHER, -1.55),
            src_box("River gauges", ["CWC, every 15 min", "2023 – 2026", "7 gauges"], C_RIVER, 1.55),
            src_box("News catalog", ["NASA landslides", "2007 – 2016", "131 in Uttarakhand"], C_SLIDE, 4.65),
        )
        self.line("So that's our data: [a satellite that spots fires,] [a weather model that replays the sky,] "
                  "[gauges beside the rivers,] and [a catalog built from the news.]",
                  *[m.FadeIn(b, shift=0.15 * m.UP) for b in boxes])
        models = m.VGroup(*[m.VGroup(m.RoundedRectangle(width=2.6, height=0.8, corner_radius=0.12, stroke_color=C_MODEL, stroke_width=2.5,
                                                        fill_color=CHIP, fill_opacity=1), label(t, 22, C_MODEL))
                            for t in ("flood model", "landslide model", "fire model")]).arrange(m.RIGHT, buff=0.7).move_to([0, -1.55, 0])
        for g in models:
            g[1].move_to(g[0])
        feeds = [(1, 0), (2, 0), (1, 1), (3, 1), (1, 2), (0, 2)]  # (source, model): weather feeds all three
        arrows = m.VGroup(*[m.Arrow(boxes[a][0].get_bottom(), models[b][0].get_top(), buff=0.1, stroke_width=2.2, color=DIM,
                                    max_tip_length_to_length_ratio=0.08) for a, b in feeds])
        self.line("Only the first is a satellite picture. But all four [are real measurements of real places,] "
                  "and together they [feed our three models.]",
                  m.Indicate(m.VGroup(*[b[1][0] for b in boxes]), color=YELLOW, scale_factor=1.15),
                  m.AnimationGroup(m.LaggedStart(*[m.GrowArrow(a) for a in arrows], lag_ratio=0.1), m.FadeIn(models, shift=0.1 * m.UP)))
        self.line("That's exactly what this project was missing before. In the next part, we'll open these files, put them on a map, "
                  "and see why [real data beats the made-up data] this project started with.",
                  m.Indicate(m.VGroup(*[g[1] for g in models]), color=YELLOW, scale_factor=1.15))
        self.clear_all(0.8)
        card, bar = end_card("Real data · Part 1: How satellites see the Earth", "Next: Part 2 · The real data, and why it beats made-up data", YELLOW)
        self.play(m.FadeIn(card, shift=0.2 * m.UP), m.Create(bar), run_time=1.2)
        self.wait(2.5)
        self.clear_all(1.0)
        self.wait(0.3)
