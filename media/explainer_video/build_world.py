"""The static world: valley terrain, river, village, forest, sensor nodes, relief centre, interiors.

Layout (metres, Z up). The river runs along X with centreline y = river_y(x).
d = y - river_y(x) is the signed distance from the river:
  |d| < 5   river bed            north d 8..32  village floor (street at d=13)
  d > 32    hill up to the relief centre / shelter at d~62
  d < -8    steep south slope: pine forest (fire zone x 25..60), landslide scar x -58..-36
"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, noise
from scene_lib import *

S_HOUSE = 3.0
NODE_SCALE = 5.0
SET_RELIEF = Vector((0, 4000, 0))   # relief-centre interior set
SET_HOME = Vector((0, 4200, 0))     # grandma's room set


def river_y(x):
    return 4.0 * math.sin(x / 40.0)


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


TERR = (28.0, 70.0, 30.0)   # terraces: x from, x to, d above


def _h(x, y):
    d = y - river_y(x)
    ad = abs(d)
    if ad < 5:
        base = -2.0
    elif ad < 8:
        base = -2.0 + 2.3 * smooth((ad - 5) / 3)
    elif d > 0:
        q = max(0.0, ad - 32)
        base = 0.3 + 0.03 * min(ad - 8, 24) + 0.012 * min(q, 68.0) ** 2 + 1.6 * max(0.0, q - 68)   # steep, not a wall
    else:
        base = 0.3 + 0.02 * min(ad - 8, 50) ** 2 + 0.6 * max(0.0, ad - 58)
    if d > 0 and x < -26:
        k = smooth((-x - 26) / 8) * smooth((80 + x) / 12)
        base += 0.02 * max(0.0, d - 27) ** 2 * k          # steep slope above the west houses
    if TERR[0] < x < TERR[1] and d > TERR[2]:
        hs = 1.4                                             # terraced fields on the east hill
        t = base / hs
        base = (math.floor(t) + smooth((t % 1 - 0.82) / 0.18)) * hs
        return base + 0.05 * noise.noise(Vector((x * 0.3, y * 0.3, 2.0)))
    n = noise.noise(Vector((x * 0.025, y * 0.025, 0.5)))
    if ad < 8:
        amp = 0.0
    elif d > 0 and ad < 34 and abs(x) < 70:
        amp = 0.25
    elif d > 0 and -30 < x < 50 and ad < 72:
        amp = 0.8          # hill path / shelter area stays walkable
    else:
        amp = 1.5 + 0.07 * (ad - 8)
    big = noise.noise(Vector((x * 0.007, y * 0.007, 3.0)))
    mount = max(0.0, ad - 75) * 0.35 * (1.0 + big)
    return base + n * amp + mount


# terrain grid, kept so heights can be looked up on the actual (faceted) surface
GX0, GX1, GY0, GY1, STEP = -270.0, 270.0, -230.0, 230.0, 2.5
NX = int((GX1 - GX0) / STEP) + 1
NY = int((GY1 - GY0) / STEP) + 1
_GRID = None


def grid():
    global _GRID
    if _GRID is None:
        _GRID = [[_h(GX0 + i * STEP, GY0 + j * STEP) for i in range(NX)] for j in range(NY)]
    return _GRID


def H(x, y):
    """Ground height on the terrain surface (bilinear on the grid)."""
    g = grid()
    fi = (x - GX0) / STEP
    fj = (y - GY0) / STEP
    i = max(0, min(NX - 2, int(fi)))
    j = max(0, min(NY - 2, int(fj)))
    u, v = fi - i, fj - j
    return (g[j][i] * (1 - u) * (1 - v) + g[j][i + 1] * u * (1 - v) +
            g[j + 1][i] * (1 - u) * v + g[j + 1][i + 1] * u * v)


def P(x, d, dz=0.0):
    """World point at x, distance d from the river, on the ground."""
    y = river_y(x) + d
    return Vector((x, y, H(x, y) + dz))


def TREELINE(x, y):
    return 125 + 20 * noise.noise(Vector((x * 0.01, y * 0.01, 6.0)))


def SNOWLINE(x, y):
    return 195 + 35 * noise.noise(Vector((x * 0.008, y * 0.008, 5.0)))


def nature_color(x, y, z, slope):
    """One palette for the whole landscape (near map and far ranges): meadow by the village, darker
    forest floor under the pines, alpine grass above the tree line, rock on steep ground, snow on top."""
    n = noise.noise(Vector((x * 0.05, y * 0.05, 7.0)))
    grass = Vector((0.20, 0.40, 0.13)).lerp(Vector((0.34, 0.52, 0.17)), 0.5 + 0.5 * n)
    floor = Vector((0.10, 0.22, 0.09)).lerp(Vector((0.16, 0.29, 0.11)), 0.5 + 0.5 * n)
    c3 = grass.lerp(floor, 0.7 * smooth((z - 25) / 60))
    tl = TREELINE(x, y)
    alpine = Vector((0.27, 0.31, 0.17)).lerp(Vector((0.33, 0.33, 0.22)), 0.5 + 0.5 * n)
    c3 = c3.lerp(alpine, smooth((z - tl + 8) / 16))
    rock = Vector((0.27, 0.26, 0.26)).lerp(Vector((0.33, 0.31, 0.29)), 0.5 + 0.5 * n)
    c3 = c3.lerp(rock, max(smooth((slope - 0.9) / 0.6), smooth((z - tl - 30) / 70)))
    sl = SNOWLINE(x, y)
    snow = smooth((z - sl) / 30) * (1.0 - 0.6 * smooth((slope - 1.3) / 0.6))   # rock shows on cliffs
    return c3.lerp(Vector((0.88, 0.90, 0.95)), snow)


def FAR_H(x, y):
    """Height of the far ranges: continues the border height of the detailed map, then rises gently
    into ridges; the valley floor keeps running along the river."""
    xc, yc = max(GX0, min(GX1, x)), max(GY0, min(GY1, y))
    if (xc, yc) == (x, y):
        return _h(x, y)
    base = _h(xc, yc)
    ox, oy = max(0.0, abs(x) - GX1), max(0.0, abs(y) - GY1)
    ad = abs(y - river_y(x))
    side = smooth((ad - 14) / 70)
    rise = 0.16 * oy + 0.07 * ox * side
    rn = 1.0 - abs(noise.noise(Vector((x * 0.004, y * 0.004, 9.0))))       # ridged noise
    ridges = 110 * rn * rn * smooth((ox + oy) / 350) * side
    return min(base + rise + ridges, 420.0)


# paths (used for ground colour, characters and keeping trees off them)
STREET = [P(x, 13).to_2d() for x in range(-45, 50, 5)]
HILL_PATH = [P(4.8, 16.5), P(5.0, 22), P(3, 30), P(-3, 37), P(6, 44), P(0, 50), P(10, 56), P(14, 59)]
TRUCK_PATH = [P(-20, 13), P(10, 13), P(26, 12), P(28, 8), P(28, -8), P(30, -12), P(34, -15)]
LANDSLIDE = (-54.0, -38.0, 30.0, 60.0)   # x0, x1, d0, d1 on the slope above the west houses
STATIONS = [P(6, 7.4), P(-35.0, 27.0), P(31, -14.0), P(-12, 14.6)]
FIRE_C = (42.0, -26.0)


def _dist_seg(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-9)))
    return (a + ab * t - p).length


def dist_poly(p, pts):
    p = p.to_2d()
    return min(_dist_seg(p, Vector(pts[i]).to_2d(), Vector(pts[i + 1]).to_2d()) for i in range(len(pts) - 1))


# ---------------------------------------------------------------------------------------------
def build_terrain(c):
    g = grid()
    me = bpy.data.meshes.new("terrain")
    verts = [(GX0 + i * STEP, GY0 + j * STEP, g[j][i]) for j in range(NY) for i in range(NX)]
    faces = [(j * NX + i, j * NX + i + 1, (j + 1) * NX + i + 1, (j + 1) * NX + i)
             for j in range(NY - 1) for i in range(NX - 1)]
    me.from_pydata(verts, [], faces)
    col = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    rnd = random.Random(3)
    cols = []
    for (x, y, z) in verts:
        d = y - river_y(x)
        ad = abs(d)
        gx = (H(x + 1, y) - H(x - 1, y)) / 2
        gy = (H(x, y + 1) - H(x, y - 1)) / 2
        slope = math.hypot(gx, gy)
        n = noise.noise(Vector((x * 0.05, y * 0.05, 7.0)))
        c3 = nature_color(x, y, z, slope)
        if ad < 7.5:
            c3 = Vector((0.42, 0.39, 0.33))
        if LANDSLIDE[0] - 3 < x < LANDSLIDE[1] + 3 and LANDSLIDE[2] - 6 < d < LANDSLIDE[3]:
            edge = min(x - LANDSLIDE[0] + 3, LANDSLIDE[1] + 3 - x, d - LANDSLIDE[2] + 6)
            c3 = c3.lerp(Vector((0.33, 0.23, 0.14)), smooth(edge / 4))
        if TERR[0] < x < TERR[1] and d > TERR[2] and z < 60:
            riser = (z / 1.4) % 1 > 0.8
            c3 = Vector((0.30, 0.27, 0.22)) if riser else Vector((0.36, 0.50, 0.16)).lerp(Vector((0.55, 0.52, 0.18)), 0.5 + 0.5 * n)
        p = Vector((x, y, z))
        if d > 6 and (dist_poly(p, STREET) < 2.6 or dist_poly(p, HILL_PATH) < 1.4):
            c3 = Vector((0.50, 0.40, 0.27))
        cols += [c3.x, c3.y, c3.z, 1.0]
    col.data.foreach_set("color", cols)
    o = mesh_obj("Terrain", me, c)
    m = bpy.data.materials.new("M_Terrain")
    m.use_nodes = True
    nt = m.node_tree
    a = nt.nodes.new("ShaderNodeVertexColor")
    a.layer_name = "Col"
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.95
    nt.links.new(a.outputs["Color"], b.inputs["Base Color"])
    me.materials.append(m)
    return o


def build_far(c):
    """Distant valley and mountain ranges around the detailed terrain, so no aerial shot sees the
    edge of the world. Same heights at the shared border, same palette and the same pines (build_forest)
    as the detailed map, coarser grid, smooth shading."""
    F, ST = 1800.0, 15.0
    n = int(2 * F / ST) + 1
    xs = [-F + i * ST for i in range(n)]
    ys = sorted(set(xs) | {-11.0, -7.5, -4.0, 4.0, 7.5, 11.0})   # extra rows so the far river bed shows
    ny = len(ys)

    def inner(x, y):
        return GX0 <= x <= GX1 and GY0 <= y <= GY1

    verts, faces, cols = [], [], []
    for y in ys:
        for x in xs:
            verts.append((x, y, FAR_H(x, y)))
    for j in range(ny - 1):
        for i in range(n - 1):
            if all(inner(xs[i + a], ys[j + b]) for a in (0, 1) for b in (0, 1)):
                continue
            faces.append((j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i))
    for (x, y, z) in verts:
        ad = abs(y - river_y(x))
        slope = math.hypot(FAR_H(x + 2, y) - FAR_H(x - 2, y), FAR_H(x, y + 2) - FAR_H(x, y - 2)) / 4
        c3 = nature_color(x, y, z, slope) if ad > 9 else Vector((0.42, 0.39, 0.33))
        cols += [c3.x, c3.y, c3.z, 1.0]
    me = bpy.data.meshes.new("far_terrain")
    me.from_pydata(verts, [], faces)
    col = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    col.data.foreach_set("color", cols)
    for poly in me.polygons:
        poly.use_smooth = True                       # 15 m facets would read as a different, faceted world
    o = mesh_obj("FarTerrain", me, c)
    o.data.materials.append(bpy.data.materials["M_Terrain"])
    o.visible_shadow = False
    return o


def build_water(c, scn):
    """One big water plane: at river level it only shows in the bed; raised, it floods the village."""
    o = prim("plane", "Water", c, loc=(0, 0, -0.8), scale=(540, 460, 1))  # keep: ripple scale assumes 540
    m = bpy.data.materials.new("M_Water")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.22
    info = nt.nodes.new("ShaderNodeObjectInfo")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(info.outputs["Location"], sep.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = -0.4
    mr.inputs["From Max"].default_value = 1.0
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (0.10, 0.32, 0.45, 1)
    mix.inputs["B"].default_value = (0.36, 0.27, 0.16, 1)
    nt.links.new(mr.outputs["Result"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])
    # flowing ripples, in world metres: streaks ~3 m long, ~0.8 m wide, drifting downstream at ~2 m/s
    # (the plane's object space spans +-1 over 1080 m, so mapping scale 1080/(noise scale * size) )
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    SX, SY = 1080 / (60 * 3.0), 1080 / (60 * 0.8)
    mp.inputs["Scale"].default_value = (SX, SY, 1)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.noise_dimensions = "4D"
    nz.inputs["Scale"].default_value = 60.0
    nz.inputs["Detail"].default_value = 3.0
    driver(nz.inputs["W"], "default_value", "frame*0.008")
    # mapping Location is added after Scale: 2 m/s = 2/30 m per frame -> (2/30)*SX/540 noise units
    driver(mp.inputs["Location"], "default_value", "frame*%.6f" % (2 / 30 * SX / 540), index=0)
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.25
    nt.links.new(nz.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    # foam: a faint glint on ripple crests (no big moving white patches)
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.66
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = (0.08, 0.08, 0.08, 1)
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    b.inputs["Emission Color"].default_value = (0.7, 0.85, 1.0, 1)
    nt.links.new(ramp.outputs["Color"], b.inputs["Emission Strength"])
    o.data.materials.append(m)
    far = prim("plane", "WaterFar", c, loc=(0, 0, -0.95), scale=(1800, 1800, 1))
    far.data.materials.append(m)
    return o


# ---------------------------------------------------------------------------------------------
# village
# ---------------------------------------------------------------------------------------------
HOUSES = [  # x, d, cells long, floors, faces street (+1 = door toward +y)
    (-30, 9.8, 2, 1, +1), (-21, 9.8, 2, 2, +1), (-12, 9.8, 1, 1, +1), (-4, 9.8, 2, 1, +1),
    (12, 9.8, 2, 2, +1), (21, 9.8, 1, 1, +1),
    (-34, 18, 2, 2, -1), (-24, 18, 1, 1, -1), (-15, 18, 2, 1, -1), (-1, 18.5, 2, 2, -1),
    (9, 18, 1, 1, -1), (17, 18.5, 2, 1, -1), (28, 18, 2, 2, -1),
]
WINDOWS = []      # glow planes (keyed later)
DOORS = []        # (world point in front of each door, facing direction)


def window_glow_mat():
    m = bpy.data.materials.get("M_WindowGlow")
    if m:
        return m
    m = bpy.data.materials.new("M_WindowGlow")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1.0, 0.62, 0.25, 1)
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_type = "OBJECT"
    at.attribute_name = "glow"
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = 10.0
    nt.links.new(at.outputs["Fac"], mul.inputs[0])
    nt.links.new(mul.outputs[0], em.inputs["Strength"])
    dark = nt.nodes.new("ShaderNodeBsdfPrincipled")
    dark.inputs["Base Color"].default_value = (0.05, 0.06, 0.08, 1)
    dark.inputs["Roughness"].default_value = 0.2
    add = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(dark.outputs[0], add.inputs[0])
    nt.links.new(em.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], out.inputs["Surface"])
    return m


def house(c, x, d, L, floors, facing, stone=False, S=S_HOUSE, name="House"):
    p = P(x, d)
    # ground under the footprint can slope a little: sit on the lowest corner
    zs = [P(x + dx, d + dd).z for dx in (-L * S / 2, L * S / 2) for dd in (-S / 2, S / 2)]
    root = empty(name, (p.x, p.y, min(zs) - 0.05), c)
    root.rotation_euler.z = 0.0 if facing < 0 else math.pi
    kind = "wall" if stone else "wall-wood"
    rnd = random.Random(int(x * 7 + d))
    for f in range(floors):
        for i in range(L):
            cx = (i - (L - 1) / 2)
            edges = [(-math.pi / 2, "front"), (math.pi / 2, "back")]
            if i == 0:
                edges.append((math.pi, "end"))
            if i == L - 1:
                edges.append((0.0, "end"))
            for rz, side in edges:
                if side == "front" and f == 0 and i == L // 2:
                    piece = kind + "-door"
                elif side in ("front", "end") or (side == "back" and rnd.random() < 0.5):
                    piece = kind + ("-window-glass" if stone else "-window-shutters")
                else:
                    piece = kind
                o = inst(town(piece), f"{name}_{piece}", c, scale=1.0)
                o.parent = root
                o.location = (cx, 0, f)
                o.rotation_euler.z = rz
                if "window" in piece:
                    g = prim("plane", f"{name}_glow", c, mat=window_glow_mat(),
                             loc=(0.505, 0, 0.55), rot=(0, math.pi / 2, 0), scale=(0.34, 0.3, 1))
                    g.parent = o
                    g["glow"] = 0.0
                    WINDOWS.append(g)
                if piece.endswith("-door"):
                    dvec = Vector((0, -1, 0)) if facing < 0 else Vector((0, 1, 0))
                    DOORS.append((p + Vector((cx * S * (-1 if facing > 0 else 1), 0, 0)) + dvec * S * 0.9, dvec))
    for i in range(L):
        r = inst(town("roof-gable"), f"{name}_roof", c)
        r.parent = root
        r.location = (i - (L - 1) / 2, 0, floors)
        r.rotation_euler.z = 0.0
    root.scale = (S,) * 3
    return root


def build_village(c):
    for k, (x, d, L, fl, fc) in enumerate(HOUSES):
        house(c, x, d, L, fl, fc, stone=(k % 4 == 3), name=f"House{k:02d}")
    lamps = []
    for x in (-26, -8, 6, 20):
        p = P(x, 15.2)
        inst(town("lantern"), "Lantern", c, loc=p, scale=1.6)
        L = bpy.data.lights.new("lamp", "POINT")
        L.energy = 320
        L.color = (1.0, 0.62, 0.32)
        L.shadow_soft_size = 0.3
        lo = bpy.data.objects.new("LampLight", L)
        lo.location = p + Vector((0, 0, 2.3))
        c.objects.link(lo)
        lamps.append(lo)
    for x, d, n in ((-36, 22, "fence"), (-30, 22, "fence"), (24, 23, "fence")):
        inst(town(n), "Fence", c, loc=P(x, d), scale=S_HOUSE)
    inst(town("stall-red"), "Stall", c, loc=P(-8, 16.4), rot_z=math.pi, scale=2.2)
    cart = inst(town("cart"), "Cart", c, loc=P(2, 11.2), rot_z=math.pi / 2 + 0.2, scale=1.7)
    for i, (x, d) in enumerate([(-38, 26), (32, 25), (-18, 27), (16, 28), (-44, 12), (40, 14)]):
        inst(qnat("CommonTree_%d" % (i % 5 + 1)), "VillageTree", c, loc=P(x, d, -0.2), rot_z=i, scale=0.8)
    for i in range(40):
        rnd = random.Random(i)
        x, d = rnd.uniform(-45, 45), rnd.uniform(8.5, 30)
        if dist_poly(P(x, d), STREET) < 3:
            continue
        inst(qnat(rnd.choice(["Bush_Common", "Grass_Common_Tall", "Plant_1"])),
             "Plant", c, loc=P(x, d, -0.05), rot_z=rnd.uniform(0, 6), scale=rnd.uniform(0.7, 1.2))
    # prayer flags across the street, over the bridge and up to the shrine
    for xs, d0, d1, z in ((-6.5, 10.5, 17.5, 5.4), (8.5, 10.5, 17.0, 5.0), (-25.5, 10.5, 17.5, 6.0)):
        prayer_flags(c, P(xs, d0, z), P(xs, d1, z), 14, 0.5)
    prayer_flags(c, P(26.4, -9, 3.6) * 1 + Vector((0, 0, 0)), P(26.4, 9, 3.6), 22, 0.7)
    prayer_flags(c, P(29.6, -9, 3.6), P(29.6, 9, 3.6), 22, 0.7)
    # small stone shrine by the bridge
    sp = P(35, 12)
    for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        inst(town("pillar-stone"), "Shrine", c, loc=sp + Vector((dx * 1.1, dy * 1.1, 0)), scale=1.4)
    inst(town("roof-point"), "ShrineRoof", c, loc=sp + Vector((0, 0, 1.4 * 1.0)), scale=3.0)
    inst(town("lantern"), "ShrineLamp", c, loc=sp + Vector((0, -1.8, 0)), scale=1.2)
    Ls = bpy.data.lights.new("shrine", "POINT")
    Ls.energy = 150
    Ls.color = (1, 0.6, 0.3)
    lso = bpy.data.objects.new("ShrineLight", Ls)
    lso.location = sp + Vector((0, 0, 1.6))
    c.objects.link(lso)
    prim("cyl", "ShrinePole", c, loc=sp + Vector((2.2, 0, 2.5)), scale=(0.06, 0.06, 5), mat=mat_basic("M_wood", (0.3, 0.2, 0.1), 0.8))
    fl = prim("plane", "ShrineFlag", c, loc=sp + Vector((2.7, 0, 4.6)), rot=(math.radians(90), 0, 0), scale=(1.0, 0.6, 1),
              mat=mat_basic("M_saffron", (1.0, 0.45, 0.05), 0.7))
    key(fl, "rotation_euler", 1)
    add_noise(fl, "rotation_euler", 0.3, 5.0)
    # firewood stacks and village clutter
    for x, d in ((-28, 21.5), (-10, 21.8), (14, 21.6), (24, 7.6), (-36, 7.8)):
        inst(knat("log_stack"), "Logs", c, loc=P(x, d), rot_z=1.57, scale=2.4)
    for x, d in ((-20, 21.5), (4, 21.8), (-30, 7.8)):
        inst(knat("pot_large"), "Pot", c, loc=P(x, d), scale=2.0)
    # wooden bridge to the south bank (the fire crew crosses it)
    bx = 28.0
    for k in range(-5, 6):
        d = k * 2.0
        p = P(bx, d)
        z = 0.55
        inst(knat("bridge_wood"), "Bridge", c, loc=(bx, river_y(bx) + d, z), rot_z=math.pi / 2, scale=2.0)
    return cart, lamps


# ---------------------------------------------------------------------------------------------
# forest
# ---------------------------------------------------------------------------------------------
TREES = []  # (obj, world pos)
# Kenney low-poly pines: opaque flat-shaded, ~10x cheaper to render than textured needle cards
PINES = ["tree_pineTallA", "tree_pineTallB", "tree_pineTallC", "tree_pineTallD", "tree_pineRoundA",
         "tree_pineRoundC", "tree_pineRoundE", "tree_pineDefaultA", "tree_pineDefaultB"]


def build_forest(c, scn):
    """Scatter pines, then instance them all from ONE object with geometry nodes; the instances sway
    with a per-tree noise wind (amplitude from scene["wind"]), which costs almost nothing to render."""
    rnd = random.Random(11)
    occupied = {}
    cell = 4.5

    def free(p, r):
        k = (int(p.x // cell), int(p.y // cell))
        for i in range(-1, 2):
            for j in range(-1, 2):
                for q in occupied.get((k[0] + i, k[1] + j), []):
                    if (q - p).length < r:
                        return False
        occupied.setdefault(k, []).append(p)
        return True

    for kind in PINES:
        for m in load_glb(knat(kind)).data.materials:
            b = m.node_tree.nodes.get("Principled BSDF") if m.use_nodes else None
            if b and "leaf" in m.name.lower():
                b.inputs["Base Color"].default_value = (0.07, 0.24, 0.10, 1)
            elif b and "wood" in m.name.lower():
                b.inputs["Base Color"].default_value = (0.25, 0.15, 0.08, 1)
    pts = []
    for _ in range(34000):
        x = rnd.uniform(GX0 + 2, GX1 - 2)
        y = rnd.uniform(GY0 + 2, GY1 - 2)
        d = y - river_y(x)
        z = H(x, y)
        p = Vector((x, y, z))
        if abs(d) < 9.5 or z > TREELINE(x, y):
            continue
        if d > 0:
            if d < 36 and abs(x) < 70:
                continue
            if dist_poly(p, HILL_PATH) < 5 or (p - P(16, 62)).length < 16:
                continue
            if -14 < x < 32 and d < 62:
                continue
            if LANDSLIDE[0] - 4 < x < LANDSLIDE[1] + 4 and d < LANDSLIDE[3] + 4:
                continue
            if TERR[0] - 2 < x < TERR[1] + 2 and d > TERR[2] - 2 and z < 60:
                continue
            if rnd.random() < 0.45:
                continue
        elif dist_poly(p, TRUCK_PATH) < 4:
            continue
        if any((p.to_2d() - q.to_2d()).length < 10 for q in STATIONS):
            continue
        if not free(p, 4.2):
            continue
        k = rnd.randrange(len(PINES))
        sc = rnd.uniform(4.2, 6.2)
        pts.append((p - Vector((0, 0, 0.1)), k, sc, rnd.uniform(0, 6.3)))
        TREES.append((p, sc))
    # the far ranges get the same pines up to the same tree line (jittered grid, no spacing checks)
    FS = 8.0
    for gy in range(int(-800 / FS), int(800 / FS) + 1):
        for gx in range(int(-1000 / FS), int(1000 / FS) + 1):
            x, y = gx * FS + rnd.uniform(-3, 3), gy * FS + rnd.uniform(-3, 3)
            if GX0 < x < GX1 and GY0 < y < GY1:
                continue
            z = FAR_H(x, y)
            if abs(y - river_y(x)) < 14 or z > TREELINE(x, y) or rnd.random() < 0.4:
                continue
            pts.append((Vector((x, y, z - 1.0)), rnd.randrange(len(PINES)), rnd.uniform(4.6, 7.0), rnd.uniform(0, 6.3)))
    # library collection with one object per pine kind (instanced, never rendered itself)
    lib = bpy.data.collections.new("PineLib")
    scn.collection.children.link(lib)
    for i, kind in enumerate(PINES):
        o = bpy.data.objects.new(f"PL_{i:02d}", load_glb(knat(kind)).data)
        lib.objects.link(o)
    bpy.context.view_layer.layer_collection.children["PineLib"].exclude = True
    me = bpy.data.meshes.new("forest_points")
    me.from_pydata([p for p, *_ in pts], [], [])
    for nm, typ, vals in (("kind", "INT", [k for _, k, _, _ in pts]), ("tscale", "FLOAT", [s for *_, s, _ in pts]),
                          ("trot", "FLOAT", [r for *_, r in pts])):
        at = me.attributes.new(nm, typ, "POINT")
        at.data.foreach_set("value", vals)
    forest = mesh_obj("Forest", me, c)
    ng = bpy.data.node_groups.new("ForestWind", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N, Lk = ng.nodes, ng.links.new
    gi, go = N.new("NodeGroupInput"), N.new("NodeGroupOutput")
    ci = N.new("GeometryNodeCollectionInfo")
    ci.inputs["Collection"].default_value = lib
    ci.inputs["Separate Children"].default_value = True
    ci.inputs["Reset Children"].default_value = True
    iop = N.new("GeometryNodeInstanceOnPoints")
    iop.inputs["Pick Instance"].default_value = True

    def attr(name, typ):
        a = N.new("GeometryNodeInputNamedAttribute")
        a.data_type = typ
        a.inputs["Name"].default_value = name
        return a.outputs["Attribute"]
    rz = N.new("ShaderNodeCombineXYZ")
    Lk(attr("trot", "FLOAT"), rz.inputs["Z"])
    Lk(gi.outputs[0], iop.inputs["Points"])
    Lk(ci.outputs[0], iop.inputs["Instance"])
    Lk(attr("kind", "INT"), iop.inputs["Instance Index"])
    Lk(rz.outputs[0], iop.inputs["Rotation"])
    Lk(attr("tscale", "FLOAT"), iop.inputs["Scale"])
    pos = N.new("GeometryNodeInputPosition")
    tm = N.new("GeometryNodeInputSceneTime")
    nz = N.new("ShaderNodeTexNoise")
    nz.noise_dimensions = "4D"
    nz.inputs["Scale"].default_value = 0.05
    nz.inputs["Detail"].default_value = 1.0
    mul = N.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = 0.45
    Lk(tm.outputs["Seconds"], mul.inputs[0])
    Lk(mul.outputs[0], nz.inputs["W"])
    Lk(pos.outputs[0], nz.inputs["Vector"])
    sep = N.new("ShaderNodeSeparateXYZ")
    Lk(nz.outputs["Color"], sep.inputs[0])
    amp = N.new("ShaderNodeValue")
    amp.outputs[0].default_value = 0.04
    driver(amp.outputs[0], "default_value", "0.025 + 0.07 * w", vars=[("w", "SCENE", scn, '["wind"]')])
    comb = N.new("ShaderNodeCombineXYZ")
    for axis in ("X", "Y"):
        sb = N.new("ShaderNodeMath")
        sb.operation = "SUBTRACT"
        sb.inputs[1].default_value = 0.5
        Lk(sep.outputs[axis], sb.inputs[0])
        m2 = N.new("ShaderNodeMath")
        m2.operation = "MULTIPLY"
        Lk(sb.outputs[0], m2.inputs[0])
        Lk(amp.outputs[0], m2.inputs[1])
        m3 = N.new("ShaderNodeMath")
        m3.operation = "MULTIPLY"
        m3.inputs[1].default_value = 3.0
        Lk(m2.outputs[0], m3.inputs[0])
        Lk(m3.outputs[0], comb.inputs[axis])
    ri = N.new("GeometryNodeRotateInstances")
    ri.inputs["Local Space"].default_value = True
    Lk(iop.outputs[0], ri.inputs["Instances"])
    Lk(comb.outputs[0], ri.inputs["Rotation"])
    Lk(ri.outputs[0], go.inputs[0])
    md = forest.modifiers.new("wind", "NODES")
    md.node_group = ng
    # river rocks with foam
    for i in range(14):
        x = rnd.uniform(-60, 60)
        inst(qnat("Rock_Medium_%d" % (i % 3 + 1)), "RiverRock", c, loc=P(x, rnd.uniform(-3.5, 3.5), 0.6),
             rot_z=rnd.uniform(0, 6), scale=rnd.uniform(0.4, 0.8))
    for i in range(30):
        x, d = rnd.uniform(-200, 200), -rnd.uniform(9, 40)
        inst(qnat("Rock_Medium_%d" % (i % 3 + 1)), "Rock", c, loc=P(x, d, 0.1), rot_z=i, scale=rnd.uniform(0.4, 1.0))
    return forest


SLIDE = {}


def build_slide(c):
    """Rocks, dirt clods, uprooted pines and a mud sheet on the slope above the west houses."""
    rnd = random.Random(21)
    x0, x1, d0, d1 = LANDSLIDE
    rocks, clods, trees = [], [], []
    m_dirt = mat_basic("M_dirt", (0.30, 0.20, 0.11), 0.95)
    for i in range(26):
        x, d = rnd.uniform(x0 + 2, x1 - 2), rnd.uniform(d0 + 8, d1 - 2)
        rocks.append(inst(qnat("Rock_Medium_%d" % (i % 3 + 1)), "SlideRock", c, loc=P(x, d, 0.3),
                          rot_z=rnd.uniform(0, 6), scale=rnd.uniform(0.5, 1.3)))
    for i in range(45):
        x, d = rnd.uniform(x0 + 1, x1 - 1), rnd.uniform(d0 + 6, d1 - 2)
        clods.append(prim("ico", "Clod", c, loc=P(x, d, 0.2), scale=(rnd.uniform(0.6, 1.6),) * 3, mat=m_dirt, sub=1))
    for i in range(8):
        x, d = rnd.uniform(x0 + 2, x1 - 2), rnd.uniform(d0 + 12, d1 - 2)
        trees.append(inst(knat(rnd.choice(PINES)), "SlidePine", c, loc=P(x, d, -0.1), rot_z=rnd.uniform(0, 6),
                          scale=rnd.uniform(4.5, 5.5)))
    # mud sheet: shape key from "bunched at the top" to "spread down to the houses"
    nx, nd = 14, 22
    me = bpy.data.meshes.new("mud")
    full, top = [], []
    for j in range(nd + 1):
        for i in range(nx + 1):
            x = x0 + (x1 - x0) * i / nx
            d = (d1 - 2) - ((d1 - 2) - 17.5) * j / nd
            full.append(P(x, d, 0.25 + 0.5 * math.sin(math.pi * i / nx)))
            dt = (d1 - 2) - ((d1 - 2) - (d1 - 8)) * j / nd
            top.append(P(x, dt, 0.25 + 0.3 * math.sin(math.pi * i / nx)))
    faces = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i)
             for j in range(nd) for i in range(nx)]
    me.from_pydata(top, [], faces)
    mud = mesh_obj("Mud", me, c)
    mud.data.materials.append(mat_basic("M_mud", (0.22, 0.14, 0.07), 0.25))
    mud.shape_key_add(name="Basis")
    sk = mud.shape_key_add(name="spread")
    for v, p in zip(sk.data, full):
        v.co = p
    SLIDE.update(rocks=rocks, clods=clods, trees=trees, mud=mud, key=sk)
    return SLIDE


def build_haze(c, scn):
    """Soft smoke cards drifting through the village (the pollution beat)."""
    m = bpy.data.materials.new("M_Haze")
    m.use_nodes = True
    m.surface_render_method = "BLENDED"
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.12, 0.12, 0.25)
    driver(mp.inputs["Location"], "default_value", "frame*0.004", index=0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 2.5
    nz.inputs["Detail"].default_value = 4.0
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[1].position = 0.8
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    # fade the card's edges (object-space gradient)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    edge = nt.nodes.new("ShaderNodeMath")
    edge.operation = "PINGPONG"
    edge.inputs[1].default_value = 0.5
    nt.links.new(sep.outputs["Y"], edge.inputs[0])
    val = nt.nodes.new("ShaderNodeValue")
    driver(val.outputs[0], "default_value", "haze*0.95", vars=[("haze", "SCENE", scn, '["haze"]')])
    m1 = nt.nodes.new("ShaderNodeMath")
    m1.operation = "MULTIPLY"
    nt.links.new(ramp.outputs["Color"], m1.inputs[0])
    nt.links.new(edge.outputs[0], m1.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath")
    m2.operation = "MULTIPLY"
    nt.links.new(m1.outputs[0], m2.inputs[0])
    nt.links.new(val.outputs[0], m2.inputs[1])
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.50, 0.45, 0.38, 1)
    em.inputs["Strength"].default_value = 0.7
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(m2.outputs[0], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    rnd = random.Random(9)
    cards = []
    for i in range(34):
        x, d = rnd.uniform(-45, 35), rnd.uniform(6, 30) if i % 2 else rnd.uniform(11.5, 15)
        o = prim("plane", "Haze", c, loc=P(x, d, 2.6), rot=(math.radians(90), 0, rnd.uniform(0, 3.14)),
                 scale=(rnd.uniform(18, 30), rnd.uniform(5, 7), 1), mat=m)
        o.visible_shadow = False
        cards.append(o)
    return cards


def prayer_flags(c, a, b, n=16, sag=0.6):
    cols = [(0.1, 0.3, 0.9), (0.95, 0.95, 0.95), (0.85, 0.1, 0.1), (0.1, 0.6, 0.2), (0.95, 0.8, 0.1)]
    a, b = Vector(a), Vector(b)
    cu = bpy.data.curves.new("flagline", "CURVE")
    cu.dimensions = "3D"
    sp = cu.splines.new("POLY")
    sp.points.add(n)
    flags = []
    for i in range(n + 1):
        t = i / n
        p = a.lerp(b, t) - Vector((0, 0, sag * 4 * t * (1 - t)))
        sp.points[i].co = (*p, 1)
        if 0 < i < n:
            f = prim("plane", "Flag", c, loc=p - Vector((0, 0, 0.22)), scale=(0.34, 0.42, 1),
                     mat=mat_basic(f"M_flag{i % 5}", cols[i % 5], 0.8))
            dv = b - a
            f.rotation_euler = (math.radians(90), 0, math.atan2(dv.y, dv.x))
            key(f, "rotation_euler", 1)
            add_noise(f, "rotation_euler", 0.25, 6.0)
            flags.append(f)
    cu.bevel_depth = 0.012
    o = bpy.data.objects.new("FlagLine", cu)
    c.objects.link(o)
    return flags


# ---------------------------------------------------------------------------------------------
# sensor nodes (our real enclosure STLs)
# ---------------------------------------------------------------------------------------------
NODE_COL = {"FLD1": (0.15, 0.65, 1.0), "SLD2": (0.95, 0.6, 0.15), "FIR3": (1.0, 0.3, 0.15), "POL4": (0.7, 0.4, 1.0)}
POD = {"FLD1": "SN_Pod_Flood_FLD1", "SLD2": "SN_Pod_Landslide_SLD2", "FIR3": "SN_Pod_Fire_FIR3", "POL4": "SN_Pod_Pollution_POL4"}


def node_assembly(kind, c):
    """Returns (root empty, led object). Root origin = back of the box at mid height; front faces -Y."""
    m_box = mat_basic("M_ASA", (0.80, 0.81, 0.82), 0.45)
    m_pod = mat_basic("M_ASA_dark", (0.33, 0.34, 0.36), 0.5)
    m_blk = mat_basic("M_black", (0.03, 0.03, 0.03), 0.4)
    root = empty(f"Node_{kind}", c=c, size=0.2)
    asm = empty(f"Node_{kind}_asm", c=c, size=0.1)
    asm.parent = root
    asm.rotation_euler.x = math.radians(90)
    asm.location = (0, 0, -0.08)
    parts = [("SN_Base", (0, 0, 0), m_box), ("SN_Lid", (0.021, 0, 0.052), m_box),
             (POD[kind], (0.021, -0.056, 0), m_pod),
             # rails as in the CAD assembly (y = +-EAR_Y = 60 mm from the box centre, pads touching the back),
             # converted to the STLs' positive-space frames: rail (77,12,4) vs base (76,82.5,0)
             ("SN_PoleRail", (-0.001, 0.0105, -0.015), m_blk), ("SN_PoleRail", (-0.001, 0.1305, -0.015), m_blk)]
    for nm, off, mt in parts:
        src = load_stl(nm)
        if not src.data.materials:
            src.data.materials.append(mt)
        o = bpy.data.objects.new(f"{kind}_{nm}", src.data)
        c.objects.link(o)
        o.parent = asm
        o.location = (off[0] - 0.076, off[1], off[2])
        o.material_slots[0].link = "OBJECT"
        o.material_slots[0].material = mt
    # antenna (bought part, as in the CAD render); the solar panel sits on the pole top (build_nodes)
    ant = prim("cyl", f"{kind}_antenna", c, loc=(0.0, 0.25, 0.026), scale=(0.008, 0.008, 0.17), mat=m_blk)
    ant.rotation_euler.x = math.radians(-90)
    ant.parent = asm
    led = prim("ico", f"{kind}_led", c, loc=(0.04, 0.152, 0.064), scale=(0.008,) * 3,
               mat=mat_emit(f"M_led_{kind}", (0.2, 1.0, 0.3), 30))
    led.parent = asm
    tag = text3d(f"{kind}_tag", kind, c, loc=(0, 0.028, 0.0625), rot=(0, 0, 0), size=0.014,
                 mat=mat_basic("M_tagtext", (0.02, 0.02, 0.02), 0.5))
    tag.parent = asm
    root.scale = (NODE_SCALE,) * 3
    return root, led


NODES = {}


def build_nodes(c):
    m_pole = mat_basic("M_pole", (0.42, 0.43, 0.45), 0.5, metal=0.6)
    specs = {
        "FLD1": dict(p=P(6, 7.4), face=0.0, h=4.6, arm=2.6),
        "SLD2": dict(p=P(-35.0, 27.0), face=math.radians(-25), h=3.0),
        "FIR3": dict(p=P(31, -14.0), face=math.radians(200), h=3.6),
        "POL4": dict(p=P(-12, 14.6), face=0.0, h=4.0),
    }
    for kind, s in specs.items():
        base = empty(f"Station_{kind}", s["p"], c)
        base.rotation_euler.z = s["face"]
        pole = prim("cyl", f"Pole_{kind}", c, loc=(0, 0, s["h"] / 2), scale=(0.16, 0.16, s["h"]), mat=m_pole)
        pole.parent = base
        node, led = node_assembly(kind, c)
        node.parent = base
        S = NODE_SCALE
        if kind == "FLD1":
            # horizontal arm reaching over the river; node hangs at the end looking down
            arm = prim("cube", "FLD1_arm", c, loc=(0, -s["arm"] / 2, s["h"] - 0.1), scale=(0.12, s["arm"], 0.12), mat=m_pole)
            arm.parent = base
            node.location = (0, -s["arm"], s["h"] - 0.95)
            top = s["h"] - 0.95 + 0.085 * S                  # box top
            rod = prim("cyl", "FLD1_hanger", c, loc=(0, -s["arm"] + 0.05, (top + s["h"] - 0.1) / 2),
                       scale=(0.05, 0.05, s["h"] - 0.1 - top), mat=m_pole)
            rod.parent = base
        else:
            # box back sits on the pole; the two rails are held by pipe clamps round the pole
            node.location = (0, -0.075 - 0.016 * S + 0.02, s["h"] - 1.0)
            for zr in (0.0225, 0.1425):                       # rail centres along the box (STL metres)
                z = s["h"] - 1.0 + (zr - 0.08) * S
                band = prim("torus", f"Clamp_{kind}", c, loc=(0, 0, z), scale=(1, 1, 1), mat=m_pole,
                            R=0.088, r=0.014, seg=24, rs=6)
                band.scale = (1, 1, 2.2)
                band.parent = base
        # solar panel on a bracket at the pole top, tilted toward the front
        m_sol = mat_basic("M_solar", (0.04, 0.10, 0.35), 0.15, metal=0.3)
        m_frame = mat_basic("M_solar_frame", (0.75, 0.76, 0.78), 0.35, metal=0.7)
        brk = prim("cube", f"SolarBracket_{kind}", c, loc=(0, 0, s["h"] + 0.06), scale=(0.1, 0.1, 0.14), mat=m_frame)
        brk.parent = base
        pan = prim("cube", f"Solar_{kind}", c, loc=(0, -0.05, s["h"] + 0.17), rot=(math.radians(35), 0, 0),
                   scale=(0.62, 0.46, 0.025), mat=m_frame)
        pan.parent = base
        cells = prim("cube", f"SolarCells_{kind}", c, loc=(0, 0, 0.6), scale=(0.94, 0.92, 0.5), mat=m_sol)
        cells.parent = pan
        NODES[kind] = dict(station=base, node=node, led=led, pole=pole, top=s["p"] + Vector((0, 0, s["h"])))
    return NODES


# ---------------------------------------------------------------------------------------------
# relief centre (on the hill, also the shelter) + siren pole
# ---------------------------------------------------------------------------------------------
RELIEF = {}


def build_relief(c):
    p = P(16, 62)
    root = house(c, 16, 62, 4, 1, -1, stone=True, S=4.0, name="Relief")
    mast_base = p + Vector((10, 2, 0))
    m_mast = mat_basic("M_mast", (0.75, 0.76, 0.78), 0.4, metal=0.7)
    mast = prim("cyl", "Mast", c, loc=mast_base + Vector((0, 0, 9)), scale=(0.35, 0.35, 18), mat=m_mast, seg=8)
    for k in range(4):
        prim("cube", "MastBar", c, loc=mast_base + Vector((0, 0, 6 + k * 3.5)), scale=(2.4, 0.12, 0.12), mat=m_mast)
    beacon = prim("ico", "MastBeacon", c, loc=mast_base + Vector((0, 0, 18.3)), scale=(0.6,) * 3,
                  mat=mat_emit("M_beacon", (1, 0.1, 0.05), 25))
    sign = text3d("ReliefSign", "RELIEF CENTRE", c, loc=p + Vector((0, -2.2, 4.6)), size=0.9,
                  mat=mat_emit("M_sign", (1.0, 0.85, 0.3), 4))
    for i in range(3):
        inst(town("lantern"), "ReliefLamp", c, loc=p + Vector((-6 + 6 * i, -3.5, 0)), scale=1.6)
    L = bpy.data.lights.new("relief_light", "AREA")
    L.energy = 2500
    L.size = 8
    L.color = (1, 0.8, 0.6)
    lo = bpy.data.objects.new("ReliefLight", L)
    lo.location = p + Vector((0, -8, 7))
    lo.rotation_euler = (math.radians(50), 0, 0)
    c.objects.link(lo)
    RELIEF.update(p=p, mast_top=mast_base + Vector((0, 0, 18)), root=root)
    return RELIEF


SIREN = {}


def build_siren(c):
    p = P(4, 15.2)
    m_pole = mat_basic("M_pole", (0.42, 0.43, 0.45), 0.5, metal=0.6)
    prim("cyl", "SirenPole", c, loc=p + Vector((0, 0, 3.5)), scale=(0.2, 0.2, 7), mat=m_pole)
    horns = []
    for k, a in enumerate((0, math.pi / 2, math.pi, 3 * math.pi / 2)):
        h = prim("cone", "SirenHorn", c, loc=p + Vector((math.cos(a) * 0.5, math.sin(a) * 0.5, 6.6)),
                 rot=(0, math.pi / 2, a), scale=(0.7, 0.7, 0.9), mat=mat_basic("M_horn", (0.85, 0.85, 0.8), 0.4), r2=0.12)
    lights = []
    for k, col in enumerate(((1, 0.05, 0.05), (0.1, 0.3, 1))):
        b = prim("ico", f"SirenLamp{k}", c, loc=p + Vector((0, 0, 7.3 + 0.45 * k)), scale=(0.35,) * 3,
                 mat=mat_emit(f"M_siren{k}", col, 0.0))
        L = bpy.data.lights.new(f"siren{k}", "POINT")
        L.energy = 0
        L.color = col
        lo = bpy.data.objects.new(f"SirenLight{k}", L)
        lo.location = b.location + Vector((0, -0.6, 0))
        c.objects.link(lo)
        lights.append((b, lo))
    SIREN.update(p=p, lights=lights)
    return SIREN


# ---------------------------------------------------------------------------------------------
# interiors
# ---------------------------------------------------------------------------------------------
def build_relief_interior(c):
    o = SET_RELIEF
    wall = mat_basic("M_intwall", (0.16, 0.19, 0.24), 0.8)
    floor = mat_basic("M_intfloor", (0.10, 0.11, 0.13), 0.6)
    prim("plane", "R_floor", c, loc=o, scale=(16, 12, 1), mat=floor)
    prim("cube", "R_back", c, loc=o + Vector((0, 5, 3)), scale=(16, 0.2, 6), mat=wall)
    prim("cube", "R_left", c, loc=o + Vector((-6, 0, 3)), scale=(0.2, 12, 6), mat=wall)
    prim("cube", "R_right", c, loc=o + Vector((6, 0, 3)), scale=(0.2, 12, 6), mat=wall)
    prim("cube", "R_ceiling", c, loc=o + Vector((0, 0, 6)), scale=(16, 12, 0.2), mat=wall)
    screens = {}
    for nm, img, loc, sc, crop in (("main", "dashboard_executive_overview.png", (0, 4.85, 3.1), 4.6, 0.075),
                                   ("left", "dashboard_live_telemetry.png", (-3.9, 4.6, 2.6), 2.4, 0.075),
                                   ("right", "dashboard_3d_terrain_topo.png", (3.9, 4.6, 2.6), 2.4, 0.0)):
        mt, im = mat_image(f"M_screen_{nm}", f"{IMG}/{img}", 0.5, crop_top=crop)
        asp = im.size[0] / max(1, im.size[1] * (1 - crop))
        s = prim("plane", f"Screen_{nm}", c, loc=o + Vector(loc), rot=(math.radians(90), 0, 0),
                 scale=(sc * asp, sc, 1), mat=mt)
        if nm != "main":
            s.rotation_euler.z = math.radians(18 if nm == "left" else -18)
        prim("cube", f"Bezel_{nm}", c, loc=s.location + Vector((0, 0.05, 0)), rot=s.rotation_euler,
             scale=(sc * asp + 0.15, 0.06, sc + 0.15), mat=mat_basic("M_black", (0.03, 0.03, 0.03), 0.4)) \
            .rotation_euler = (0, 0, s.rotation_euler.z)
        screens[nm] = s
    desk = prim("cube", "Desk", c, loc=o + Vector((0, 1.0, 0.75)), scale=(4.0, 1.4, 0.08),
                mat=mat_basic("M_desk", (0.35, 0.24, 0.15), 0.5))
    for sx in (-1.8, 1.8):
        prim("cube", "DeskLeg", c, loc=o + Vector((sx, 1.0, 0.37)), scale=(0.08, 1.2, 0.74), mat=desk.data.materials[0])
    # Jetson box with heat-sink fins
    jb = o + Vector((0.6, 0.9, 0.84))
    prim("cube", "Jetson", c, loc=jb + Vector((0, 0, 0.06)), scale=(0.42, 0.34, 0.12),
         mat=mat_basic("M_jetson", (0.07, 0.08, 0.09), 0.35, metal=0.5))
    for k in range(9):
        prim("cube", "Fin", c, loc=jb + Vector((-0.17 + k * 0.042, 0, 0.16)), scale=(0.012, 0.3, 0.08),
             mat=mat_basic("M_fin", (0.45, 0.47, 0.5), 0.3, metal=0.9))
    prim("cube", "JetsonLED", c, loc=jb + Vector((0.16, -0.172, 0.08)), scale=(0.05, 0.005, 0.012),
         mat=mat_emit("M_jled", (0.4, 1.0, 0.2), 20))
    text3d("JetsonLabel", "JETSON", c, loc=jb + Vector((-0.05, -0.173, 0.06)), size=0.045,
           mat=mat_emit("M_jtext", (0.6, 1.0, 0.3), 3))
    # glowing AI brain
    brain = prim("ico", "Brain", c, loc=jb + Vector((0, 0, 0.75)), scale=(0.55,) * 3,
                 mat=mat_emit("M_brain", (0.3, 0.8, 1.0), 6), sub=2)
    wf = brain.modifiers.new("wire", "WIREFRAME")
    wf.thickness = 0.03
    core = prim("ico", "BrainCore", c, loc=brain.location, scale=(0.3,) * 3,
                mat=mat_emit("M_braincore", (0.75, 0.4, 1.0), 4, alpha=0.6), sub=2)
    # hologram forecast graph
    holo = empty("Holo", o + Vector((-1.1, 0.4, 1.65)), c)
    panel = prim("plane", "HoloPanel", c, loc=(0, 0, 0), rot=(math.radians(90), 0, 0), scale=(2.2, 1.3, 1),
                 mat=mat_emit("M_holo", (0.1, 0.35, 0.6), 1.0, alpha=0.35))
    panel.parent = holo
    m_ax = mat_emit("M_axis", (0.7, 0.9, 1.0), 3)
    for nm, loc, sc in (("x", (0, -0.01, -0.5), (2.0, 0.01, 0.012)), ("y", (-1.0, -0.01, 0), (0.012, 0.01, 1.0))):
        a = prim("cube", "Axis" + nm, c, loc=loc, scale=sc, mat=m_ax)
        a.parent = holo
    cu = bpy.data.curves.new("forecast", "CURVE")
    cu.dimensions = "3D"
    sp = cu.splines.new("POLY")
    pts = [(-1.0, -0.40), (-0.7, -0.36), (-0.4, -0.30), (-0.1, -0.16), (0.2, 0.02), (0.5, 0.20), (0.8, 0.36), (0.98, 0.42)]
    sp.points.add(len(pts) - 1)
    for i, (x, z) in enumerate(pts):
        sp.points[i].co = (x, -0.02, z, 1)
    cu.bevel_depth = 0.018
    cu.use_fill_caps = True
    curve = bpy.data.objects.new("ForecastCurve", cu)
    c.objects.link(curve)
    curve.parent = holo
    cu.materials.append(mat_emit("M_curve", (1.0, 0.45, 0.15), 8))
    markers = []
    for lbl, (x, z) in (("T+15", (-0.1, -0.16)), ("T+30", (0.5, 0.20)), ("T+60", (0.98, 0.42))):
        dot = prim("ico", "Dot" + lbl, c, loc=(x, -0.03, z), scale=(0.07,) * 3, mat=mat_emit("M_dot", (1, 0.8, 0.3), 10))
        dot.parent = holo
        t = text3d("Lbl" + lbl, lbl, c, loc=(x, -0.03, z + 0.16), rot=(math.radians(90), 0, 0), size=0.13,
                   mat=mat_emit("M_lbl", (1, 1, 1), 4))
        t.parent = holo
        markers.append((dot, t))
    # operator at the desk
    for loc, en in (((0, 0, 5.6), 220), ((-3, -2, 5.6), 90), ((3, -2, 5.6), 90)):
        L = bpy.data.lights.new("rl", "AREA")
        L.energy = en
        L.size = 3
        L.color = (0.7, 0.85, 1.0)
        lo = bpy.data.objects.new("RoomLight", L)
        lo.location = o + Vector(loc)
        c.objects.link(lo)
    stool = inst(town("stall-stool"), "Stool", c, loc=o + Vector((-0.9, -0.1, 0)), scale=1.6)
    return dict(brain=brain, core=core, curve=curve, markers=markers, holo=holo, jetson=jb, desk=desk, stool=stool)


def build_home_interior(c):
    """Grandma's room: phone on a table in front, grandma sitting on the bed behind."""
    o = SET_HOME
    wood = mat_basic("M_homewall", (0.55, 0.34, 0.20), 0.8)
    prim("plane", "H_floor", c, loc=o, scale=(10, 10, 1), mat=mat_basic("M_homefloor", (0.30, 0.20, 0.12), 0.7))
    prim("cube", "H_back", c, loc=o + Vector((0, 3.2, 2)), scale=(10, 0.2, 4), mat=wood)
    prim("cube", "H_left", c, loc=o + Vector((-3, 0, 2)), scale=(0.2, 10, 4), mat=wood)
    prim("cube", "H_right", c, loc=o + Vector((3.5, 0, 2)), scale=(0.2, 10, 4), mat=wood)
    prim("cube", "H_front", c, loc=o + Vector((0, -4, 2)), scale=(10, 0.2, 4), mat=wood)
    prim("cube", "H_ceiling", c, loc=o + Vector((0, 0, 3.2)), scale=(10, 10, 0.2), mat=wood)
    win = prim("plane", "H_window", c, loc=o + Vector((1.2, 3.08, 2.0)), rot=(math.radians(90), 0, 0),
               scale=(1.1, 0.9, 1), mat=mat_emit("M_nightwin", (0.15, 0.25, 0.5), 1.5))
    bed = inst(knat("bed"), "Bed", c, loc=o + Vector((-1.2, 2.0, 0)), rot_z=math.pi / 2, scale=2.2)
    table = prim("cube", "Table", c, loc=o + Vector((0.4, -0.2, 0.55)), scale=(1.2, 0.8, 0.06),
                 mat=mat_basic("M_table", (0.40, 0.25, 0.14), 0.5))
    for sx in (-0.5, 0.5):
        for sy in (-0.3, 0.3):
            prim("cube", "TLeg", c, loc=o + Vector((0.4 + sx, -0.2 + sy, 0.27)), scale=(0.05, 0.05, 0.54),
                 mat=table.data.materials[0])
    brass = mat_basic("M_brass", (0.75, 0.5, 0.18), 0.3, metal=0.9)
    prim("cyl", "Diya", c, loc=o + Vector((-0.05, 0.0, 0.60)), scale=(0.09, 0.09, 0.03), mat=brass)
    prim("cone", "DiyaFlame", c, loc=o + Vector((-0.05, 0.0, 0.64)), scale=(0.018, 0.018, 0.05),
         mat=mat_emit("M_diya", (1.0, 0.6, 0.2), 25), seg=8)
    prim("plane", "Rug", c, loc=o + Vector((-0.6, 0.6, 0.005)), scale=(2.2, 1.4, 1), mat=mat_basic("M_rug", (0.55, 0.08, 0.06), 0.9))
    for k, (x, col) in enumerate(((-1.8, (0.7, 0.55, 0.3)), (-0.9, (0.3, 0.45, 0.6)), (1.9, (0.6, 0.3, 0.25)))):
        prim("cube", "Frame", c, loc=o + Vector((x, 3.08, 2.1 + 0.2 * (k % 2))), scale=(0.5, 0.03, 0.4), mat=mat_basic("M_frame", (0.2, 0.12, 0.06), 0.6))
        prim("plane", "Photo", c, loc=o + Vector((x, 3.06, 2.1 + 0.2 * (k % 2))), rot=(math.radians(90), 0, 0),
             scale=(0.4, 0.3, 1), mat=mat_basic(f"M_photo{k}", col, 0.5))
    for x, nm in ((2.6, "pot_large"), (2.9, "pot_small"), (-2.6, "pot_small")):
        inst(knat(nm), "HomePot", c, loc=o + Vector((x, 2.6, 0)), scale=1.6)
    shelf = prim("cube", "Shelf", c, loc=o + Vector((2.5, 2.9, 1.5)), scale=(1.4, 0.3, 0.05), mat=mat_basic("M_desk", (0.35, 0.24, 0.15), 0.5))
    L = bpy.data.lights.new("oil", "POINT")
    L.energy = 110
    L.color = (1, 0.5, 0.2)
    L.shadow_soft_size = 0.15
    L2 = bpy.data.lights.new("moonwin", "AREA")
    L2.energy = 20
    L2.size = 1.2
    L2.color = (0.5, 0.65, 1.0)
    lw = bpy.data.objects.new("MoonWindow", L2)
    lw.location = o + Vector((1.2, 2.9, 2.0))
    lw.rotation_euler = (math.radians(-80), 0, 0)
    c.objects.link(lw)
    lo = bpy.data.objects.new("OilLight", L)
    lo.location = o + Vector((-0.05, 0.0, 1.0))
    c.objects.link(lo)
    # phone: rounded slab + screen (screen content built in build_scene)
    ph = empty("Phone", o + Vector((0.55, -0.35, 0.59)), c)
    body = prim("cube", "PhoneBody", c, loc=(0, 0, 0.005), scale=(0.075, 0.155, 0.009),
                mat=mat_basic("M_phone", (0.05, 0.05, 0.06), 0.25, metal=0.4))
    bv = body.modifiers.new("bevel", "BEVEL")
    bv.width = 0.008
    bv.segments = 4
    body.parent = ph
    scr = prim("plane", "PhoneScreen", c, loc=(0, 0, 0.0101), scale=(0.068, 0.146, 1))
    scr.parent = ph
    ph.rotation_euler.z = math.radians(-12)
    return dict(phone=ph, screen=scr, o=o)
