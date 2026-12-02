"""Software B · Scene 5 — a tour of the real dashboard (screenshots taken from web/server.py running a drill)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from soft_common import *

W = 8.4  # screenshot width (16:10 → 5.25 tall)


def notes(items, col):
    g = m.VGroup(*[m.VGroup(m.Dot(radius=0.05, color=col), label(t, 20, INK)).arrange(m.RIGHT, buff=0.15) for t in items])
    return g.arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.28).move_to([4.55, 0.6, 0])


class Tour(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        pos = [-1.85, 0.75, 0]
        a = shot("overview_all_clear", W).move_to(pos)
        n1 = notes(["4 headline numbers", "one row per station", "now · limits · forecast", "siren & strobe state"], BLUE)
        ttl = label("Overview", 26, BLUE).next_to(n1, m.UP, buff=0.35).align_to(n1, m.LEFT)
        self.line(
            "Let's tour the real dashboard. I ran the server on a laptop, with drill data. [The overview page] answers one question first: is anything wrong? "
            "Four numbers at the top, then [one row per station:] the reading now, its warning and critical limits, and where the forecast says it's heading.",
            m.AnimationGroup(m.FadeIn(a, shift=0.15 * m.UP), m.FadeIn(ttl)),
            m.LaggedStart(*[m.FadeIn(x, shift=0.1 * m.RIGHT) for x in n1], lag_ratio=0.25),
        )
        b = shot("overview_forest_fire", W).move_to(pos)
        n2 = notes(["red banner across the top", "FIR3 marked critical", "'in 10 min' breach warning", "siren · strobe: On"], RED)
        ttl2 = label("during a fire drill", 26, RED).next_to(n2, m.UP, buff=0.35).align_to(n2, m.LEFT)
        self.line(
            "Now [the same page during a wildfire drill.] A red banner runs across the top, the fire station turns critical, "
            "and the hub has [switched on the siren and strobe] by itself.",
            m.AnimationGroup(m.FadeOut(a), m.FadeIn(b), m.FadeOut(n1), m.FadeOut(ttl), m.FadeIn(ttl2)),
            m.LaggedStart(*[m.FadeIn(x, shift=0.1 * m.RIGHT) for x in n2], lag_ratio=0.25),
        )
        pages = [("monitoring", "Live telemetry", ["every sensor on every node", "battery and LoRa signal", "last packet: how long ago"], TEAL,
                  "[The live telemetry page] shows every individual sensor, plus each node's battery and radio signal strength, and how long ago it last spoke."),
                 ("map3d", "3D terrain", ["stations on satellite terrain", "relief exaggerated to see slopes", "click a station for details"], GREEN,
                  "[The 3D terrain page] places the stations on satellite imagery, with the relief stretched so you can see the slopes they watch."),
                 ("analytics", "Forecasts", ["the GRU's next 50 minutes", "dashed line = forecast", "table of the 5 steps"], PURPLE,
                  "[The forecasts page] draws the G R U's prediction, the dashed line, fifty minutes ahead, with the five steps listed in a table."),
                 ("alerts", "Alerts", ["what needs action now", "incident log", "filter by hazard"], ORANGE,
                  "[The alerts page] lists what needs action now, and keeps an incident log of everything that happened."),
                 ("hardware", "Hub & LoRa", ["hub and radio status", "each station's link quality", "siren / strobe switches", "drill buttons"], RED,
                  "And [the hub page] shows the radio link to each station, with manual switches for the siren and strobe, and buttons to run drills.")]
        cur, cur_n, cur_t = b, n2, ttl2
        for name, title, items, col, script in pages:
            img = shot(name, W).move_to(pos)
            nn = notes(items, col)
            tt = label(title, 26, col).next_to(nn, m.UP, buff=0.35).align_to(nn, m.LEFT)
            self.line(script, m.AnimationGroup(m.FadeOut(cur), m.FadeIn(img), m.FadeOut(cur_n), m.FadeOut(cur_t), m.FadeIn(tt),
                                               m.LaggedStart(*[m.FadeIn(x, shift=0.1 * m.RIGHT) for x in nn], lag_ratio=0.25)))
            cur, cur_n, cur_t = img, nn, tt
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
