"""Real data · Part 2 · Scene 9 — what the models now learn from, the catch in each, the Nilometer callback, and a teaser of the faults Part 3 cleans."""
import sys, pathlib, itertools
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from data_common import *
from nodes_common import end_card

W = R["flood"]["windows"]
assert W["total"] == 155992 and round(W["total"] / 1000) == 156 and round(W["total"] / W["rises"], -1) == 180
assert R["fire"]["rows_total"] == 29456 and R["landslide"]["uk_events"] == 131
PY = R["fire"]["per_year"]
assert round(max(PY.values()) / min(PY.values())) == 7
FA = R["flood"]["faults"]


def series(k):
    return np.array(FA[k]["t_h"], float), np.array([np.nan if x is None else x for x in FA[k]["v"]], float)


T0, V0 = series("no_data")
T1, V1 = series("stuck")
T2, V2 = series("datum_jump")
assert np.nanmax(V0) == 99999.99 and round(np.nanmax(V0), -5) == 100000
runs, i = [], 0
for _, g in itertools.groupby(V1):
    n = len(list(g)); runs.append((T1[i + n - 1] - T1[i], i)); i += n
assert max(runs)[0] >= 24  # one value, unchanged, for a whole day
J = int(np.nanargmax(np.abs(np.diff(V2))))
FLIPS = int(np.sum(np.abs(np.diff((V2 > 680).astype(int)))))  # two datums mixed in one feed: ~580 m and ~782 m
assert round(abs(V2[J + 1] - V2[J]), -1) == 200 and T2[J + 1] - T2[J] == 0.25 and FLIPS == 46 and T2[-1] - T2[0] < 48
assert [FA[k]["name"] for k in ("no_data", "stuck", "datum_jump")] == ["Karnaprayag (P)", "Karnaprayag (P)", "Marchula_1"]


def card(title, big, sub, catch, col, x):
    box = m.RoundedRectangle(width=3.9, height=3.0, corner_radius=0.15, stroke_color=col, stroke_width=2.5, fill_color=CHIP, fill_opacity=1).move_to([x, 0.6, 0])
    g = m.VGroup(label(title, 26, col), label(big, 48, INK), label(sub, 20, DIM)).arrange(m.DOWN, buff=0.18).move_to(box.get_center() + [0, 0.35, 0])
    c = label(catch, 20, YELLOW).move_to(box.get_bottom() + [0, 0.45, 0])
    return m.VGroup(box, g), c


def spark(t, v, x, w=3.4, h=1.5, y=0.1, col=C_RIVER):
    """Real readings scaled into a box centred at (x, y); NaN leaves a gap."""
    xs = x - w / 2 + w * (t - t[0]) / (t[-1] - t[0])
    ys = y - h / 2 + h * (v - np.nanmin(v)) / (np.nanmax(v) - np.nanmin(v))
    g, cur = m.VGroup(), []
    for px, py in zip(xs, ys):
        if np.isnan(py):
            if len(cur) > 1:
                g.add(m.VMobject(stroke_color=col, stroke_width=2.5).set_points_as_corners(cur))
            cur = []
        else:
            cur.append(np.array([px, py, 0.0]))
    if len(cur) > 1:
        g.add(m.VMobject(stroke_color=col, stroke_width=2.5).set_points_as_corners(cur))
    frame = m.RoundedRectangle(width=w + 0.3, height=h + 0.4, corner_radius=0.1, stroke_color=FAINT, stroke_width=2).move_to([x, y, 0])
    return m.VGroup(frame, g)


class Summary(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        (c1, k1), (c2, k2), (c3, k3) = (card("floods", "155,992", "windows of real river level", "real rises: 1 in 180", C_RIVER, -4.3),
                                        card("fires", "29,456", "rows of fire-season weather", "fires swing 7× between years", C_FIRE, 0.0),
                                        card("landslides", "131", "rain-triggered landslides", "small, fuzzy, from the news", C_SLIDE, 4.3))
        self.line("So here's what our models now learn from. [For floods: about a hundred and fifty-six thousand windows of real river level.]",
                  m.FadeIn(c1, shift=0.1 * m.UP))
        self.line("[For fires: nearly thirty thousand rows of fire-season weather.] [For landslides: a hundred and thirty-one real events.]",
                  m.FadeIn(c2, shift=0.1 * m.UP), m.FadeIn(c3, shift=0.1 * m.UP))
        self.line("Each one comes with a catch: [real rises are rare,] [fire counts swing sevenfold between years,] [and the landslide list is small and fuzzy.]",
                  m.FadeIn(k1), m.FadeIn(k2), m.FadeIn(k3))
        motto = label("measure the real world, then predict", 30, YELLOW).move_to([0, -1.75, 0])
        self.line("Messier, yes. But like the Nilometer, [it measures the world as it really is,] and that's the world we need to predict.",
                  m.FadeIn(motto, shift=0.1 * m.UP))
        self.wait(0.4)
        self.clear_all(0.6)

        head = label("but first, it had to be cleaned", 30, INK).move_to([0, 2.7, 0])
        panels = [spark(T0, V0, -4.3), spark(T1, V1, 0.0), spark(T2, V2, 4.3)]
        tops = [label(s, 22, C_RIVER).next_to(p, m.UP, buff=0.15) for s, p in
                zip(("a river 99,999.99 m high", "stuck for a whole day", "200 m leaps, again and again"), panels)]
        subs = [label(s, 18, DIM).next_to(p, m.DOWN, buff=0.15) for s, p in
                zip(("Karnaprayag gauge, July 2026", "Karnaprayag gauge, September 2024", "Marchula gauge, May 2025"), panels)]
        self.line("Before any model could learn from it, though, [this data had to be cleaned.]", m.FadeIn(head, shift=0.1 * m.DOWN))
        self.line("Real gauges [report rivers a hundred thousand metres high,] [freeze on one number for a whole day,] [or leap two hundred metres, again and again.]",
                  *[m.AnimationGroup(m.FadeIn(p[0]), m.Create(p[1], run_time=1.4), m.FadeIn(tp), m.FadeIn(sb)) for p, tp, sb in zip(panels, tops, subs)])
        self.line("[How we found and fixed all of that] is the next part.", m.Circumscribe(head, color=YELLOW))
        self.clear_all(0.6)
        card_, bar = end_card("Real data · Part 2: Why real data beats made-up data", "Next: Part 3 · Cleaning and preparing the data", C_RIVER)
        self.play(m.FadeIn(card_, shift=0.2 * m.UP), m.Create(bar), run_time=1.2)
        self.wait(2.5)
        self.clear_all(1.0)
        self.wait(0.3)
