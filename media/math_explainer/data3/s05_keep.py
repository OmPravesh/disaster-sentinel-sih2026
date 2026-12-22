"""Real data · Part 3 · Scene 5 — gauges that don't fit (a dam, an hourly gauge with two kinds of numbers, one place
under two codes with different zeros), and which map points lie inside Uttarakhand (even-odd ray casting)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from data_common import *

ROOT = HERE.parents[1]
F = R["flood"]
ST, RAW, FA, MAR = F["steps"], F["raw"], F["faults"], F["marchula"]
STA = {s["code"]: s for s in R["map"]["stations"]}
SRC = (ROOT / "ai" / "train_flood_real.py").read_text()
assert 'REGULATED = {"AG6-1111"}' in SRC and "stations[~stations.station_code.isin(REGULATED)]" in SRC
assert "STEP_MIN, HIST, AHEAD = 15, 10, 5" in SRC and "w[:, 0, :HIST] - now" in SRC
assert (ROOT / "ai" / "downloaders" / "download_fire_events.py").read_text().count("BOX = (28.7, 31.5, 77.5, 81.1)") == 1
assert "inside ^= ((y1 > y) != (y2 > y)) & (x < x1 + (y - y1) * (x2 - x1) / (y2 - y1))" in (ROOT / "ai" / "downloaders" / "uttarakhand.py").read_text()

DT, DV = np.array(FA["dam_peaking"]["t_h"], float), np.array(FA["dam_peaking"]["v"], float)
DAYS = [np.nanmax(DV[(DT >= d) & (DT < d + 24)]) - np.nanmin(DV[(DT >= d) & (DT < d + 24)]) for d in (0, 24, 48)]
assert FA["dam_peaking"]["start"].startswith("2024-05-01") and DT[-1] < 72 and min(DAYS) > 4.5 and round(max(DAYS)) == 5
KOT = ST["AG6-1111"]["kept_steps"]
assert KOT == 48838 and round(KOT / 1000) == 49

UK = RAW["ukhimath_scales"]
assert F["sampling_min"]["73DA46AE"] == 60.0 and UK == {"near_3_m": 1767, "near_1000_m": 723}
assert UK["near_3_m"] + UK["near_1000_m"] == ST["73DA46AE"]["readings"] and "73DA46AE" not in F["windows"]["per_station"]

A, B = STA["AG6-1250"], STA["AG6-1364"]
APART = 6371000 * np.radians(np.hypot(A["lat"] - B["lat"], (A["lon"] - B["lon"]) * np.cos(np.radians(A["lat"]))))
assert round(APART) == 33 and round(MAR["offset_m"]) == 202 and 2024 in MAR["years"] and MAR["common_steps"] > 1000

LS = R["landslide"]
RING = np.array(R["map"]["boundary"], float)  # lon, lat (every third vertex of the real outline)
INSIDE = [(p[0], p[1]) for p in R["map"]["landslides"]]
OUTSIDE = [tuple(p) for p in LS["box_not_state"]]
assert len(INSIDE) == LS["uk_events"] == 131 and len(OUTSIDE) == LS["in_box"] - LS["uk_events"] == 9 and LS["india_events"] == 934
assert R["fire"]["total"] == 173954


def crossings(lat, lon):
    """Where a line from (lat, lon) due east crosses the border: the same test as in_uttarakhand()."""
    out = []
    for (x1, y1), (x2, y2) in zip(RING, np.roll(RING, -1, axis=0)):
        if (y1 > lat) != (y2 > lat):
            xi = x1 + (lat - y1) * (x2 - x1) / (y2 - y1)
            if xi > lon:
                out.append(xi)
    return sorted(out)


IN_PT = min((p for p in INSIDE if len(crossings(*p)) == 1), key=lambda p: abs(p[0] - 30.05) + abs(p[1] - 78.4))
OUT_PT = min((p for p in OUTSIDE if len(crossings(*p)) == 2), key=lambda p: abs(p[0] - 30.6))  # west of the state, mid-map
assert abs(OUT_PT[0] - IN_PT[0]) > 0.4


class Keep(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        sc, cen = 1.4, (-4.15, 0.45)
        outline = uk_outline(sc, cen, color=INK, width=2)
        dots = m.VGroup(*[m.Dot(uk_xy(s["lat"], s["lon"], sc, cen), radius=0.08, color=C_RIVER) for s in STA.values()])
        head = label("7 river gauges", 22, DIM).move_to([cen[0], 2.85, 0])
        ring = {c: m.Circle(radius=0.2, color=ORANGE, stroke_width=3).move_to(uk_xy(STA[c]["lat"], STA[c]["lon"], sc, cen)) for c in ("AG6-1111", "73DA46AE")}
        self.line("[Clean readings still weren't enough.] [Two of the seven gauges didn't fit the model at all.]",
                  m.AnimationGroup(m.FadeIn(outline), m.FadeIn(dots), m.FadeIn(head)),
                  m.AnimationGroup(*[m.Create(r) for r in ring.values()]))

        # ── Koteshwar: a dam's timetable ──
        fr = m.RoundedRectangle(width=6.5, height=2.3, corner_radius=0.1, stroke_color=FAINT, stroke_width=2).move_to([2.6, 1.3, 0])
        dline = m.VMobject(stroke_color=C_RIVER, stroke_width=2.5).set_points_as_corners(
            [[2.6 - 3.0 + 6.0 * t / 72, 1.3 - 0.9 + 1.8 * (v - DV.min()) / (DV.max() - DV.min()), 0] for t, v in zip(DT, DV) if not np.isnan(v)])
        dtitle = label("Koteshwar, 1 – 3 May 2024", 20, DIM).next_to(fr, m.UP, buff=0.12)
        dy = m.VGroup(label(f"{DV.max():.0f} m", 18, DIM).move_to([-1.2, 2.2, 0]), label(f"{DV.min():.0f} m", 18, DIM).move_to([-1.2, 0.4, 0]))
        self.line("[Koteshwar sits at a dam.] [Its river rises and falls by five metres a day, on the dam's timetable, not the rain's.]",
                  m.AnimationGroup(m.Indicate(ring["AG6-1111"], color=ORANGE), m.FadeIn(fr), m.FadeIn(dtitle), m.FadeIn(dy)),
                  m.Create(dline, run_time=2.5))
        decide = label("the dam decides, not the rain", 24, ORANGE).move_to([2.6, -0.25, 0])
        aside = label(f"{KOT:,} clean steps set aside", 24, YELLOW).move_to([2.6, -0.85, 0])
        self.line("[A model learning how rain moves rivers would only learn a timetable,] [so nearly forty-nine thousand clean steps were set aside.]",
                  m.FadeIn(decide, shift=0.1 * m.UP), m.FadeIn(aside, shift=0.1 * m.UP))
        self.play(*[m.FadeOut(x) for x in (fr, dline, dtitle, dy, decide, aside)], run_time=0.6)

        # ── Ukhimath: hourly, two kinds of numbers ──
        gx = np.linspace(-0.4, 5.6, 16)
        slots = m.VGroup(*[m.Circle(radius=0.09, stroke_color=FAINT, stroke_width=2).move_to([x, 1.6, 0]) for x in gx])
        hourly = m.VGroup(*[m.Dot([x, 1.6, 0], radius=0.09, color=C_RIVER) for k, x in enumerate(gx) if k % 4 == 0])
        gl = m.VGroup(label("Ukhimath: a reading once an hour", 20, C_RIVER), label("(circles: the 15-minute grid)", 18, DIM)) \
            .arrange(m.RIGHT, buff=0.25).move_to([2.6, 2.3, 0])
        kinds = m.VGroup(label(f"{UK['near_3_m']:,} readings near 3", 22, INK), label(f"{UK['near_1000_m']} readings near 1,000", 22, INK)) \
            .arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.15).move_to([2.6, -0.45, 0])
        self.line("[Ukhimath reports only once an hour,] [and in two kinds of numbers: around three, and around a thousand.]",
                  m.AnimationGroup(m.Indicate(ring["73DA46AE"], color=ORANGE), m.FadeIn(slots), m.FadeIn(hourly), m.FadeIn(gl)),
                  m.FadeIn(kinds, shift=0.1 * m.UP))
        brace = m.Brace(m.Line([gx[0], 1.35, 0], [gx[14], 1.35, 0]), m.DOWN, color=DIM)
        bl = label("one window: 15 readings in a row", 20, DIM).next_to(brace, m.DOWN, buff=0.08)
        zero = label("never complete: 0 windows", 26, RED).move_to([2.6, -1.55, 0])
        self.line("[The model needs fifteen readings in a row, fifteen minutes apart.] [Ukhimath never gives one, so it adds no windows at all.]",
                  m.AnimationGroup(m.GrowFromCenter(brace), m.FadeIn(bl)),
                  m.AnimationGroup(brace.animate.set_color(RED), m.FadeIn(zero, shift=0.1 * m.UP)))
        self.play(*[m.FadeOut(x) for x in (slots, hourly, gl, kinds, brace, bl, zero)], *[m.FadeOut(r) for r in ring.values()], run_time=0.6)

        # ── Marchula: one place, two codes, two zeros ──
        mring = m.Circle(radius=0.22, color=YELLOW, stroke_width=3).move_to(uk_xy(A["lat"], A["lon"], sc, cen))
        box = m.RoundedRectangle(width=2.4, height=2.3, corner_radius=0.1, stroke_color=FAINT, stroke_width=2).move_to([0.6, 1.25, 0])
        pa, pb = np.array([0.35, 0.65, 0]), np.array([0.35, 1.85, 0])  # 1364 lies 33 m north of 1250
        zoom = m.VGroup(box, m.Dot(pa, radius=0.1, color=C_RIVER), m.Dot(pb, radius=0.1, color=C_RIVER),
                        label("1250", 20, INK).next_to(pa, m.RIGHT, buff=0.2), label("1364", 20, INK).next_to(pb, m.RIGHT, buff=0.2),
                        m.DoubleArrow(pa + [-0.45, 0, 0], pb + [-0.45, 0, 0], buff=0, color=DIM, stroke_width=2, tip_length=0.12),
                        label(f"{APART:.0f} m", 18, DIM).move_to([-0.35, 1.25, 0]).rotate(np.pi / 2))
        zt = label("Marchula, two codes", 20, DIM).next_to(box, m.UP, buff=0.12)
        levels = m.VGroup(m.Line([2.6, -0.4, 0], [5.2, -0.4, 0], color=C_RIVER, stroke_width=4), label("1250 reads", 20, INK).move_to([3.9, -0.15, 0]),
                          m.Line([2.6, 2.3, 0], [5.2, 2.3, 0], color=C_RIVER, stroke_width=4), label("1364 reads", 20, INK).move_to([3.9, 2.55, 0]),
                          m.DoubleArrow([5.45, -0.4, 0], [5.45, 2.3, 0], buff=0, color=YELLOW, stroke_width=3, tip_length=0.15),
                          label(f"{MAR['offset_m']:.0f} m", 24, YELLOW).move_to([5.95, 0.95, 0]),
                          label("at the same moments, in 2024", 18, DIM).move_to([3.9, -0.7, 0]))
        self.line("[Marchula appears twice, under two codes thirty-three metres apart.] "
                  "[For a while their readings sat two hundred metres apart: different zeros.]",
                  m.AnimationGroup(m.Create(mring), m.FadeIn(zoom), m.FadeIn(zt)),
                  m.FadeIn(levels))
        raw_h = label("never used: the raw height", 22, RED).move_to([2.2, -1.25, 0])
        moved = label("used: how far it moved in the last 2½ h", 22, GREEN).move_to([2.2, -1.8, 0])
        self.line("[So the model is never shown a raw height,] [only how far the river moved in the last two and a half hours.]",
                  m.FadeIn(raw_h, shift=0.1 * m.UP), m.FadeIn(moved, shift=0.1 * m.UP))
        self.wait(0.6)
        self.clear_all(0.6)

        # ── fires and landslides: inside the border? ──
        sc2, cen2 = 1.8, (-1.4, 0.35)
        out2 = uk_outline(sc2, cen2, color=INK, width=2.5)
        pin = m.VGroup(*[m.Dot(uk_xy(la, lo, sc2, cen2), radius=0.05, color=C_SLIDE) for la, lo in INSIDE])
        pout = m.VGroup(*[m.Dot(uk_xy(la, lo, sc2, cen2), radius=0.06, color=C_SLIDE) for la, lo in OUTSIDE])
        self.line("Fires and landslides arrive as points, each with a latitude and a longitude. [Which ones are in Uttarakhand?]",
                  m.AnimationGroup(m.FadeIn(out2), m.FadeIn(pin, lag_ratio=0.01), m.FadeIn(pout, lag_ratio=0.05)))
        c0, c1 = uk_xy(28.7, 77.5, sc2, cen2), uk_xy(31.5, 81.1, sc2, cen2)
        boxr = m.Polygon([c0[0], c0[1], 0], [c1[0], c0[1], 0], [c1[0], c1[1], 0], [c0[0], c1[1], 0], stroke_color=YELLOW, stroke_width=2.5)
        bl1 = label(f"in the box: {LS['in_box']} landslides", 22, YELLOW).move_to([1.95, 2.45, 0], aligned_edge=m.LEFT)
        bl2 = label(f"{len(OUTSIDE)} of them not in Uttarakhand", 22, RED).move_to([1.95, 1.95, 0], aligned_edge=m.LEFT)
        self.line("[A box around the state is a quick first cut,] [but the border isn't a box:] [nine landslides in this box are not in Uttarakhand.]",
                  m.AnimationGroup(m.Create(boxr), m.FadeIn(bl1)), m.Indicate(out2, color=YELLOW, scale_factor=1.0),
                  m.AnimationGroup(pout.animate.set_color(RED).scale(1.3), m.FadeIn(bl2)))

        def ray(p, col):
            a = uk_xy(p[0], p[1], sc2, cen2)
            end = uk_xy(p[0], 81.1, sc2, cen2)
            xs = [uk_xy(p[0], x, sc2, cen2) for x in crossings(*p)]
            hits = m.VGroup(*[m.Dot(x, radius=0.08, color=YELLOW) for x in xs])
            return m.VGroup(m.Dot(a, radius=0.1, color=col), m.Arrow(a, end + [0.3, 0, 0], buff=0, color=col, stroke_width=3, tip_length=0.18)), hits

        r_in, h_in = ray(IN_PT, GREEN)
        r_out, h_out = ray(OUT_PT, RED)
        self.line("To test a point, [draw a line from it, due east,] [and count how many times it crosses the border.]",
                  m.AnimationGroup(pin.animate.set_opacity(0.35), pout.animate.set_opacity(0.35), m.GrowArrow(r_in[1]), m.FadeIn(r_in[0])),
                  m.FadeIn(h_in, scale=1.5))
        odd = label("1 crossing: odd, so inside", 22, GREEN).move_to([1.95, 0.85, 0], aligned_edge=m.LEFT)
        even = label("2 crossings: even, so outside", 22, RED).move_to([1.95, 0.35, 0], aligned_edge=m.LEFT)
        self.line("[An odd number means inside;] [an even number means outside,] because every way in is matched by a way out.",
                  m.FadeIn(odd, shift=0.1 * m.LEFT),
                  m.AnimationGroup(m.FadeIn(r_out[0]), m.GrowArrow(r_out[1]), m.FadeIn(h_out, scale=1.5), m.FadeIn(even, shift=0.1 * m.LEFT)))
        k1 = label(f"landslides kept: {LS['uk_events']} of {LS['india_events']}", 22, C_SLIDE).move_to([1.95, -0.7, 0], aligned_edge=m.LEFT)
        k2 = label(f"fire detections kept: {R['fire']['total']:,}", 22, C_FIRE).move_to([1.95, -1.2, 0], aligned_edge=m.LEFT)
        self.line("[That kept a hundred and thirty-one of India's nine hundred and thirty-four landslides,] "
                  "[and a hundred and seventy-four thousand fire detections.]",
                  m.FadeIn(k1, shift=0.1 * m.UP), m.FadeIn(k2, shift=0.1 * m.UP))
        self.wait(0.8)
        self.clear_all(0.8)
        self.wait(0.3)

