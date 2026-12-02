"""Node POL4 · Scene 5 — the little screen: 128×160 pixels, RGB565 colour maths, traffic-light thresholds, the threat bar."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from nodes_common import *

C565 = {"red": ("0xF800", "#ff0000"), "amber": ("0xFD20", "#ffa600"), "green": ("0x2667", "#21ce3a"), "cyan": ("0x07FF", "#00ffff")}


def screen_mock():
    """The firmware's layout, drawn at 1 px = 0.022 units: header, AQI card, PM2.5 card, threat card with bar."""
    s = 0.028
    org = np.array([-6.2, 3.1, 0])  # top-left of the 128×160 screen

    def rect(x, y, w, h, col, op=1.0, stroke=None):
        r = m.Rectangle(width=w * s, height=h * s, stroke_width=1.5 if stroke else 0, stroke_color=stroke or col, fill_color=col, fill_opacity=op)
        return r.move_to(org + [(x + w / 2) * s, -(y + h / 2) * s, 0])

    g = m.VGroup(rect(0, 0, 128, 160, "#0a0f1a", stroke=DIM), rect(0, 0, 128, 22, "#3068f8"),
                 rect(4, 26, 120, 38, "#10151e", stroke="#2a2f3a"), rect(4, 68, 120, 38, "#10151e", stroke="#2a2f3a"), rect(4, 110, 120, 32, "#10151e", stroke="#2a2f3a"))
    head = m.VGroup(mono("DISASTER SENTINEL", 13, INK), mono("NODE 4 - AIR BASIN", 13, INK)).arrange(m.DOWN, buff=0.03).move_to(g[1])
    aqi = m.VGroup(mono("AIR QUALITY (MQ135)", 13, DIM), m.VGroup(mono("250", 30, "#ff0000"), m.VGroup(mono("AQI", 13, DIM), mono("ALERT!", 13, "#ff0000")).arrange(m.DOWN, buff=0.02)).arrange(m.RIGHT, buff=0.15)).arrange(m.DOWN, buff=0.05).move_to(g[2])
    pm = m.VGroup(mono("PM2.5 DUST SENSOR", 13, DIM), m.VGroup(mono("145.1", 30, "#ff0000"), mono("ug/m3", 13, DIM)).arrange(m.RIGHT, buff=0.12)).arrange(m.DOWN, buff=0.05).move_to(g[3])
    bar_bg = rect(10, 126, 108, 10, BG, stroke="#2a2f3a")
    bar = rect(12, 128, int(0.80 * 104), 6, "#ff0000")
    thr = mono("THREAT LEVEL:", 13, DIM).move_to(org + [(10 + 30) * s, -118 * s, 0])
    return g, m.VGroup(head, thr), aqi, pm, bar_bg, bar, rect


