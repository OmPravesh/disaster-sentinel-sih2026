"""Part 1 · Scene 6 — I²C: two shared wires, pull-ups, addresses, a real frame to the BME280."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from common import *

REGS = [("F7", "press_msb"), ("F8", "press_lsb"), ("F9", "press_xlsb"), ("FA", "temp_msb"),
        ("FB", "temp_lsb"), ("FC", "temp_xlsb"), ("FD", "hum_msb"), ("FE", "hum_lsb")]


class I2C(Narrated, m.Scene):
    def construct(self):
        self.setup_look()

        # ── the BME280 is a tiny computer ───────────────────────────────────
        chip = chip2d("BME280", 3.9, 2.0, color=C_I2C, sub="weather sensor", pins=5).move_to(3.3 * m.LEFT + 0.4 * m.UP)
        icons = m.VGroup(*[m.VGroup(m.Circle(0.32, color=c, stroke_width=2.5), m.MathTex(t, font_size=30, color=c)) for t, c in [("P", TEAL), ("H", BLUE), ("T", RED)]])
        for ic in icons:
            ic[1].move_to(ic[0])
        icons.arrange(m.RIGHT, buff=0.35).next_to(chip, m.DOWN, buff=0.45)
        table = m.VGroup()
        for addr, name in REGS:
            row = m.VGroup(mono("0x" + addr, 20, YELLOW), label(name, 18, DIM)).arrange(m.RIGHT, buff=0.35)
            table.add(row)
        table.arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.12)
        frame = m.SurroundingRectangle(table, color=C_I2C, buff=0.22, corner_radius=0.08, stroke_width=2)
        reg_title = label("registers (its own memory)", 20, C_I2C).next_to(frame, m.UP, buff=0.15)
        regs = m.VGroup(frame, table, reg_title).move_to(3.0 * m.RIGHT + 0.3 * m.UP)
        link = m.Arrow(chip.get_right(), frame.get_left(), buff=0.2, color=C_I2C, stroke_width=3)

        self.line(
            "The B M E two eighty is different. It's not a simple sensor. It's [a tiny computer,] that measures "
            "[pressure, humidity and temperature,] and keeps the results in its own memory, [in numbered slots called registers.]",
            m.FadeIn(chip, scale=0.9),
            m.LaggedStart(*[m.GrowFromCenter(i) for i in icons], lag_ratio=0.25),
            m.AnimationGroup(m.GrowArrow(link), m.FadeIn(reg_title), m.Create(frame), m.LaggedStart(*[m.FadeIn(r, shift=0.1 * m.RIGHT) for r in table], lag_ratio=0.1)),
        )
        self.clear_all(0.8)

        # ── the bus ─────────────────────────────────────────────────────────
        Y_SDA, Y_SCL = 1.05, 0.25
        XL, XR = -4.1, 6.0
        esp = chip2d("ESP32", 1.9, 2.2, color=YELLOW, sub="controller").move_to([-5.4, 0.65, 0])
        sda = m.Line([XL, Y_SDA, 0], [XR, Y_SDA, 0], color=C_I2C, stroke_width=5)
        scl = m.Line([XL, Y_SCL, 0], [XR, Y_SCL, 0], color=TEAL, stroke_width=5)
        l_sda = label("SDA · data · GPIO 21", 20, C_I2C).next_to(sda, m.UP, buff=0.08).align_to(sda, m.RIGHT)
        l_scl = label("SCL · clock · GPIO 22", 20, TEAL).next_to(scl, m.DOWN, buff=0.08).align_to(scl, m.RIGHT)

        def device(name, addr, x):
            box = chip2d(name, 2.4, 1.05, color=INK, sub=addr).move_to([x, -1.55, 0])
            t1 = m.Line([x - 0.35, Y_SDA, 0], [x - 0.35, box.get_top()[1], 0], color=C_I2C, stroke_width=3)
            t2 = m.Line([x + 0.35, Y_SCL, 0], [x + 0.35, box.get_top()[1], 0], color=TEAL, stroke_width=3)
            dots = m.VGroup(m.Dot([x - 0.35, Y_SDA, 0], radius=0.06, color=C_I2C), m.Dot([x + 0.35, Y_SCL, 0], radius=0.06, color=TEAL))
            return m.VGroup(t1, t2, dots, box)

        BME_X = -0.6
        bme = device("BME280", "address 0x76", BME_X)
        oled = device("OLED screen", "address 0x3C", 2.5)
        self.play(m.FadeIn(esp), run_time=0.6)
        self.line(
            "To read it, the chip uses I squared C. [Just two wires,] shared by everyone on the bus. "
            "[S D A carries the data.] [S C L carries the clock:] a steady tick that says when to read each bit.",
            m.AnimationGroup(m.Create(sda), m.Create(scl), m.FadeIn(bme, shift=0.2 * m.UP), m.FadeIn(oled, shift=0.2 * m.UP)),
            m.AnimationGroup(m.FadeIn(l_sda), m.ShowPassingFlash(sda.copy().set_stroke(YELLOW, 9), time_width=0.4, run_time=1.2)),
            m.AnimationGroup(m.FadeIn(l_scl), m.ShowPassingFlash(scl.copy().set_stroke(YELLOW, 9), time_width=0.4, run_time=1.2)),
        )

        # pull-ups and open drain
        rail = m.Line([-4.0, 3.0, 0], [-1.9, 3.0, 0], color=RED, stroke_width=3)
        rail_l = label("3.3 V", 22, RED).next_to(rail, m.LEFT, buff=0.12)
        pu1 = m.VGroup(m.Line([-3.6, 3.0, 0], [-3.6, 2.7, 0], color=INK, stroke_width=3), zigzag([-3.6, 2.7, 0], [-3.6, 1.6, 0], n=4, amp=0.1),
                       m.Line([-3.6, 1.6, 0], [-3.6, Y_SDA, 0], color=INK, stroke_width=3), m.Dot([-3.6, Y_SDA, 0], radius=0.06))
        pu2 = m.VGroup(m.Line([-2.6, 3.0, 0], [-2.6, 2.7, 0], color=INK, stroke_width=3), zigzag([-2.6, 2.7, 0], [-2.6, 1.6, 0], n=4, amp=0.1),
                       m.Line([-2.6, 1.6, 0], [-2.6, Y_SCL, 0], color=INK, stroke_width=3), m.Dot([-2.6, Y_SCL, 0], radius=0.06))
        lvl = m.always_redraw(lambda: label("SDA = 3.3 V  (1)" if sda.get_stroke_opacity() > 0.6 else "SDA = 0 V  (0)", 24, C_I2C if sda.get_stroke_opacity() > 0.6 else DIM).move_to([1.2, 2.2, 0]))
        # switch inside the BME280 that can short SDA to ground
        bx = BME_X - 0.35
        piv = np.array([bx - 1.0, -0.55, 0])
        sw_wire = m.Line([bx, -0.55, 0], piv, color=C_I2C, stroke_width=2.5)
        lever = m.Line(piv, piv + np.array([-0.42, 0.28, 0]), color=YELLOW, stroke_width=4)
        stub_top = piv + np.array([-0.5, 0, 0])
        stub = m.Line(stub_top, stub_top + 0.3 * m.DOWN, color=INK, stroke_width=2.5)
        g = ground_symbol(stub_top + 0.3 * m.DOWN)
        switch = m.VGroup(sw_wire, lever, stub, g).shift(0.0 * m.UP)
        self.add(lvl)
        self.line(
            "Both wires are [pulled up] to 3.3 volts by resistors. A device can [pull a wire down to zero,] but no one ever pushes it up. "
            "So two devices can never fight. The worst that can happen is, both pull low.",
            m.AnimationGroup(m.Create(rail), m.FadeIn(rail_l), m.Create(pu1), m.Create(pu2)),
            m.Succession(m.FadeIn(switch, run_time=0.5),
                         m.AnimationGroup(m.Rotate(lever, 0.58, about_point=lever.get_start(), run_time=0.5), sda.animate(run_time=0.5).set_stroke(opacity=0.35)),
                         m.Wait(1.2),
                         m.AnimationGroup(m.Rotate(lever, -0.58, about_point=lever.get_start(), run_time=0.5), sda.animate(run_time=0.5).set_stroke(opacity=1))),
        )
        self.remove(lvl)
        addr_hl = m.VGroup(m.Underline(bme[3][2], color=YELLOW, buff=0.04), m.Underline(oled[3][2], color=YELLOW, buff=0.04))
        mpu = label("(the landslide node adds a tilt sensor, MPU6050, at 0x68)", 18, DIM).move_to([2.0, -2.55, 0])
        self.line(
            "Every device has [an address.] The B M E two eighty is [hex seventy six.] The screen is [hex three C.]",
            m.FadeOut(switch),
            m.Create(addr_hl[0]),
            m.AnimationGroup(m.Create(addr_hl[1]), m.FadeIn(mpu)),
        )
        self.clear_all(0.8)

        # ── one real frame ──────────────────────────────────────────────────
        P = 0.54
        Y_D, Y_C, H = 1.35, -0.25, 0.65
        x = -5.2
        sda_e, scl_e = [(x - 0.4, 1)], [(x - 0.4, 1)]
        slots = []  # (x_start, kind, bit)
        # START
        sda_e.append((x, 0))
        scl_e.append((x + 0.25, 0))
        x_start_evt = x
        x += 0.4
        bits = [("addr", b) for b in "1110110"] + [("rw", "0"), ("ack", "0")] + [("data", b) for b in "11110111"] + [("ack", "0")]
        samples = []
        for kind, b in bits:
            sda_e.append((x + 0.06, int(b)))
            scl_e.append((x + P * 0.35, 1))
            scl_e.append((x + P * 0.85, 0))
            samples.append((x + P * 0.35, int(b), kind))
            slots.append((x, kind, b))
            x += P
        # STOP
        sda_e.append((x + 0.06, 0))
        scl_e.append((x + 0.22, 1))
        sda_e.append((x + 0.45, 1))
        x_stop_evt = x + 0.45
        x_end = x + 0.75

        def clean(edges):
            out = [edges[0]]
            for e in edges[1:]:
                if e[1] != out[-1][1]:
                    out.append(e)
            return out

        sda_w = wave_from_edges(clean(sda_e), x_end, Y_D, H, INK, sw=4)
        scl_w = wave_from_edges(clean(scl_e), x_end, Y_C, H, TEAL, sw=4)
        n_sda = label("SDA", 22, C_I2C).next_to([-5.65, Y_D + H / 2, 0], m.LEFT, buff=0.05)
        n_scl = label("SCL", 22, TEAL).next_to([-5.65, Y_C + H / 2, 0], m.LEFT, buff=0.05)
        kind_col = {"addr": YELLOW, "rw": PINK, "ack": GREEN, "data": C_I2C}
        bands, digits = m.VGroup(), m.VGroup()
        for xs, kind, b in slots:
            bands.add(m.Rectangle(width=P - 0.04, height=2.6, stroke_width=0, fill_color=kind_col[kind], fill_opacity=0.08).move_to([xs + P / 2, 0.75, 0]))
            digits.add(mono(b, 24, kind_col[kind]).move_to([xs + P / 2, Y_D + H + 0.35, 0]))
        sample_dots = m.VGroup(*[m.Dot([sx, Y_D + H * lv, 0], radius=0.055, color=YELLOW) for sx, lv, _ in samples])
        sample_lines = m.VGroup(*[m.DashedLine([sx, Y_C + H, 0], [sx, Y_D + H * lv, 0], color=FAINT, stroke_width=1.5, dash_length=0.06) for sx, lv, _ in samples])

        def brace_over(i0, i1, text, col):
            a, b = slots[i0][0] + 0.02, slots[i1][0] + P - 0.02
            br = m.BraceBetweenPoints([a, Y_C - 0.15, 0], [b, Y_C - 0.15, 0], direction=m.DOWN, color=col)
            return m.VGroup(br, label(text, 18, col).next_to(br, m.DOWN, buff=0.06))

        g_addr = brace_over(0, 6, "address 0x76", YELLOW)
        g_rw = brace_over(7, 7, "W", PINK)
        g_ack1 = brace_over(8, 8, "ACK", GREEN)
        g_data = brace_over(9, 16, "register 0xF7", C_I2C)
        g_ack2 = brace_over(17, 17, "ACK", GREEN)
        st_l = label("START", 18, RED).move_to([x_start_evt, Y_C - 0.6, 0])
        sp_l = label("STOP", 18, RED).move_to([x_stop_evt + 0.3, Y_C - 0.6, 0])
        st_mark = m.DashedLine([x_start_evt, Y_C - 0.3, 0], [x_start_evt, Y_D + H + 0.1, 0], color=RED, stroke_width=2)
        sp_mark = m.DashedLine([x_stop_evt, Y_C - 0.3, 0], [x_stop_evt, Y_D + H + 0.1, 0], color=RED, stroke_width=2)

        reveal = m.ValueTracker(-5.65)
        curtain = m.always_redraw(lambda: m.Rectangle(width=max(0.01, 7.2 - reveal.get_value()), height=4.6, stroke_width=0, fill_color=BG, fill_opacity=1)
                                  .move_to([(reveal.get_value() + 7.2) / 2, 0.9, 0]))
        self.add(bands, sda_w, scl_w, sample_lines, sample_dots, digits, curtain)
        self.play(m.FadeIn(n_sda), m.FadeIn(n_scl), run_time=0.6)

        def upto(xv, rt=1.4):
            return reveal.animate(run_time=rt, rate_func=m.linear).set_value(xv)

        self.line(
            "A conversation begins with [a start signal:] the data line falls, while the clock is still high. Everyone on the bus wakes up and listens.",
            m.AnimationGroup(upto(slots[0][0], 1.2), m.Create(st_mark), m.FadeIn(st_l)),
        )
        self.line(
            "Then the chip sends [seven address bits,] one per clock tick. Hex seventy six is one, one, one, zero, one, one, zero. "
            "Each bit is [read when the clock rises.]",
            m.AnimationGroup(upto(slots[7][0], 4.2), m.FadeIn(g_addr)),
            m.LaggedStart(*[m.Flash(d, color=YELLOW, line_length=0.12, flash_radius=0.15) for d in sample_dots[:7]], lag_ratio=0.15),
        )
        self.line(
            "An [eighth bit] gives the direction. Zero means write. One means read.",
            m.AnimationGroup(upto(slots[8][0], 0.6), m.FadeIn(g_rw)),
        )
        ack_note = label("pulled low by the BME280", 18, GREEN).move_to([slots[8][0] + P / 2, Y_D + H + 0.85, 0])
        self.line(
            "Only the device with that address answers. It [pulls the data line low,] for one tick. That's an acknowledgement: an ACK.",
            m.AnimationGroup(upto(slots[9][0], 0.6), m.FadeIn(g_ack1), m.FadeIn(ack_note)),
        )
        self.line(
            "Next comes [a whole byte:] the register to start from, hex F 7, where the pressure reading lives. "
            "[Another ACK.] And then [a stop signal:] data rises, while the clock is high.",
            m.AnimationGroup(upto(slots[17][0], 3.6), m.FadeIn(g_data), m.FadeOut(ack_note)),
            m.AnimationGroup(upto(slots[17][0] + P, 0.6), m.FadeIn(g_ack2)),
            m.AnimationGroup(upto(7.2, 0.8), m.Create(sp_mark), m.FadeIn(sp_l)),
        )
        self.clear_all(0.8)

        # ── reading the 8 bytes ─────────────────────────────────────────────
        esp2 = chip2d("ESP32", 2.0, 1.4, color=YELLOW).move_to([-4.8, 0.4, 0])
        bme2 = chip2d("BME280", 2.0, 1.4, color=C_I2C).move_to([4.8, 0.4, 0])
        wires = m.VGroup(m.Line(esp2.get_right() + 0.2 * m.UP, bme2.get_left() + 0.2 * m.UP, color=C_I2C, stroke_width=3),
                         m.Line(esp2.get_right() + 0.2 * m.DOWN, bme2.get_left() + 0.2 * m.DOWN, color=TEAL, stroke_width=3))
        self.play(m.FadeIn(esp2), m.FadeIn(bme2), m.Create(wires), run_time=0.8)
        packets = m.VGroup()
        rng = np.random.default_rng(5)
        for i, (addr, name) in enumerate(REGS):
            byte = "".join(rng.choice(["0", "1"], 8))
            packets.add(m.VGroup(mono(byte, 18, C_I2C), mono("0x" + addr, 18, DIM)).arrange(m.DOWN, buff=0.05))
        for p_ in packets:
            p_.move_to(bme2.get_left() + 0.55 * m.UP + 0.6 * m.LEFT)
        dest = m.VGroup(*[p_.copy() for p_ in packets]).arrange(m.RIGHT, buff=0.22).move_to([0, -1.6, 0])
        brace = m.Brace(dest, m.DOWN, color=DIM)
        bl = label("pressure (3 bytes) · temperature (3) · humidity (2)", 20, DIM).next_to(brace, m.DOWN, buff=0.1)
        self.line(
            "Then it reads [the eight bytes] stored there, pressure, temperature and humidity, each byte followed by its own acknowledgement.",
            m.LaggedStart(*[m.Succession(m.FadeIn(p_, run_time=0.15), p_.animate(run_time=0.7, path_arc=0.6).move_to(d)) for p_, d in zip(packets, dest)], lag_ratio=0.3),
        )
        self.play(m.GrowFromCenter(brace), m.FadeIn(bl), run_time=0.7)
        speed = m.MathTex(r"100\,\text{kHz} \;\Rightarrow\; \frac{1}{100\,000}\,\text{s} = 10\,\mu\text{s per bit}", font_size=36).move_to([0, 2.5, 0])
        self.line(
            "At one hundred kilohertz, [each bit takes ten microseconds.] The whole exchange is over [in about a millisecond.]",
            m.Write(speed),
            m.Indicate(dest, color=YELLOW, scale_factor=1.05),
        )
        self.clear_all(0.8)

        # ── the boot-time scanner ───────────────────────────────────────────
        grid = m.VGroup()
        for a in range(1, 128):
            c = m.Square(0.5, stroke_width=1.2, stroke_color=FAINT, fill_color=BG, fill_opacity=1)
            grid.add(m.VGroup(c, mono(f"{a:02X}", 16, DIM).move_to(c)))
        grid.arrange_in_grid(rows=8, cols=16, buff=0.06).move_to(0.35 * m.UP + 1.35 * m.LEFT)
        title = label("Wire.beginTransmission(a) for a = 0x01 … 0x7F", 22, DIM).next_to(grid, m.UP, buff=0.3)
        self.play(m.FadeIn(grid), m.FadeIn(title), run_time=0.8)
        hits = {0x3C: "OLED", 0x76: "BME280"}
        sweep = []
        for i, cell in enumerate(grid):
            a = i + 1
            if a in hits:
                sweep.append(m.AnimationGroup(cell[0].animate.set_fill(YELLOW, 0.85).set_stroke(YELLOW), cell[1].animate.set_color(BG), run_time=0.25))
            else:
                sweep.append(m.Indicate(cell, color=C_I2C, scale_factor=1.0, run_time=0.25))
        tags = m.VGroup(*[label(f"0x{a:02X} → {n}", 22, YELLOW).move_to([5.0, y, 0]) for (a, n), y in zip(hits.items(), [1.2, -0.4])])
        found_t = label("found:", 22, DIM).move_to([5.0, 2.0, 0])
        self.line(
            "When the node boots, the firmware even [calls every address, from 1 to 127,] and lists who answers. That's how it [finds the screen.]",
            m.LaggedStart(*sweep, lag_ratio=0.03, run_time=4.0),
            m.AnimationGroup(m.FadeIn(found_t), m.LaggedStart(*[m.FadeIn(t, shift=0.15 * m.LEFT) for t in tags], lag_ratio=0.4)),
        )
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
