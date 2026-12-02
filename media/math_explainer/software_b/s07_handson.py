"""Software B · Scene 7 — try it yourself: find the IP, SSH in, start both programs, open the dashboard, poke the API with curl, run a drill."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from soft_common import *


def step_tag(n, text, col):
    c = m.Circle(0.22, color=col, stroke_width=2.5, fill_color=CHIP, fill_opacity=1)
    return m.VGroup(m.VGroup(c, label(str(n), 20, col).move_to(c)), label(text, 22, INK)).arrange(m.RIGHT, buff=0.2)


class HandsOn(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        ttl = label("try it yourself", 30, YELLOW).move_to([0, 3.1, 0])
        s1 = step_tag(1, "on the Jetson, once: find its address", C_NET).move_to([-2.6, 2.3, 0], aligned_edge=m.LEFT).shift(3.6 * m.LEFT)
        t1 = terminal(["$ hostname -I", "192.168.1.50"], width=4.6, title="jetson terminal", colors={0: GREEN, 1: YELLOW}).next_to(s1, m.DOWN, buff=0.2).align_to(s1, m.LEFT)
        s2 = step_tag(2, "from the laptop: log in, start both", C_SSH).move_to([0.2, 2.3, 0], aligned_edge=m.LEFT)
        t2 = terminal(["$ ssh user@192.168.1.50", "$ cd disaster-sentinel-sih2026", "$ python3 jetson/main.py &", "$ python3 web/server.py"], width=5.8,
                      title="laptop terminal (via SSH)", colors={0: GREEN, 2: C_LORA, 3: C_HTTP}).next_to(s2, m.DOWN, buff=0.2).align_to(s2, m.LEFT)
        self.play(m.FadeIn(ttl), run_time=0.5)
        self.line(
            "Let's put it all together, as if you were setting it up. [Step one,] on the Jetson itself, just once: [ask for its I P address.] "
            "Here it's one nine two dot one six eight dot one dot fifty.",
            m.FadeIn(s1),
            m.FadeIn(t1, shift=0.1 * m.DOWN),
        )
        self.line(
            "[Step two,] from the laptop: [log in with S S H,] go into the project folder, and [start the two programs,] the radio listener in the background, then the web server.",
            m.FadeIn(s2),
            m.AnimationGroup(m.FadeIn(t2[0]), m.FadeIn(t2[1][0]), m.FadeIn(t2[1][1])),
            m.AnimationGroup(m.FadeIn(t2[1][2]), m.FadeIn(t2[1][3])),
        )
        tip = label("tip: run them inside tmux, so they keep running if the SSH connection drops", 19, DIM).move_to([0, -0.55, 0])
        self.line(
            "One practical tip: if the S S H connection drops, programs started from it can stop too. A tool called [tmux] keeps them running on the Jetson, even after the laptop disconnects.",
            m.FadeIn(tip),
        )
        self.clear_all(0.7)

        s3 = step_tag(3, "open the dashboard", BLUE).move_to([-6.0, 2.9, 0], aligned_edge=m.LEFT)
        ways = m.VGroup(m.VGroup(label("same Wi-Fi:", 20, DIM), mono("http://192.168.1.50:5000", 22, C_NET)).arrange(m.RIGHT, buff=0.2),
                        m.VGroup(label("or tunnel:", 20, DIM), mono("ssh -L 5000:localhost:5000 user@192.168.1.50", 20, C_SSH)).arrange(m.RIGHT, buff=0.2),
                        m.VGroup(label("then:", 20, DIM), mono("http://localhost:5000", 22, C_SSH)).arrange(m.RIGHT, buff=0.2)).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.15)
        ways.next_to(s3, m.DOWN, buff=0.2).align_to(s3, m.LEFT).shift(0.6 * m.RIGHT)
        self.line(
            "[Step three,] open the dashboard: either [straight to the Jetson's address,] on the same Wi-Fi, or [through the S S H tunnel] we built in part A.",
            m.FadeIn(s3),
            m.FadeIn(ways[0], shift=0.1 * m.RIGHT),
            m.AnimationGroup(m.FadeIn(ways[1], shift=0.1 * m.RIGHT), m.FadeIn(ways[2], shift=0.1 * m.RIGHT)),
        )
        s4 = step_tag(4, "talk to the API yourself", C_HTTP).move_to([-6.0, 0.6, 0], aligned_edge=m.LEFT)
        t4 = terminal(['$ curl -X POST http://localhost:5000/api/simulate/forest_fire', '{"success": true, ...}', '$ curl http://localhost:5000/api/state',
                       '{"hub": {...}, "nodes": {"FIR3": {"status": "Hazardous", ...'], width=8.6, title="laptop terminal", size=19,
                      colors={0: ORANGE, 1: C_JSON, 2: GREEN, 3: C_JSON}).next_to(s4, m.DOWN, buff=0.2).align_to(s4, m.LEFT).shift(0.6 * m.RIGHT)
        self.line(
            "[Step four,] the fun one: the A P I is just text, so you can talk to it yourself with a command called curl. [Start a fire drill with a POST,] "
            "then [read the state with a GET,] and watch the dashboard turn red at the same moment.",
            m.FadeIn(s4),
            m.AnimationGroup(m.FadeIn(t4[0]), m.FadeIn(t4[1][0]), m.FadeIn(t4[1][1])),
            m.AnimationGroup(m.FadeIn(t4[1][2]), m.FadeIn(t4[1][3])),
        )
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
