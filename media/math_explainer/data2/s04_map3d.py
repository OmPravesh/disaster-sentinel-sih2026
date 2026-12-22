"""Real data · Part 2 · Scene 4 — all the data on one 3D map: real terrain (Copernicus DEM), gauges, fires, landslides and the hub's nodes."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from data_common import *

D = json.loads((HERE / "geo" / "uttarakhand_dem.json").read_text())
LONS, LATS, E = np.array(D["lons"]), np.array(D["lats"]), np.array(D["elev_m"], float)
S, ZS = 2.2, 0.2                 # screen units per degree of latitude; per km of height
COSL = np.cos(np.radians(LAT0))
assert round(ZS / (S / 111.2)) == 10  # heights drawn 10x taller than the map's own scale
B = np.array(R["map"]["boundary"], float)  # [lon, lat]


def elev(lat, lon):
    """Height in metres, bilinear between the DEM's grid points."""
    i = np.interp(lat, LATS, np.arange(len(LATS)))
    j = np.interp(lon, LONS, np.arange(len(LONS)))
    i0 = np.clip(np.floor(i).astype(int), 0, len(LATS) - 2)
    j0 = np.clip(np.floor(j).astype(int), 0, len(LONS) - 2)
    fi, fj = i - i0, j - j0
    return (E[i0, j0] * (1 - fi) * (1 - fj) + E[i0 + 1, j0] * fi * (1 - fj)
            + E[i0, j0 + 1] * (1 - fi) * fj + E[i0 + 1, j0 + 1] * fi * fj)


def xyz(lat, lon, dz=0.0, z_from=None):
    lat, lon = np.asarray(lat, float), np.asarray(lon, float)
    h = elev(lat, lon) if z_from is None else z_from
    return np.stack([(lon - LON0) * S * COSL, (lat - LAT0) * S, h / 1000 * ZS + dz], -1)


def inside(lon, lat):
    """Ray casting: a point is inside the border if a ray from it crosses the border an odd number of times."""
    xs, ys = B[:, 0], B[:, 1]
    xj, yj = np.roll(xs, 1), np.roll(ys, 1)
    cross = ((ys[None] > lat[:, None]) != (yj[None] > lat[:, None])) & \
            (lon[:, None] < (xj - xs)[None] * (lat[:, None] - ys[None]) / ((yj - ys)[None] + 1e-12) + xs[None])
    return cross.sum(1) % 2 == 1


LO, LA = np.meshgrid(LONS, LATS)
INS = inside(LO.ravel(), LA.ravel()).reshape(E.shape)
LOW_I, HIGH_I = np.unravel_index(np.where(INS, E, 1e9).argmin(), E.shape), np.unravel_index(np.where(INS, E, -1).argmax(), E.shape)
assert E[LOW_I] == 196 and E[HIGH_I] == 7112
FP = np.array(R["map"]["fire_points"], float)
LS = np.array([[a, b] for a, b, _ in R["map"]["landslides"]], float)
assert len(FP) == 4000 and len(LS) == 131 and round(np.mean(elev(FP[:, 0], FP[:, 1]) < 2000), 1) == 0.9
assert [round(v, -2) for v in np.percentile(elev(LS[:, 0], LS[:, 1]), [25, 75])] == [1300, 2500]
NODES = R["map"]["nodes"]


def terrain():
    pts = xyz(LA.ravel(), LO.ravel(), z_from=E.ravel())
    hs = [0, 600, 1500, 2500, 3500, 4600, 5600]
    cs = np.array([m.ManimColor(c).to_rgb() for c in ("#22492b", "#3a6a34", "#6c7a3b", "#86694a", "#8e857b", "#cfccc6", "#f6f6f6")])
    rgb = np.stack([np.interp(E.ravel(), hs, cs[:, k]) for k in range(3)], -1)
    rgb[~INS.ravel()] *= 0.38  # outside Uttarakhand: dimmed
    col = np.c_[rgb, np.ones(len(rgb))]
    n, k = E.shape
    idx = np.arange(n * k).reshape(n, k)
    a, b, c, d = idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]
    tri = np.concatenate([np.stack([a, b, c], -1).reshape(-1, 3), np.stack([a, c, d], -1).reshape(-1, 3)])
    return m.MeshMobject(pts, tri, vertex_colors=col, shade_in_3d=True)


def border(dz=0.025):
    lon, lat = B[:, 0], B[:, 1]
    return m.VMobject(stroke_color=YELLOW, stroke_width=3).set_points_as_corners(list(xyz(lat, lon, dz)) + [xyz(lat[0], lon[0], dz)])


def quads(latlon, size_deg, color, dz=0.02):
    p = np.asarray(latlon, float)
    h = size_deg / 2
    z = elev(p[:, 0], p[:, 1])
    corners = [xyz(p[:, 0] + a, p[:, 1] + b / COSL, dz, z_from=z) for a, b in ((-h, -h), (-h, h), (h, h), (h, -h))]
    base = np.arange(len(p))[:, None] * 4
    tri = np.concatenate([base + [0, 1, 2], base + [0, 2, 3]])
    col = np.tile(np.r_[m.ManimColor(color).to_rgb(), 1.0], (4 * len(p), 1))
    return m.MeshMobject(np.stack(corners, 1).reshape(-1, 3), tri, vertex_colors=col)


def pin(lat, lon, h, color, head=0.09, sw=3):
    foot = xyz(lat, lon)
    top = foot + [0, 0, h]
    return m.Group(m.Line(foot, top, color=color, stroke_width=sw), box3d((head, head, head), color, center=top))


def tag(text):
    t = label(text, 26, YELLOW)
    return m.VGroup(m.BackgroundRectangle(t, color=BG, fill_opacity=0.75, buff=0.08), t)


