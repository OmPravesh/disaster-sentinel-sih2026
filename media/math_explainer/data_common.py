"""Shared pieces for the real-data series (data1 … data4): the real numbers, a textured globe, flat maps of
Uttarakhand, Planck's law and a bar-chart helper. Every number comes from realdata.json (realdata_extract.py)."""
from __future__ import annotations

import json

from common import *
from nodes_common import end_card  # noqa: F401  (the scenes import it from here)

HERE = pathlib.Path(__file__).resolve().parent
R = json.loads((HERE / "realdata.json").read_text())
DEG = m.DEGREES

# one colour per data source, the same in all four parts
C_FIRE, C_WEATHER, C_RIVER, C_SLIDE, C_SYN, C_MODEL = RED, TEAL, BLUE, ORANGE, PURPLE, YELLOW


# ── light: Planck's law, wavelengths in micrometres ────────────────────────────────────
C1, C2 = 1.191042e8, 14387.77  # 2hc² in W·µm⁴/(m²·sr), and hc/k in µm·K


def planck(lam, T):
    """How brightly a black body at T kelvin shines at wavelength lam (µm), in W/(m²·sr·µm)."""
    return C1 / lam**5 / np.expm1(C2 / (lam * T))


def bright_temp(lam, L):
    """The temperature a black body needs to shine with radiance L at wavelength lam: Planck's law backwards."""
    return C2 / (lam * np.log1p(C1 / (lam**5 * L)))


assert abs(bright_temp(4.0, planck(4.0, 350.0)) - 350.0) < 1e-6


# ── the globe ──────────────────────────────────────────────────────────────────────────
EARTH_KM = 6371.0


def on_globe(lat, lon, r=2.0):
    """Latitude/longitude in degrees → a point on a sphere of radius r (x towards 0°E, z towards the north pole)."""
    a, o = np.radians(lat), np.radians(lon)
    return np.stack([r * np.cos(a) * np.cos(o), r * np.cos(a) * np.sin(o), r * np.sin(a)], -1)


def land_texture(w=4096, h=2048, sea="#0d2540", land="#284530", coast="#6f9c7f"):
    """Natural Earth's land polygons painted on an equirectangular picture (RGBA, 0–255)."""
    from PIL import Image, ImageDraw
    img = Image.new("RGBA", (w, h), sea)
    d = ImageDraw.Draw(img)
    for f in json.loads((HERE / "geo" / "ne_110m_land.geojson").read_text())["features"]:
        g = f["geometry"]
        for poly in ([g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]):
            d.polygon([((lo + 180) / 360 * w, (90 - la) / 180 * h) for lo, la in poly[0]], fill=land, outline=coast)
    return np.ascontiguousarray(np.asarray(img, dtype=np.uint8))


def globe(r=2.0, nu=180, nv=90, **kw) -> m.MeshMobject:
    lon, lat = np.linspace(-180, 180, nu + 1), np.linspace(-90, 90, nv + 1)
    LO, LA = np.meshgrid(lon, lat, indexing="ij")
    uv = np.stack([(LO + 180) / 360, (90 - LA) / 180], -1).reshape(-1, 2)
    idx = np.arange((nu + 1) * (nv + 1)).reshape(nu + 1, nv + 1)
    a, b, c, d = idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]
    tri = np.stack([np.stack([a, b, c], -1), np.stack([a, c, d], -1)], 2).reshape(-1, 3)
    return m.MeshMobject(on_globe(LA, LO, r).reshape(-1, 3), tri, uvs=uv, texture=land_texture(), **kw)


def sphere_quads(latlon, size_deg, r, color, alpha=1.0) -> m.MeshMobject:
    """A small square lying on the sphere at each (lat, lon): thousands of them in one cheap mesh."""
    p = np.asarray(latlon, float)[:, :2]
    h, k = size_deg / 2, 1 / np.cos(np.radians(p[:, 0]))
    corners = [on_globe(p[:, 0] + a, p[:, 1] + b * k, r) for a, b in ((-h, -h), (-h, h), (h, h), (h, -h))]
    base = np.arange(len(p))[:, None] * 4
    tri = np.concatenate([base + [0, 1, 2], base + [0, 2, 3]])
    col = np.tile(np.r_[m.ManimColor(color).to_rgb(), alpha], (4 * len(p), 1))
    return m.MeshMobject(np.stack(corners, 1).reshape(-1, 3), tri, vertex_colors=col)


def globe_outline(r=2.004, color=YELLOW, width=3.0) -> m.VMobject:
    """Uttarakhand's border drawn on the globe."""
    ring = np.asarray(R["map"]["boundary"])
    pts = on_globe(ring[:, 1], ring[:, 0], r)
    return m.VMobject(stroke_color=color, stroke_width=width).set_points_as_corners([*pts, pts[0]])


