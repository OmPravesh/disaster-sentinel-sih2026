"""Part 1 · Scene 5 — the ultrasonic sensor: echo timing, speed of sound, median, calibration."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from common import *

S = 0.55          # scene units per metre
Z_S = 3.3         # probe face height (riverbed = 0)
CX = -3.4         # channel centre (x)
HALF_W = 1.25     # channel half width
BANK = 2.0        # bank top height
TAN = np.tan(14 * m.DEGREES)


def z_of(d_m: float) -> float:
    return Z_S - d_m * S


class Ultrasonic(Narrated, m.ThreeDScene):
    def construct(self):
        self.setup_look()
        self.set_camera_orientation(phi=74 * m.DEGREES, theta=-90 * m.DEGREES, zoom=0.9)
        self.camera.frame_center = np.array([0.0, 0.0, 1.55])

        # ── the river channel ───────────────────────────────────────────────
        bed = box3d([2 * HALF_W + 3.4, 2.6, 0.3], "#3b3229", center=(CX, 0, -0.15))
        lbank = box3d([1.7, 2.6, BANK], "#4a4f45", center=(CX - HALF_W - 0.85, 0, BANK / 2))
        rbank = box3d([1.7, 2.6, BANK], "#4a4f45", center=(CX + HALF_W + 0.85, 0, BANK / 2))
        grass = m.Group(box3d([1.7, 2.6, 0.05], "#2f5a36", center=(CX - HALF_W - 0.85, 0, BANK + 0.025)),
                        box3d([1.7, 2.6, 0.05], "#2f5a36", center=(CX + HALF_W + 0.85, 0, BANK + 0.025)))
        d_m = m.ValueTracker(4.732)  # metres from probe to water

        def water_box():
            zt = max(0.02, z_of(d_m.get_value()))
            return box3d([2 * HALF_W, 2.6, zt], "#2a7fc0", center=(CX, 0, zt / 2), opacity=0.85, roughness=0.15)

        water = water_box()
        water.add_updater(lambda mob: mob.become(water_box()))

        px = CX - HALF_W - 0.6
        pole = m.Line3D([px, 0, BANK], [px, 0, Z_S + 0.55], thickness=0.05, color="#c9ced6")
        arm = m.Line3D([px, 0, Z_S + 0.5], [CX, 0, Z_S + 0.5], thickness=0.04, color="#c9ced6")
        housing = box3d([0.5, 0.4, 0.3], "#e6e9ee", center=(CX, 0, Z_S + 0.33), roughness=0.4)
        probe = m.Cylinder(radius=0.14, height=0.14, direction=m.OUT, fill_color="#20242b", color="#20242b", checkerboard_colors=False, resolution=(16, 2))
        probe.move_to([CX, 0, Z_S + 0.07])
        rig = m.Group(pole, arm, housing, probe)
        name = billboard(self, label("JSN-SR04T", 22, C_DIGITAL), (CX + 0.95, 0, Z_S + 0.55))

        world = m.Group(bed, lbank, rbank, grass, water)
        self.play(m.FadeIn(world), run_time=1.2)
        self.line(
            "Now, the river itself. The flood node hangs above the water, [looking straight down,] "
            "with a waterproof ultrasonic sensor.",
            m.AnimationGroup(m.FadeIn(rig, shift=0.3 * m.DOWN), m.FadeIn(name)),
        )

        # sound pulses
        def burst(color, up=False, n=3, run=1.6):
            zw = z_of(d_m.get_value())
            anims = []
            for k in range(n):
                ring = m.Circle(radius=0.14, color=color, stroke_width=4).move_to([CX, 0, Z_S if not up else zw])

                def upd(mob, a, up=up, zw=zw):
                    z = Z_S + (zw - Z_S) * a if not up else zw + (Z_S - zw) * a
                    travelled = (Z_S - z) if not up else (Z_S - zw) + (z - zw)
                    r = 0.14 + travelled * TAN
                    mob.become(m.Circle(radius=r, color=color, stroke_width=4, stroke_opacity=1 - 0.5 * a).move_to([CX, 0, z]))

                anims.append(m.Succession(m.Wait(0.12 * k), m.UpdateFromAlphaFunc(ring, upd, run_time=run, rate_func=m.linear), m.FadeOut(ring, run_time=0.1)))
            return m.AnimationGroup(*anims)

        self.line(
            "It works like a bat. It shouts [a short burst of sound,] at forty kilohertz, far too high for us to hear, "
            "and then [listens for the echo.]",
            burst(C_DIGITAL),
            burst(YELLOW, up=True),
        )

        # ── the digital conversation: timing diagram ────────────────────────
        X0, X1 = 0.8, 6.2
        trig_y, echo_y, H = 2.55, 1.15, 0.6
        lt = label("TRIG", 22, C_DIGITAL).move_to([X0 - 0.05, trig_y + H / 2, 0]).align_to([X0 - 0.15, 0, 0], m.RIGHT)
        le = label("ECHO", 22, YELLOW).move_to([X0 - 0.05, echo_y + H / 2, 0]).align_to([X0 - 0.15, 0, 0], m.RIGHT)
        x_tr, w_tr = 1.0, 0.22
        x_e0, x_e1 = 1.55, 5.7
        trig = wave_from_edges([(X0, 0), (x_tr, 1), (x_tr + w_tr, 0)], X1, trig_y, H, C_DIGITAL)
        echo = wave_from_edges([(X0, 0), (x_e0, 1), (x_e1, 0)], X1, echo_y, H, YELLOW)
        b_tr = m.MathTex(r"20\,\mu\text{s}", font_size=26, color=C_DIGITAL).next_to([x_tr + w_tr / 2, trig_y + H, 0], m.UP, buff=0.08)
        br = m.BraceBetweenPoints([x_e0, echo_y - 0.05, 0], [x_e1, echo_y - 0.05, 0], direction=m.DOWN, color=YELLOW)
        bt = m.MathTex("t", font_size=34, color=YELLOW).next_to(br, m.DOWN, buff=0.08)
        gpio = m.VGroup(label("ESP32 → sensor (GPIO 13)", 16, DIM).next_to([X1, trig_y + H, 0], m.UP, buff=0.05).align_to([X1, 0, 0], m.RIGHT),
                        label("sensor → ESP32 (GPIO 12)", 16, DIM).next_to([X1, echo_y + H, 0], m.UP, buff=0.05).align_to([X1, 0, 0], m.RIGHT))
        timing = m.VGroup(lt, le, trig, echo, b_tr, br, bt, gpio)
        self.pin(timing)

        self.line(
            "The conversation with the chip is purely digital. The E S P thirty two raises [the trigger pin] high, for twenty microseconds. "
            "That's the command: shout.",
            m.AnimationGroup(m.FadeIn(lt), m.FadeIn(gpio[0]), m.Create(trig, run_time=1.2), m.FadeIn(b_tr)),
        )
        self.line(
            "The sensor then raises [its echo pin,] and holds it high, until the echo comes back. "
            "The chip just measures [how long the echo pin stayed high.]",
            m.AnimationGroup(m.FadeIn(le), m.FadeIn(gpio[1]), m.Create(echo, run_time=2.4, rate_func=m.linear), burst(C_DIGITAL, run=1.1), m.Succession(m.Wait(1.2), burst(YELLOW, up=True, run=1.1))),
            m.AnimationGroup(m.GrowFromCenter(br), m.Write(bt)),
        )

        # distance arrow in 3D
        def d_arrow():
            zw = z_of(d_m.get_value())
            return m.Line3D([CX + 0.32, 0, Z_S - 0.02], [CX + 0.32, 0, zw], thickness=0.02, color=YELLOW)

        darr = d_arrow()
        darr.add_updater(lambda mob: mob.become(d_arrow()))
        dlab = billboard(self, m.MathTex("d", font_size=40, color=YELLOW), lambda: [CX + 0.62, 0, (Z_S + z_of(d_m.get_value())) / 2])

        f_d = m.MathTex(r"d = \frac{v\,t}{2}", font_size=48, tex_to_color_map={"d": YELLOW, "t": YELLOW, "v": BLUE}).move_to([3.6, -0.6, 0])
        self.pin(f_d)
        self.line(
            "The sound went down, and came back up. So the distance is [half the trip:] d equals v times t, over two.",
            m.AnimationGroup(m.Create(darr), m.FadeIn(dlab), m.Write(f_d)),
        )
        self.wait(0.2)
        self.play(m.FadeOut(timing), f_d.animate.move_to([1.55, 3.05, 0]).scale(0.8), run_time=0.8)

        # ── speed of sound vs temperature ───────────────────────────────────
        ax = m.Axes(x_range=[-10, 45, 10], y_range=[320, 362, 10], x_length=4.6, y_length=2.2,
                    axis_config={"color": DIM, "stroke_width": 2, "include_tip": False},
                    x_axis_config={"include_numbers": True, "font_size": 18}, y_axis_config={"include_numbers": True, "font_size": 18}).move_to([3.75, 0.85, 0])
        axl = m.VGroup(label("°C", 18, DIM).next_to(ax.x_axis, m.RIGHT, buff=0.1), label("m/s", 18, DIM).next_to(ax.y_axis, m.UP, buff=0.1))
        vline = ax.plot(lambda T: 331.3 + 0.606 * T, x_range=[-10, 45], color=BLUE, stroke_width=3.5)
        f_v = m.MathTex(r"v = 331.3 + 0.606\,T", font_size=38, tex_to_color_map={"v": BLUE, "T": RED}).move_to([4.5, 3.05, 0])
        self.pin(ax, axl, vline, f_v)
        self.line(
            "But the speed of sound depends on [temperature.] Warm air carries sound faster. The firmware uses [this line:] "
            "v equals 331.3, plus 0.606 times the temperature, in degrees Celsius.",
            m.AnimationGroup(m.Create(ax), m.FadeIn(axl)),
            m.AnimationGroup(m.Create(vline), m.Write(f_v)),
        )
        pt = m.Dot(ax.c2p(25, 346.45), color=YELLOW, radius=0.07)
        guide = m.VGroup(m.DashedLine(ax.c2p(25, 320), ax.c2p(25, 346.45), color=RED, stroke_width=2),
                         m.DashedLine(ax.c2p(25, 346.45), ax.c2p(-10, 346.45), color=YELLOW, stroke_width=2))
        vv = m.MathTex(r"v = 346.45\,\text{m/s}", font_size=30, color=YELLOW).next_to(pt, m.UP + m.LEFT, buff=0.12)
        self.pin(pt, guide, vv)
        self.line(
            "The B M E two eighty, which we'll meet in a moment, measures that temperature. At [twenty five degrees,] "
            "sound travels at [346.45 metres per second.]",
            m.Create(guide[0]),
            m.AnimationGroup(m.GrowFromCenter(pt), m.Create(guide[1]), m.FadeIn(vv)),
        )

        # ── the calculation ─────────────────────────────────────────────────
        calc = m.MathTex(r"d = \frac{346.45 \times 0.025}{2} = 4.33\,\text{m}", font_size=40, tex_to_color_map={"4.33": YELLOW}).move_to([3.7, -1.85, 0])
        tval = m.MathTex(r"t = 25{,}000\,\mu\text{s}", font_size=34, color=YELLOW).move_to([2.5, -0.95, 0])
        self.pin(calc, tval)
        self.line(
            "Suppose the echo pin stays high for [25,000 microseconds.] Then d equals 346.45, times 0.025 seconds, over two, "
            "which is [4.33 metres.]",
            m.FadeIn(tval, shift=0.2 * m.DOWN),
            m.Write(calc),
        )
        cold = m.MathTex(r"\text{at } 0^\circ\text{C}: \; d = 4.14\,\text{m}", font_size=32, color=RED).move_to([5.2, -0.95, 0])
        self.pin(cold)
        self.line(
            "Ignore the temperature, use the speed at zero degrees, and you'd get 4.14 metres. "
            "[Nineteen centimetres wrong,] just because of the weather.",
            m.FadeIn(cold, shift=0.2 * m.UP),
        )
        self.play(*[m.FadeOut(x) for x in [ax, axl, vline, f_v, pt, guide, vv, calc, tval, cold, f_d]], run_time=0.8)

        # ── five pings and the median ───────────────────────────────────────
        pings = [433.2, 432.9, 380.4, 433.1, 433.4]
        cards = m.VGroup()
        for v in pings:
            r = m.RoundedRectangle(width=0.98, height=0.6, corner_radius=0.08, stroke_color=YELLOW if v > 400 else RED, stroke_width=2, fill_color=BG, fill_opacity=1)
            cards.add(m.VGroup(r, mono(f"{v:.1f}", 20, YELLOW if v > 400 else RED).move_to(r)))
        cards.arrange(m.RIGHT, buff=0.1).move_to([3.55, 2.2, 0])
        unit = label("raw distance, cm  ·  one ping every 60 ms", 18, DIM).next_to(cards, m.UP, buff=0.2)
        self.pin(cards, unit)
        leaf = m.Dot([CX + 0.3, 0, z_of(4.732) + 0.9], radius=0.08, color=GREEN)

        def ping_anims():
            out = []
            for i, c in enumerate(cards):
                out.append(m.Succession(m.Wait(0.45 * i), m.FadeIn(c, shift=0.15 * m.DOWN, run_time=0.3)))
            return m.AnimationGroup(*out)

        order = np.argsort(pings)
        slots = [cards[i].get_center().copy() for i in range(5)]
        sort_anim = m.AnimationGroup(*[cards[int(j)].animate(path_arc=0.8).move_to(slots[k]) for k, j in enumerate(order)], run_time=1.4)
        self.line(
            "Sometimes an echo bounces off [a leaf, or a wave.] So the firmware [pings five times,] sixty milliseconds apart, "
            "[sorts the results,] and keeps [the middle one.]",
            m.Succession(m.FadeIn(leaf), leaf.animate(run_time=1.0).shift(0.6 * m.DOWN), m.FadeOut(leaf, run_time=0.3)),
            m.AnimationGroup(m.FadeIn(unit), ping_anims()),
            sort_anim,
            m.Indicate(cards[int(order[2])], color=YELLOW, scale_factor=1.2),
        )
        med = cards[int(order[2])]
        med_box = m.SurroundingRectangle(med, color=YELLOW, buff=0.08, corner_radius=0.08, stroke_width=4)
        f_med = m.MathTex(r"\text{median} = 433.1", font_size=36, color=YELLOW).move_to([2.6, 0.9, 0])
        f_mean = m.MathTex(r"\text{mean} = 422.6", font_size=36, color=RED).move_to([5.3, 0.9, 0])
        self.pin(med_box, f_med, f_mean)
        self.line(
            "This is the median. One wild reading [can't move it,] while an average would be dragged [ten centimetres] away.",
            m.AnimationGroup(m.Create(med_box), m.Write(f_med)),
            m.Write(f_mean),
        )

        # ── calibration ─────────────────────────────────────────────────────
        ax2 = m.Axes(x_range=[0, 600, 200], y_range=[0, 650, 200], x_length=3.2, y_length=1.9,
                     axis_config={"color": DIM, "stroke_width": 2, "include_tip": False},
                     x_axis_config={"include_numbers": True, "font_size": 16}, y_axis_config={"include_numbers": True, "font_size": 16}).move_to([2.45, -0.85, 0])
        cal = ax2.plot(lambda x: 1.1039 * x - 4.9, x_range=[5, 590], color=TEAL, stroke_width=3)
        cal_lbl = m.VGroup(label("raw", 15, DIM).next_to(ax2.x_axis, m.DOWN, buff=0.32), label("true", 15, DIM).next_to(ax2.y_axis, m.LEFT, buff=0.42))
        f_cal = m.MathTex(r"d = 1.1039\,d_{\text{raw}} - 4.9", font_size=24, tex_to_color_map={"d": YELLOW}).move_to([5.5, -0.35, 0]).align_to([4.15, 0, 0], m.LEFT)
        f_cal2 = m.MathTex(r"= 1.1039 \times 433.1 - 4.9", font_size=23).next_to(f_cal, m.DOWN, buff=0.22).align_to(f_cal, m.LEFT)
        f_cal3 = m.MathTex(r"= 473.2\,\text{cm}", font_size=30, color=YELLOW).next_to(f_cal2, m.DOWN, buff=0.22).align_to(f_cal, m.LEFT)
        self.pin(ax2, cal, cal_lbl, f_cal, f_cal2, f_cal3)
        self.line(
            "Finally, a calibration line, measured against a real tape, corrects the sensor: "
            "[distance equals 1.1039 times the raw value, minus 4.9 centimetres.] So 433.1 becomes [473.2 centimetres.]",
            m.AnimationGroup(m.Create(ax2), m.FadeIn(cal_lbl), m.Create(cal), m.Write(f_cal)),
            m.AnimationGroup(m.Write(f_cal2), m.Write(f_cal3)),
        )
        self.play(*[m.FadeOut(x) for x in [cards, unit, med_box, f_med, f_mean, ax2, cal, cal_lbl, f_cal, f_cal2]],
                  f_cal3.animate.move_to([3.7, 2.6, 0]).scale(1.2), run_time=0.9)

        # ── thresholds: the river rises ─────────────────────────────────────
        def zone_color(dv):
            return GREEN if dv >= 4.5 else (ORANGE if dv >= 3.0 else RED)

        readout = m.always_redraw(lambda: m.VGroup(
            m.MathTex("d =", font_size=48, color=zone_color(d_m.get_value())),
            m.DecimalNumber(d_m.get_value() * 100, num_decimal_places=1, unit=r"\text{cm}", unit_buff_per_font_unit=0.004, font_size=48, color=zone_color(d_m.get_value())),
        ).arrange(m.RIGHT, buff=0.15).move_to([3.7, 2.6, 0]))
        state = m.always_redraw(lambda: label(
            "NORMAL" if d_m.get_value() >= 4.5 else ("WARNING  ·  d < 4.5 m" if d_m.get_value() >= 3.0 else "DANGER  ·  d < 3.0 m"),
            30, zone_color(d_m.get_value()), weight=m.BOLD).move_to([3.7, 1.7, 0]))
        scale = m.NumberLine(x_range=[2.5, 5.5, 0.5], length=5.0, color=DIM, include_numbers=True, font_size=20).move_to([3.7, 0.2, 0])
        zones = m.VGroup(
            m.Line(scale.n2p(2.5), scale.n2p(3.0), color=RED, stroke_width=10),
            m.Line(scale.n2p(3.0), scale.n2p(4.5), color=ORANGE, stroke_width=10),
            m.Line(scale.n2p(4.5), scale.n2p(5.5), color=GREEN, stroke_width=10)).shift(0.18 * m.UP)
        sl = label("distance to water (m)", 18, DIM).next_to(scale, m.DOWN, buff=0.35)
        mk = m.always_redraw(lambda: m.Triangle(fill_color=INK, fill_opacity=1, stroke_width=0).scale(0.13).rotate(np.pi)
                             .next_to(scale.n2p(float(np.clip(d_m.get_value(), 2.5, 5.5))), m.UP, buff=0.32))
        self.pin(readout, state, scale, zones, sl, mk)
        self.remove(f_cal3)
        self.add(readout, state)
        self.play(m.FadeIn(scale), m.FadeIn(zones), m.FadeIn(sl), m.FadeIn(mk), run_time=0.8)
        self.line(
            "Remember, this is the distance [down to the water.] When the river rises, this number falls. "
            "Below [4.5 metres] is a warning. Below [3 metres,] danger.",
            m.Indicate(darr, color=YELLOW),
            d_m.animate(run_time=3.0, rate_func=m.smooth).set_value(4.1),
            d_m.animate(run_time=3.0, rate_func=m.smooth).set_value(2.7),
        )
        self.play(d_m.animate.set_value(4.732), run_time=2.0)
        self.wait(0.4)
        self.clear_all(1.0)
        self.wait(0.3)
