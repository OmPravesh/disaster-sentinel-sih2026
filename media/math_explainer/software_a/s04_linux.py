"""Software A · Scene 3 — Linux on the Jetson: the two programs, processes, devices as files, the 40-pin header."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from soft_common import *


class Linux(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        layers = m.VGroup(
            box("hardware: CPU · GPU · memory · pins", col=DIM, w=9.0, h=0.7, size=22),
            box("Linux kernel: shares time, memory and devices", col=TEAL, w=9.0, h=0.7, size=22),
            m.VGroup(box("jetson/main.py", "radio listener", col=C_LORA, w=4.3, h=0.95, size=24),
                     box("web/server.py", "web server", col=C_HTTP, w=4.3, h=0.95, size=24)).arrange(m.RIGHT, buff=0.4),
        ).arrange(m.UP, buff=0.25).move_to([0, 0.6, 0])
        self.line(
            "The Jetson runs [Ubuntu Linux.] At the bottom is the hardware. Above it, [the Linux kernel,] which shares out processor time, memory and devices. "
            "And on top, [our two Python programs.]",
            m.FadeIn(layers[0], shift=0.15 * m.UP),
            m.FadeIn(layers[1], shift=0.15 * m.UP),
            m.FadeIn(layers[2], shift=0.15 * m.UP),
        )
        self.play(*[m.FadeOut(x) for x in layers[:2]], layers[2].animate.move_to([0, 2.4, 0]), run_time=0.8)
        roles = m.VGroup(
            m.VGroup(label("listens to the radio, decodes,", 20, C_LORA), label("stores, raises alarms", 20, C_LORA)).arrange(m.DOWN, buff=0.04).next_to(layers[2][0], m.DOWN, buff=0.15),
            m.VGroup(label("runs the AI and", 20, C_HTTP), label("serves the dashboard", 20, C_HTTP)).arrange(m.DOWN, buff=0.04).next_to(layers[2][1], m.DOWN, buff=0.15))
        ps = terminal(["$ ps aux | grep python", "user  1204  python3 jetson/main.py", "user  1311  python3 web/server.py"], width=7.6, title="jetson terminal",
                      colors={0: GREEN, 1: C_LORA, 2: C_HTTP}).move_to([0, -0.9, 0])
        self.line(
            "The first, [the radio listener,] receives and decodes packets. The second, [the web server,] runs the A I and serves the dashboard. "
            "Linux runs both at once as [separate processes,] each with its own number.",
            m.FadeIn(roles[0]),
            m.FadeIn(roles[1]),
            m.FadeIn(ps, shift=0.15 * m.UP),
        )
        self.clear_all(0.7)

        files = m.VGroup(
            m.VGroup(mono("/dev/spidev0.0", 26, C_SPI), label("the LoRa radio, over SPI", 22, INK)),
            m.VGroup(mono("/dev/ttyTHS1", 26, TEAL), label("the SIM800L GSM module, over a serial UART", 22, INK)),
            m.VGroup(mono("GPIO pins 12 · 16", 26, RED), label("buzzer and strobe light", 22, INK)),
        )
        for f in files:
            f.arrange(m.RIGHT, buff=0.5)
        files.arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.35).move_to([0, 1.6, 0])
        idea = label("in Linux, devices look like files: write to them, read from them", 24, YELLOW).move_to([0, 3.1, 0])
        self.line(
            "Linux has a lovely idea: [hardware looks like files.] The radio chip appears as a file called [spi-dev zero point zero.] "
            "[The SMS modem is a serial port file.] And [the buzzer and strobe] are pins the program can switch on and off.",
            m.FadeIn(idea),
            m.FadeIn(files[0], shift=0.1 * m.RIGHT),
            m.FadeIn(files[1], shift=0.1 * m.RIGHT),
            m.FadeIn(files[2], shift=0.1 * m.RIGHT),
        )
        # 40-pin header
        hdr = m.VGroup()
        used = {19: ("MOSI", C_SPI), 21: ("MISO", C_SPI), 23: ("SCK", C_SPI), 24: ("CS", C_SPI), 22: ("RST", C_SPI), 7: ("DIO0", C_SPI),
                8: ("TX", TEAL), 10: ("RX", TEAL), 12: ("buzzer", RED), 16: ("strobe", RED)}
        for pin in range(1, 41):
            col = used.get(pin, (None, FAINT))[1]
            d = m.Circle(0.11, stroke_width=1.5, stroke_color=col, fill_color=col if pin in used else CHIP, fill_opacity=1 if pin in used else 1)
            d.move_to([-4.6 + 0.46 * ((pin - 1) // 2), -0.85 + (0.32 if pin % 2 == 0 else 0), 0])
            hdr.add(d)
        hdr_l = label("the Jetson's 40-pin header", 20, DIM).next_to(hdr, m.LEFT, buff=0.3)
        tags = m.VGroup()
        lift = {8: 0, 10: 0.42, 12: 0, 16: 0, 22: 0, 24: 0.42, 7: 0, 19: 0, 21: 0.42, 23: 0}
        for pin, (nm, col) in used.items():
            up = pin % 2 == 0
            t = m.VGroup(label(nm, 16, col), mono(str(pin), 14, DIM)).arrange(m.DOWN if up else m.UP, buff=0.02)
            t.next_to(hdr[pin - 1], m.UP if up else m.DOWN, buff=0.1 + lift[pin])
            tags.add(t)
        hdr_g = m.VGroup(hdr, hdr_l, tags).move_to([0.3, -1.25, 0])
        pick = lambda pins: m.VGroup(*[tags[i] for i, p in enumerate(used) if p in pins])
        self.line(
            "Physically, they all connect to [the Jetson's forty-pin header:] [four S P I pins and two control pins] for the radio, "
            "[two serial pins] for the S M S modem, and [two output pins] for the alarms.",
            m.AnimationGroup(m.FadeIn(hdr), m.FadeIn(hdr_l)),
            m.FadeIn(pick((19, 21, 23, 24, 22, 7))),
            m.FadeIn(pick((8, 10))),
            m.FadeIn(pick((12, 16))),
        )
        self.wait(0.6)
        self.clear_all(0.8)
        self.wait(0.3)
