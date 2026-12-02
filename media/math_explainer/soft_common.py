"""Shared helpers for the two software episodes (software_a, software_b)."""
import sys, pathlib

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from nodes_common import *  # noqa: F401,F403  (common palette, label/mono, 3D parts, end_card, packet helpers)

SHOTS = HERE / "software" / "shots"
C_NET = BLUE        # network / IP
C_SSH = GREEN       # SSH
C_HTTP = ORANGE     # HTTP / API
C_JSON = YELLOW     # JSON data
TERM_BG = "#11151c"


def jetson_3d(c=(0, 0, 0)):
    """Jetson Orin Nano dev kit: carrier board, module, big heatsink + fan, 40-pin header."""
    c = np.array(c, float)
    g = m.Group(box3d([3.0, 2.4, 0.08], "#1c2a1f", center=c),
                box3d([2.0, 1.4, 0.06], "#20252c", center=c + [0.1, 0.2, 0.07]),
                box3d([1.7, 1.2, 0.45], "#5d646d", center=c + [0.1, 0.2, 0.35], metallic=0.8, roughness=0.35),
                cyl(c + [0.1, 0.2, 0.6], 0.42, 0.06, "#15181c", res=24),
                box3d([1.3, 0.14, 0.12], "#111111", center=c + [0.1, 1.08, 0.1]))
    for k in range(20):
        g.add(box3d([0.035, 0.035, 0.1], GOLD, center=c + [-0.55 + 0.06 * k, 1.08, 0.2], metallic=0.8, roughness=0.3))
    for dx in (-1.2, -0.75):
        g.add(box3d([0.35, 0.5, 0.3], "#9aa3ad", center=c + [dx, -0.95, 0.19], metallic=0.8, roughness=0.35))
    return g


def laptop_3d(c=(0, 0, 0), screen="#1d3b5c"):
    c = np.array(c, float)
    base = box3d([2.4, 1.6, 0.08], "#9aa3ad", center=c, metallic=0.6, roughness=0.4)
    lid = box3d([2.4, 0.06, 1.5], "#9aa3ad", center=c + [0, 0.8, 0.75], metallic=0.6, roughness=0.4)
    scr = box3d([2.2, 0.01, 1.32], screen, center=c + [0, 0.76, 0.76])
    keys = box3d([2.0, 0.8, 0.01], "#3a3f46", center=c + [0, 0.15, 0.05])
    return m.Group(base, keys, lid, scr)


def terminal(lines, width=7.0, title="laptop terminal", colors=None, size=22):
    """A terminal window: title bar with three dots, then mono lines (list of strings)."""
    colors = colors or {}
    body = m.VGroup(*[mono(t, size, colors.get(i, INK)) for i, t in enumerate(lines)]).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.14)
    h = body.height + 0.75
    w = max(width, body.width + 0.6)
    win = m.RoundedRectangle(width=w, height=h, corner_radius=0.12, stroke_color=FAINT, stroke_width=2, fill_color=TERM_BG, fill_opacity=1)
    bar = m.Line(win.get_corner(m.UL) + 0.38 * m.DOWN, win.get_corner(m.UR) + 0.38 * m.DOWN, color=FAINT, stroke_width=1.5)
    dots = m.VGroup(*[m.Dot(radius=0.06, color=col) for col in ("#ff5f57", "#febc2e", "#28c840")]).arrange(m.RIGHT, buff=0.1)
    dots.move_to(win.get_corner(m.UL) + [0.35, -0.19, 0])
    ttl = label(title, 16, DIM).move_to(win.get_top() + 0.19 * m.DOWN)
    body.next_to(bar, m.DOWN, buff=0.18).align_to(win, m.LEFT).shift(0.3 * m.RIGHT)
    return m.VGroup(m.VGroup(win, bar, dots, ttl), body)


def shot(name, width=9.0):
    """A dashboard screenshot inside a thin frame."""
    img = m.ImageMobject(str(SHOTS / f"{name}.png"))
    img.width = width
    frame = m.SurroundingRectangle(img, buff=0.02, color=FAINT, stroke_width=2)
    return m.Group(img, frame)


def box(text, sub=None, col=INK, w=2.6, h=1.0, size=22):
    r = m.RoundedRectangle(width=w, height=h, corner_radius=0.12, stroke_color=col, stroke_width=2.5, fill_color=CHIP, fill_opacity=1)
    t = label(text, size, col) if sub is None else m.VGroup(label(text, size, col), label(sub, size - 5, DIM)).arrange(m.DOWN, buff=0.06)
    return m.VGroup(r, t.move_to(r))


def flow_arrow(a, b, col=DIM, sw=3):
    return m.Arrow(a, b, buff=0.08, color=col, stroke_width=sw, max_tip_length_to_length_ratio=0.18)


def chip(text, col, w=1.5, h=0.5, size=16):
    r = m.RoundedRectangle(width=w, height=h, corner_radius=0.08, stroke_color=col, stroke_width=1.8, fill_color=CHIP, fill_opacity=1)
    return m.VGroup(r, label(text, size, col).move_to(r))


