"""Software A · Scene 7 — decoding: struct.unpack('<B4sBfBfBfBBBBHHB'), the CRC check, a Python object → JSON,
the main.py pipeline (store, validate, predict, alert), and the HTTP POST to the web server."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from soft_common import *

# the SLD2 example packet from the landslide episode (float32 exactly as main.cpp builds it)
PKT = "FF 53 4C 44 32 03 63 1B 60 41 50 00 00 A0 42 50 00 40 7A 44 3C 4C 03 48 07 05 68 E6 0D".split()
FMT = ["<", "B", "4s", "B", "f", "B", "f", "B", "f", "B", "B", "B", "B", "H", "H", "B"]
NBYTES = {"B": 1, "4s": 4, "f": 4, "H": 2}


class Decode(Narrated, m.Scene):
    def construct(self):
        self.setup_look()
        cells = packet_cells(PKT, {0: RED, 26: PURPLE, 27: PURPLE}, y=2.4)
        fmt = m.VGroup(*[mono(t, 30, YELLOW if t == "<" else (C_JSON if t in ("f",) else INK)) for t in FMT]).arrange(m.RIGHT, buff=0.12).move_to([0, 0.9, 0])
        call = m.VGroup(mono("struct.unpack('", 30, DIM), fmt.copy(), mono("', data)", 30, DIM)).arrange(m.RIGHT, buff=0.05).move_to([0, 0.9, 0])
        self.play(m.LaggedStart(*[m.FadeIn(c) for c in cells], lag_ratio=0.02), run_time=1.0)
        self.line(
            "Twenty-nine raw bytes. To the program, they're just numbers. Python's [struct] module turns them back into meaning, "
            "using [a short pattern string] that mirrors the C structure in the node's firmware.",
            m.Indicate(cells, color=YELLOW, scale_factor=1.02),
            m.Write(call),
        )
        key = m.VGroup(*[m.VGroup(mono(a, 24, c_), label(b, 20, INK)).arrange(m.RIGHT, buff=0.25) for a, b, c_ in
                         [("<", "little-endian: lowest byte first", YELLOW), ("B", "one byte, 0 to 255", INK), ("4s", "four letters", INK),
                          ("f", "a 4-byte decimal number", C_JSON), ("H", "a 2-byte whole number", INK)]]).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.15).move_to([0, -1.2, 0])
        self.line(
            "Each letter is a size and a type. [Less-than means little-endian,] lowest byte first, as the E S P thirty two stores them. "
            "[B is one byte. Four s, four letters.] [F, a four-byte decimal number.] [H, a two-byte whole number.]",
            m.FadeIn(key[0], shift=0.1 * m.RIGHT),
            m.AnimationGroup(m.FadeIn(key[1], shift=0.1 * m.RIGHT), m.FadeIn(key[2], shift=0.1 * m.RIGHT)),
            m.FadeIn(key[3], shift=0.1 * m.RIGHT),
            m.FadeIn(key[4], shift=0.1 * m.RIGHT),
        )
        self.play(m.FadeOut(key), m.FadeOut(call), run_time=0.5)
        # map each pattern letter onto its bytes
        groups, i = [], 0
        for t in FMT[1:]:
            groups.append((i, i + NBYTES[t], t))
            i += NBYTES[t]
        brs = m.VGroup()
        for k, (a, b, t) in enumerate(groups):
            g = m.VGroup(*cells[a:b])
            br = m.Brace(g, m.DOWN, buff=0.06, color=C_JSON if t == "f" else DIM)
            brs.add(m.VGroup(br, mono(t, 18, C_JSON if t == "f" else DIM).next_to(br, m.DOWN, buff=0.04)))
        vals = m.VGroup(*[mono(v, 22, c_) for v, c_ in [("0xFF", RED), ("'SLD2'", INK), ("3", INK), ("14.0067", C_JSON), ("80", INK), ("80.0", C_JSON), ("80", INK),
                                                       ("1001.0", C_JSON), ("60", INK), ("76", YELLOW), ("3", INK), ("72", INK), ("1287", INK), ("0xE668", PURPLE), ("0x0D", DIM)]])
        vals.arrange(m.RIGHT, buff=0.22).move_to([0, 0.4, 0])
        if vals.width > 12.6:
            vals.set_width(12.6)
        f4 = m.VGroup(mono("63 1B 60 41", 24, C_JSON), mono("→ read backwards 0x41601B63 → IEEE-754 float → 14.0067", 22, DIM)).arrange(m.RIGHT, buff=0.3).move_to([0, -0.7, 0])
        self.line(
            "Laid over the bytes, the pattern [cuts them into fields:] header, name, type, the three raw readings, the scores, and so on. "
            "[Out come real values:] the S L D two packet from the landslide episode, tilt fourteen degrees, soil eighty percent, pressure one thousand and one.",
            m.LaggedStart(*[m.FadeIn(b_) for b_ in brs], lag_ratio=0.05, run_time=1.6),
            m.LaggedStart(*[m.FadeIn(v, shift=0.1 * m.DOWN) for v in vals], lag_ratio=0.05, run_time=1.6),
        )
        self.line(
            "For example, the four tilt bytes [are read backwards,] because of little-endian, and interpreted as a standard floating-point number: fourteen point zero.",
            m.FadeIn(f4, shift=0.1 * m.UP),
        )
        crc = m.VGroup(mono("calculate_crc16(data[:26]) == 0xE668 ?", 24, PURPLE), label("yes → crc_valid = True · a damaged packet is flagged, never trusted", 20, GREEN)).arrange(m.DOWN, buff=0.12).move_to([0, -1.85, 0])
        self.line(
            "Then the same C R C sum the node computed is recomputed over the first twenty-six bytes. [If it matches,] the packet is intact.",
            m.FadeIn(crc, shift=0.1 * m.UP),
        )
        self.clear_all(0.7)

        # JSON
        js = terminal(['{', '  "node_id": "SLD2",', '  "hazard_name": "LANDSLIDE",', '  "is_priority": true,', '  "l1_raw": 14.007,', '  "l2_raw": 80.0,',
                       '  "l3_raw": 1001.0,', '  "combined_score": 0.76,', '  "crc_valid": true,', '  "rssi": -72', '}'],
                      width=5.2, title="packet.to_dict() → JSON", colors={1: C_JSON, 4: C_JSON, 5: C_JSON, 6: C_JSON, 7: YELLOW}, size=18).move_to([-3.5, 0.55, 0])
        why = m.VGroup(label("JSON", 30, C_JSON), label("plain text: names and values", 22, INK), label("every language and browser can read it", 22, DIM),
                       label("the common language of web APIs", 22, DIM)).arrange(m.DOWN, buff=0.18).move_to([3.4, 0.8, 0])
        self.line(
            "The decoded values become a Python object, and then [J S O N:] plain text, with a name and a value on every line. "
            "[Any program, in any language, and every web browser, can read it.] That's why almost every web A P I speaks J S O N.",
            m.FadeIn(js, shift=0.15 * m.RIGHT),
            m.LaggedStart(*[m.FadeIn(x) for x in why], lag_ratio=0.3),
        )
        self.clear_all(0.7)

        # main.py pipeline
        steps = [("1 · store", "SQLite table", TEAL), ("2 · validate", "layers agree?", C_ANALOG),
                 ("3 · predict risk", "GREEN … RED", ORANGE), ("4 · alert", "SMS · buzzer · strobe", RED),
                 ("5 · forward", "to the web server", C_HTTP)]
        bxs = m.VGroup(*[box(a, b, col=c_, w=2.3, h=1.1, size=21) for a, b, c_ in steps]).arrange(m.RIGHT, buff=0.28).move_to([0, 1.6, 0])
        arrs = m.VGroup(*[flow_arrow(bxs[i].get_right(), bxs[i + 1].get_left()) for i in range(4)])
        self.line(
            "Inside the listener program, every packet runs through [five steps.] It's [stored] in a small database file. "
            "The layers are [checked for agreement.] A [risk level] is worked out. Alarms are [raised if needed.] "
            "And finally the packet is [forwarded to the web server.]",
            m.Wait(0.1),
            m.FadeIn(bxs[0], shift=0.1 * m.UP),
            m.AnimationGroup(m.GrowArrow(arrs[0]), m.FadeIn(bxs[1], shift=0.1 * m.UP)),
            m.AnimationGroup(m.GrowArrow(arrs[1]), m.FadeIn(bxs[2], shift=0.1 * m.UP)),
            m.AnimationGroup(m.GrowArrow(arrs[2]), m.FadeIn(bxs[3], shift=0.1 * m.UP)),
            m.AnimationGroup(m.GrowArrow(arrs[3]), m.FadeIn(bxs[4], shift=0.1 * m.UP)),
        )
        cool = label("an SMS is not repeated for the same hazard within 5 minutes · no spam", 20, DIM).move_to([0, 0.45, 0])
        post = terminal(['urllib.request.Request(', '    "http://localhost:5000/api/telemetry",', '    data=json.dumps(packet.to_dict()),',
                         '    headers={"Content-Type": "application/json"})'], width=7.6, title="jetson/main.py", colors={1: C_HTTP, 2: C_JSON}, size=18).move_to([0, -0.9, 0])
        self.line(
            "To avoid alarm spam, the same hazard won't trigger another S M S for five minutes. And the forwarding is [one H T T P request] "
            "to the web server on the same Jetson: localhost, door five thousand, with the J S O N attached.",
            m.AnimationGroup(m.FadeIn(cool), m.FadeIn(post, shift=0.15 * m.UP)),
        )
        self.wait(0.4)
        self.clear_all(0.8)
        self.wait(0.3)
