"""Node SLD2 · Scene 2 — open the landslide node: ESP32, MPU-6050 on bus 0, BME280 on bus 1, capacitive soil probe, LoRa."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from nodes_common import *

C_BUS1 = TEAL


class NodeMap(Narrated, m.ThreeDScene):
    def construct(self):
        self.setup_look()
        node_scene_setup(self)
        board = esp32_board()
        mp = mpu_module((-2.9, -1.5, 0))
        sp = cap_probe((2.8, -1.1, 0))
        bm = bme((-2.6, 1.7, 0))
        lr = lora((2.6, 1.7, 0))
        px = lambda i: -1.25 + i * 0.175
        w_mp = [wire((-2.65, -1.3, 0.03), (px(3), -0.47, 0.17), C_I2C), wire((-2.55, -1.3, 0.03), (px(4), -0.47, 0.17), C_I2C)]
        w_sp = [wire((2.8, -0.85, 0.06), (px(9), -0.47, 0.17), C_ANALOG)]
        w_bm = [wire((-2.65, 1.6, 0.03), (px(5), 0.47, 0.17), C_BUS1), wire((-2.55, 1.6, 0.03), (px(6), 0.47, 0.17), C_BUS1)]
        w_spi = [wire((2.35 + 0.08 * k, 1.4, 0.03), (px(8 + k), 0.47, 0.17), C_SPI) for k in range(4)]
        t_esp = billboard(self, label("ESP32", 28, YELLOW), (0, 0, 0.55))
        t_mp = tag2(self, "MPU-6050 tilt · I²C bus 0", "SDA 21 · SCL 22 · address 0x68", C_I2C, (-2.95, -2.6, 0.0))
        t_sp = m.VGroup(label("capacitive soil probe", 22, C_ANALOG), label("analog only", 18, C_ANALOG), label("AO → GPIO 32", 17, DIM)).arrange(m.DOWN, buff=0.05).move_to([4.7, -1.55, 0])
        self.pin(t_sp)
        t_bme = tag2(self, "BME280 · I²C bus 1", "SDA 25 · SCL 26 · address 0x76", C_BUS1, (-2.6, 1.9, 0.85))
        t_lr = tag2(self, "LoRa SX1278 · SPI", "SCK 18 · MISO 19 · MOSI 23 · CS 5", C_SPI, (2.6, 2.2, 1.05))
        self.begin_ambient_camera_rotation(rate=0.006)
        self.line(
            "Here's the inside of the landslide node. Once again, [the same E S P thirty two] sits at the centre.",
            m.LaggedStart(m.FadeIn(board, shift=0.3 * m.OUT), m.FadeIn(t_esp), lag_ratio=0.4, run_time=1.6),
        )

        def part(mod, t, wires):
            return m.LaggedStart(m.FadeIn(mod, shift=0.3 * m.OUT), m.FadeIn(t), m.LaggedStart(*[m.Create(w) for w in wires], lag_ratio=0.15), lag_ratio=0.3, run_time=2.0)

        self.line(
            "[A motion sensor,] the M P U sixty fifty. It contains an accelerometer, so it can feel which way gravity pulls. "
            "It talks over I squared C, on pins twenty one and twenty two.",
            part(mp, t_mp, w_mp),
        )
        self.line(
            "[A soil moisture probe,] a black blade pushed into the ground. It speaks only one language: [an analog voltage,] on pin thirty two.",
            part(sp, t_sp, w_sp),
            m.Indicate(t_sp[1], color=C_ANALOG, scale_factor=1.15),
        )
        self.line(
            "[The weather sensor,] the B M E two eighty, also on I squared C, but on [a second, separate bus,] pins twenty five and twenty six. "
            "[And the LoRa radio,] on S P I, exactly as before.",
            part(bm, t_bme, w_bm),
            m.ShowPassingFlash(m.VGroup(*w_bm).copy().set_stroke(width=8, color=YELLOW), time_width=0.5, run_time=1.2),
            part(lr, t_lr, w_spi),
        )
        rows = legend([("analog voltage", C_ANALOG), ("I²C bus 0 · tilt", C_I2C), ("I²C bus 1 · weather", C_BUS1), ("SPI bus", C_SPI)])
        self.pin(rows)
        self.line(
            "Why two I squared C buses? The two chips don't share an address, so they could share one. "
            "But on two separate buses, [a wet or broken wire on one] can't freeze the other. "
            "Every three seconds, the firmware also [checks for a missing sensor,] and wakes it up again if it comes back.",
            m.LaggedStart(*[m.FadeIn(r, shift=0.2 * m.RIGHT) for r in rows], lag_ratio=0.2, run_time=1.6),
            m.LaggedStart(*[m.ShowPassingFlash(w.copy().set_stroke(width=8, color=YELLOW), time_width=0.4, run_time=1.4) for w in w_mp + w_bm], lag_ratio=0.1),
        )
        self.stop_ambient_camera_rotation()
        self.clear_all(1.0)

        # who-am-I: identify the chip before trusting it
        req = m.VGroup(mono("ESP32 → 0x68:  'read register 0x75'", 26, C_I2C), mono("MPU   → ESP32: 0x68", 26, INK)).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.3).move_to([0, 2.2, 0])
        table = m.VGroup(*[m.VGroup(mono(a, 22, YELLOW), label(b, 22, INK)).arrange(m.RIGHT, buff=0.5) for a, b in
                           [("0x68", "MPU-6050"), ("0x70 – 0x73", "MPU-6500"), ("0x98 / 0x75", "MPU-9250")]]).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.18).move_to([-2.6, -0.1, 0])
        bme_id = m.VGroup(label("same trick on bus 1", 22, C_BUS1), mono("register 0xD0", 22, INK),
                          m.VGroup(mono("0x60", 22, YELLOW), label("BME280", 22, INK)).arrange(m.RIGHT, buff=0.4),
                          m.VGroup(mono("0x58", 22, YELLOW), label("BMP280", 22, INK)).arrange(m.RIGHT, buff=0.4)).arrange(m.DOWN, buff=0.16).move_to([3.2, -0.1, 0])
        self.pin(req, table, bme_id)
        self.line(
            "Before trusting a chip, the firmware asks it [who it is.] It reads register hex seven five, called who am I. "
            "[An M P U sixty fifty answers hex six eight.] Other family members give other answers, so the firmware knows exactly which chip it has.",
            m.FadeIn(req[0], shift=0.15 * m.RIGHT),
            m.AnimationGroup(m.FadeIn(req[1], shift=0.15 * m.LEFT), m.LaggedStart(*[m.FadeIn(r) for r in table], lag_ratio=0.25)),
        )
        self.line(
            "The weather sensor gets [the same check] on its own bus, register hex D zero: [hex six zero means B M E two eighty,] hex five eight means its cheaper cousin.",
            m.FadeIn(bme_id[:2]),
            m.FadeIn(bme_id[2:]),
        )
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
