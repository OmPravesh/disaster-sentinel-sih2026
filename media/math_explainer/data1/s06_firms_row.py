"""Real data · Part 1 · Scene 6 — one real FIRMS row: place, time, confidence, fire radiative power; saturation; what our downloader kept."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from data_common import *

F = R["fire"]
TYPICAL, STRONG = F["sample"]  # the median-FRP 2024 detection and the strongest one of 2024
assert STRONG == ["30.10084", "78.74023", "2024-05-14", "834", "h", "115.48"] and TYPICAL[5] == "2.32"
assert F["frp_mw"] == {"median": 2.4, "p99": 24.1, "max": 299.8} and F["total"] == 173954
assert set(F["confidence"]) == {"n", "h"}


class FirmsRow(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        heads = ["latitude", "longitude", "date", "time (UTC)", "confidence", "FRP (MW)"]
        xs = [-5.0, -2.95, -0.75, 1.5, 3.4, 5.25]
        hdr = m.VGroup(*[label(h, 22, DIM).move_to([x, 1.6, 0]) for h, x in zip(heads, xs)])
        rule = m.Line([-6.1, 1.3, 0], [6.1, 1.3, 0], color=FAINT, stroke_width=2)
        name = m.VGroup(label("NASA FIRMS", 30, YELLOW), label("Fire Information for Resource Management System", 22, DIM)) \
            .arrange(m.DOWN, buff=0.12).move_to([0, 2.85, 0])
        self.line("When VIIRS flags a fire pixel, NASA's FIRMS system, short for Fire Information for Resource Management System, "
                  "[adds it to a table,] usually within three hours.",
                  m.AnimationGroup(m.FadeIn(name), m.FadeIn(hdr), m.Create(rule)))
        vals = ["30.10084", "78.74023", "2024-05-14", "08:34", "h", "115.48"]
        row = m.VGroup(*[mono(v, 26, INK).move_to([x, 0.85, 0]) for v, x in zip(vals, xs)])
        ist = label("= 14:04 in India", 20, DIM).next_to(row[3], m.DOWN, buff=0.18)
        self.line("Here's a real row from our data: [the fourteenth of May, 2024,] [at 8:34 universal time, just after two in the afternoon in India,] "
                  "[at latitude 30.1, longitude 78.7.]",
                  m.FadeIn(row[2], shift=0.1 * m.UP), m.AnimationGroup(m.FadeIn(row[3], shift=0.1 * m.UP), m.FadeIn(ist)),
                  m.AnimationGroup(m.FadeIn(row[0], shift=0.1 * m.UP), m.FadeIn(row[1], shift=0.1 * m.UP)))
        self.line("Its confidence is [h, for high.] And the last column is [F R P, the fire radiative power:] how much heat the fire is sending out as light. "
                  "[This one: 115 megawatts.]",
                  m.FadeIn(row[4], shift=0.1 * m.UP), m.Indicate(hdr[5], color=YELLOW, scale_factor=1.15),
                  m.AnimationGroup(m.FadeIn(row[5], shift=0.1 * m.UP), m.Circumscribe(row[5], color=YELLOW)))

        # where 115 MW sits among all 173,954 detections (log axis)
        lo, hi = 0.5, 500.0
        x0, x1, y = -5.4, 5.4, -1.15
        X = lambda v: x0 + (x1 - x0) * (np.log10(v) - np.log10(lo)) / (np.log10(hi) - np.log10(lo))
        axis = m.Line([x0, y, 0], [x1, y, 0], color=DIM, stroke_width=2)
        ticks = m.VGroup(*[m.VGroup(m.Line([X(t), y - 0.07, 0], [X(t), y + 0.07, 0], color=DIM, stroke_width=2),
                                    label(f"{t:g}", 20, DIM).move_to([X(t), y - 0.32, 0])) for t in (1, 10, 100)])
        unit = label("fire radiative power, megawatts (log scale)", 20, DIM).move_to([0, y - 0.7, 0])

        def mark(v, txt, col, up=True):
            d = m.Dot([X(v), y, 0], radius=0.08, color=col)
            t = label(txt, 22, col).move_to([X(v), y + (0.42 if up else 0.42), 0])
            return m.VGroup(d, t)

        med = mark(F["frp_mw"]["median"], "typical: 2.4", GREEN)
        p99 = mark(F["frp_mw"]["p99"], "1 in 100 above 24", ORANGE)
        ours = mark(115.48, "this row: 115", YELLOW)
        top = mark(F["frp_mw"]["max"], "max: 300", RED)
        ours[1].shift(0.42 * m.UP)
        self.play(m.Create(axis), m.FadeIn(ticks), m.FadeIn(unit), run_time=0.8)
        self.line("That's the strongest fire of 2024 in our data. [A typical detection radiates just 2.4 megawatts,] "
                  "and [only one in a hundred passes 24.]",
                  m.AnimationGroup(m.FadeIn(ours), m.FadeIn(med)), m.FadeIn(p99))
        self.play(m.FadeIn(top), run_time=0.6)
        self.clear_all(0.7)

        # saturation of the 4 µm band
        tube = m.RoundedRectangle(width=0.55, height=4.2, corner_radius=0.27, stroke_color=INK, stroke_width=2.5).move_to([-3.4, 0.2, 0])
        lvl = m.ValueTracker(300)
        bottom, top_y = tube.get_bottom()[1] + 0.12, tube.get_top()[1] - 0.12
        Ty = lambda t: bottom + (top_y - bottom) * (t - 280) / (480 - 280)
        fill = m.always_redraw(lambda: m.Rectangle(width=0.38, height=max(0.02, Ty(min(lvl.get_value(), 367)) - bottom), stroke_width=0,
                                                   fill_color=RED if lvl.get_value() >= 367 else ORANGE, fill_opacity=1)
                               .move_to([-3.4, (bottom + Ty(min(lvl.get_value(), 367))) / 2, 0]))
        cap = m.DashedLine([-4.0, Ty(367), 0], [-2.8, Ty(367), 0], color=RED, stroke_width=3)
        cap_l = label("367 K: the band saturates", 24, RED).next_to(cap, m.RIGHT, buff=0.25)
        true_t = m.always_redraw(lambda: label(f"true pixel: {lvl.get_value():.0f} K", 26, INK).move_to([1.6, Ty(440), 0]))
        read_t = m.always_redraw(lambda: label(f"band reads: {min(lvl.get_value(), 367):.0f} K", 26, ORANGE if lvl.get_value() < 367 else RED)
                                 .move_to([1.6, Ty(410), 0]))
        name4 = label("the 4 µm band", 24, DIM).next_to(tube, m.DOWN, buff=0.2)
        self.add(tube, fill, name4)
        self.play(m.FadeIn(tube), m.FadeIn(name4), m.FadeIn(true_t), m.FadeIn(read_t), run_time=0.6)
        self.line("There's a limit, though: the four-micrometre band [saturates at 367 kelvin.] [Any pixel hotter than that reads the same,] "
                  "so for big fires the algorithm leans on other bands.",
                  m.AnimationGroup(m.Create(cap), m.FadeIn(cap_l)), lvl.animate(run_time=3.0).set_value(470))
        self.clear_all(0.7)

        # what our downloader kept
        years = list(range(2012, 2026))
        files = m.VGroup()
        for i, yv in enumerate(years):
            page = m.VGroup(m.Polygon([-0.25, -0.32, 0], [0.25, -0.32, 0], [0.25, 0.2, 0], [0.13, 0.32, 0], [-0.25, 0.32, 0],
                                      stroke_color=DIM, stroke_width=2, fill_color=CHIP, fill_opacity=1),
                            label(str(yv), 16, INK))
            page.move_to([-5.3 + (i % 7) * 0.72, 1.25 - (i // 7) * 0.95, 0])
            files.add(page)
        flab = label("one file a year, all of India", 22, DIM).next_to(files, m.UP, buff=0.25)
        filt = m.VGroup(m.RoundedRectangle(width=3.9, height=1.55, corner_radius=0.15, stroke_color=YELLOW, stroke_width=2.5, fill_color=CHIP, fill_opacity=1),
                        m.VGroup(label("inside Uttarakhand", 22, YELLOW), label("vegetation fires", 22, INK), label("nominal or high confidence", 22, INK))
                        .arrange(m.DOWN, buff=0.08)).move_to([1.45, 0.8, 0])
        filt[1].move_to(filt[0])
        a1 = m.Arrow(files.get_right(), filt.get_left(), buff=0.25, color=DIM, stroke_width=3)
        count = m.ValueTracker(0)
        num = m.always_redraw(lambda: label(f"{int(count.get_value()):,}", 44, C_FIRE).move_to([5.0, 1.0, 0]))
        rows_l = label("rows, 2012 – 2025", 22, INK).move_to([5.0, 0.4, 0])
        a2 = m.Arrow(filt.get_right(), [4.05, 0.8, 0], buff=0.1, color=DIM, stroke_width=3)
        self.line("Our downloader fetched [one archive file per year, for all of India,] from 2012 to 2025, then kept only "
                  "[vegetation fires inside Uttarakhand,] with nominal or high confidence.",
                  m.AnimationGroup(m.FadeIn(flab), m.LaggedStart(*[m.FadeIn(f, shift=0.1 * m.UP) for f in files], lag_ratio=0.08)),
                  m.AnimationGroup(m.GrowArrow(a1), m.FadeIn(filt)))
        self.add(num)
        self.line("The result: [a hundred and seventy-three thousand, nine hundred and fifty-four rows.] "
                  "Each one is a place and a moment when this satellite saw something burning.",
                  m.AnimationGroup(m.GrowArrow(a2), m.FadeIn(rows_l), count.animate(run_time=2.5, rate_func=m.linear).set_value(F["total"])))
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
