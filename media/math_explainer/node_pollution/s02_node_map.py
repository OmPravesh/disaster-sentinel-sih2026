"""Node POL4 · Scene 2 — open the pollution node: ESP32, MQ-135, GP2Y1010 dust sensor, TFT screen and LoRa sharing one SPI bus."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from nodes_common import *


class NodeMap(Narrated, m.ThreeDScene):
    def construct(self):
        self.setup_look()
        node_scene_setup(self)
        board = esp32_board()
        mq = mq_module((-2.9, -1.6, 0))
        du = dust_module((2.8, -1.7, 0))
        tf = tft_module((-2.6, 1.8, 0))
        lr = lora((2.6, 1.7, 0))
        px = lambda i: -1.25 + i * 0.175
        w_mq = [wire((-2.5, -1.35, 0.03), (px(4), -0.47, 0.17), C_ANALOG)]
        w_du = [wire((2.45, -1.55, 0.2), (px(7), -0.47, 0.17), C_DIGITAL), wire((2.5, -1.45, 0.2), (px(5), -0.47, 0.17), C_ANALOG)]
        w_tf = [wire((-2.65 + 0.08 * k, 1.3, 0.03), (px(3 + k), 0.47, 0.17), C_SPI) for k in range(3)]
        w_spi = [wire((2.35 + 0.08 * k, 1.4, 0.03), (px(8 + k), 0.47, 0.17), C_SPI) for k in range(4)]
        t_esp = billboard(self, label("ESP32", 28, YELLOW), (0, 0, 0.55))
        t_mq = tag2(self, "MQ-135 gas · analog", "AO → GPIO 34 · 5 V heater", C_ANALOG, (-2.95, -2.7, 0.0))
        t_du = m.VGroup(label("GP2Y1010 dust", 22, C_ANALOG), label("infrared LED + light sensor", 18, C_ANALOG), label("LED ← GPIO 4 · Vo → GPIO 35", 17, DIM)).arrange(m.DOWN, buff=0.05).move_to([4.7, -1.55, 0])
        self.pin(t_du)
        t_tf = tag2(self, "1.8-inch TFT screen · SPI", "CS 15 · DC 21 · RST 22", C_SPI, (-2.6, 2.3, 1.0))
        t_lr = tag2(self, "LoRa SX1278 · SPI", "SCK 18 · MISO 19 · MOSI 23 · CS 5", C_SPI, (2.9, 2.2, 1.05))
        self.begin_ambient_camera_rotation(rate=0.006)
        self.line(
            "Inside the pollution node: [the same E S P thirty two] again, and this time, only two sensors.",
            m.LaggedStart(m.FadeIn(board, shift=0.3 * m.OUT), m.FadeIn(t_esp), lag_ratio=0.4, run_time=1.6),
        )

        def part(mod, t, wires):
            return m.LaggedStart(m.FadeIn(mod, shift=0.3 * m.OUT), m.FadeIn(t), m.LaggedStart(*[m.Create(w) for w in wires], lag_ratio=0.15), lag_ratio=0.3, run_time=2.0)

        self.line(
            "[A gas sensor,] the M Q one thirty-five, a close cousin of the smoke sensor in the fire node. It gives [an analog voltage] on pin thirty four.",
            part(mq, t_mq, w_mq),
            m.Indicate(t_mq, color=C_ANALOG, scale_factor=1.05),
        )
        self.line(
            "[A dust sensor,] a small dark box with a hole through it. The chip [switches its infrared LED on] with one pin, "
            "and [reads the answer] as a voltage on another.",
            part(du, t_du, w_du),
            m.ShowPassingFlash(w_du[0].copy().set_stroke(width=8, color=YELLOW), time_width=0.5, run_time=1.2),
            m.ShowPassingFlash(w_du[1].copy().set_stroke(width=8, color=YELLOW), time_width=0.5, run_time=1.2),
        )
        self.line(
            "[A colour screen,] and [the LoRa radio.] And here's something new: [both of them talk over the same S P I wires.]",
            part(tf, t_tf, w_tf),
            part(lr, t_lr, w_spi),
            m.LaggedStart(*[m.ShowPassingFlash(w.copy().set_stroke(width=8, color=YELLOW), time_width=0.4, run_time=1.4) for w in w_tf + w_spi], lag_ratio=0.08),
        )
        rows = legend([("analog voltage", C_ANALOG), ("digital on / off", C_DIGITAL), ("SPI bus (shared)", C_SPI)])
        self.pin(rows)
        self.play(m.LaggedStart(*[m.FadeIn(r, shift=0.2 * m.RIGHT) for r in rows], lag_ratio=0.2, run_time=1.2))
        self.wait(0.6)
        self.stop_ambient_camera_rotation()
        self.clear_all(1.0)

        # one bus, two chips: chip select
        esp = chip2d("ESP32", w=2.0, h=3.8, color=YELLOW).move_to([-4.4, 0.4, 0])
        lo = chip2d("LoRa", w=2.0, h=1.3, color=C_SPI).move_to([2.9, 1.6, 0])
        tv = chip2d("screen", w=2.0, h=1.3, color=C_SPI).move_to([2.9, -0.9, 0])
        self.pin(esp, lo, tv)
        xl, xr = esp.get_right()[0], lo.get_left()[0]
        bus = m.VGroup()
        names = m.VGroup()
        for i, (nm, y) in enumerate([("SCK 18", 1.0), ("MOSI 23", 0.4)]):
            j = 0.2 + 0.35 * i
            ylo, ytv = 1.75 - 0.35 * i, -0.65 - 0.35 * i
            kw = dict(color=C_SPI, stroke_width=4)
            bus.add(m.VGroup(m.Line([xl, y, 0], [j, y, 0], **kw), m.Line([j, ytv, 0], [j, ylo, 0], **kw),
                             m.Line([j, ylo, 0], [xr, ylo, 0], **kw), m.Line([j, ytv, 0], [xr, ytv, 0], **kw)))
            names.add(label(nm, 18, C_SPI).next_to([xl, y, 0], m.UR, buff=0.08).shift(0.3 * m.RIGHT))
        cs1 = m.VGroup(m.Line([xl, 2.1, 0], [xr, 2.1, 0], color=ORANGE, stroke_width=4), label("CS 5", 18, ORANGE).next_to([xl, 2.1, 0], m.UR, buff=0.08).shift(0.3 * m.RIGHT))
        cs2 = m.VGroup(m.Line([xl, -1.3, 0], [xr, -1.3, 0], color=ORANGE, stroke_width=4), label("CS 15", 18, ORANGE).next_to([xl, -1.3, 0], m.UR, buff=0.08).shift(0.3 * m.RIGHT))
        self.pin(bus, names, cs1, cs2)
        self.line(
            "[How can two chips share one set of wires] without talking over each other? The clock and data lines are shared, "
            "but each chip gets [its own chip-select wire.]",
            m.AnimationGroup(m.FadeIn(esp), m.FadeIn(lo), m.FadeIn(tv), m.LaggedStart(*[m.Create(b) for b in bus], lag_ratio=0.2), m.FadeIn(names)),
            m.AnimationGroup(m.Create(cs1[0]), m.FadeIn(cs1[1]), m.Create(cs2[0]), m.FadeIn(cs2[1])),
        )
        lo_on = m.VGroup(mono("LOW = listen", 20, GREEN).next_to(lo, m.RIGHT, buff=0.15))
        tv_off = m.VGroup(mono("HIGH = ignore", 20, DIM).next_to(tv, m.RIGHT, buff=0.15))
        self.pin(lo_on, tv_off)
        self.line(
            "Only the chip whose chip-select is pulled [low] listens. So before sending a packet, the firmware [lifts the screen's line high,] "
            "[pulls the radio's low,] and the screen simply ignores everything on the bus.",
            m.Indicate(cs1[1], color=GREEN, scale_factor=1.3),
            m.FadeIn(tv_off, shift=0.1 * m.LEFT),
            m.AnimationGroup(m.FadeIn(lo_on, shift=0.1 * m.LEFT), m.ShowPassingFlash(m.VGroup(*[b for b in bus]).copy().set_stroke(width=8, color=YELLOW), time_width=0.5, run_time=1.4)),
        )
        ver = m.VGroup(mono("read register 0x42 → 0x12", 22, C_SPI), label("the SX1278's version number: is the radio really there?", 20, DIM)).arrange(m.DOWN, buff=0.12).move_to([0, -2.0, 0])
        self.pin(ver)
        self.line(
            "If the radio doesn't start, the firmware checks it by hand: register hex four two should read [hex one two,] the SX1278's version number.",
            m.FadeIn(ver, shift=0.15 * m.UP),
        )
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
