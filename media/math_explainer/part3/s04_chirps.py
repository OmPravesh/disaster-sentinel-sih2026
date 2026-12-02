"""Part 3 · Scene 4 — chirps: a 3D helix, its spectrogram, symbols as start offsets, SF7 timing."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from common import *

CYCLES = 14.0  # visual number of turns across one chirp


def chirp_pt(t, L=9.0, R=1.1):
    """Complex baseband up-chirp from -B/2 to +B/2 over t in [0,1], drawn as (time, Re, Im)."""
    ph = 2 * np.pi * CYCLES * (t * t - t)  # frequency goes from -CYCLES to +CYCLES (normalised)
    return np.array([-L / 2 + L * t, R * np.cos(ph), R * np.sin(ph)])


class Chirps(Narrated, m.ThreeDScene):
    def construct(self):
        self.setup_look()
        self.set_camera_orientation(phi=70 * m.DEGREES, theta=-55 * m.DEGREES, zoom=0.95)

        axis = m.Line3D([-4.8, 0, 0], [4.8, 0, 0], thickness=0.015, color=DIM)
        helix = m.ParametricFunction(chirp_pt, t_range=[0, 1], color=C_LORA, stroke_width=4)
        tl = billboard(self, label("time →", 22, DIM), (4.4, 0, -1.5))
        self.add(axis, tl)
        self.line(
            "A normal radio sends a steady tone. LoRa does something stranger: it sends [chirps.] "
            "Each chirp is a tone that [sweeps steadily,] from the bottom of the channel to the top.",
            m.Wait(0.1),
            m.Create(helix, run_time=3.5, rate_func=m.linear),
        )
        self.begin_ambient_camera_rotation(rate=0.05)
        self.line(
            "Here's a chirp in three dimensions. Time runs along the axis, and the signal spins around it. "
            "[At first it spins one way,] slows to a stop in the middle, [then spins faster and faster the other way.]",
            m.Indicate(helix, color=YELLOW, scale_factor=1.0),
            m.Indicate(helix, color=ORANGE, scale_factor=1.0),
        )
        self.stop_ambient_camera_rotation()
        self.move_camera(phi=90 * m.DEGREES, theta=-90 * m.DEGREES, zoom=0.95, run_time=2.2)
        self.line("Seen from the side, it's [a wave whose pitch keeps changing.]", m.Indicate(helix, color=YELLOW, scale_factor=1.0))

        # ── spectrogram (pinned 2D) ─────────────────────────────────────────
        shade = m.FullScreenRectangle(fill_color=BG, fill_opacity=1, stroke_width=0)
        ax = m.Axes(x_range=[0, 4, 1], y_range=[0, 125, 62.5], x_length=9.0, y_length=4.0,
                    axis_config={"color": DIM, "stroke_width": 2, "include_tip": False, "include_ticks": False}).move_to([-0.2, 0.45, 0])
        yl = m.VGroup(label("+62.5 kHz", 18, DIM).next_to(ax.c2p(0, 125), m.LEFT, buff=0.12),
                      label("−62.5 kHz", 18, DIM).next_to(ax.c2p(0, 0), m.LEFT, buff=0.12),
                      label("frequency", 20, DIM).next_to(ax.y_axis, m.UP, buff=0.12))
        xl = label("time (one chirp = 1.024 ms)", 20, DIM).next_to(ax.x_axis, m.DOWN, buff=0.25)
        bw = m.BraceBetweenPoints(ax.c2p(4, 0) + 0.12 * m.RIGHT, ax.c2p(4, 125) + 0.12 * m.RIGHT, direction=m.RIGHT, color=YELLOW)
        bwl = label("125 kHz", 22, YELLOW).next_to(bw, m.RIGHT, buff=0.1)
        bwg = m.VGroup(bw, bwl)
        up = m.Line(ax.c2p(0, 0), ax.c2p(1, 125), color=C_LORA, stroke_width=5)
        self.pin(shade, ax, yl, xl, up, bwg)
        self.line(
            "Engineers draw it as frequency against time: [a straight, rising line,] across the [125 kilohertz] channel.",
            m.AnimationGroup(m.FadeIn(shade), m.Create(ax), m.FadeIn(yl), m.FadeIn(xl), m.Create(up)),
            m.AnimationGroup(m.GrowFromCenter(bw), m.FadeIn(bwl)),
        )
        self.remove(axis, helix, tl)

        # symbols as start offsets
        def sym(k, x0, col):
            y0 = 125 * k / 128
            tw = 1 - k / 128  # time until the top
            g = m.VGroup(m.Line(ax.c2p(x0, y0), ax.c2p(x0 + tw, 125), color=col, stroke_width=5))
            if k:
                g.add(m.DashedLine(ax.c2p(x0 + tw, 125), ax.c2p(x0 + tw, 0), color=col, stroke_width=1.5, stroke_opacity=0.6),
                      m.Line(ax.c2p(x0 + tw, 0), ax.c2p(x0 + 1, y0), color=col, stroke_width=5))
            return g

        s89 = sym(89, 1, YELLOW)
        start = m.Dot(ax.c2p(1, 125 * 89 / 128), color=YELLOW, radius=0.08)
        self.pin(s89, start)
        self.line(
            "To carry data, LoRa [starts the chirp somewhere else.] When it hits the top, [it wraps around] to the bottom, and keeps rising.",
            m.AnimationGroup(m.GrowFromCenter(start), m.Create(s89[0])),
            m.AnimationGroup(m.Create(s89[1]), m.Create(s89[2])),
        )
        n128 = m.MathTex(r"2^{7} = 128 \ \text{possible starts} \ \Rightarrow\ 7\ \text{bits per chirp}", font_size=34).move_to([0.3, 3.15, 0])
        val = m.MathTex(r"89 = \texttt{1011001}_2", font_size=32, color=YELLOW).move_to(ax.c2p(1.66, 112))
        s17 = sym(17, 2, BLUE)
        s3 = sym(120, 3, GREEN)
        self.pin(n128, val, s17, s3)
        self.line(
            "With spreading factor seven, there are [two to the seven: 128 possible starting points.] So each chirp carries [seven bits.]",
            m.Write(n128),
            m.AnimationGroup(m.Write(val), m.Create(s17), m.Create(s3)),
        )
        ts = m.MathTex(r"T_{\text{sym}} = \frac{2^{SF}}{BW} = \frac{128}{125\,000} = 1.024\ \text{ms}", font_size=36).move_to([0.3, -2.05, 0])
        self.pin(ts)
        self.play(m.FadeOut(xl), run_time=0.3)
        self.line(
            "And each chirp lasts [two to the seven, over 125,000: 1.024 milliseconds.]",
            m.Write(ts),
        )
        self.clear_all(0.8)

        # spreading factor table
        rows = [("SF", "bits / chirp", "chirp time", "decodes down to"), ("7", "7", "1.0 ms", "−7.5 dB SNR"), ("8", "8", "2.0 ms", "−10 dB"),
                ("9", "9", "4.1 ms", "−12.5 dB"), ("10", "10", "8.2 ms", "−15 dB"), ("11", "11", "16.4 ms", "−17.5 dB"), ("12", "12", "32.8 ms", "−20 dB")]
        tbl = m.VGroup()
        for i, r_ in enumerate(rows):
            col = YELLOW if i == 1 else (DIM if i == 0 else INK)
            row = m.VGroup(*[label(c, 24 if i else 22, col) for c in r_])
            for j, c in enumerate(row):
                c.move_to([-4.2 + j * 2.9, 2.6 - i * 0.62, 0])
            tbl.add(row)
        hl = m.SurroundingRectangle(tbl[1], color=YELLOW, buff=0.12, corner_radius=0.08)
        note = label("each step: twice as slow, about 2.5 dB more robust", 22, DIM).move_to([0.1, -2.05, 0])
        self.pin(tbl, hl, note)
        self.line(
            "Higher spreading factors use longer chirps. Each step up [doubles the time,] and lets the radio dig deeper below the noise. "
            "The project uses [S F 7,] the fastest.",
            m.AnimationGroup(m.LaggedStart(*[m.FadeIn(r_, shift=0.1 * m.UP) for r_ in tbl], lag_ratio=0.12), m.FadeIn(note)),
            m.Create(hl),
        )
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
