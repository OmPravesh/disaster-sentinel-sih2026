"""Part 3 · Scene 5 — hearing below the noise: dechirp, FFT, and 21 dB of processing gain (real simulation)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from common import *

N, K = 128, 89
n = np.arange(N)
CLEAN = np.exp(1j * np.pi * ((n + K) % N) ** 2 / N)          # SF7 up-chirp carrying symbol 89
_rng = np.random.default_rng(0)
NOISE = np.sqrt(10 ** (7.5 / 10) / 2) * (_rng.standard_normal(N) + 1j * _rng.standard_normal(N))  # SNR = -7.5 dB
DOWN = np.exp(-1j * np.pi * n**2 / N)
F_CLEAN = np.abs(np.fft.fft(CLEAN * DOWN))
F_NOISY = np.abs(np.fft.fft((CLEAN + NOISE) * DOWN))
assert int(np.argmax(F_NOISY)) == K


class Dechirp(Narrated, m.Scene):
    def construct(self):
        self.setup_look()

        # what the receiver sees
        ax = m.Axes(x_range=[0, 128, 32], y_range=[-4, 4, 2], x_length=10.5, y_length=2.6,
                    axis_config={"color": DIM, "stroke_width": 2, "include_tip": False, "include_ticks": False}).move_to([0.3, 1.5, 0])
        lab = label("received samples (real part)", 20, DIM).next_to(ax, m.UP, buff=0.1).align_to(ax, m.LEFT)
        pts = lambda sig: [ax.c2p(i, float(sig[i].real)) for i in range(N)]
        clean = m.VMobject(stroke_color=C_LORA, stroke_width=3).set_points_as_corners(pts(CLEAN))
        noisy = m.VMobject(stroke_color=DIM, stroke_width=2).set_points_as_corners(pts(CLEAN + NOISE))
        self.play(m.Create(ax), m.FadeIn(lab), run_time=0.8)
        snr = m.MathTex(r"\text{SNR} = -7.5\ \text{dB: the noise is 5.6}\times\text{ stronger}", font_size=34, color=DIM).move_to([0.3, -0.55, 0])
        self.line(
            "At the hub, the chirp arrives [buried in noise.] Here's the clean chirp, and here's [what the radio actually receives.] "
            "The noise is more than five times stronger than the signal.",
            m.Create(clean, run_time=1.5),
            m.AnimationGroup(m.Transform(clean, noisy), m.Write(snr)),
        )
        self.clear_all(0.7)

        # dechirp on a spectrogram
        def panel(cx, title):
            a = m.Axes(x_range=[0, 1, 1], y_range=[-1, 1, 1], x_length=3.0, y_length=2.4,
                       axis_config={"color": DIM, "stroke_width": 2, "include_tip": False, "include_ticks": False}).move_to([cx, 0.9, 0])
            t = label(title, 22, INK).next_to(a, m.UP, buff=0.15)
            return a, t

        a1, t1 = panel(-4.4, "received chirp")
        a2, t2 = panel(0.0, "× falling chirp")
        a3, t3 = panel(4.4, "= a steady tone")
        y0 = -1 + 2 * K / 128
        tw = 1 - K / 128
        rx = m.VGroup(m.Line(a1.c2p(0, y0), a1.c2p(tw, 1), color=C_LORA, stroke_width=4), m.Line(a1.c2p(tw, -1), a1.c2p(1, y0), color=C_LORA, stroke_width=4))
        dn = m.Line(a2.c2p(0, 1), a2.c2p(1, -1), color=BLUE, stroke_width=4)
        tone = m.Line(a3.c2p(0, y0), a3.c2p(1, y0), color=YELLOW, stroke_width=5)
        tone_l = label("pitch = symbol 89", 20, YELLOW).next_to(a3.c2p(0.5, y0), m.UP, buff=0.12)
        ops = m.VGroup(m.MathTex(r"\times", font_size=48).move_to([-2.2, 0.9, 0]), m.MathTex("=", font_size=48).move_to([2.2, 0.9, 0]))
        self.play(*[m.Create(a) for a in (a1, a2, a3)], *[m.FadeIn(t) for t in (t1, t2, t3)], m.Create(rx), run_time=1.0)
        self.line(
            "The trick: [multiply by a falling chirp,] its exact mirror image. [Every rising sweep cancels,] and what's left is a pure, steady tone, "
            "whose pitch is exactly [where the chirp started.]",
            m.AnimationGroup(m.FadeIn(ops[0]), m.Create(dn)),
            m.AnimationGroup(m.FadeIn(ops[1]), m.Create(tone)),
            m.FadeIn(tone_l),
        )
        self.clear_all(0.7)

        # FFT bars
        ax2 = m.Axes(x_range=[0, 128, 16], y_range=[0, 160, 40], x_length=11.2, y_length=3.6,
                     axis_config={"color": DIM, "stroke_width": 2, "include_tip": False},
                     x_axis_config={"include_numbers": True, "font_size": 24}).move_to([0, 0.5, 0])
        xl = label("frequency bin (= symbol value)", 20, DIM).next_to(ax2.x_axis, m.DOWN, buff=0.4)
        w = ax2.c2p(1, 0)[0] - ax2.c2p(0, 0)[0]

        def bars(F, col_peak, col_rest):
            g = m.VGroup()
            for i, v in enumerate(F):
                h = max(0.004, ax2.c2p(0, float(v))[1] - ax2.c2p(0, 0)[1])
                g.add(m.Rectangle(width=w * 0.8, height=h, stroke_width=0, fill_color=col_peak if i == K else col_rest, fill_opacity=0.9)
                      .move_to(ax2.c2p(i + 0.5, 0) + h / 2 * m.UP))
            return g

        b_clean = bars(F_CLEAN, YELLOW, BLUE)
        b_noisy = bars(F_NOISY, YELLOW, DIM)
        fft_l = m.MathTex(r"\text{FFT: } 128 \text{ bins}", font_size=34).move_to([-4.3, 3.2, 0])
        self.play(m.Create(ax2), m.FadeIn(xl), run_time=0.8)
        self.line(
            "Now a Fourier transform, the F F T, sorts the tone [into 128 frequency bins.] Without noise, there's a single spike, [at bin 89.]",
            m.AnimationGroup(m.Write(fft_l), m.LaggedStart(*[m.GrowFromEdge(b, m.DOWN) for b in b_clean], lag_ratio=0.004, run_time=1.4)),
            m.Indicate(b_clean[K], color=YELLOW, scale_factor=1.0),
        )
        pk = label("peak · symbol 89", 22, YELLOW).next_to(b_noisy[K], m.UP, buff=0.12)
        self.line(
            "Now with the real noise added. [The noise spreads evenly over all 128 bins,] while the chirp's energy [piles into just one.]",
            m.Transform(b_clean, b_noisy),
            m.FadeIn(pk),
        )
        gain = m.MathTex(r"10\log_{10} 128 \approx 21\ \text{dB}", font_size=38, color=YELLOW).move_to([-2.9, 2.45, 0])
        sn = m.MathTex(r"-7.5\ \text{dB} \ \to\ \approx +13.5\ \text{dB}", font_size=34).next_to(gain, m.DOWN, buff=0.2)
        self.line(
            "Gathering everything into one bin out of 128 is a gain of [ten log 128: 21 decibels.] "
            "Minus 7.5 dB goes in, [about plus 13.5 comes out.] The peak stands clear.",
            m.Write(gain),
            m.Write(sn),
        )
        self.clear_all(0.7)
        idea = m.VGroup(label("LoRa doesn't shout louder.", 34, INK),
                        label("It spreads the signal in a known pattern,", 30, C_LORA),
                        label("then gathers it all back into one place.", 30, YELLOW)).arrange(m.DOWN, buff=0.35).move_to([0, 0.5, 0])
        self.line(
            "That's how LoRa hears below the noise. [It doesn't shout louder.] It [spreads the signal out, in a known pattern,] and then [gathers it all back.]",
            m.FadeIn(idea[0]),
            m.FadeIn(idea[1], shift=0.2 * m.UP),
            m.FadeIn(idea[2], shift=0.2 * m.UP),
        )
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
