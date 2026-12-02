"""Software A · Scene 5 — SSH: a remote terminal, agreeing a secret key (Diffie–Hellman toy numbers), logging in,
starting the programs, then two ways to open the dashboard: direct IP, or an SSH tunnel."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from soft_common import *

P, G, A_SEC, B_SEC = 23, 5, 6, 15
A_PUB, B_PUB = pow(G, A_SEC, P), pow(G, B_SEC, P)  # 8, 19
SHARED = pow(B_PUB, A_SEC, P)  # 2 == pow(A_PUB, B_SEC, P)


class SSH(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        lap = box("laptop", "SSH client", col=INK, w=2.8, h=1.0).move_to([-4.3, 1.8, 0])
        jet = box("Jetson", "SSH server · door 22", col=GREEN, w=3.2, h=1.0).move_to([4.2, 1.8, 0])
        wire = m.Line(lap.get_right(), jet.get_left(), color=C_SSH, stroke_width=4)
        idea = m.VGroup(label("SSH = Secure SHell", 28, C_SSH), label("type on the laptop, the commands run on the Jetson", 22, INK)).arrange(m.DOWN, buff=0.12).move_to([0, -0.2, 0])
        self.line(
            "The Jetson usually has [no screen or keyboard] in the field. So we control it from the laptop, using [S S H, the secure shell:] "
            "you type on the laptop, and the commands run on the Jetson.",
            m.AnimationGroup(m.FadeIn(lap), m.FadeIn(jet)),
            m.AnimationGroup(m.Create(wire), m.FadeIn(idea, shift=0.15 * m.UP)),
        )
        risk = label("but Wi-Fi is shared air: anyone nearby can listen", 24, RED).move_to([0, -1.6, 0])
        self.line(
            "The secure part matters. Wi-Fi is [shared air:] anyone nearby can record what's sent. So before anything else, the two sides agree on a secret key.",
            m.FadeIn(risk, shift=0.15 * m.UP),
        )
        self.clear_all(0.7)

        # Diffie–Hellman with small numbers
        pub = m.MathTex(rf"\text{{public: }} p = {P},\ \ g = {G}", font_size=38).move_to([0, 2.9, 0])
        la = label("laptop", 26, INK).move_to([-4.2, 2.1, 0])
        ja = label("Jetson", 26, GREEN).move_to([4.2, 2.1, 0])
        sa = m.MathTex(rf"\text{{secret }} a = {A_SEC}", font_size=34, color=ORANGE).move_to([-4.2, 1.35, 0])
        sb = m.MathTex(rf"\text{{secret }} b = {B_SEC}", font_size=34, color=ORANGE).move_to([4.2, 1.35, 0])
        A_ = m.MathTex(rf"A = {G}^{{{A_SEC}}} \ \mathrm{{mod}}\  {P} = {A_PUB}", font_size=34).move_to([-4.2, 0.45, 0])
        B_ = m.MathTex(rf"B = {G}^{{{B_SEC}}} \ \mathrm{{mod}}\  {P} = {B_PUB}", font_size=34).move_to([4.2, 0.45, 0])
        self.line(
            "Here's the trick, with small numbers. Two public numbers, [twenty-three and five,] are known to everyone. "
            "Each side [picks a secret] it never sends: six for the laptop, fifteen for the Jetson. "
            "Each raises five to its secret power and keeps the remainder after dividing by twenty-three: [eight, and nineteen.]",
            m.Write(pub),
            m.AnimationGroup(m.FadeIn(la), m.FadeIn(ja), m.FadeIn(sa), m.FadeIn(sb)),
            m.AnimationGroup(m.Write(A_), m.Write(B_)),
        )
        x1 = m.Arrow([-2.2, 0.45, 0], [2.0, -0.35, 0], buff=0.1, color=C_SSH, stroke_width=3)
        x2 = m.Arrow([2.2, 0.45, 0], [-2.0, -0.35, 0], buff=0.1, color=C_SSH, stroke_width=3)
        spy = label("a listener sees only 23, 5, 8 and 19", 22, RED).move_to([0, -0.9, 0])
        self.line(
            "They [swap those results openly.] Someone listening sees twenty-three, five, eight and nineteen, [but not the secrets.]",
            m.AnimationGroup(m.GrowArrow(x1), m.GrowArrow(x2)),
            m.FadeIn(spy),
        )
        ka = m.MathTex(rf"{B_PUB}^{{{A_SEC}}} \ \mathrm{{mod}}\  {P} = {SHARED}", font_size=36, color=YELLOW).move_to([-4.2, -1.8, 0])
        kb = m.MathTex(rf"{A_PUB}^{{{B_SEC}}} \ \mathrm{{mod}}\  {P} = {SHARED}", font_size=36, color=YELLOW).move_to([4.2, -1.8, 0])
        same = label("same key on both sides", 24, YELLOW).move_to([0, -2.4, 0])
        self.line(
            "Now each side raises [the number it received] to its own secret. Both land on [the same answer, two,] without ever sending it. "
            "Real S S H uses numbers hundreds of digits long, so working backwards is practically impossible.",
            m.AnimationGroup(m.Write(ka), m.Write(kb)),
            m.FadeIn(same, shift=0.15 * m.UP),
        )
        self.clear_all(0.7)

        # log in and start the programs
        term = terminal(["$ ssh user@192.168.1.50", "user@192.168.1.50's password:", "user@jetson:~$ cd disaster-sentinel-sih2026",
                         "user@jetson:~$ python3 jetson/main.py &", "user@jetson:~$ python3 web/server.py",
                         " -> Web Dashboard URL: http://localhost:5000"], width=9.4, title="laptop terminal",
                        colors={0: GREEN, 1: DIM, 3: C_LORA, 4: C_HTTP, 5: YELLOW}).move_to([0, 0.6, 0])
        self.play(m.FadeIn(term[0]), run_time=0.6)
        self.line(
            "With the key agreed, everything is encrypted. We [log in] with the Jetson's user name and address, then [start the radio listener,] "
            "the ampersand keeps it running in the background, and [start the web server.]",
            m.AnimationGroup(m.FadeIn(term[1][0]), m.FadeIn(term[1][1]), m.FadeIn(term[1][2])),
            m.FadeIn(term[1][3]),
            m.AnimationGroup(m.FadeIn(term[1][4]), m.FadeIn(term[1][5])),
        )
        self.clear_all(0.7)

        # two ways to open the dashboard
        t1 = label("way 1 · direct, same Wi-Fi", 26, C_NET).move_to([0, 3.0, 0])
        lapb = box("laptop browser", col=INK, w=3.0, h=0.9).move_to([-4.2, 2.0, 0])
        jetb = box("Jetson :5000", col=GREEN, w=3.0, h=0.9).move_to([4.2, 2.0, 0])
        d1 = m.Arrow(lapb.get_right(), jetb.get_left(), buff=0.1, color=C_NET, stroke_width=4)
        u1 = mono("http://192.168.1.50:5000", 22, C_NET).next_to(d1, m.UP, buff=0.1)
        w1 = label("simple · but plain HTTP: readable by anyone on the Wi-Fi", 20, DIM).move_to([0, 1.25, 0])
        self.line(
            "Now, two ways to see the dashboard. [The simple way:] if both are on the same Wi-Fi, just type the Jetson's address and door five thousand. "
            "It works, but the dashboard's traffic [isn't encrypted.]",
            m.AnimationGroup(m.FadeIn(t1), m.FadeIn(lapb), m.FadeIn(jetb), m.GrowArrow(d1), m.FadeIn(u1)),
            m.FadeIn(w1),
        )
        t2 = label("way 2 · through an SSH tunnel", 26, C_SSH).move_to([0, 0.3, 0])
        cmd = mono("ssh -L 5000:localhost:5000 user@192.168.1.50", 22, C_SSH).move_to([0, -0.3, 0])
        lb2 = box("browser", "localhost:5000", col=INK, w=2.6, h=1.0).move_to([-5.0, -1.7, 0])
        lp = box("laptop :5000", col=DIM, w=2.3, h=0.8).move_to([-2.0, -1.7, 0])
        jp = box("Jetson :22", col=C_SSH, w=2.3, h=0.8).move_to([2.0, -1.7, 0])
        js = box("server :5000", col=GREEN, w=2.4, h=0.8).move_to([5.0, -1.7, 0])
        pipe = m.VGroup(m.Line(lp.get_right() + 0.12 * m.UP, jp.get_left() + 0.12 * m.UP, color=C_SSH, stroke_width=3),
                        m.Line(lp.get_right() + 0.12 * m.DOWN, jp.get_left() + 0.12 * m.DOWN, color=C_SSH, stroke_width=3))
        lock = label("encrypted tunnel", 18, C_SSH).next_to(pipe, m.UP, buff=0.12)
        h1 = flow_arrow(lb2.get_right(), lp.get_left(), INK)
        h2 = flow_arrow(jp.get_right(), js.get_left(), GREEN)
        self.line(
            "[The secure way: an S S H tunnel.] This command says: anything sent to door five thousand on my laptop, carry it inside the encrypted S S H connection, "
            "and deliver it to door five thousand on the Jetson. Then the browser simply opens [localhost, five thousand.]",
            m.AnimationGroup(m.FadeIn(t2), m.Write(cmd)),
            m.AnimationGroup(m.FadeIn(lb2), m.FadeIn(lp), m.FadeIn(jp), m.FadeIn(js), m.GrowArrow(h1), m.Create(pipe), m.FadeIn(lock), m.GrowArrow(h2)),
        )
        dot = m.Dot(lb2.get_right(), color=YELLOW, radius=0.1)
        path = m.VMobject().set_points_as_corners([lb2.get_right(), lp.get_left(), lp.get_right(), jp.get_left(), jp.get_right(), js.get_left()])
        self.line(
            "The dashboard's traffic now [rides inside the tunnel,] protected all the way. It even works when only door twenty-two is open.",
            m.MoveAlongPath(dot, path, run_time=2.4, rate_func=m.linear),
        )
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
