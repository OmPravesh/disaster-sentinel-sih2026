"""Real data · Part 2 · Scene 8 — how the live hub uses real data: live weather every 30 min from the same model family, the flood inputs, and the 0–100 danger score."""
import sys, pathlib, re
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from data_common import *

ROOT = HERE.parents[1]
assert R["landslide"]["warning_index"] == 95 and R["fire"]["warning_index"] == 90
FS = json.loads((ROOT / "models" / "flood_gru_scaler.json").read_text())
assert FS["features"] == ["dlevel_m", "rain_1h_mm", "rain_24h_mm"] and FS["rapid_rise_m"] == 0.5 and "ERA5" in FS["data"]
STEP, HIST, AHEAD = map(int, re.search(r"STEP_MIN, HIST, AHEAD = (\d+), (\d+), (\d+)", (ROOT / "ai" / "train_flood_real.py").read_text()).groups())
assert STEP == FS["step_min"] == 15 and STEP * HIST == 150 and STEP * AHEAD == 75
SRV = (ROOT / "web" / "server.py").read_text()
assert "every 30 min" in SRV and '"models": "ecmwf_ifs025"' in SRV and "if not 2 <= today.month <= 6:" in SRV
NODES = R["map"]["nodes"]


def chip(title, sub, col, w=3.3):
    t = m.VGroup(label(title, 24, col), label(sub, 18, DIM)).arrange(m.DOWN, buff=0.06)
    box = m.RoundedRectangle(width=max(w, t.width + 0.4), height=0.95, corner_radius=0.12, stroke_color=col, stroke_width=2.5, fill_color=CHIP, fill_opacity=1)
    return m.VGroup(box, t.move_to(box))


def cloud(col=C_WEATHER):
    return m.VGroup(*[m.Circle(radius=r, stroke_width=0, fill_color=col, fill_opacity=0.9).move_to([x, y, 0])
                      for r, x, y in ((0.3, -0.3, 0), (0.42, 0.1, 0.15), (0.3, 0.5, 0), (0.28, 0.1, -0.12))])


def clock(r=0.42):
    face = m.Circle(radius=r, stroke_color=INK, stroke_width=2.5)
    hands = m.VGroup(m.Line([0, 0, 0], [0, 0.75 * r, 0], color=INK, stroke_width=3), m.Line([0, 0, 0], [0, -0.85 * r, 0], color=YELLOW, stroke_width=3))
    return m.VGroup(face, hands)


