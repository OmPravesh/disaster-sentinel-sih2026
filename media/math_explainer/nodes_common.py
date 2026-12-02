"""Shared 3D parts and helpers for the per-node episodes (fire, landslide, pollution)."""
import sys, pathlib

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import *
import importlib.util as _ilu

_spec = _ilu.spec_from_file_location("p1_node_map", HERE / "part1" / "s02_node_map.py")
_p1 = _ilu.module_from_spec(_spec)
_spec.loader.exec_module(_p1)
bez, wire, esp32_board, bme, lora = _p1.bez, _p1.wire, _p1.esp32_board, _p1.bme, _p1.lora  # reused from Part 1


def sphere(c, r, col, res=10):
    return m.Sphere(radius=r, resolution=(res, res), fill_color=col, color=col, checkerboard_colors=False).move_to(np.array(c, float))


def cyl(c, r, h, col, res=16):
    return m.Cylinder(radius=r, height=h, direction=m.OUT, fill_color=col, color=col, checkerboard_colors=False, resolution=(res, 2)).move_to(np.array(c, float))


# ── sensor modules ─────────────────────────────────────────────────────────────────────

def flame_module(c):
    """KY-026: small PCB, a dark IR phototransistor 'dome', a blue trim pot."""
    c = np.array(c, float)
    return m.Group(box3d([0.9, 0.5, 0.04], "#1b4f8a", center=c),
                   sphere(c + [-0.32, 0, 0.09], 0.09, "#1a1a1f"),
                   box3d([0.18, 0.18, 0.12], "#2a6fd6", center=c + [0.12, 0.0, 0.08]),
                   box3d([0.2, 0.14, 0.06], "#111111", center=c + [0.32, 0.0, 0.05]))


def mq_module(c, cap="#c9ced6"):
    """MQ-2 / MQ-135: a metal-mesh can on a small board."""
    c = np.array(c, float)
    return m.Group(box3d([0.8, 0.8, 0.04], "#1d5a3c", center=c),
                   cyl(c + [0, 0, 0.16], 0.28, 0.28, "#7d838b"),
                   cyl(c + [0, 0, 0.31], 0.24, 0.02, cap))


def mpu_module(c):
    c = np.array(c, float)
    return m.Group(box3d([0.7, 0.5, 0.04], "#1b4f8a", center=c), box3d([0.18, 0.18, 0.06], "#111111", center=c + [0, 0, 0.05]))


def soil_probe(c):
    c = np.array(c, float)
    g = m.Group(box3d([0.8, 0.12, 0.04], "#1d5a3c", center=c))
    for dx in (-0.22, 0.22):
        g.add(box3d([0.12, 0.9, 0.03], GOLD, center=c + [dx, -0.5, 0], metallic=0.7, roughness=0.3))
    return g


def cap_probe(c):
    """Capacitive soil-moisture sensor v1.2: one long black blade, a little timer chip near the top."""
    c = np.array(c, float)
    return m.Group(box3d([0.42, 0.5, 0.04], "#15171c", center=c),
                   box3d([0.14, 0.12, 0.05], "#2b2f37", center=c + [-0.08, 0.05, 0.04]),
                   box3d([0.3, 0.08, 0.1], "#e9edf2", center=c + [0, 0.27, 0.05]),
                   box3d([0.36, 1.3, 0.03], "#15171c", center=c + [0, -0.9, 0]),
                   box3d([0.36, 0.02, 0.005], "#d6dbe2", center=c + [0, -0.3, 0.02]))


def tft_module(c):
    """1.8-inch ST7735 TFT: red board, dark glass, a lit cyan screen."""
    c = np.array(c, float)
    return m.Group(box3d([0.8, 1.05, 0.04], "#8a2a2a", center=c),
                   box3d([0.66, 0.84, 0.03], "#101318", center=c + [0, -0.04, 0.035]),
                   box3d([0.58, 0.74, 0.005], "#1d6f7a", center=c + [0, -0.04, 0.052]))


def dust_module(c):
    """GP2Y1010: a dark box with a hole through it."""
    c = np.array(c, float)
    return m.Group(box3d([0.9, 0.6, 0.35], "#26292f", center=c + [0, 0, 0.17]), cyl(c + [0, 0, 0.36], 0.11, 0.03, "#000000"))


def node_scene_setup(scene, zoom=1.1):
    scene.set_camera_orientation(phi=56 * m.DEGREES, theta=-80 * m.DEGREES, zoom=zoom)
    scene.camera.frame_center = np.array([0.0, -0.75, 0.3])


def tag2(scene, top, bottom, col, p):
    g = m.VGroup(label(top, 22, col), label(bottom, 17, DIM)).arrange(m.DOWN, buff=0.06)
    return billboard(scene, g, p)


def legend(rows):
    g = m.VGroup()
    for name, col in rows:
        g.add(m.VGroup(m.Line(m.ORIGIN, 0.5 * m.RIGHT, color=col, stroke_width=5), label(name, 22, INK)).arrange(m.RIGHT, buff=0.2))
    g.arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.18).to_corner(m.UL, buff=0.75)
    return g


def end_card(title_sub, next_line, color):
    t1 = serif("Disaster Sentinel", 54)
    t2 = label(title_sub, 28, color)
    t3 = label(next_line, 24, DIM)
    card = m.VGroup(t1, t2, t3).arrange(m.DOWN, buff=0.35)
    bar = m.Line(m.LEFT, m.RIGHT, color=color, stroke_width=2)
    bar.width = t1.width + 0.6
    bar.next_to(t1, m.DOWN, buff=0.15)
    return card, bar


def crc16(b: bytes) -> int:
    c = 0xFFFF
    for x in b:
        c ^= x << 8
        for _ in range(8):
            c = ((c << 1) ^ 0x1021) & 0xFFFF if c & 0x8000 else (c << 1) & 0xFFFF
    return c


def packet_cells(hexes, special=None, y=0.9):
    special = special or {}
    cells = m.VGroup()
    for i, b in enumerate(hexes):
        col = special.get(i, INK)
        sq = m.Rectangle(width=0.42, height=0.6, stroke_color=FAINT if i not in special else col, stroke_width=1.5, fill_color=CHIP, fill_opacity=1)
        cells.add(m.VGroup(sq, mono(b, 17, col).move_to(sq)))
    return cells.arrange(m.RIGHT, buff=0.02).move_to([0, y, 0])


PKT_FIELDS = [(0, 1, "header", RED), (1, 5, "node ID", INK), (5, 6, "type", DIM), (6, 10, "L1 raw", BLUE), (10, 11, "L1", BLUE),
              (11, 15, "L2 raw", C_ANALOG), (15, 16, "L2", C_ANALOG), (16, 20, "L3 raw", TEAL), (20, 21, "L3", TEAL), (21, 22, "S", YELLOW),
              (22, 23, "rate", ORANGE), (23, 24, "batt", DIM), (24, 26, "seq", DIM), (26, 28, "CRC", PURPLE), (28, 29, "end", DIM)]


def packet_braces(cells):
    braces = m.VGroup()
    for i, (a, b, name, col) in enumerate(PKT_FIELDS):
        grp = m.VGroup(*cells[a:b])
        br = m.Brace(grp, m.DOWN if i % 2 == 0 else m.UP, buff=0.06, color=col)
        braces.add(m.VGroup(br, label(name, 17, col).next_to(br, m.DOWN if i % 2 == 0 else m.UP, buff=0.05)))
    return braces