def architecture():
    """The whole software system on one map. Returns a dict of named parts (VGroups) to animate separately."""
    A = {}
    # field
    nodes = m.VGroup(*[chip(n, c_, w=1.5, h=0.48, size=17) for n, c_ in [("FLD1", BLUE), ("SLD2", ORANGE), ("FIR3", RED), ("POL4", PURPLE)]])
    nodes.arrange(m.DOWN, buff=0.22).move_to([-5.65, 1.25, 0])
    A["field"] = m.VGroup(label("FIELD", 18, DIM).next_to(nodes, m.UP, buff=0.2), nodes,
                          m.VGroup(label("ESP32", 14, DIM), label("C++ firmware", 14, DIM)).arrange(m.DOWN, buff=0.04).next_to(nodes, m.DOWN, buff=0.15))
    # hub frame
    hub = m.RoundedRectangle(width=7.0, height=5.35, corner_radius=0.2, stroke_color=GREEN, stroke_width=2.5, fill_color="#0f1a14", fill_opacity=0.6).move_to([-1.1, 0.68, 0])
    A["hub"] = m.VGroup(hub, label("HUB · Jetson Orin Nano · Ubuntu Linux", 18, GREEN).next_to(hub.get_top(), m.DOWN, buff=0.15))
    sx = chip("SX1278", C_LORA, w=1.25, h=0.6, size=17).move_to([-3.85, 1.0, 0])
    A["radio"] = m.VGroup(sx)
    p1 = m.RoundedRectangle(width=5.1, height=1.35, corner_radius=0.12, stroke_color=C_LORA, stroke_width=2, fill_color=CHIP, fill_opacity=1).move_to([-0.8, 2.05, 0])
    p1c = m.VGroup(chip("decode + CRC", YELLOW, w=1.5), chip("SQLite store", TEAL, w=1.5), chip("risk + alerts", ORANGE, w=1.5)).arrange(m.RIGHT, buff=0.12).move_to([-0.8, 1.85, 0])
    A["p1"] = m.VGroup(p1, label("process 1 · jetson/main.py · radio listener", 16, C_LORA).next_to(p1.get_top(), m.DOWN, buff=0.1), p1c)
    p2 = m.RoundedRectangle(width=5.1, height=1.75, corner_radius=0.12, stroke_color=C_HTTP, stroke_width=2, fill_color=CHIP, fill_opacity=1).move_to([-0.8, -0.55, 0])
    p2c = m.VGroup(chip("API routes", C_HTTP, w=1.2, size=14), chip("forest + GRU", PURPLE, w=1.2, size=14), chip("hard limits", ORANGE, w=1.2, size=14),
                   chip("GPIO pins", RED, w=1.2, size=14)).arrange(m.RIGHT, buff=0.06).move_to([-0.8, -0.6, 0])
    A["p2"] = m.VGroup(p2, label("process 2 · web/server.py · Flask web server", 16, C_HTTP).next_to(p2.get_top(), m.DOWN, buff=0.1), p2c,
                       label("pages (HTML templates) · models/*.joblib · *.pth", 13, DIM).next_to(p2c, m.DOWN, buff=0.12))
    # links inside the hub
    A["spi"] = m.VGroup(m.Arrow(sx.get_top(), [-3.0, 1.75, 0], buff=0.05, color=C_SPI, stroke_width=3, max_tip_length_to_length_ratio=0.25),
                        label("SPI", 14, C_SPI).move_to([-4.2, 1.55, 0]))
    post = m.Arrow([-0.8, 1.35, 0], [-0.8, 0.35, 0], buff=0.02, color=C_HTTP, stroke_width=3, max_tip_length_to_length_ratio=0.2)
    A["post"] = m.VGroup(post, mono("POST /api/telemetry", 14, C_HTTP).next_to(post, m.RIGHT, buff=0.1))
    # radio from the field
    A["lora"] = m.VGroup(*[m.DashedLine(n[0].get_right(), sx.get_left(), color=C_LORA, stroke_width=2, dash_length=0.08) for n in nodes],
                         label("LoRa 433 MHz", 14, C_LORA).move_to([-5.65, -0.95, 0]))
    # outputs
    sim = chip("SIM800L → SMS", TEAL, w=1.75, h=0.55, size=15).move_to([3.4, 2.05, 0])
    siren = chip("siren · strobe", RED, w=1.75, h=0.55, size=15).move_to([3.4, -0.6, 0])
    A["outputs"] = m.VGroup(sim, siren, label("OUTPUTS", 16, DIM).next_to(sim, m.UP, buff=0.15),
                            m.Arrow([1.7, 2.05, 0], sim.get_left(), buff=0.05, color=TEAL, stroke_width=2.5, max_tip_length_to_length_ratio=0.2),
                            label("UART", 13, TEAL).move_to([2.12, 2.28, 0]),
                            m.Arrow([1.7, -0.6, 0], siren.get_left(), buff=0.05, color=RED, stroke_width=2.5, max_tip_length_to_length_ratio=0.2),
                            label("GPIO", 13, RED).move_to([2.12, -0.37, 0]))
    # laptop + access
    lap = m.RoundedRectangle(width=1.8, height=1.5, corner_radius=0.12, stroke_color=BLUE, stroke_width=2.2, fill_color=CHIP, fill_opacity=1).move_to([5.55, 0.75, 0])
    lapt = m.VGroup(label("laptop", 18, BLUE), label("browser", 14, DIM), label("terminal", 14, DIM)).arrange(m.DOWN, buff=0.06).move_to(lap)
    A["laptop"] = m.VGroup(lap, lapt, label("Wi-Fi", 16, C_NET).next_to(lap, m.UP, buff=0.15))
    ssh = m.DoubleArrow([4.62, 1.15, 0], [2.45, 1.15, 0], buff=0, color=C_SSH, stroke_width=2.5, tip_length=0.14)
    http = m.DoubleArrow([4.62, 0.4, 0], [1.75, -0.1, 0], buff=0, color=C_HTTP, stroke_width=2.5, tip_length=0.14)
    A["access"] = m.VGroup(ssh, label("SSH · door 22", 14, C_SSH).next_to(ssh, m.UP, buff=0.06),
                           http, label("HTTP · door 5000", 14, C_HTTP).move_to([3.4, 0.55, 0]).shift(0.12 * m.UP))
    return A