class LiveHub(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        hub = chip("the hub", "on the Jetson", YELLOW, 2.6).move_to([-3.4, 0.0, 0])
        nodes = m.VGroup(chip("flood node", NODES["FLD1"][2], C_RIVER), chip("landslide node", NODES["SLD2"][2], C_SLIDE),
                         chip("fire node", NODES["FIR3"][2], C_FIRE)).arrange(m.DOWN, buff=0.35).move_to([3.4, 0.0, 0])
        links = m.VGroup(*[m.Line(hub.get_right(), n.get_left(), color=FAINT, stroke_width=2) for n in nodes])
        om = m.VGroup(cloud(), label("Open-Meteo", 22, C_WEATHER)).arrange(m.DOWN, buff=0.12).move_to([-3.4, 2.5, 0])
        clk = m.VGroup(clock(), label("every 30 min", 20, INK)).arrange(m.DOWN, buff=0.1).move_to([-5.7, 1.0, 0])
        fetch = m.Arrow(om.get_bottom(), hub.get_top(), buff=0.15, color=C_WEATHER, stroke_width=3)
        self.play(m.FadeIn(hub), m.FadeIn(nodes), m.Create(links), m.FadeIn(clk), run_time=0.8)
        self.line("So how does real data reach the live system? [Every thirty minutes,] [the hub asks Open-Meteo for the latest weather] at each node.",
                  m.Rotate(clk[0][1][1], angle=-2 * np.pi, about_point=clk[0][0].get_center(), run_time=1.5),
                  m.AnimationGroup(m.FadeIn(om), m.GrowArrow(fetch), m.LaggedStart(*[m.ShowPassingFlash(l.copy().set_stroke(YELLOW, width=5), time_width=0.6)
                                                                                    for l in links], lag_ratio=0.2)))
        same = m.VGroup(label("live: ECMWF's forecast model", 22, C_WEATHER), label("training: ERA5, made by ECMWF", 22, C_WEATHER)) \
            .arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.1).move_to([0.1, 2.55, 0])
        self.line("It asks for [the same family of weather model] the training data came from, so [the live numbers look like the ones the models learned on.]",
                  m.FadeIn(same[0], shift=0.1 * m.UP), m.FadeIn(same[1], shift=0.1 * m.UP))
        self.clear_all(0.6)

        # the flood node: its own sensor + rain in, level + rise chance out
        sensor = m.VGroup(m.Rectangle(width=0.9, height=0.4, stroke_color=INK, stroke_width=2, fill_color=CHIP, fill_opacity=1),
                          *[m.Arc(radius=0.25 + 0.15 * k, start_angle=-np.pi / 2 - 0.5, angle=1.0, color=C_RIVER, stroke_width=2).shift(0.15 * m.DOWN) for k in range(3)]) \
            .move_to([-5.4, 2.3, 0])
        water = m.Rectangle(width=1.7, height=0.4, stroke_width=0, fill_color="#1d4f7a", fill_opacity=0.9).move_to([-5.4, 1.05, 0])
        gap = m.DoubleArrow([-4.75, 2.05, 0], [-4.75, 1.3, 0], buff=0, color=DIM, stroke_width=2, tip_length=0.12)
        gl = label("distance to water", 18, DIM).next_to(water, m.DOWN, buff=0.15)
        rainy = m.VGroup(cloud().scale(0.75), *[m.Line([x, -0.45, 0], [x - 0.1, -0.75, 0], color=C_WEATHER, stroke_width=2.5) for x in (-0.25, 0.05, 0.35)]) \
            .move_to([-5.4, -1.0, 0])
        lvl = chip("river level", "last 2½ hours, from the sensor", C_RIVER, 3.6).move_to([-1.8, 1.55, 0])
        rain = chip("rain", "last hour and last day", C_WEATHER, 3.6).move_to([-1.8, -1.0, 0])
        a1 = m.Arrow([-4.45, 1.55, 0], lvl.get_left(), buff=0.1, color=DIM, stroke_width=3)
        a2 = m.Arrow(rainy.get_right(), rain.get_left(), buff=0.15, color=DIM, stroke_width=3)
        gru = chip("flood model", "trained on CWC gauges", YELLOW, 3.0).move_to([3.0, 0.3, 0])
        b1 = m.Arrow(lvl.get_right(), gru.get_left() + [0, 0.15, 0], buff=0.15, color=DIM, stroke_width=3)
        b2 = m.Arrow(rain.get_right(), gru.get_left() + [0, -0.15, 0], buff=0.15, color=DIM, stroke_width=3)
        out = m.VGroup(label("the level, 15 to 75 min ahead", 22, INK), label("the chance it rises 0.5 m or more", 22, RED)) \
            .arrange(m.DOWN, buff=0.12).move_to([3.0, -1.75, 0])
        b3 = m.Arrow(gru.get_bottom(), out.get_top(), buff=0.12, color=YELLOW, stroke_width=3)
        self.line("The flood node has [its own water sensor.] [Two and a half hours of its readings,] [plus the last hour and day of rain,] "
                  "[go into the flood model.]",
                  m.AnimationGroup(m.FadeIn(sensor), m.FadeIn(water), m.GrowFromCenter(gap), m.FadeIn(gl)),
                  m.AnimationGroup(m.GrowArrow(a1), m.FadeIn(lvl, shift=0.1 * m.RIGHT)),
                  m.AnimationGroup(m.FadeIn(rainy), m.GrowArrow(a2), m.FadeIn(rain, shift=0.1 * m.RIGHT)),
                  m.AnimationGroup(m.GrowArrow(b1), m.GrowArrow(b2), m.FadeIn(gru)))
        self.line("Out come [the river level, every fifteen minutes up to seventy-five minutes ahead,] and [the chance of a rapid rise.]",
                  m.AnimationGroup(m.GrowArrow(b3), m.FadeIn(out[0], shift=0.1 * m.DOWN)), m.FadeIn(out[1], shift=0.1 * m.DOWN))
        self.wait(0.6)
        self.clear_all(0.6)

        # landslide and fire: a month of weather in, a 0–100 score out
        days = m.VGroup(*[m.Rectangle(width=0.09, height=0.1 + 0.9 * abs(np.sin(1.7 * k) * np.cos(0.6 * k)), stroke_width=0, fill_color=C_WEATHER, fill_opacity=0.8)
                          for k in range(31)]).arrange(m.RIGHT, buff=0.03, aligned_edge=m.DOWN).move_to([-4.6, 1.9, 0])
        dl = label("the last month of weather", 22, C_WEATHER).next_to(days, m.DOWN, buff=0.2)
        mdl = chip("landslide or fire model", "trained on NASA records", YELLOW, 3.6).move_to([0.1, 1.9, 0])
        b1 = m.Arrow(days.get_right(), mdl.get_left(), buff=0.12, color=DIM, stroke_width=3)
        arc = m.Arc(radius=1.2, start_angle=np.pi, angle=-np.pi, color=FAINT, stroke_width=14).move_to([4.6, 1.6, 0])
        warm = m.Arc(radius=1.2, start_angle=np.pi * 0.1, angle=-np.pi * 0.1, color=RED, stroke_width=14)
        warm.shift(arc.get_arc_center() - warm.get_arc_center())
        nums = m.VGroup(label("0", 20, DIM).next_to(arc.point_from_proportion(0), m.DOWN, buff=0.1), label("100", 20, DIM).next_to(arc.point_from_proportion(1), m.DOWN, buff=0.1))
        needle = m.Line(arc.get_arc_center(), arc.get_arc_center() + 1.0 * np.array([np.cos(0.55 * np.pi), np.sin(0.55 * np.pi), 0]), color=YELLOW, stroke_width=4)
        b2 = m.Arrow(mdl.get_right(), arc.get_left() + [0, 0.4, 0], buff=0.2, color=YELLOW, stroke_width=3)
        sl = label("danger today: 0 – 100", 22, YELLOW).move_to([4.6, 0.0, 0])
        self.line("The landslide and fire nodes send [the last month of weather] to their models, and get back [a danger score from zero to a hundred.]",
                  m.AnimationGroup(m.LaggedStart(*[m.GrowFromEdge(d, m.DOWN) for d in days], lag_ratio=0.03), m.FadeIn(dl), m.GrowArrow(b1), m.FadeIn(mdl)),
                  m.AnimationGroup(m.GrowArrow(b2), m.Create(arc), m.FadeIn(nums), m.FadeIn(needle), m.FadeIn(sl)))
        ranks = m.VGroup(*[m.Line([0, 0, 0], [0, 0.35, 0], color=RED if k >= 90 else DIM, stroke_width=3) for k in range(100)]).arrange(m.RIGHT, buff=0.065).move_to([0, -1.55, 0])
        rk = label("all the days the model learned from, calmest to most dangerous", 20, DIM).next_to(ranks, m.UP, buff=0.15)
        top = label("90+: the riskiest 10% of fire-season days", 22, RED).next_to(ranks, m.DOWN, buff=0.15)
        self.line("The score is a ranking: [ninety means today's weather looks riskier than ninety percent of the days the model learned from.]",
                  m.AnimationGroup(m.Rotate(needle, angle=-0.45 * np.pi, about_point=arc.get_arc_center()), m.Create(warm), m.FadeIn(rk),
                                   m.LaggedStart(*[m.FadeIn(r) for r in ranks], lag_ratio=0.01), m.FadeIn(top)))
        self.wait(0.6)
        self.clear_all(0.6)

        months = m.VGroup(*[m.VGroup(m.RoundedRectangle(width=0.85, height=0.6, corner_radius=0.08, stroke_width=0,
                                                         fill_color=C_FIRE if 1 <= i <= 5 else FAINT, fill_opacity=0.9 if 1 <= i <= 5 else 0.6),
                                      label(t, 20, INK)) for i, t in enumerate(["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])])
        for g in months:
            g[1].move_to(g[0])
        months.arrange(m.RIGHT, buff=0.12).move_to([0, 1.2, 0])
        ft = label("the fire model only learned February – June", 24, C_FIRE).next_to(months, m.UP, buff=0.3)
        dec = m.VGroup(label("fire danger in December:", 26, INK), label("no score", 26, DIM)).arrange(m.RIGHT, buff=0.25).move_to([0, -0.4, 0])
        ring = m.SurroundingRectangle(months[11], color=YELLOW, buff=0.06)
        motto = label("better no number than a wrong one", 26, YELLOW).move_to([0, -1.6, 0])
        self.line("Outside the fire season, [the fire score switches off,] because the model never saw a December day. [Better no number than a wrong one.]",
                  m.AnimationGroup(m.FadeIn(months, lag_ratio=0.05), m.FadeIn(ft), m.Create(ring), m.FadeIn(dec)), m.FadeIn(motto, shift=0.1 * m.UP))
        self.wait(1.0)
        self.clear_all(0.8)
        self.wait(0.3)