def key(text, col):
    return m.VGroup(m.Square(side_length=0.2, stroke_width=0, fill_color=col, fill_opacity=1), label(text, 22, INK)).arrange(m.RIGHT, buff=0.15)


class TerrainMap(Narrated, m.ThreeDScene):
    def construct(self):
        self.setup_look()
        cam = self.camera
        self.set_camera_orientation(phi=0, theta=-90 * DEG, zoom=0.8)
        land, line = terrain(), border()
        title = label("Uttarakhand", 30, YELLOW).to_corner(m.UL, buff=0.7)
        self.pin(title)
        self.line("[Let's put all of this on one map.] This is Uttarakhand, [with every hill and valley at its real height,] "
                  "measured from space by radar satellites.",
                  m.AnimationGroup(m.FadeIn(land), m.Create(line), m.FadeIn(title)),
                  m.AnimationGroup(cam.phi_tracker.animate(run_time=3.0).set_value(56 * DEG),
                                   cam.theta_tracker.animate(run_time=3.0).set_value(-104 * DEG),
                                   cam.zoom_tracker.animate(run_time=3.0).set_value(1.02),
                                   cam.frame.animate.move_to([-1.35, -0.25, 0])))  # map to the right, legend on the left
        self.remove(cam.frame)
        note = m.VGroup(label("heights: Copernicus elevation map,", 18, DIM), label("from radar satellites; drawn 10× taller", 18, DIM)) \
            .arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.08).to_corner(m.DL, buff=0.7).shift(0.6 * m.UP)
        self.pin(note)
        self.begin_ambient_camera_rotation(rate=0.008)
        low = m.Group(pin(LATS[LOW_I[0]], LONS[LOW_I[1]], 0.35, INK, 0.07))
        high = m.Group(pin(LATS[HIGH_I[0]], LONS[HIGH_I[1]], 0.35, INK, 0.07))
        lo_t = billboard(self, label("196 m", 24, INK), xyz(LATS[LOW_I[0]], LONS[LOW_I[1]], 0.6))
        hi_t = billboard(self, label("7,112 m", 24, INK), xyz(LATS[HIGH_I[0]], LONS[HIGH_I[1]], 0.6))
        self.line("It rises [from about two hundred metres in the southern plains] [to over seven thousand in the high Himalaya.]",
                  m.AnimationGroup(m.FadeIn(note), m.FadeIn(low), m.FadeIn(lo_t)), m.AnimationGroup(m.FadeIn(high), m.FadeIn(hi_t)))
        legend = m.VGroup(key("river gauges (7)", C_RIVER), key("fires (4,000 of 173,954)", C_FIRE), key("landslides (131)", C_SLIDE),
                          key("our hub's 3 nodes", YELLOW)).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.18)
        places = label("Rishikesh · Chamoli · Almora", 20, DIM)
        legend.next_to(title, m.DOWN, buff=0.35, aligned_edge=m.LEFT)
        self.pin(*legend)
        gauges = m.Group(*[pin(s["lat"], s["lon"], 0.45, C_RIVER) for s in R["map"]["stations"]])
        self.line("Our seven river gauges [sit down in the valleys,] where the rivers run.",
                  m.AnimationGroup(m.FadeOut(low), m.FadeOut(high), m.FadeOut(lo_t), m.FadeOut(hi_t), m.FadeIn(legend[0]),
                                   m.LaggedStart(*[m.FadeIn(g, shift=0.3 * m.OUT) for g in gauges], lag_ratio=0.15)))
        fires = quads(FP, 0.022, C_FIRE)
        nine = label("9 in 10 are below 2,000 m", 22, C_FIRE).next_to(legend, m.DOWN, buff=0.4, aligned_edge=m.LEFT)
        self.pin(nine)
        self.line("The fires: [a sample of four thousand detections.] [Nine in ten are below two thousand metres,] "
                  "in the forested lower hills, not the snowy north.",
                  m.AnimationGroup(m.FadeIn(legend[1]), m.FadeIn(fires)), m.FadeIn(nine))
        slides = quads(LS, 0.06, C_SLIDE, 0.03)
        mid = label("half between 1,300 and 2,500 m", 22, C_SLIDE).next_to(nine, m.DOWN, buff=0.15, aligned_edge=m.LEFT)
        self.pin(mid)
        self.line("The landslides: [all hundred and thirty-one from the catalog,] [half of them between thirteen hundred and twenty-five hundred metres up.]",
                  m.AnimationGroup(m.FadeIn(legend[2]), m.FadeIn(slides), m.FadeOut(nine)), m.FadeIn(mid))
        nodes = [pin(NODES[k][0], NODES[k][1], 1.1, YELLOW, 0.17, 5) for k in ("FLD1", "SLD2", "FIR3")]
        tags = [billboard(self, tag(t), xyz(NODES[k][0], NODES[k][1], 1.42))
                for k, t in (("FLD1", "flood"), ("SLD2", "landslide"), ("FIR3", "fire"))]
        places.next_to(legend, m.DOWN, buff=0.15, aligned_edge=m.LEFT).shift(0.35 * m.RIGHT)
        self.pin(places)
        self.line("And here are [the three nodes of our hub:] [the flood node at Rishikesh,] [the landslide node in Chamoli,] "
                  "[and the fire node near Almora.]",
                  m.AnimationGroup(m.FadeIn(legend[3]), m.FadeOut(mid), m.FadeIn(places)),
                  *[m.AnimationGroup(m.FadeIn(n, shift=0.4 * m.OUT), m.FadeIn(t)) for n, t in zip(nodes, tags)])
        self.wait(1.5)
        self.stop_ambient_camera_rotation()
        self.clear_all(0.8)
        self.wait(0.3)