class Display(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        g, head, aqi, pm, bar_bg, bar, rect = screen_mock()
        dims = m.VGroup(m.Brace(g[0], m.DOWN, buff=0.08, color=DIM), m.Brace(g[0], m.RIGHT, buff=0.08, color=DIM))
        dl = m.VGroup(label("128 px", 18, DIM).next_to(dims[0], m.DOWN, buff=0.06), label("160 px", 18, DIM).next_to(dims[1], m.RIGHT, buff=0.06))
        self.line(
            "The pollution node also draws its own little dashboard, on a screen [128 pixels wide and 160 tall.]",
            m.AnimationGroup(m.FadeIn(g), m.FadeIn(head), m.FadeIn(dims), m.FadeIn(dl)),
        )
        rules = m.VGroup(
            m.VGroup(label("AQI", 20, INK), label("< 100", 20, "#21ce3a"), label("< 200", 20, "#ffa600"), label("200 +", 20, "#ff0000")).arrange(m.RIGHT, buff=0.35),
            m.VGroup(label("PM2.5", 20, INK), label("< 35", 20, "#21ce3a"), label("< 75", 20, "#ffa600"), label("75 +", 20, "#ff0000")).arrange(m.RIGHT, buff=0.35),
            m.VGroup(label("score S", 20, INK), label("< 0.5", 20, "#21ce3a"), label("< 0.7", 20, "#ffa600"), label("0.7 +", 20, "#ff0000")).arrange(m.RIGHT, buff=0.35),
        ).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.25).move_to([2.6, 2.0, 0])
        barw = m.MathTex(r"\text{bar width} = S \times 104 = 0.80 \times 104 \approx 83\ \text{px}", font_size=32, color=YELLOW).move_to([2.6, 0.2, 0])
        self.line(
            "Each number is coloured like a traffic light: [green, amber or red,] using fixed limits. Our air is [red on both counts.] "
            "And a bar shows the combined score: [eighty percent of the bar is filled.]",
            m.FadeIn(rules, shift=0.15 * m.LEFT),
            m.AnimationGroup(m.FadeIn(aqi), m.FadeIn(pm)),
            m.AnimationGroup(m.FadeIn(bar_bg), m.GrowFromEdge(bar, m.LEFT), m.Write(barw)),
        )
        self.play(*[m.FadeOut(x) for x in (rules, barw)], run_time=0.6)

        bits = "1111100000000000"
        cells = bit_cells(bits, size=0.4).move_to([2.6, 2.3, 0])
        for i in range(16):
            col = RED if i < 5 else (GREEN if i < 11 else BLUE)
            cells[i][0].set_stroke(color=col, width=2.5)
        br = m.VGroup(m.Brace(m.VGroup(*cells[:5]), m.DOWN, buff=0.06, color=RED), m.Brace(m.VGroup(*cells[5:11]), m.DOWN, buff=0.06, color=GREEN),
                      m.Brace(m.VGroup(*cells[11:]), m.DOWN, buff=0.06, color=BLUE))
        bl = m.VGroup(label("red · 5 bits", 18, RED).next_to(br[0], m.DOWN, buff=0.06), label("green · 6 bits", 18, GREEN).next_to(br[1], m.DOWN, buff=0.06),
                      label("blue · 5 bits", 18, BLUE).next_to(br[2], m.DOWN, buff=0.06))
        title = label("one pixel = 16 bits  ·  RGB565", 24, INK).next_to(cells, m.UP, buff=0.3)
        self.line(
            "Every pixel's colour is packed into [just sixteen bits:] [five for red, six for green, and five for blue.] "
            "Green gets the extra bit because [our eyes are most sensitive to green.]",
            m.AnimationGroup(m.FadeIn(title), m.LaggedStart(*[m.FadeIn(c) for c in cells], lag_ratio=0.03)),
            m.AnimationGroup(m.FadeIn(br), m.FadeIn(bl)),
            m.Indicate(bl[1], color=GREEN, scale_factor=1.2),
        )
        ex = m.VGroup()
        for name, (hx, rgb) in [("red", C565["red"]), ("amber", C565["amber"]), ("cyan", C565["cyan"])]:
            v = int(hx, 16)
            r5, g6, b5 = v >> 11, (v >> 5) & 63, v & 31
            ex.add(m.VGroup(m.Square(0.36, stroke_width=0, fill_color=rgb, fill_opacity=1), mono(hx, 20, INK),
                            m.MathTex(rf"({r5},\ {g6},\ {b5})", font_size=28), m.MathTex(rf"\to ({round(r5 * 255 / 31)},\ {round(g6 * 255 / 63)},\ {round(b5 * 255 / 31)})", font_size=28, color=DIM)).arrange(m.RIGHT, buff=0.3))
        ex.arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.25).move_to([2.6, -0.6, 0])
        scale = m.MathTex(r"\text{8-bit} = \text{value} \times \tfrac{255}{31}\ \text{or}\ \tfrac{255}{63}", font_size=28, color=DIM).next_to(ex, m.DOWN, buff=0.3)
        self.line(
            "[Hex F 8 0 0 is red at full strength,] and nothing else. [Hex F D 2 0 is the amber:] full red, two-thirds green. "
            "[And hex zero seven F F is cyan.] Scaling each part up to 255 gives the familiar colour values.",
            m.FadeIn(ex[0], shift=0.15 * m.LEFT),
            m.FadeIn(ex[1], shift=0.15 * m.LEFT),
            m.AnimationGroup(m.FadeIn(ex[2], shift=0.15 * m.LEFT), m.FadeIn(scale)),
        )
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
