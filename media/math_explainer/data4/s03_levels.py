"""Real data · Part 4 · Scene 3 — the level forecast against two simple rules ("no change", "trend of the last hour") on
2026, the honest result (at best about 2 % better on moving water, no better over all windows), and the clean rise the
model worried about most: a 1.1 m rise forecast as ~10 cm, but a 12 % rise chance, above 99 windows in 100."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from data_common import *

ROOT = HERE.parents[1]
SRC = (ROOT / "ai" / "train_flood_real.py").read_text()
assert "slope = (xt[:, -1, 0] - xt[:, -5, 0]) / 4  # metres per step over the last hour" in SRC
assert "moving = np.abs(y).max(1) >= 0.2" in SRC
TF = R["train"]["flood"]
M = TF["metrics"]
NC, TRD, GRU = (M[k]["mae_moving_m"] for k in ("no_change", "trend", "gru"))
BETTER = [100 * (a - b) / a for a, b in zip(NC, GRU)]
assert all(b > 0 for b in BETTER) and round(max(BETTER)) == 2
assert all(g >= n for g, n in zip(M["gru"]["mae_all_m"], M["no_change"]["mae_all_m"]))  # no better over all windows
assert round(100 * NC[0]) == 10 and round(100 * NC[-1], -1) == 30
EX = TF["example_hit"]
NAME = {s["code"]: s["name"] for s in R["map"]["stations"]}[EX["code"]]
assert NAME == "Lambagarh" and max(EX["y"]) == 1.1 and round(100 * max(EX["pred"]), -1) == 10
assert round(EX["risk_pct"]) == 12 and EX["risk_pct"] > TF["risk_pct_quantiles"][2]  # above the 99th percentile
C_NC, C_TR, C_GRU = INK, ORANGE, PINK


class Levels(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        q = label("did it learn to forecast the river?", 30, PINK).move_to([0, 3.0, 0])
        beat = label("to judge it: something to beat", 22, DIM).next_to(q, m.DOWN, buff=0.15)
        self.line("[So, did it learn to forecast the river?] [To judge that, you need something to beat.]", m.FadeIn(q), m.FadeIn(beat))
        # a sketch: a river's last hours, then two simple forecasts
        hx = np.linspace(-5.2, -0.4, 11)
        hy = [-0.9, -0.85, -0.9, -0.8, -0.7, -0.62, -0.5, -0.35, -0.2, -0.05, 0.1]
        past = m.VMobject(stroke_color=BLUE, stroke_width=3.5).set_points_as_corners([[x, y + 0.6, 0] for x, y in zip(hx, hy)])
        now = m.Dot([hx[-1], hy[-1] + 0.6, 0], radius=0.07, color=BLUE)
        nl = label("now", 28, BLUE).next_to(now, m.DOWN, buff=0.15)
        fx = [hx[-1], hx[-1] + 2.4]
        flat = m.DashedLine([fx[0], hy[-1] + 0.6, 0], [fx[1], hy[-1] + 0.6, 0], color=C_NC, stroke_width=3)
        fl = label("'no change'", 22, C_NC).next_to(flat, m.RIGHT, buff=0.15)
        slope = (hy[-1] - hy[-5]) / 4 / (hx[1] - hx[0])
        trend = m.DashedLine([fx[0], hy[-1] + 0.6, 0], [fx[1], hy[-1] + 0.6 + slope * 2.4, 0], color=C_TR, stroke_width=3)
        tl = label("'trend'", 22, C_TR).next_to(trend.get_end(), m.RIGHT, buff=0.15)
        sk = label("a sketch", 18, DIM).move_to([-4.6, -1.5, 0])
        self.line("[The simplest forecast of all: the river stays exactly where it is.] [Call it 'no change'.]",
                  m.AnimationGroup(m.Create(past), m.FadeIn(now), m.FadeIn(nl), m.FadeIn(sk)), m.AnimationGroup(m.Create(flat), m.FadeIn(fl)))
        self.line("[A slightly smarter one: the river keeps moving the way it moved over the last hour.] [Call it 'trend'.]",
                  m.FadeIn(m.VGroup(*[m.Dot([x, y + 0.6, 0], radius=0.06, color=YELLOW) for x, y in zip(hx[-5:], hy[-5:])]), lag_ratio=0.2),
                  m.AnimationGroup(m.Create(trend), m.FadeIn(tl)))
        self.wait(0.3)
        self.clear_all(0.6)

        # ── the 2026 test ──
        ox, oy, W, H = -5.6, -1.75, 6.6, 4.2
        px = lambda k: ox + 0.6 + (W - 1.0) * k / 4
        py = lambda v: oy + H * v / 0.35
        ax = m.VGroup(m.Line([ox, oy, 0], [ox + W, oy, 0], color=DIM, stroke_width=2), m.Line([ox, oy, 0], [ox, oy + H, 0], color=DIM, stroke_width=2))
        xt = m.VGroup(*[label(f"+{15 * (k + 1)}", 18, DIM).next_to([px(k), oy, 0], m.DOWN, buff=0.12) for k in range(5)])
        xl = label("minutes ahead", 18, DIM).next_to(xt, m.DOWN, buff=0.1)
        yt = m.VGroup(*[label(f"{c} cm", 18, DIM).next_to([ox, py(c / 100), 0], m.LEFT, buff=0.12) for c in (10, 20, 30)])
        ttl = label("average error, 2026, moving water only", 22, INK).move_to([ox, oy + H + 0.3, 0], aligned_edge=m.LEFT)
        self.line("[On the 2026 test, counting only windows where the water was moving,] [here's the average error at each step ahead.]",
                  m.AnimationGroup(m.Create(ax), m.FadeIn(xt), m.FadeIn(xl), m.FadeIn(yt)), m.FadeIn(ttl))
        mk = lambda vals, col, w: m.VGroup(m.VMobject(stroke_color=col, stroke_width=w).set_points_as_corners([[px(k), py(v), 0] for k, v in enumerate(vals)]),
                                           *[m.Dot([px(k), py(v), 0], radius=0.06, color=col) for k, v in enumerate(vals)])
        l_nc, l_tr, l_gru = mk(NC, C_NC, 4), mk(TRD, C_TR, 3), mk(GRU, C_GRU, 3)
        key = m.VGroup(*[m.VGroup(m.Line([0, 0, 0], [0.4, 0, 0], color=c, stroke_width=4), label(t, 20, c)).arrange(m.RIGHT, buff=0.15)
                         for t, c in (("no change", C_NC), ("trend", C_TR), ("the model", C_GRU))]).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.12) \
            .move_to([ox + 0.4, oy + H - 0.5, 0], aligned_edge=m.LEFT)
        self.line("[The error grows from about ten centimetres, fifteen minutes ahead,] [to about thirty, seventy-five minutes ahead.]",
                  m.AnimationGroup(m.Create(l_nc[0]), m.FadeIn(l_nc[1:]), m.FadeIn(key[0])),
                  m.AnimationGroup(m.Create(l_tr[0]), m.FadeIn(l_tr[1:]), m.FadeIn(key[1])))
        rows = [("", "+15 min", "+75 min")] + [(n, f"{100 * v[0]:.1f}", f"{100 * v[-1]:.1f}") for n, v in (("no change", NC), ("trend", TRD), ("the model", GRU))]
        cols = (C_NC, C_TR, C_GRU)
        tab = m.VGroup(*[m.VGroup(*[label(c, 20, DIM if r == 0 else cols[r - 1]).move_to([1.9 + (0 if j == 0 else 1.5 + 1.2 * j), 1.8 - 0.45 * r, 0],
                                                                                         aligned_edge=m.LEFT if j == 0 else m.ORIGIN)
                                    for j, c in enumerate(row)]) for r, row in enumerate(rows)])
        unit = label("error in cm", 18, DIM).next_to(tab, m.UP, buff=0.2).align_to(tab, m.RIGHT)
        self.line("[The model's line sits just under 'no change':] [at best, about two percent better.]",
                  m.AnimationGroup(m.Create(l_gru[0]), m.FadeIn(l_gru[1:]), m.FadeIn(key[2])), m.AnimationGroup(m.FadeIn(tab), m.FadeIn(unit)))
        ALL = {k: M[k]["mae_all_m"] for k in ("no_change", "gru")}
        allw = m.VGroup(label("all windows, calm ones too:", 20, INK),
                        label(f"no change {100 * ALL['no_change'][0]:.1f} → {100 * ALL['no_change'][-1]:.1f} cm", 20, C_NC),
                        label(f"the model {100 * ALL['gru'][0]:.1f} → {100 * ALL['gru'][-1]:.1f} cm", 20, C_GRU)) \
            .arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.1).move_to([2.0, -0.85, 0], aligned_edge=m.LEFT)
        self.line("[Over all windows, calm ones included, it doesn't beat 'no change' at all.]", m.FadeIn(allw, shift=0.1 * m.UP))
        why = m.VGroup(label("over 75 minutes, a river", 22, YELLOW), label("mostly carries on as it was", 22, YELLOW)) \
            .arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.08).move_to([2.0, -1.95, 0], aligned_edge=m.LEFT)
        self.line("[That's disappointing, but not unusual:] [over the next seventy-five minutes, a river mostly carries on as it was.]",
                  m.Indicate(l_nc[0], color=YELLOW, scale_factor=1.0), m.FadeIn(why, shift=0.1 * m.UP))
        self.wait(0.4)
        self.clear_all(0.6)

        # ── the clean rise it worried about most ──
        ex0, sx, sy = -5.4, 0.5, 1.9
        ey0 = -2.4 - sy * min(EX["x_dlevel"])  # the lowest point sits just above the captions
        exy = lambda i, v: [ex0 + sx * i, ey0 + sy * v, 0]  # i: 0-9 history, 9 = now, 10-14 ahead
        hist = m.VMobject(stroke_color=BLUE, stroke_width=3.5).set_points_as_corners([exy(i, v) for i, v in enumerate(EX["x_dlevel"])])
        fut = m.VMobject(stroke_color=BLUE, stroke_width=3.5).set_points_as_corners([exy(9 + k, v) for k, v in enumerate([0.0] + EX["y"])])
        nowl = m.DashedLine(exy(9, min(EX["x_dlevel"])), exy(9, 1.25), color=DIM, stroke_width=1.5)
        nl2 = label("now", 26, DIM).next_to(nowl, m.UP, buff=0.08)
        zero = m.DashedLine(exy(0, 0), exy(14, 0), color=FAINT, stroke_width=1.2)
        rise = label(f"+{max(EX['y']):.1f} m in 75 min", 24, BLUE).next_to(exy(14, max(EX["y"])), m.UP, buff=0.15)
        head = label(f"{NAME}, 2026: the clean rise the model worried about most", 22, INK).move_to([0, 3.05, 0])
        self.line("[Here's the clean, rapid rise in 2026 that worried the model most.] "
                  "[In seventy-five minutes, the river at Lambagarh rose one point one metres.]",
                  m.AnimationGroup(m.FadeIn(head), m.Create(zero), m.Create(hist), m.Create(nowl), m.FadeIn(nl2)),
                  m.AnimationGroup(m.Create(fut), m.FadeIn(rise)))
        pred = m.VMobject(stroke_color=PINK, stroke_width=3.5).set_points_as_corners([exy(9 + k, v) for k, v in enumerate([0.0] + EX["pred"])])
        pl = label(f"the model's forecast: +{100 * max(EX['pred']):.0f} cm", 22, PINK).next_to(exy(14, EX["pred"][-1]), m.RIGHT, buff=0.25)
        self.line("[The model's level forecast: about ten centimetres.] [Far too low.]",
                  m.AnimationGroup(m.Create(pred), m.FadeIn(pl)), m.Indicate(pl, color=RED, scale_factor=1.05))
        gauge = m.VGroup(label("its rise chance", 22, PINK), label(f"{EX['risk_pct']:.0f}%", 56, PINK),
                         label("higher than 99 windows in 100", 20, YELLOW)).arrange(m.DOWN, buff=0.12).move_to([4.6, 0.6, 0])
        self.line("[But its rise chance read twelve percent:] [higher than ninety-nine windows in a hundred.]",
                  m.FadeIn(gauge[:2], shift=0.1 * m.LEFT), m.FadeIn(gauge[2], shift=0.1 * m.UP))
        nxt = m.VGroup(label("the level line is weak;", 22, INK), label("the warning might not be", 22, INK)) \
            .arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.08).move_to([2.3, -1.7, 0], aligned_edge=m.LEFT)
        self.line("[So the level line is weak,] [but the warning might not be. That's what we test next.]",
                  m.FadeIn(nxt, shift=0.1 * m.UP), m.Indicate(gauge[1], color=YELLOW))
        self.wait(0.8)
        self.clear_all(0.8)
        self.wait(0.3)
