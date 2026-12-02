"""Node FIR3 · Scene 2 — open the fire node: ESP32, flame sensor, smoke sensor, BME280, LoRa."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from nodes_common import *


class NodeMap(Narrated, m.ThreeDScene):
    def construct(self):
        self.setup_look()
        node_scene_setup(self)
        board = esp32_board()
        fl = flame_module((-2.9, -1.5, 0))
        mq = mq_module((2.8, -1.7, 0))
        bm = bme((-2.6, 1.7, 0))
        lr = lora((2.6, 1.7, 0))
        px = lambda i: -1.25 + i * 0.175
        w_fl = [wire((-2.45, -1.3, 0.03), (px(4), -0.47, 0.17), C_ANALOG), wire((-2.5, -1.4, 0.03), (px(6), -0.47, 0.17), C_DIGITAL)]
        w_mq = [wire((2.4, -1.5, 0.03), (px(5), -0.47, 0.17), C_ANALOG), wire((2.5, -1.45, 0.03), (px(7), -0.47, 0.17), C_DIGITAL),
                wire((2.6, -1.4, 0.03), (px(13), -0.47, 0.17), RED)]
        w_i2c = [wire((-2.65, 1.6, 0.03), (px(3), 0.47, 0.17), C_I2C), wire((-2.55, 1.6, 0.03), (px(4), 0.47, 0.17), C_I2C)]
        w_spi = [wire((2.35 + 0.08 * k, 1.4, 0.03), (px(8 + k), 0.47, 0.17), C_SPI) for k in range(4)]
        t_esp = billboard(self, label("ESP32", 28, YELLOW), (0, 0, 0.55))
        t_fl = tag2(self, "KY-026 flame · analog + digital", "AO → GPIO 34 · DO → GPIO 27", C_ANALOG, (-2.95, -2.6, 0.0))
        t_mq = m.VGroup(label("MQ-2 smoke", 22, C_ANALOG), label("analog + digital", 18, C_ANALOG), label("AO → 35 · DO → 26 · 5 V", 17, DIM)).arrange(m.DOWN, buff=0.05).move_to([4.7, -1.55, 0])
        self.pin(t_mq)
        t_bme = tag2(self, "BME280 · I²C", "SDA 21 · SCL 22", C_I2C, (-2.6, 1.9, 0.85))
        t_lr = tag2(self, "LoRa SX1278 · SPI", "SCK 18 · MISO 19 · MOSI 23 · CS 5", C_SPI, (2.9, 2.2, 1.05))
        self.begin_ambient_camera_rotation(rate=0.006)
        self.line(
            "Here's the inside of the fire node. At its heart is [the same E S P thirty two] as the flood node.",
            m.LaggedStart(m.FadeIn(board, shift=0.3 * m.OUT), m.FadeIn(t_esp), lag_ratio=0.4, run_time=1.6),
        )

        def part(mod, t, wires):
            return m.LaggedStart(m.FadeIn(mod, shift=0.3 * m.OUT), m.FadeIn(t), m.LaggedStart(*[m.Create(w) for w in wires], lag_ratio=0.15), lag_ratio=0.3, run_time=2.0)

        self.line(
            "[A flame sensor,] that watches for infrared light. It talks in two languages at once: a smooth analog voltage, and a simple digital yes or no.",
            part(fl, t_fl, w_fl),
        )
        self.line(
            "[A smoke sensor,] the M Q two, with a tiny heater inside. It also gives an analog voltage, and a digital alarm line.",
            part(mq, t_mq, w_mq),
        )
        self.line(
            "[The same weather sensor,] the B M E two eighty, on the I squared C bus, [and the same LoRa radio,] on S P I, "
            "both working exactly as we saw in part one.",
            part(bm, t_bme, w_i2c),
            part(lr, t_lr, w_spi),
        )
        rows = legend([("analog voltage", C_ANALOG), ("digital yes / no", C_DIGITAL), ("I²C bus", C_I2C), ("SPI bus", C_SPI), ("5 V heater power", RED)])
        self.pin(rows)
        self.line(
            "So this episode is about [the two new sensors:] how they turn light and smoke into electricity, and how the chip turns that into [a fire score.]",
            m.LaggedStart(*[m.FadeIn(r, shift=0.2 * m.RIGHT) for r in rows], lag_ratio=0.2, run_time=1.6),
            m.LaggedStart(*[m.ShowPassingFlash(w.copy().set_stroke(width=8, color=YELLOW), time_width=0.4, run_time=1.4) for w in w_fl + w_mq], lag_ratio=0.1),
        )
        self.wait(0.5)
        self.stop_ambient_camera_rotation()
        self.clear_all(1.0)
        self.wait(0.3)
