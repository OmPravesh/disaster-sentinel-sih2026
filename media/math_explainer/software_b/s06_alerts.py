"""Software B · Scene 6 — alarms: button → POST → Flask → GPIO → transistor/relay; manual override; one owner per pin;
SMS through the SIM800L with AT commands."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from soft_common import *


class Alerts(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        chain = [("click 'Turn on'", "dashboard button", BLUE), ("POST", "/api/actuators/…", C_HTTP), ("Flask", "set_actuator_state", GREEN),
                 ("GPIO pin 12", "3.3 V, tiny current", RED), ("2N2222", "transistor switch", ORANGE)]
        bxs = m.VGroup(*[box(a, b, col=c_, w=2.3, h=1.1, size=20) for a, b, c_ in chain]).arrange(m.RIGHT, buff=0.2).move_to([0, 2.2, 0])
        arrs = m.VGroup(*[flow_arrow(bxs[i].get_right(), bxs[i + 1].get_left()) for i in range(4)])
        self.line(
            "Let's follow one click. You press [turn on siren] in the dashboard. The page sends [a POST request] to the server. "
            "[Flask runs a function,] which [sets pin twelve on the Jetson's header] to three point three volts.",
            m.FadeIn(bxs[0], shift=0.1 * m.UP),
            m.AnimationGroup(m.GrowArrow(arrs[0]), m.FadeIn(bxs[1], shift=0.1 * m.UP)),
            m.AnimationGroup(m.GrowArrow(arrs[1]), m.FadeIn(bxs[2], shift=0.1 * m.UP)),
            m.AnimationGroup(m.GrowArrow(arrs[2]), m.FadeIn(bxs[3], shift=0.1 * m.UP)),
        )
        why = m.VGroup(label("a GPIO pin can only supply a tiny current", 22, INK), label("so it drives a transistor switch for the buzzer, and a relay for the strobe light", 20, DIM)).arrange(m.DOWN, buff=0.1).move_to([0, 0.6, 0])
        self.line(
            "But a header pin can only supply a tiny current, so it doesn't power the buzzer directly. It [switches a transistor,] which switches the buzzer. "
            "The strobe light works the same way, [through a relay.]",
            m.AnimationGroup(m.GrowArrow(arrs[3]), m.FadeIn(bxs[4], shift=0.1 * m.UP)),
            m.FadeIn(why, shift=0.1 * m.UP),
        )
        rules = m.VGroup(
            m.VGroup(label("automatic", 24, GREEN), label("any node Hazardous → on · all clear → off", 20, INK)).arrange(m.DOWN, buff=0.08),
            m.VGroup(label("manual override", 24, ORANGE), label("a person switched it on? automation can't switch it off", 20, INK)).arrange(m.DOWN, buff=0.08),
        ).arrange(m.RIGHT, buff=0.9).move_to([0, -1.1, 0])
        self.line(
            "The server switches the alarms [automatically] when any node becomes hazardous. But if [a person turned the siren on by hand,] "
            "the automation is not allowed to switch it off. People get the last word.",
            m.FadeIn(rules[0], shift=0.1 * m.UP),
            m.FadeIn(rules[1], shift=0.1 * m.UP),
        )
        self.clear_all(0.7)

        # one owner per pin
        listener = box("jetson/main.py", "radio listener", col=C_LORA, w=3.4, h=1.0).move_to([-4.3, 1.3, 0])
        server = box("web/server.py", "owns pins 12 · 16", col=GREEN, w=3.4, h=1.0).move_to([0.6, 1.3, 0])
        pins = box("GPIO pins", "buzzer · strobe", col=RED, w=2.8, h=1.0).move_to([4.8, 1.3, 0])
        a1 = flow_arrow(listener.get_right(), server.get_left(), C_HTTP)
        a1l = mono("POST /api/actuators/buzzer/on", 18, C_HTTP).move_to([-1.9, 2.25, 0])
        a2 = flow_arrow(server.get_right(), pins.get_left(), RED)
        busy = m.VGroup(label("two programs grabbing the same pin → 'device or resource busy'", 22, DIM), label("so only the web server touches the pins; the listener asks it over HTTP", 22, YELLOW)).arrange(m.DOWN, buff=0.15).move_to([0, -0.6, 0])
        self.line(
            "A neat detail: the radio listener also wants to sound the alarm. But if two programs grab the same pin, Linux says [device busy.] "
            "So [only the web server owns the pins,] and the listener simply [asks it, with the same kind of web request.]",
            m.FadeIn(busy[0]),
            m.AnimationGroup(m.FadeIn(server), m.FadeIn(pins), m.GrowArrow(a2), m.FadeIn(busy[1])),
            m.AnimationGroup(m.FadeIn(listener), m.GrowArrow(a1), m.FadeIn(a1l)),
        )
        self.clear_all(0.7)

        # SMS via SIM800L
        hdr = m.VGroup(label("SMS without the internet", 28, TEAL), label("SIM800L GSM module · serial port /dev/ttyTHS1 · 9600 baud", 20, DIM)).arrange(m.DOWN, buff=0.1).move_to([0, 3.0, 0])
        at = terminal(['→ AT+CMGF=1', '← OK', '→ AT+CMGS="+91XXXXXXXXXX"', '← >', '→ RED ALERT SLD2 landslide … [Ctrl+Z]', '← +CMGS: 12  OK'],
                      width=7.4, title="Jetson ⇄ SIM800L", colors={0: TEAL, 2: TEAL, 4: TEAL, 1: GREEN, 3: GREEN, 5: GREEN}, size=21).move_to([-2.4, 0.2, 0])
        expl = m.VGroup(label("text mode, please", 20, INK), label("message for this number", 20, INK), label("Ctrl+Z (byte 26) = send", 20, INK),
                        label("sent ✓", 20, GREEN))
        for e_, row in zip(expl, (0, 2, 4, 5)):
            e_.move_to([3.2, at[1][row].get_center()[1], 0], aligned_edge=m.LEFT)
        self.line(
            "And the text messages. The Jetson talks to [a GSM module] with a real SIM card, through a serial port, using [A T commands,] plain text instructions from the age of modems. "
            "A T plus C M G F equals one: text mode please. [Then the phone number,] the message, and [the byte twenty-six,] control Z, which means send.",
            m.FadeIn(hdr),
            m.AnimationGroup(m.FadeIn(at[0]), m.FadeIn(at[1][0]), m.FadeIn(at[1][1])),
            m.AnimationGroup(m.FadeIn(expl[0]), m.FadeIn(at[1][2]), m.FadeIn(at[1][3]), m.FadeIn(expl[1])),
            m.AnimationGroup(m.FadeIn(at[1][4]), m.FadeIn(at[1][5]), m.FadeIn(expl[2]), m.FadeIn(expl[3])),
        )
        note = m.VGroup(label("sent automatically by the listener for RED risk · at most once per 5 min per hazard", 19, DIM),
                        label("the dashboard's SOS button currently prepares the message as a drill", 19, DIM)).arrange(m.DOWN, buff=0.08).move_to([0, -2.0, 0])
        self.line(
            "This needs only the mobile network, not the internet. The listener sends it automatically for red-level risk. "
            "The S O S button in the dashboard [currently prepares the same message as a drill.]",
            m.FadeIn(note),
        )
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
