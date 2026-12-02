"""Software B · Scene 2 — what a web server is: Flask routes, pages vs API, GET vs POST, the API list, status codes."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from soft_common import *


class Flask(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        idea = m.VGroup(label("a web server = a program that waits for requests", 28, INK), label("and answers each one", 24, DIM)).arrange(m.DOWN, buff=0.12).move_to([0, 2.7, 0])
        code = terminal(['from flask import Flask', 'app = Flask(__name__)', '# one route = one address', '@app.route("/api/state")', 'def get_state():',
                         '    return jsonify(nodes=..., hub=..., forecasts=...)'], width=7.8, title="web/server.py", colors={3: C_HTTP, 5: C_JSON}).move_to([0, 0.2, 0])
        self.line(
            "A web server is just [a program that waits for requests, and answers them.] Ours is written with [Flask,] a small Python library. "
            "Each [route] connects an address to a Python function: ask for slash A P I slash state, and this function runs and replies.",
            m.FadeIn(idea, shift=0.15 * m.DOWN),
            m.FadeIn(code, shift=0.15 * m.UP),
            m.AnimationGroup(m.Indicate(code[1][3], color=C_HTTP, scale_factor=1.06), m.Indicate(code[1][4], color=C_HTTP, scale_factor=1.06)),
        )
        self.clear_all(0.7)

        kinds = m.VGroup(
            m.VGroup(label("pages", 28, BLUE), mono("/  /monitoring  /alerts  /hardware …", 20, INK), label("→ HTML: what you see", 22, DIM)).arrange(m.DOWN, buff=0.14),
            m.VGroup(label("API", 28, C_HTTP), mono("/api/state  /api/history  /api/forecast …", 20, INK), label("→ JSON: data for programs", 22, DIM)).arrange(m.DOWN, buff=0.14),
        ).arrange(m.RIGHT, buff=1.0).move_to([0, 2.2, 0])
        self.line(
            "Our server has two kinds of routes. [Pages] return H T M L, the things you look at. [The A P I] returns J S O N, data meant for programs, "
            "including the dashboard's own code.",
            m.FadeIn(kinds[0], shift=0.15 * m.UP),
            m.FadeIn(kinds[1], shift=0.15 * m.UP),
        )
        verbs = m.VGroup(m.VGroup(mono("GET", 28, GREEN), label("read: 'give me the current state'", 22, INK)).arrange(m.RIGHT, buff=0.35),
                         m.VGroup(mono("POST", 28, ORANGE), label("change: 'here is a new packet' · 'turn the siren on'", 22, INK)).arrange(m.RIGHT, buff=0.35)
                         ).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.3).move_to([0, -0.4, 0])
        self.line(
            "Requests also carry [a verb.] [GET means read:] give me something, change nothing. [POST means change:] here's a new packet, or, turn the siren on.",
            m.Indicate(kinds[1][0], color=C_HTTP),
            m.FadeIn(verbs[0], shift=0.1 * m.RIGHT),
            m.FadeIn(verbs[1], shift=0.1 * m.RIGHT),
        )
        self.clear_all(0.7)

        api = [("GET", "/api/state", "everything a page needs, in one reply", GREEN), ("GET", "/api/history", "recent readings for the charts", GREEN),
               ("GET", "/api/forecast", "the GRU's next 50 minutes, per node", GREEN), ("GET", "/api/nodes", "the four stations", GREEN),
               ("POST", "/api/telemetry", "a new packet from the radio listener", ORANGE), ("POST", "/api/actuators/<device>/<action>", "buzzer or strobe on / off", ORANGE),
               ("POST", "/api/simulate/<scenario>", "run a drill: flood, landslide, fire, smog", ORANGE), ("POST", "/api/sos", "prepare an emergency message", ORANGE)]
        rows = m.VGroup(*[m.VGroup(mono(v, 20, c_), mono(p, 20, INK), label(d, 19, DIM)) for v, p, d, c_ in api])
        for r in rows:
            r[0].move_to([-5.8, 0, 0], aligned_edge=m.LEFT); r[1].move_to([-4.6, 0, 0], aligned_edge=m.LEFT); r[2].move_to([0.9, 0, 0], aligned_edge=m.LEFT)
        for i, r in enumerate(rows):
            r.shift((2.9 - 0.56 * i) * m.UP)
        self.line(
            "That's the whole A P I. There are [four GET routes] that the dashboard reads, and [four POST routes:] new packets, the alarms, drills, and the S O S message.",
            m.LaggedStart(*[m.FadeIn(r, shift=0.1 * m.RIGHT) for r in rows[:4]], lag_ratio=0.15),
            m.LaggedStart(*[m.FadeIn(r, shift=0.1 * m.RIGHT) for r in rows[4:]], lag_ratio=0.15),
        )
        codes = m.VGroup(*[m.VGroup(mono(a, 22, c_), label(b, 19, INK)).arrange(m.RIGHT, buff=0.25) for a, b, c_ in
                           [("200", "OK", GREEN), ("400", "your JSON has no node_id", ORANGE), ("404", "unknown node", RED)]]).arrange(m.RIGHT, buff=0.7).move_to([0, -2.0, 0])
        self.line(
            "Every answer starts with [a status code.] Two hundred means O K. Four hundred: the J S O N had no node name. Four oh four: that node doesn't exist.",
            m.LaggedStart(*[m.FadeIn(c_) for c_ in codes], lag_ratio=0.3),
        )
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