# ── flat maps of Uttarakhand ─────────────────────────────────────────────────────────────
LON0, LAT0 = 79.3, 30.08  # the state's middle


def uk_xy(lat, lon, scale=1.95, center=(0.0, 0.0)):
    """Degrees → scene units on a flat map (east–west shrunk by cos(latitude), so shapes stay true)."""
    return np.array([center[0] + (lon - LON0) * scale * np.cos(np.radians(LAT0)), center[1] + (lat - LAT0) * scale, 0.0])


def uk_outline(scale=1.95, center=(0.0, 0.0), color=INK, width=2.5, fill=None, fill_opacity=0.0) -> m.Polygon:
    pts = [uk_xy(la, lo, scale, center) for lo, la in R["map"]["boundary"]]
    return m.Polygon(*pts, stroke_color=color, stroke_width=width, fill_color=fill or BG, fill_opacity=fill_opacity)


def flat_squares(latlon, size, scale, center, color, alpha=0.9) -> m.MeshMobject:
    """Many small squares on the flat map as one mesh (e.g. the 4,000 sampled fire detections)."""
    p = np.array([uk_xy(la, lo, scale, center) for la, lo in np.asarray(latlon, float)[:, :2]])
    h = size / 2
    corners = [p + [a, b, 0] for a, b in ((-h, -h), (h, -h), (h, h), (-h, h))]
    base = np.arange(len(p))[:, None] * 4
    tri = np.concatenate([base + [0, 1, 2], base + [0, 2, 3]])
    col = np.tile(np.r_[m.ManimColor(color).to_rgb(), alpha], (4 * len(p), 1))
    return m.MeshMobject(np.stack(corners, 1).reshape(-1, 3), tri, vertex_colors=col)


# ── charts ───────────────────────────────────────────────────────────────────────────────
def bar_chart(values, labels, x0, y0, w, h, color, vmax=None, gap=0.25, size=17, every=1) -> m.VGroup:
    """Bars standing on a baseline from (x0, y0), w wide and up to h tall, with a label under every `every`-th bar.
    Returns VGroup(bars, labels, baseline); bars[i] is a Rectangle."""
    vmax = vmax or max(values)
    n = len(values)
    bw = w / n
    bars, labs = m.VGroup(), m.VGroup()
    for i, (v, t) in enumerate(zip(values, labels)):
        bh = max(1e-3, h * v / vmax)
        bars.add(m.Rectangle(width=bw * (1 - gap), height=bh, stroke_width=0, fill_color=color, fill_opacity=0.9)
                 .move_to([x0 + bw * (i + 0.5), y0 + bh / 2, 0]))
        if i % every == 0:
            labs.add(label(str(t), size, DIM).move_to([x0 + bw * (i + 0.5), y0 - 0.25, 0]))
    base = m.Line([x0, y0, 0], [x0 + w, y0, 0], color=DIM, stroke_width=2)
    return m.VGroup(bars, labs, base)


# ── a satellite ──────────────────────────────────────────────────────────────────────────
def satellite_3d(s=1.0) -> m.Group:
    """A small model in the spirit of Suomi NPP: a gold box, an instrument underneath and one solar wing."""
    return m.Group(
        box3d([0.36 * s, 0.26 * s, 0.26 * s], GOLD, metallic=0.6, roughness=0.35),
        box3d([0.14 * s, 0.14 * s, 0.1 * s], "#c9ced6", center=(0, 0, -0.18 * s), metallic=0.7, roughness=0.3),
        box3d([0.02 * s, 0.24 * s, 0.02 * s], "#9aa3ad", center=(0, 0.25 * s, 0)),
        box3d([0.30 * s, 0.64 * s, 0.012 * s], "#25407a", center=(0, 0.69 * s, 0), metallic=0.3, roughness=0.4),
    )


def satellite_icon(s=1.0, color=INK) -> m.VGroup:
    """A flat satellite: a body with two striped solar wings."""
    body = m.Rectangle(width=0.46 * s, height=0.34 * s, stroke_color=color, stroke_width=2.5, fill_color=CHIP, fill_opacity=1)
    wings = m.VGroup()
    for side in (-1, 1):
        wing = m.Rectangle(width=0.62 * s, height=0.26 * s, stroke_color=BLUE, stroke_width=2, fill_color="#1c2f52", fill_opacity=1)
        wing.move_to(body.get_center() + side * (0.23 + 0.06 + 0.31) * s * m.RIGHT)
        stripes = m.VGroup(*[m.Line(wing.get_top() + x * s * m.RIGHT, wing.get_bottom() + x * s * m.RIGHT, color=BLUE, stroke_width=1)
                             for x in (-0.15, 0, 0.15)])
        arm = m.Line(body.get_center() + side * 0.23 * s * m.RIGHT, wing.get_center() - side * 0.31 * s * m.RIGHT, color=DIM, stroke_width=2)
        wings.add(m.VGroup(arm, wing, stripes))
    lens = m.Circle(radius=0.06 * s, stroke_color=color, stroke_width=2, fill_color=BG, fill_opacity=1).move_to(body.get_bottom())
    return m.VGroup(wings, body, lens)


