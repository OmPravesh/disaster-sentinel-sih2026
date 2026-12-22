"""Real data · Part 4 · Scene 1 — cold open: the Opana radar on 7 December 1941 (the blip seen, the warning waved off),
the two kinds of warning mistake, the radar origin of the ROC curve, and the roadmap of Part 4.

Sources: NPS, "Opana Mobile Radar Site" and "Remembering Pearl Harbor: Minute by Minute" (contact at 7:02 about 130-137
miles north, the call at 7:06, a flight of B-17s expected from the mainland, the radar still experimental, 183 aircraft
in the first wave, attack from about 7:50); Wikipedia, "Radar warning of Pearl Harbor attack" (132 miles, Tyler's
"Don't worry about it"); Wikipedia, "Receiver operating characteristic", and National Academies (2005): the curve and
its name come from Second World War radar."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from data_common import *

MILES = (130, 132, 137)  # the sources' distances for the 7:02 contact
assert min(MILES) * 1.609 > 200  # "more than two hundred kilometres"
FIRST_WAVE = 183
SCREEN_MI = 150  # the oscilloscope's display limit
NOISE = [(0.08, 0.42), (0.21, 0.55), (0.33, 0.36), (0.47, 0.78), (0.58, 0.48), (0.83, 0.6), (0.93, 0.4)]  # a sketch
ECHO = (0.7, 0.7)
LOW, MID, HIGH = 0.3, 0.65, 0.9
assert all(h > LOW for _, h in NOISE) and ECHO[1] > LOW  # low bar: every noise spike alarms, the echo too
assert ECHO[1] < HIGH and max(h for _, h in NOISE) < HIGH  # high bar: silence, the echo missed
assert ECHO[1] > MID and sum(h > MID for _, h in NOISE) == 1  # middle: the echo caught, one false alarm
assert max(h for _, h in NOISE) > ECHO[1]  # so no bar is free of mistakes


def trace(x0, x1, y0, pulses, seed, grass=0.13, n=150, w=0.07, col=GREEN):
    """An A-scope line (echo strength along distance): grass from noise, plus pulses [(fraction of the way, height)]."""
    rng = np.random.default_rng(seed)
    peaks = [(x0 + p * (x1 - x0), h) for p, h in pulses]
    pts = [(x, y0 + grass * rng.random() ** 2) for x in np.linspace(x0, x1, n)]
    pts = [(x, y) for x, y in pts if all(abs(x - xp) > w for xp, _ in peaks)]
    for xp, h in peaks:
        pts += [(xp - w, y0), (xp, y0 + h), (xp + w, y0)]
    pts.sort()
    return m.VMobject(stroke_color=col, stroke_width=2.5).set_points_as_corners([[x, y, 0] for x, y in pts]), peaks


def screen(w, h, at):
    return m.RoundedRectangle(width=w, height=h, corner_radius=0.18, stroke_color=DIM, stroke_width=2, fill_color="#0d1712",
                              fill_opacity=1).move_to(at)


class Radar(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        # ── 7:02, Opana ──
        scr = screen(8.4, 3.1, [-1.7, 0.85, 0])
        X0, X1, Y0 = -5.55, 2.15, -0.35
        quiet, _ = trace(X0, X1, Y0, [(132 / SCREEN_MI, 0.0)], seed=1)
        loud, peaks = trace(X0, X1, Y0, [(132 / SCREEN_MI, 2.1)], seed=1)
        dist = label("distance →", 18, DIM).next_to(scr, m.DOWN, buff=0.12).align_to(scr, m.LEFT)
        note = label("a sketch of the radar's screen", 18, DIM).next_to(scr, m.DOWN, buff=0.12).align_to(scr, m.RIGHT)
        scope = m.VGroup(scr, quiet, dist, note)
        place = m.VGroup(label("Opana radar site", 24, INK), label("Oahu, Hawaii", 22, DIM), label("7 December 1941", 22, DIM)) \
            .arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.12).move_to([3.3, 2.0, 0], aligned_edge=m.LEFT)
        self.line("On the morning of the seventh of December, 1941, [two privates were watching a radar screen] [on the northern tip of Oahu, in Hawaii.]",
                  m.FadeIn(scope), m.FadeIn(place, shift=0.1 * m.LEFT))
        clock = label("7:02 am", 44, PINK).move_to([3.3, 0.6, 0], aligned_edge=m.LEFT)
        bx = peaks[0][0]
        what = label("aircraft, more than 200 km to the north", 22, YELLOW).move_to([0, 2.75, 0]).align_to(scr, m.RIGHT)
        ptr = m.Line([bx, what.get_bottom()[1] - 0.08, 0], [bx, Y0 + 2.2, 0], color=YELLOW, stroke_width=1.5)
        self.line("[At two minutes past seven,] [a huge blip appeared: a large formation of aircraft, more than two hundred kilometres to the north.]",
                  m.FadeIn(clock, scale=1.2), m.AnimationGroup(m.Transform(quiet, loud, run_time=1.2), m.FadeIn(what), m.FadeIn(ptr)))
        self.wait(0.4)
        self.clear_all(0.6)

        # ── the call ──
        def box(lines, at, col):
            t = m.VGroup(*[label(s, 22 if k else 24, col if not k else DIM) for k, s in enumerate(lines)]).arrange(m.DOWN, buff=0.1)
            b = m.RoundedRectangle(width=t.width + 0.6, height=t.height + 0.45, corner_radius=0.12, stroke_color=col, stroke_width=2,
                                   fill_color=CHIP, fill_opacity=1).move_to(at)
            return m.VGroup(b, t.move_to(b))
        radar = box(["Opana radar", "the blip, 7:02"], [-4.3, 2.0, 0], GREEN)
        centre = box(["Information Center", "Fort Shafter"], [3.6, 2.0, 0], INK)
        call = m.DashedLine(radar.get_right() + 0.15 * m.RIGHT, centre.get_left() + 0.15 * m.LEFT, color=DIM, stroke_width=2)
        cl = label("7:06 am: a phone call", 20, DIM).next_to(call, m.UP, buff=0.12)
        n1 = label("the radar: new, still experimental", 22, INK)
        n2 = label("due that morning: B-17 bombers from the mainland", 22, INK)
        notes = m.VGroup(n1, n2).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.2).move_to([0, 0.55, 0])
        self.line("[They phoned it in.] [But the radar was new,] [and a flight of American B-17 bombers was due from the mainland that morning.]",
                  m.AnimationGroup(m.FadeIn(radar), m.Create(call), m.FadeIn(cl), m.FadeIn(centre)), m.FadeIn(n1, shift=0.1 * m.UP),
                  m.FadeIn(n2, shift=0.1 * m.UP))
        who = label("Lieutenant Kermit Tyler, on duty", 20, DIM).next_to(centre, m.DOWN, buff=0.15)
        said = label("“Don't worry about it.”", 40, PINK).move_to([0, -1.05, 0])
        self.line("[So the officer on duty, Lieutenant Kermit Tyler, told them:] ['Don't worry about it.']",
                  m.FadeIn(who, shift=0.1 * m.UP), m.FadeIn(said, scale=1.1))
        self.wait(0.6)
        self.clear_all(0.6)

        # ── the timeline ──
        t0, t1, ty = -5.6, 5.6, 0.6
        tx = lambda hh, mm: t0 + (t1 - t0) * ((hh - 7) * 60 + mm) / 60
        axis = m.Line([t0, ty, 0], [t1, ty, 0], color=DIM, stroke_width=2)
        ends = m.VGroup(label("7:00", 18, DIM).next_to([t0, ty, 0], m.DOWN, buff=0.15), label("8:00", 18, DIM).next_to([t1, ty, 0], m.DOWN, buff=0.15))
        ev = lambda hh, mm, txt, col, up: m.VGroup(m.Dot([tx(hh, mm), ty, 0], radius=0.08, color=col),
                                                   label(txt, 20, col).next_to([tx(hh, mm), ty, 0], m.UP if up else m.DOWN, buff=0.25))
        e1, e2 = ev(7, 2, "7:02 blip", GREEN, True), ev(7, 6, "7:06 call", INK, False)
        e2[1].align_to(e2[0], m.LEFT).shift(0.05 * m.LEFT)
        e1[1].align_to(e1[0], m.LEFT).shift(0.05 * m.LEFT)
        e3 = ev(7, 50, "about 7:50: the attack", RED, True)
        wave = label(f"{FIRST_WAVE} aircraft in the first wave", 22, RED).next_to(e3[1], m.UP, buff=0.12)
        span = m.DoubleArrow([tx(7, 2), ty - 0.85, 0], [tx(7, 50), ty - 0.85, 0], buff=0, color=YELLOW, stroke_width=2.5)
        sl = label("less than an hour of warning", 20, YELLOW).next_to(span, m.DOWN, buff=0.12)
        self.line("[Less than an hour later,] [the first wave of the attack on Pearl Harbor arrived: a hundred and eighty-three aircraft.]",
                  m.AnimationGroup(m.Create(axis), m.FadeIn(ends), m.FadeIn(e1), m.FadeIn(e2), m.GrowFromCenter(span), m.FadeIn(sl)),
                  m.AnimationGroup(m.FadeIn(e3), m.FadeIn(wave, shift=0.1 * m.DOWN)))
        ok = label("✓ the radar saw it", 24, GREEN).move_to([-3.0, -1.9, 0])
        bad = label("✗ the decision: no alarm", 24, RED).move_to([2.6, -1.9, 0])
        self.line("[The radar had done its job.] [What failed was the last step: deciding whether a blip deserves an alarm.]",
                  m.FadeIn(ok, shift=0.1 * m.UP), m.FadeIn(bad, shift=0.1 * m.UP))
        self.wait(0.4)
        self.clear_all(0.6)

        # ── the bar: false alarms against misses ──
        scr2 = screen(11.6, 3.4, [0, 0.85, 0])
        A0, A1, B0 = -5.4, 5.4, -0.45
        tr2, pk = trace(A0, A1, B0, NOISE + [ECHO], seed=4, grass=0.1)
        hscale = 2.6
        tr2 = tr2.stretch(hscale, 1, about_point=[0, B0, 0])
        tip = lambda k: [pk[k][0], B0 + hscale * pk[k][1], 0]
        echo_k = len(NOISE)
        real = label("↑ the real aircraft", 18, YELLOW).move_to([pk[echo_k][0], B0 - 0.22, 0])  # under the line, clear of the flags
        bar_y = lambda t: B0 + hscale * t
        bar = m.DashedLine([A0 - 0.1, bar_y(MID), 0], [A1 + 0.1, bar_y(MID), 0], color=PINK, stroke_width=2.5)
        key = m.DashedLine([0, 0, 0], [0.8, 0, 0], color=PINK, stroke_width=2.5)
        bl = m.VGroup(key, label("the alarm bar: a spike above it raises an alarm", 20, PINK)).arrange(m.RIGHT, buff=0.2) \
            .next_to(scr2, m.UP, buff=0.2).align_to(scr2, m.LEFT)
        bars_txt = bar
        flag = lambda k, col: m.Triangle(fill_color=col, fill_opacity=1, stroke_width=0).scale(0.09).rotate(m.PI).move_to([pk[k][0], tip(k)[1] + 0.22, 0])
        marks = m.VGroup(*[flag(k, RED) for k in range(echo_k)], flag(echo_k, GREEN))
        self.line("[Every warning system has to make that call.] [Set the bar low, and noise sets off alarm after alarm,] [until nobody listens.]",
                  m.AnimationGroup(m.FadeIn(scr2), m.FadeIn(tr2), m.FadeIn(real), m.FadeIn(bar), m.FadeIn(bl)),
                  m.AnimationGroup(bars_txt.animate.shift((bar_y(LOW) - bar_y(MID)) * m.UP)),
                  m.LaggedStart(*[m.FadeIn(mk) for mk in marks], lag_ratio=0.15))
        tally = label(f"{len(NOISE)} false alarms", 22, RED).move_to([0, -1.95, 0])
        self.play(m.FadeIn(tally), run_time=0.5)
        missed = label("missed", 20, RED).next_to(real, m.RIGHT, buff=0.2)
        self.line("[Set it high, and the alarms stop,] [along with the real one.]",
                  m.AnimationGroup(m.FadeOut(marks), m.FadeOut(tally), bars_txt.animate.shift((bar_y(HIGH) - bar_y(LOW)) * m.UP)),
                  m.FadeIn(missed, shift=0.1 * m.DOWN))
        one, got = flag(3, RED), flag(echo_k, GREEN)
        trade = label("1 false alarm · the real one caught", 22, INK).move_to([0, -1.95, 0])
        self.line("[There's no setting with no mistakes,] [only a trade between false alarms and misses.]",
                  m.AnimationGroup(m.FadeOut(missed), bars_txt.animate.shift((bar_y(MID) - bar_y(HIGH)) * m.UP)),
                  m.AnimationGroup(m.FadeIn(one), m.FadeIn(got), m.FadeIn(trade)))
        self.wait(0.4)
        self.clear_all(0.6)

        # ── the curve with a radar name ──
        ox, oy, L = -4.6, -1.6, 3.6
        ax = m.VGroup(m.Line([ox, oy, 0], [ox + L, oy, 0], color=DIM, stroke_width=2), m.Line([ox, oy, 0], [ox, oy + L, 0], color=DIM, stroke_width=2))
        xl = label("false alarms →", 20, DIM).next_to(ax[0], m.DOWN, buff=0.15)
        yl = label("real ones caught →", 20, DIM).rotate(m.PI / 2).next_to(ax[1], m.LEFT, buff=0.15)
        q = np.linspace(0, 1, 60)
        curve = m.VMobject(stroke_color=PINK, stroke_width=4).set_points_smoothly([[ox + L * a, oy + L * (1 - (1 - a) ** 2.6), 0] for a in q])
        sk = label("a sketch", 18, DIM).next_to(ax[0], m.UP, buff=0.15).align_to(ax[0], m.RIGHT)
        self.line("[Radar engineers in the Second World War studied exactly this trade.]",
                  m.AnimationGroup(m.Create(ax), m.FadeIn(xl), m.FadeIn(yl), m.FadeIn(sk)))
        name = m.VGroup(label("receiver", 34, INK), label("operating", 34, INK), label("characteristic", 34, INK)) \
            .arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.15).move_to([0.6, 0.9, 0], aligned_edge=m.LEFT)
        roc = label("the ROC curve", 30, PINK).next_to(name, m.DOWN, buff=0.4).align_to(name, m.LEFT)
        self.line("[The curve that shows it is still named after their receivers:] [the receiver operating characteristic, or R O C curve.]",
                  m.Create(curve, run_time=1.6), m.AnimationGroup(m.FadeIn(name, shift=0.1 * m.LEFT), m.FadeIn(roc)))
        uses = label("medical tests · weather warnings · our models", 20, DIM).next_to(roc, m.DOWN, buff=0.45).align_to(name, m.LEFT)
        self.line("[Today the same curve scores medical tests and weather warnings,] [and in this video, our models.]",
                  m.FadeIn(uses, shift=0.1 * m.UP), m.Indicate(uses, color=PINK, scale_factor=1.04))
        self.wait(0.4)
        self.clear_all(0.6)

        road = m.VGroup(*[label(s, 28, INK) for s in ("how the models learned", "how they did on years they never saw",
                                                         "what works, and what doesn't")]).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.35).move_to([0, 0.5, 0])
        self.line("[In this last part: how the models learned,] [how they did on years they never saw,] [and an honest list of what works and what doesn't.]",
                  *[m.FadeIn(r, shift=0.1 * m.RIGHT) for r in road])
        self.clear_all(0.8)
        card = section_title("REAL DATA · PART 4", "Training and results", color=PINK).move_to(m.ORIGIN)
        self.play(m.FadeIn(card, shift=0.2 * m.UP), run_time=1.2)
        self.wait(1.6)
        self.clear_all(1.0)
        self.wait(0.3)
