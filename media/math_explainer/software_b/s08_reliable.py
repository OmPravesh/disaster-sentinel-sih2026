"""Software B · Scene 7 — built to keep running: drills, the 15-second disconnect rule, port fallback, debug off, bounded memory."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from soft_common import *


class Reliable(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        ttl = label("built to keep running", 30, INK).move_to([0, 3.0, 0])
        drills = m.VGroup(*[mono(s, 20, ORANGE) for s in ["flash_flood", "landslide_collapse", "forest_fire", "toxic_smog", "all_clear"]]).arrange(m.RIGHT, buff=0.35)
        d = m.VGroup(m.VGroup(mono("POST /api/simulate/", 22, C_HTTP), label("<scenario>", 20, DIM)).arrange(m.RIGHT, buff=0.1), drills).arrange(m.DOWN, buff=0.2).move_to([0, 2.1, 0])
        self.play(m.FadeIn(ttl), run_time=0.5)
        self.line(
            "A warning system must work on its worst day, so a few design choices keep it dependable. First, [drills:] five scenarios can be played at any time, "
            "so the team can [rehearse a flood, a landslide, a fire or smog] and check that every alarm fires, without waiting for a real disaster.",
            m.FadeIn(d[0]),
            m.LaggedStart(*[m.FadeIn(x, shift=0.1 * m.DOWN) for x in d[1]], lag_ratio=0.15),
        )
        tl = m.NumberLine(x_range=[0, 20, 5], length=6.0, color=DIM, include_numbers=True, font_size=20).move_to([-2.9, 0.55, 0])
        lastp = m.VGroup(m.Dot(tl.n2p(0), color=GREEN, radius=0.09), label("last packet", 18, GREEN).next_to(tl.n2p(0), m.UP, buff=0.15).shift(0.5 * m.RIGHT))
        cut = m.VGroup(m.DashedLine(tl.n2p(15) + 0.5 * m.DOWN, tl.n2p(15) + 0.6 * m.UP, color=RED), label("15 s: 'Disconnected'", 18, RED).next_to(tl.n2p(15), m.UP, buff=0.62).shift(0.95 * m.RIGHT))
        silent = m.VGroup(label("a silent node is shown as silent,", 20, YELLOW), label("never as 'safe'", 20, YELLOW)).arrange(m.DOWN, buff=0.06).move_to([3.4, 0.65, 0])
        self.line(
            "Second, [silence is never treated as safety.] If a station hasn't been heard for [fifteen seconds,] the dashboard says disconnected, "
            "instead of showing its last happy reading.",
            m.AnimationGroup(m.Create(tl), m.FadeIn(lastp), m.FadeIn(silent)),
            m.FadeIn(cut),
        )
        rows = m.VGroup(*[m.VGroup(label(a, 22, c_), label(b, 20, DIM)).arrange(m.RIGHT, buff=0.3) for a, b, c_ in
                          [("door 5000 busy?", "the server tries 5001, 8080, 5050, then 8000", C_NET),
                           ("debug mode off", "Flask's debugger would let anyone on the Wi-Fi run code", RED),
                           ("bounded memory", "incident log capped at 200 · rolling windows stay short", TEAL)]]).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.22).move_to([0, -0.95, 0])
        self.line(
            "And a few quieter safeguards: if door five thousand is already taken, [the server picks another one.] [Flask's debug mode stays off,] "
            "because on a shared network it would let a stranger run code.",
            m.FadeIn(rows[0], shift=0.1 * m.RIGHT),
            m.FadeIn(rows[1], shift=0.1 * m.RIGHT),
        )
        self.line(
            "And [every list has a size limit,] so the hub can run for weeks without filling its memory.",
            m.FadeIn(rows[2], shift=0.1 * m.RIGHT),
        )
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