_TEX = None


def earth_disc(radius=1.9, lat0=20.0, lon0=79.0, px=900, rim=BLUE) -> m.Group:
    """A flat picture of the Earth seen from far away (orthographic), centred on (lat0, lon0), with a thin rim."""
    global _TEX
    if _TEX is None:
        _TEX = land_texture()
    h, w = _TEX.shape[:2]
    u = np.linspace(-1, 1, px)
    X, Y = np.meshgrid(u, -u)
    inside = X**2 + Y**2 <= 1
    Z = np.sqrt(np.clip(1 - X**2 - Y**2, 0, 1))
    a0, o0 = np.radians(lat0), np.radians(lon0)
    lat = np.arcsin(np.clip(Y * np.cos(a0) + Z * np.sin(a0), -1, 1))  # rotate the view direction back to the globe
    lon = o0 + np.arctan2(X, Z * np.cos(a0) - Y * np.sin(a0))
    col = ((np.degrees(lon) + 180) % 360 / 360 * (w - 1)).astype(int)
    row = ((90 - np.degrees(lat)) / 180 * (h - 1)).astype(int)
    img = _TEX[row, col].copy()
    img[..., :3] = (img[..., :3] * (0.55 + 0.45 * Z[..., None])).astype(np.uint8)  # darker towards the edge
    img[~inside] = 0
    pic = m.ImageMobject(img)
    pic.height = 2 * radius
    return m.Group(pic, m.Circle(radius=radius, stroke_color=rim, stroke_width=2.5).move_to(pic.get_center()))


def wavelength_rgb(nm: float) -> str:
    """An approximate on-screen colour for visible light of wavelength nm (380–750 nm)."""
    if nm < 440:
        r, g, b = (440 - nm) / 60, 0.0, 1.0
    elif nm < 490:
        r, g, b = 0.0, (nm - 440) / 50, 1.0
    elif nm < 510:
        r, g, b = 0.0, 1.0, (510 - nm) / 20
    elif nm < 580:
        r, g, b = (nm - 510) / 70, 1.0, 0.0
    elif nm < 645:
        r, g, b = 1.0, (645 - nm) / 65, 0.0
    else:
        r, g, b = 1.0, 0.0, 0.0
    fade = 0.3 + 0.7 * (nm - 380) / 40 if nm < 420 else 0.3 + 0.7 * (750 - nm) / 50 if nm > 700 else 1.0
    return m.ManimColor.from_rgb([max(0.0, min(1.0, c * fade)) for c in (r, g, b)]).to_hex()


class LogAxis:
    """A wavelength axis in micrometres on a log scale, from lo to hi µm across [x0, x1] at height y."""

    def __init__(self, lo, hi, x0, x1, y):
        self.lo, self.hi, self.x0, self.x1, self.y = lo, hi, x0, x1, y

    def x(self, lam):
        return self.x0 + (self.x1 - self.x0) * (np.log10(lam) - np.log10(self.lo)) / (np.log10(self.hi) - np.log10(self.lo))

    def p(self, lam, dy=0.0):
        return np.array([self.x(lam), self.y + dy, 0.0])

    def draw(self, ticks, size=20, color=DIM) -> m.VGroup:
        line = m.Line([self.x0, self.y, 0], [self.x1, self.y, 0], color=color, stroke_width=2)
        marks = m.VGroup(*[m.Line(self.p(t, -0.08), self.p(t, 0.08), color=color, stroke_width=2) for t in ticks])
        nums = m.VGroup(*[label(f"{t:g}", size, color).move_to(self.p(t, -0.32)) for t in ticks])
        unit = label("wavelength (micrometres)", size, color).move_to([(self.x0 + self.x1) / 2, self.y - 0.72, 0])
        return m.VGroup(line, marks, nums, unit)

    def strip(self, a, b, color, h=0.28, dy=0.0, opacity=0.9) -> m.Rectangle:
        return m.Rectangle(width=max(0.02, self.x(b) - self.x(a)), height=h, stroke_width=0, fill_color=color, fill_opacity=opacity) \
            .move_to([(self.x(a) + self.x(b)) / 2, self.y + dy, 0])

    def rainbow(self, h=0.28, dy=0.0) -> m.VGroup:
        nms = np.arange(380, 751, 5)
        return m.VGroup(*[self.strip(n / 1000, (n + 5) / 1000, wavelength_rgb(n + 2.5), h, dy, 1.0) for n in nms[:-1]])
