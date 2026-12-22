"""Real data · Part 4 · Scene 9 — what real data changed (a rapid rise in a third of the made-up windows vs about 4 in
1,000 real ones), the scorecard on unseen years, an honest "not yet" list, what would help, and the radar callback."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from data_common import *
from nodes_common import end_card

ROOT = HERE.parents[1]
SRV = (ROOT / "web" / "server.py").read_text()
assert 'if threat == "CRITICAL" and node["status"] != "Hazardous":' in SRV and 'risk_label = "Rapid-rise chance"' in SRV
assert all(f in SRV for f in ('"landslide_gru.pth"', '"fire_gru.pth"', '"fire_model.joblib"'))
assert "this file keeps the\n# synthetic trainers of the other three nodes." in (ROOT / "ai" / "train_gru.py").read_text()  # slope, gas, pollution GRUs
SYN, TF = R["synthetic"], R["train"]["flood"]
REAL = 100 * TF["test_rises"] / TF["test_windows"]
assert round(SYN["rise_0p5_in_50min_pct"]) == 34 and round(10 * REAL) == 4  # 0.4 %, about 4 in 1,000
FL, FIRE, LS = TF["metrics"], R["fire"]["metrics"], R["landslide"]["metrics"]
NC, GRU = FL["no_change"]["mae_moving_m"], FL["gru"]["mae_moving_m"]
BEST = max(100 * (a - b) / a for a, b in zip(NC, GRU))
assert round(BEST) == 2


class Scorecard(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        q = label("what did real data change?", 30, PINK).move_to([0, 3.0, 0])
        self.line("[So, what did real data change?]", m.FadeIn(q))
        side = lambda t, c, v, note, x: m.VGroup(label(t, 24, c), label(v, 80, c), label("of windows held a rapid rise", 20, INK),
                                                 label(note, 16, DIM)).arrange(m.DOWN, buff=0.15).move_to([x, 0.6, 0])
        syn = side("the old made-up data", C_SYN, f"{SYN['rise_0p5_in_50min_pct']:.0f}%", "rise of 0.5 m or more within 50 minutes", -3.4)
        real = side("the real river, 2026", BLUE, f"{REAL:.1f}%", "rise of 0.5 m or more within 75 minutes", 3.4)
        self.line("[In the old made-up data, a third of all windows held a rapid rise.] [In the real river in 2026: about four in a thousand.]",
                  m.FadeIn(syn, shift=0.1 * m.UP), m.FadeIn(real, shift=0.1 * m.UP))
        msg = label("trained on a made-up world, a model learns a made-up world", 22, YELLOW).move_to([0, -2.1, 0])
        self.line("[A model trained on a made-up world learns a made-up world.] [These learned the real one, rare rises and all.]",
                  m.FadeIn(msg, shift=0.1 * m.UP), m.Indicate(real[1], color=YELLOW))
        self.wait(0.3)
        self.clear_all(0.6)

        # ── the scorecard ──
        ttl = label("the scorecard, on years they never saw", 26, INK).move_to([0, 3.05, 0])
        cx = (-6.3, -0.2, 1.8, 4.3)
        hdr = m.VGroup(*[label(t, 18, DIM).move_to([x, 2.2, 0], aligned_edge=m.LEFT) for t, x in zip(("", "the model", "the simple rule", ""), cx)])
        rows_data = [
            ("flood: rapid-rise warning", f"{FL['gru']['rapid_rise_auc']:.2f}", f"{FL['trend']['rapid_rise_auc']:.2f} trend", "✓ far better", GREEN),
            ("flood: river level", f"≤ {BEST:.0f}% better", "no change", "≈ barely", YELLOW),
            ("fire danger", f"{FIRE['boosted_trees']['roc_auc']:.2f}", f"{FIRE['calendar']['roc_auc']:.2f} calendar", "✓ better", GREEN),
            ("landslide danger", f"{LS['logistic']['roc_auc']:.2f}", f"{LS['rule_3day_rain']['roc_auc']:.2f} 3-day rain", "✓ slightly", GREEN)]
        rows = m.VGroup()
        for k, (what, mod, rule, verdict, c) in enumerate(rows_data):
            y = 1.45 - 0.8 * k
            rows.add(m.VGroup(label(what, 22, INK).move_to([cx[0], y, 0], aligned_edge=m.LEFT), label(mod, 24, PINK).move_to([cx[1], y, 0], aligned_edge=m.LEFT),
                              label(rule, 22, DIM).move_to([cx[2], y, 0], aligned_edge=m.LEFT), label(verdict, 22, c).move_to([cx[3], y, 0], aligned_edge=m.LEFT)))
        note = label("ROC scores: 0.5 is a coin toss, 1 is perfect", 18, DIM).move_to([0, -1.85, 0])
        self.line("[Here's the scorecard.] [All three warnings beat the simple rules, on years they never saw.]",
                  m.AnimationGroup(m.FadeIn(ttl), m.FadeIn(hdr)),
                  m.AnimationGroup(m.FadeIn(rows[0], shift=0.1 * m.RIGHT), m.FadeIn(rows[2], shift=0.1 * m.RIGHT), m.FadeIn(rows[3], shift=0.1 * m.RIGHT),
                                   m.FadeIn(note), lag_ratio=0.25))
        self.line("[The river-level forecast is the weak spot: it barely beats 'no change'.]", m.FadeIn(rows[1], shift=0.1 * m.RIGHT))
        self.wait(0.4)
        self.clear_all(0.6)

        # ── not yet ──
        nt = label("not yet", 30, RED).move_to([-6.3, 3.05, 0], aligned_edge=m.LEFT)
        items = ["the app's alarm still comes from the old tripwires and the level forecast;",
                 "the rise chance and danger scores are only displayed",
                 "the slope, gas and pollution forecasts still learn from made-up data",
                 "on a fast-rising river, more rain can lower the flood chance",
                 "2026 helped choose and correct the flood model: no longer a clean test",
                 "the landslide list is news-based, with rough locations"]
        lines = m.VGroup()
        y = 2.2
        for k, t in enumerate(items):
            cont = k == 1
            y -= 0.42 if cont else 0.72
            lines.add(m.VGroup(label("" if cont else "✗", 22, RED), label(t, 22, INK)).arrange(m.RIGHT, buff=0.25)
                      .move_to([-6.3 + (0.37 if cont else 0), y + 0.72, 0], aligned_edge=m.LEFT))
        self.line("[Now what's not done yet.] [In the app, the alarm still comes from the old tripwires and the level forecast,]",
                  m.FadeIn(nt), m.FadeIn(lines[0], shift=0.1 * m.RIGHT))
        self.line("[while the rise chance and the danger scores, the strongest parts, are only displayed.]", m.FadeIn(lines[1], shift=0.1 * m.RIGHT))
        self.line("[The slope, gas and pollution forecasts still learn from made-up data.]", m.FadeIn(lines[2], shift=0.1 * m.RIGHT))
        self.line("[On a fast-rising river, more rain can lower the flood chance.]", m.FadeIn(lines[3], shift=0.1 * m.RIGHT))
        self.line("[2026 helped choose and correct the flood model, so it's no longer a clean test.] [And the landslide list is weak.]",
                  m.FadeIn(lines[4], shift=0.1 * m.RIGHT), m.FadeIn(lines[5], shift=0.1 * m.RIGHT))
        self.wait(0.4)
        self.clear_all(0.6)

        # ── what would help ──
        ht = label("what would help", 30, GREEN).move_to([-6.3, 3.05, 0], aligned_edge=m.LEFT)
        helps = ["another monsoon, 2027, to check the percentages honestly",
                 "gauges further upstream, so a rise is seen before it arrives",
                 "a live fire feed, from NOAA-20 and NOAA-21",
                 "the rise chance wired into the alarm, with inputs kept in range"]
        hl = m.VGroup(*[m.VGroup(label("→", 22, GREEN), label(t, 22, INK)).arrange(m.RIGHT, buff=0.25) for t in helps]) \
            .arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.35).move_to([-6.3, 0.9, 0], aligned_edge=m.LEFT)
        self.line("[What would help most?] [Another monsoon to test on,] [and gauges further upstream, so a rise is seen before it arrives.]",
                  m.FadeIn(ht), m.FadeIn(hl[0], shift=0.1 * m.RIGHT), m.FadeIn(hl[1], shift=0.1 * m.RIGHT))
        self.line("[A live fire feed,] [and the rise chance wired into the alarm, with its inputs kept in range.]",
                  m.FadeIn(hl[2], shift=0.1 * m.RIGHT), m.FadeIn(hl[3], shift=0.1 * m.RIGHT))
        self.wait(0.4)
        self.clear_all(0.6)

        # ── the radar, once more ──
        scr = m.Circle(radius=1.5, stroke_color=GREEN, stroke_width=3, fill_color="#0d1712", fill_opacity=1).move_to([-3.6, 0.5, 0])
        rings = m.VGroup(*[m.Circle(radius=r, stroke_color=GREEN, stroke_width=1, stroke_opacity=0.35).move_to(scr) for r in (0.5, 1.0)])
        sweep = m.Line(scr.get_center(), scr.get_center() + [0, 1.5, 0], color=GREEN, stroke_width=3)
        blip = m.Dot(scr.get_center() + [0.35, 1.0, 0], radius=0.1, color=YELLOW)
        yr = label("1941", 26, PINK).next_to(scr, m.DOWN, buff=0.25)
        self.line("[In 1941, the radar saw the planes coming nearly an hour early.] [The warning was lost in a judgement about how far to trust it.]",
                  m.AnimationGroup(m.FadeIn(scr), m.FadeIn(rings), m.FadeIn(yr), m.FadeIn(sweep), m.FadeIn(blip, scale=1.5)),
                  m.Rotate(sweep, -2 * m.PI, about_point=scr.get_center(), run_time=3))
        trust = m.VGroup(label("a warning only helps", 26, INK), label("if you know how far to trust it", 26, INK)) \
            .arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.1).move_to([-0.9, 1.1, 0], aligned_edge=m.LEFT)
        why = m.VGroup(label("so: every model tested on years it never saw,", 22, YELLOW), label("and every weakness shown", 22, YELLOW)) \
            .arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.08).move_to([-0.9, -0.5, 0], aligned_edge=m.LEFT)
        self.line("[A warning only helps if you know how far to trust it.]", m.FadeIn(trust, shift=0.1 * m.UP))
        self.line("[That's why every model here was tested on years it never saw,] [and why we've shown you exactly where each one falls short.]",
                  m.FadeIn(why[0], shift=0.1 * m.UP), m.FadeIn(why[1], shift=0.1 * m.UP))
        self.line("[Thanks for watching.]", m.Indicate(blip, color=YELLOW, scale_factor=1.6))
        self.clear_all(0.8)
        card_, bar = end_card("Real data · Part 4: Training and results", "Thanks for watching", PINK)
        self.play(m.FadeIn(card_, shift=0.2 * m.UP), m.Create(bar), run_time=1.2)
        self.wait(2.5)
        self.clear_all(1.0)
        self.wait(0.3)
