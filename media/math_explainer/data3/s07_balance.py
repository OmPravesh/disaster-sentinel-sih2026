"""Real data · Part 3 · Scene 7 — the rare-event problem: 879 rapid rises in 155,992 windows, the 99.4 % "always no"
trap, and the three ways training was tilted toward the rare windows (numbers replayed from the seeded trainer)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from data_common import *

ROOT = HERE.parents[1]
WIN, BAL = R["flood"]["windows"], R["train"]["flood"]["balance"]
SRC = (ROOT / "ai" / "train_flood_real.py").read_text()
assert "busy = (np.abs(y).max(1) >= 0.1) | (np.abs(x[:, :, 0]).max(1) >= 0.1)" in SRC
assert "keep = busy | (np.random.rand(len(x)) < 0.25)" in SRC and "np.where(busy[keep], 1.0, 4.0)" in SRC
assert "w = 1 + (pos_w ** 0.5 - 1) * rt[idx]" in SRC and "np.random.seed(42)" in SRC
TOTAL, RISES = WIN["total"], WIN["rises"]
assert (TOTAL, RISES) == (155992, 879) and round(TOTAL / RISES, -1) == 180
ACC = 100 * (1 - RISES / TOTAL)
assert f"{ACC:.1f}" == "99.4"
assert BAL["busy"] + BAL["calm"] == BAL["windows"] == 113193 and BAL["rises"] == 704 and round(BAL["calm_kept"] / BAL["calm"], 2) == 0.25
assert round(BAL["rise_weight"], 1) == 8.8 and round(BAL["rise_weight"]) == 9


class Balance(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        grid = m.VGroup(*[m.Dot(radius=0.07, color=FAINT) for _ in range(180)]).arrange_in_grid(12, 15, buff=0.15).move_to([-3.6, 0.35, 0])
        red = grid[97].copy().set_color(RED).scale(1.6)
        gl = label("180 windows: 1 rapid rise", 20, DIM).next_to(grid, m.DOWN, buff=0.25)
        cnt = m.VGroup(label(f"{TOTAL:,} windows", 26, INK), label(f"{RISES} rapid rises", 26, RED)).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.15) \
            .move_to([0.6, 2.35, 0], aligned_edge=m.LEFT)
        self.line("[Here's a catch.] [Of a hundred and fifty-six thousand windows, just eight hundred and seventy-nine hold a rapid rise:] "
                  "about one in a hundred and eighty.",
                  m.FadeIn(grid, lag_ratio=0.005), m.AnimationGroup(m.FadeIn(red, scale=2.0), m.FadeIn(gl), m.FadeIn(cnt)))
        box = m.VGroup(m.RoundedRectangle(width=5.1, height=0.9, corner_radius=0.12, stroke_color=PURPLE, stroke_width=2.5, fill_color=CHIP, fill_opacity=1),
                       label("a lazy model: always says 'no rise'", 22, PURPLE))
        box[1].move_to(box[0])
        box.move_to([0.6, 0.85, 0], aligned_edge=m.LEFT)
        acc = label(f"right {ACC:.1f}% of the time", 26, GREEN).move_to([0.6, -0.1, 0], aligned_edge=m.LEFT)
        caught = label(f"rapid rises caught: 0 of {RISES}", 26, RED).move_to([0.6, -0.75, 0], aligned_edge=m.LEFT)
        self.line("[A lazy model that always answers 'no rise'] [would be right ninety-nine point four percent of the time,] [and would never warn anyone.]",
                  m.FadeIn(box, shift=0.1 * m.LEFT), m.FadeIn(acc, shift=0.1 * m.UP), m.FadeIn(caught, shift=0.1 * m.UP))
        self.wait(0.6)
        self.clear_all(0.6)

        head = label("tilting training toward the rare windows", 28, GREEN).move_to([0, 3.0, 0])
        sub = label(f"training windows: {BAL['windows']:,}", 20, DIM).next_to(head, m.DOWN, buff=0.15)
        self.line("[So training was tilted toward the rare windows, in three ways.]", m.AnimationGroup(m.FadeIn(head), m.FadeIn(sub)))
        x0, wmax = -2.2, 8.0
        bw = lambda n: max(0.04, wmax * n / BAL["calm"])
        rowy = (1.6, 0.35, -1.3)
        names = m.VGroup(label("busy: river moved 10 cm or more", 20, INK), label("calm: it barely moved", 20, INK), label("rapid rises", 20, RED))
        for n_, y in zip(names, rowy):
            n_.move_to([x0 - 0.25, y, 0], aligned_edge=m.RIGHT)
        busy = m.Rectangle(width=bw(BAL["busy"]), height=0.42, stroke_width=0, fill_color=GREEN, fill_opacity=0.85).move_to([x0, rowy[0], 0], aligned_edge=m.LEFT)
        calm = m.Rectangle(width=bw(BAL["calm"]), height=0.42, stroke_width=0, fill_color=DIM, fill_opacity=0.6).move_to([x0, rowy[1], 0], aligned_edge=m.LEFT)
        kept = m.Rectangle(width=bw(BAL["calm_kept"]), height=0.42, stroke_width=0, fill_color=GREEN, fill_opacity=0.85).move_to([x0, rowy[1], 0], aligned_edge=m.LEFT)
        gone = m.Rectangle(width=bw(BAL["calm"]), height=0.42, stroke_color=FAINT, stroke_width=1.5).move_to([x0, rowy[1], 0], aligned_edge=m.LEFT)
        bl = label(f"{BAL['busy']:,}: all kept", 20, GREEN).next_to(busy, m.RIGHT, buff=0.15)
        cl = label(f"{BAL['calm']:,}", 20, DIM).next_to(calm, m.UP, buff=0.08).align_to(calm, m.RIGHT)
        kl = label(f"{BAL['calm_kept']:,} kept: a random quarter", 20, GREEN).next_to(kept, m.DOWN, buff=0.1).align_to(kept, m.LEFT)
        self.line("[First, it kept every window where the river moved at least ten centimetres,] [but only a random quarter of the calm ones.]",
                  m.AnimationGroup(m.FadeIn(names[:2]), m.GrowFromEdge(busy, m.LEFT), m.FadeIn(bl), m.GrowFromEdge(calm, m.LEFT), m.FadeIn(cl)),
                  m.AnimationGroup(m.FadeIn(gone), m.FadeIn(kept), calm.animate.set_fill(opacity=0.0), m.FadeIn(kl)))
        x4 = label("× 4 for levels", 24, YELLOW).next_to(kept, m.RIGHT, buff=0.25)
        why = label("each one stands in for the three left out", 20, DIM).move_to([x4.get_left()[0], rowy[1] - 0.8, 0], aligned_edge=m.LEFT)
        self.line("[Second, each calm window kept counts four times when it learns levels,] "
                  "[so the model doesn't start expecting movement that isn't there.]",
                  m.FadeIn(x4, scale=1.3), m.FadeIn(why))
        rise = m.Rectangle(width=bw(BAL["rises"]), height=0.42, stroke_width=0, fill_color=RED, fill_opacity=0.9).move_to([x0, rowy[2], 0], aligned_edge=m.LEFT)
        rl = label(f"{BAL['rises']}", 20, RED).next_to(rise, m.RIGHT, buff=0.15)
        x9 = label(f"× {BAL['rise_weight']:.1f} for the alarm", 24, YELLOW).next_to(rl, m.RIGHT, buff=0.35)
        self.line("[Third, when it learns to raise the alarm,] [each rapid rise counts almost nine times as much.]",
                  m.AnimationGroup(m.FadeIn(names[2]), m.GrowFromEdge(rise, m.LEFT), m.FadeIn(rl)), m.FadeIn(x9, scale=1.3))
        end = label("ignoring the floods no longer pays", 26, GREEN).move_to([0, -2.0, 0])
        self.line("[Now, ignoring the floods no longer pays.]", m.FadeIn(end, shift=0.1 * m.UP))
        self.wait(0.8)
        self.clear_all(0.8)
        self.wait(0.3)
