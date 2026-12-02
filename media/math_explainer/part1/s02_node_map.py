"""Part 1 · Scene 2 — open the flood node: ESP32 and four parts, four ways of talking."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from common import *


def bez(p0, p1, lift=0.7):
    p0, p1 = np.array(p0, float), np.array(p1, float)
    c0, c1 = p0 + np.array([0, 0, lift]), p1 + np.array([0, 0, lift])

    def f(t):
        return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * c0 + 3 * (1 - t) * t**2 * c1 + t**3 * p1

    return f


def wire(p0, p1, color, lift=0.7, sw=3.5):
    return m.ParametricFunction(bez(p0, p1, lift), t_range=[0, 1], color=color, stroke_width=sw)


def esp32_board():
    g = m.Group()
    pcb = box3d([2.8, 1.1, 0.06], "#1a1d24", center=(0, 0, 0))
    can = box3d([0.95, 0.75, 0.1], "#b8bec7", center=(-0.55, 0, 0.08), metallic=0.9, roughness=0.3)
    ant = box3d([0.35, 0.75, 0.02], "#2c3340", center=(-1.2, 0, 0.04))
    usb = box3d([0.25, 0.32, 0.12], "#9aa3ad", center=(1.33, 0, 0.09), metallic=0.8, roughness=0.35)
    g.add(pcb, can, ant, usb)
    for sgn in (1, -1):
        for i in range(15):
            x = -1.25 + i * 0.175
            g.add(box3d([0.07, 0.07, 0.14], GOLD, center=(x, sgn * 0.47, 0.1), metallic=0.9, roughness=0.3))
    return g


def rain_plate(c):
    c = np.array(c, float)
    g = m.Group(box3d([1.4, 1.1, 0.04], "#1b4f8a", center=c))
    for i in range(7):
        y = c[1] - 0.42 + i * 0.14
        x0 = c[0] - 0.55 + (0.1 if i % 2 else 0)
        g.add(m.Line3D([x0, y, c[2] + 0.025], [x0 + 1.0, y, c[2] + 0.025], thickness=0.012, color=GOLD))
    g.add(m.Line3D([c[0] - 0.58, c[1] - 0.45, c[2] + 0.025], [c[0] - 0.58, c[1] + 0.45, c[2] + 0.025], thickness=0.014, color=GOLD))
    g.add(m.Line3D([c[0] + 0.58, c[1] - 0.45, c[2] + 0.025], [c[0] + 0.58, c[1] + 0.45, c[2] + 0.025], thickness=0.014, color=GOLD))
    return g


def ultrasonic(c):
    c = np.array(c, float)
    board = box3d([0.9, 0.6, 0.05], "#1f6a3e", center=c)
    probe = m.Cylinder(radius=0.24, height=0.32, direction=m.OUT, fill_color="#20242b", color="#20242b", checkerboard_colors=False, resolution=(16, 2))
    probe.move_to(c + np.array([0, 0.75, 0.16]))
    face = m.Circle(radius=0.2, color="#565d68", fill_color="#565d68", fill_opacity=1, stroke_width=0).move_to(c + np.array([0, 0.75, 0.325]))
    return m.Group(board, probe, face)


def bme(c):
    c = np.array(c, float)
    return m.Group(box3d([0.5, 0.45, 0.04], "#5a2a82", center=c),
                   box3d([0.13, 0.13, 0.06], "#c9ced6", center=c + np.array([0, 0.05, 0.05]), metallic=0.9, roughness=0.3))


def lora(c):
    c = np.array(c, float)
    board = box3d([0.75, 0.75, 0.05], "#1c6b5a", center=c)
    shield = box3d([0.5, 0.5, 0.08], "#aeb5bf", center=c + np.array([0, 0, 0.065]), metallic=0.9, roughness=0.3)
    coil = m.ParametricFunction(lambda t: c + np.array([0.3 + 0.05 * np.cos(t), 0.3 + 0.05 * np.sin(t), 0.06 + 0.045 * t / (2 * np.pi)]),
                                t_range=[0, 2 * np.pi * 14], color=GOLD, stroke_width=2.5)
    return m.Group(board, shield, coil)


class NodeMap(Narrated, m.ThreeDScene):
    def construct(self):
        self.setup_look()
        self.set_camera_orientation(phi=56 * m.DEGREES, theta=-80 * m.DEGREES, zoom=1.02)
        self.camera.frame_center = np.array([0.0, -0.75, 0.3])

        board = esp32_board()
        rain = rain_plate((-2.9, -1.5, 0))
        us = ultrasonic((2.8, -1.75, 0))
        bm = bme((-2.6, 1.7, 0))
        lr = lora((2.6, 1.7, 0))

        pin_x = lambda i: -1.25 + i * 0.175
        # wires (module end -> ESP32 pin), coloured by language
        w_an = [wire((-2.2, -1.2, 0.03), (pin_x(4), -0.47, 0.17), C_ANALOG)]
        w_dg = [wire((2.45, -1.55, 0.03), (pin_x(11), -0.47, 0.17), C_DIGITAL), wire((2.6, -1.5, 0.03), (pin_x(12), -0.47, 0.17), C_DIGITAL)]
        w_i2c = [wire((-2.65, 1.6, 0.03), (pin_x(3), 0.47, 0.17), C_I2C), wire((-2.55, 1.6, 0.03), (pin_x(4), 0.47, 0.17), C_I2C)]
        w_spi = [wire((2.35 + 0.08 * k, 1.4, 0.03), (pin_x(8 + k), 0.47, 0.17), C_SPI) for k in range(4)]

        tag = lambda text, col, p, size=22: billboard(self, label(text, size, col), p)
        t_esp = tag("ESP32", YELLOW, (0, 0, 0.55), 28)

        def tag2(top, bottom, col, p):
            g = m.VGroup(label(top, 22, col), label(bottom, 17, DIM)).arrange(m.DOWN, buff=0.06)
            return billboard(self, g, p)

        t_rain = tag2("rain sensor · analog", "AO → GPIO 34", C_ANALOG, (-3.6, -1.2, 1.05))
        t_us = tag2("ultrasonic · digital", "TRIG 13 · ECHO 12", C_DIGITAL, (4.75, -1.55, 0.35))
        t_bme = tag2("BME280 · I²C", "SDA 21 · SCL 22", C_I2C, (-2.6, 1.9, 0.85))
        t_lr = tag2("LoRa SX1278 · SPI", "SCK 18 · MISO 19 · MOSI 23 · CS 5", C_SPI, (2.9, 2.2, 1.05))
        pins = [m.VGroup() for _ in range(4)]

        self.begin_ambient_camera_rotation(rate=0.006)
        self.line(
            "Let's open up the flood node. At its heart is [the E S P thirty two:] a tiny computer, "
            "smaller than a matchbox, running at [two hundred and forty million cycles a second.]",
            m.LaggedStart(m.FadeIn(board, shift=0.3 * m.OUT), m.FadeIn(t_esp), lag_ratio=0.4, run_time=1.6),
            m.Indicate(t_esp, color=YELLOW),
        )

        def part(mod, t, wires, ptag):
            return m.LaggedStart(m.FadeIn(mod, shift=0.3 * m.OUT), m.FadeIn(t),
                                 m.LaggedStart(*[m.Create(w) for w in wires], lag_ratio=0.15),
                                 m.FadeIn(ptag), lag_ratio=0.3, run_time=2.0)

        self.line(
            "Around it are four parts. [A rain sensor,] that speaks with a smooth, analog voltage.",
            part(rain, t_rain, w_an, pins[0]),
        )
        self.line(
            "[An ultrasonic sensor,] that measures the river with sound, using simple digital pulses.",
            part(us, t_us, w_dg, pins[1]),
        )
        self.line(
            "[A weather sensor, the B M E two eighty,] that talks over a two-wire bus, called I squared C.",
            part(bm, t_bme, w_i2c, pins[2]),
        )
        self.line(
            "And [the LoRa radio,] that talks over a faster, four-wire bus, called S P I.",
            part(lr, t_lr, w_spi, pins[3]),
        )

        # legend
        rows = m.VGroup()
        for name, col in [("analog voltage", C_ANALOG), ("digital pulses", C_DIGITAL), ("I²C bus", C_I2C), ("SPI bus", C_SPI)]:
            rows.add(m.VGroup(m.Line(m.ORIGIN, 0.5 * m.RIGHT, color=col, stroke_width=5), label(name, 22, INK)).arrange(m.RIGHT, buff=0.2))
        rows.arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.18).to_corner(m.UL, buff=0.75)
        self.pin(rows)
        flashes = [m.ShowPassingFlash(w.copy().set_stroke(width=8, color=YELLOW), time_width=0.4, run_time=1.4) for w in w_an + w_dg + w_i2c + w_spi]
        self.line(
            "Four parts. [Four ways of talking.] Let's learn each one, [from the very beginning.]",
            m.LaggedStart(*[m.FadeIn(r, shift=0.2 * m.RIGHT) for r in rows], lag_ratio=0.2, run_time=1.6),
            m.LaggedStart(*flashes, lag_ratio=0.08),
        )
        self.wait(0.6)
        self.stop_ambient_camera_rotation()
        self.clear_all(1.0)
        self.wait(0.3)
