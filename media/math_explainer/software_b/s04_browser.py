"""Software B · Scene 4 — the browser side: HTML/CSS/JS, one shared template, polling /api/state every 2.5 s, the libraries."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from soft_common import *


class Browser(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        trio = m.VGroup(
            m.VGroup(label("HTML", 32, ORANGE), label("the structure", 22, INK), mono("<h2>Stations</h2>", 20, DIM)).arrange(m.DOWN, buff=0.15),
            m.VGroup(label("CSS", 32, BLUE), label("the look", 22, INK), mono("color: red;", 20, DIM)).arrange(m.DOWN, buff=0.15),
            m.VGroup(label("JavaScript", 32, YELLOW), label("the behaviour", 22, INK), mono("fetch('/api/state')", 20, DIM)).arrange(m.DOWN, buff=0.15),
        ).arrange(m.RIGHT, buff=1.3).move_to([0, 1.9, 0])
        self.line(
            "When the browser asks for a page, it receives three kinds of code. [H T M L, the structure:] headings, boxes, buttons. "
            "[C S S, the look:] colours, spacing, fonts. And [JavaScript, the behaviour:] the part that keeps the page alive.",
            m.FadeIn(trio[0], shift=0.15 * m.UP),
            m.FadeIn(trio[1], shift=0.15 * m.UP),
            m.FadeIn(trio[2], shift=0.15 * m.UP),
        )
        base = box("base.html", "menu · top bar · alarm banner · polling code", col=C_HTTP, w=6.4, h=1.0).move_to([0, -0.4, 0])
        pages = m.VGroup(*[box(p, col=BLUE, w=1.9, h=0.6, size=19) for p in ["dashboard", "monitoring", "map3d", "analytics", "alerts", "hardware"]]).arrange(m.RIGHT, buff=0.15).move_to([0, -1.9, 0])
        links = m.VGroup(*[m.Line(base.get_bottom(), p_.get_top(), color=FAINT, stroke_width=1.5) for p_ in pages])
        self.line(
            "All the pages share [one template,] base dot H T M L, with the menu, the top bar, the red alarm banner and the polling code. "
            "[Each page fills in only its own middle part,] so the dashboard feels like one app.",
            m.FadeIn(base, shift=0.15 * m.UP),
            m.AnimationGroup(m.Create(links), m.LaggedStart(*[m.FadeIn(p_) for p_ in pages], lag_ratio=0.1)),
        )
        self.clear_all(0.7)

        # polling loop
        code = terminal(["async function pollTelemetryOnce() {", "  const st = await fetch(`${API_BASE}/api/state`)", "                     .then(r => r.json());",
                         "  // update numbers, colours, charts …", "}", "setInterval(pollTelemetryOnce, 2500);"], width=7.6, title="base.html · JavaScript",
                        colors={1: C_HTTP, 2: C_JSON, 5: YELLOW}, size=20).move_to([0, 1.7, 0])
        self.line(
            "Here's the heartbeat of the dashboard. Every [two and a half seconds,] the page quietly [asks the server for the current state,] "
            "gets J S O N back, and updates the numbers, colours and charts, [without reloading the page.]",
            m.AnimationGroup(m.FadeIn(code), m.Indicate(code[1][5], color=YELLOW, scale_factor=1.05)),
            m.Indicate(code[1][1], color=C_HTTP, scale_factor=1.05),
            m.Indicate(code[1][3], color=GREEN, scale_factor=1.05),
        )
        tl = m.NumberLine(x_range=[0, 10, 1], length=10.0, color=DIM, include_numbers=True, font_size=22).move_to([0, -1.4, 0])
        tll = label("seconds", 18, DIM).next_to(tl, m.RIGHT, buff=0.2)
        polls = m.VGroup(*[m.VGroup(m.Line(tl.n2p(t) + 0.05 * m.UP, tl.n2p(t) + 0.55 * m.UP, color=BLUE, stroke_width=3), mono("GET", 14, BLUE).move_to(tl.n2p(t) + 0.72 * m.UP)) for t in (0, 2.5, 5, 7.5, 10)])
        pk = m.VGroup(m.Dot(tl.n2p(3.7) + 0.3 * m.DOWN, color=C_LORA, radius=0.1), label("packet arrives", 18, C_LORA).move_to(tl.n2p(3.7) + 0.95 * m.DOWN))
        shown = m.VGroup(m.Dot(tl.n2p(5) + 0.3 * m.DOWN, color=GREEN, radius=0.1), label("on screen", 18, GREEN).move_to(tl.n2p(5.6) + 0.95 * m.DOWN))
        gap = m.Arrow(tl.n2p(3.7) + 0.3 * m.DOWN, tl.n2p(5) + 0.3 * m.DOWN, buff=0.1, color=YELLOW, stroke_width=3, max_tip_length_to_length_ratio=0.3)
        self.play(m.Create(tl), m.FadeIn(tll), run_time=0.6)
        self.line(
            "This is called [polling.] So a packet that arrives [between two checks] waits [at most two and a half seconds] before it appears. "
            "For landslides and floods, that's plenty fast, and polling is very simple and robust.",
            m.LaggedStart(*[m.FadeIn(p_, shift=0.1 * m.DOWN) for p_ in polls], lag_ratio=0.15),
            m.FadeIn(pk),
            m.AnimationGroup(m.GrowArrow(gap), m.FadeIn(shown)),
        )
        self.clear_all(0.7)

        libs = m.VGroup(*[m.VGroup(label(a, 26, c_), label(b, 20, DIM)).arrange(m.DOWN, buff=0.08) for a, b, c_ in
                          [("Chart.js", "trend lines and forecasts", ORANGE), ("Leaflet · MapLibre", "the 2D map and 3D terrain", GREEN),
                           ("Tailwind CSS", "the clean layout", BLUE)]]).arrange(m.RIGHT, buff=0.9).move_to([0, 1.0, 0])
        ttl = label("borrowed building blocks: free, open-source libraries", 24, INK).move_to([0, 2.5, 0])
        self.line(
            "And we didn't draw every chart by hand. The pages use [free, open-source libraries:] [Chart dot J S] for the graphs, [Leaflet and Map Libre] for the maps, "
            "and [Tailwind] for the layout.",
            m.FadeIn(ttl),
            m.FadeIn(libs[0], shift=0.1 * m.UP),
            m.FadeIn(libs[1], shift=0.1 * m.UP),
            m.FadeIn(libs[2], shift=0.1 * m.UP),
        )
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
