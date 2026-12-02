"""Everything that moves: world events, people, effects and the cameras, all keyed to the voiceover.

Shot names and beat frames (EV) come from shots.py, which reads the measured voice timings, so a
beat like the lightning strike lands on the word that describes it.

Story: the disaster night (fire while it is still dry -> smoke into the village -> cloudburst puts the
fire out and floods the river -> landslide -> nobody warned), a rewind, then the same night with
Disaster Sentinel. Rain and flames are never on screen together.
"""
import bpy, math, random
from mathutils import Vector, Matrix
from shots import *
from scene_lib import *
import build_world as BW
from build_world import (P, H, river_y, NODES, RELIEF, SIREN, WINDOWS, DOORS, HILL_PATH, TRUCK_PATH,
                         FIRE_C, SLIDE)

RESET = EV["reset"]
CAMS = {}
WALK_CARRY = 0.81 * 30 / 24   # Walk_Carry_Loop root speed (measured at 24 fps), at the 30 fps import


# ---------------------------------------------------------------------------------------------
# global state
# ---------------------------------------------------------------------------------------------
def anim_state(scn, water):
    k = lambda f, z, i="BEZIER": key(water, "location", f, (0, 0, z), i)
    k(1, -0.8)
    k(EV["rain1"], -0.8)
    k(EV["flood1"] - 12, -0.4)
    k(EV["flood1"] + 55, 1.7, "CONSTANT")
    k(RESET, -0.75, "LINEAR")
    k(EV["rain2"], -0.75, "LINEAR")
    k(end("alert"), -0.3)
    k(EV["flood2"], -0.3)
    k(EV["flood2"] + 110, 1.7, "CONSTANT")

    def series(prop, pts):
        for f, v, i in pts:
            key(scn, f'["{prop}"]', f, v, i)
    series("rain", [(1, 0.0, "CONSTANT"), (EV["rain1"] - 2, 0.0, "LINEAR"), (EV["rain1"] + 22, 1.0, "CONSTANT"),
                    (RESET, 0.0, "CONSTANT"), (EV["rain2"], 0.0, "LINEAR"), (EV["rain2"] + 20, 0.65, "CONSTANT"),
                    (start("end"), 0.65, "LINEAR"), (end("end"), 0.25, "CONSTANT")])
    series("wind", [(1, 0.2, "LINEAR"), (start("fire"), 0.35, "LINEAR"), (EV["rain1"], 0.4, "LINEAR"),
                    (EV["rain1"] + 30, 1.0, "CONSTANT"), (RESET, 0.25, "CONSTANT"), (EV["rain2"], 0.3, "LINEAR"),
                    (EV["rain2"] + 30, 0.85, "CONSTANT")])
    series("haze", [(1, 0.0, "CONSTANT"), (EV["smoke_in"], 0.0, "LINEAR"), (EV["smoke_in"] + 50, 1.0, "CONSTANT"),
                    (start("burst"), 1.0, "LINEAR"), (start("burst") + 45, 0.0, "CONSTANT"),
                    (start("pol4"), 0.0, "LINEAR"), (start("pol4") + 40, 0.8, "CONSTANT"), (end("pol4") + 1, 0.0, "CONSTANT")])
    lt = bpy.data.objects["Lightning"].data
    key(lt, "energy", 1, 0.0, "CONSTANT")
    key(scn, '["sky"]', 1, 0.7, "CONSTANT")
    for n, f in enumerate(EV["flashes"]):
        big = 1.0 if n in (0, 4) else 0.6
        for df, e in ((0, 14.0), (2, 3.0), (3, 10.0), (6, 0.0)):
            key(lt, "energy", f + df, e * big, "CONSTANT")
            key(scn, '["sky"]', f + df, 0.7 + e * big * 0.22, "CONSTANT")


def bolt(c, top, bottom, f, name="Bolt"):
    rnd = random.Random(f)
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    for branch in range(3):
        sp = cu.splines.new("POLY")
        n = 10 if branch == 0 else 4
        sp.points.add(n - 1)
        a = Vector(top) if branch == 0 else Vector(top).lerp(Vector(bottom), 0.3 + 0.2 * branch)
        b = Vector(bottom) if branch == 0 else a + Vector((rnd.uniform(-20, 20), rnd.uniform(-20, 20), -25))
        for i in range(n):
            t = i / (n - 1)
            p = a.lerp(b, t)
            if 0 < i < n - 1:
                p += Vector((rnd.uniform(-5, 5), rnd.uniform(-5, 5), 0))
            sp.points[i].co = (*p, 1)
    cu.bevel_depth = 0.4
    cu.materials.append(mat_emit("M_bolt", (0.75, 0.85, 1.0), 60))
    o = bpy.data.objects.new(name, cu)
    c.objects.link(o)
    vis(o, [(f, f + 4)])
    return o


def anim_clouds(c, scn):
    """A soft storm-cloud deck (noise-alpha plane) that drifts in when the weather turns."""
    m = bpy.data.materials.new("M_CloudDeck")
    m.use_nodes = True
    m.surface_render_method = "BLENDED"
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (6, 6, 1)
    driver(mp.inputs["Location"], "default_value", "frame*0.0006", index=0)
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 2.0
    nz.inputs["Detail"].default_value = 6.0
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.38
    ramp.color_ramp.elements[1].position = 0.72
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    val = nt.nodes.new("ShaderNodeValue")
    driver(val.outputs[0], "default_value", "clouds*0.85", vars=[("clouds", "SCENE", scn, '["clouds"]')])
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    nt.links.new(ramp.outputs["Color"], mul.inputs[0])
    nt.links.new(val.outputs[0], mul.inputs[1])
    b = nt.nodes.new("ShaderNodeBsdfDiffuse")
    b.inputs["Color"].default_value = (0.12, 0.14, 0.2, 1)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mul.outputs[0], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(b.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    deck = prim("plane", "CloudDeck", c, loc=(0, 0, 175), scale=(1800, 1800, 1), mat=m)
    deck.visible_shadow = False
    for f, v, i in ((1, 0.0, "CONSTANT"), (start("fire"), 0.0, "LINEAR"), (start("fire") + 60, 0.6, "LINEAR"),
                    (EV["rain1"], 1.0, "CONSTANT"), (RESET, 0.6, "CONSTANT"), (EV["rain2"] - 30, 0.6, "LINEAR"),
                    (EV["rain2"], 1.0, "CONSTANT")):
        key(scn, '["clouds"]', f, v, i)


# ---------------------------------------------------------------------------------------------
# fire (only while it is dry)
# ---------------------------------------------------------------------------------------------
def flame(c, name, loc, size):
    root = empty(name, loc, c, 0.3)
    for k, (col, s, h, st) in enumerate((((1, 0.25, 0.02), 1.0, 1.6, 5), ((1, 0.55, 0.06), 0.65, 1.25, 7),
                                        ((1, 0.85, 0.35), 0.35, 0.8, 9))):
        for j in range(3):
            a = j * 2.1 + k
            o = prim("cone", f"{name}_f{k}{j}", c, loc=(math.cos(a) * 0.35 * s, math.sin(a) * 0.35 * s, h * 0.5 * s),
                     scale=(s * 0.9, s * 0.9, h * s * (1.0 + 0.25 * j)), mat=mat_emit(f"M_flame{k}", col, st), seg=6)
            o.parent = root
            key(o, "scale", 1)
            add_noise(o, "scale", 0.3 * s, 2.5)
    root.scale = (size,) * 3
    return root


def smoke_mat(col, alpha=0.32):
    """Soft puff: smooth sphere whose opacity fades to nothing at the silhouette and is broken up by
    noise, so puffs read as smoke instead of faceted balls."""
    name = "M_smoke%.2f" % col[0]
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.surface_render_method = "BLENDED"
    m.use_backface_culling = True
    if hasattr(m, "use_transparency_overlap"):
        m.use_transparency_overlap = False
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = 1.0
    b.inputs["Specular IOR Level"].default_value = 0.0     # no bright rim at the silhouette
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.5
    edge = nt.nodes.new("ShaderNodeMath")
    edge.operation = "POWER"
    inv = nt.nodes.new("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    nt.links.new(lw.outputs["Facing"], inv.inputs[1])
    nt.links.new(inv.outputs[0], edge.inputs[0])
    edge.inputs[1].default_value = 2.4
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 2.5
    nz.inputs["Detail"].default_value = 4.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    nt.links.new(edge.outputs[0], mul.inputs[0])
    nt.links.new(nz.outputs["Fac"], mul.inputs[1])
    k = nt.nodes.new("ShaderNodeMath")
    k.operation = "MULTIPLY"
    k.inputs[1].default_value = alpha * 2.0
    k.use_clamp = True
    nt.links.new(mul.outputs[0], k.inputs[0])
    nt.links.new(k.outputs[0], b.inputs["Alpha"])
    return m


def smoke_plume(c, name, base, frames, height=28, n=7, col=(0.10, 0.10, 0.12), sz=4.0, drift=(5, 0)):
    m = smoke_mat(col)
    sz *= 1.5                    # bigger, fainter puffs overlap into one plume
    period = 120
    for i in range(n):
        o = prim("uv", f"{name}_{i}", c, loc=base, scale=(sz,) * 3, mat=m, seg=24, ring=12, smooth=True)
        o.visible_shadow = False
        ph = int(i * period / n)
        rnd = random.Random(i + len(name))
        dv = Vector((drift[0] * rnd.uniform(0.8, 1.6), drift[1] + rnd.uniform(-2, 2), 0))
        for f, t in ((frames[0] - period + ph, 0.0), (frames[0] + ph, 1.0)):
            key(o, "location", f, base + dv * t + Vector((0, 0, height * t)), "LINEAR")
            key(o, "scale", f, (sz * (0.4 + 1.6 * t),) * 3, "LINEAR")
        for fc in fcurves(o):
            fc.modifiers.new("CYCLES")
        vis(o, [frames])


def anim_fire(c):
    ign = EV["ignite"]
    out = EV["fire_out"]
    fc = Vector((*FIRE_C, 0))
    root = empty("FireRoot", c=c)
    for p, sc in BW.TREES:
        d = (p.to_2d() - fc.to_2d()).length
        if d < 32 and (p.y - river_y(p.x)) < -10:
            f0 = int(ign + d / 7.0 * FPS)
            if f0 >= out:
                continue
            k = sc / 5.0
            fl = flame(c, "Flame", p + Vector((0, 0, 2.0 * k)), 1.6 * k)
            fl.parent = root
            key(fl, "scale", 1, (0.0001,) * 3, "CONSTANT")
            key(fl, "scale", f0, (0.0001,) * 3, "BEZIER")
            key(fl, "scale", f0 + 20, (1.6 * k,) * 3, "CONSTANT")
    scale_vis(root, [(ign, out - 1)])
    for i in range(4):
        L = bpy.data.lights.new("firelight", "POINT")
        L.color = (1, 0.45, 0.12)
        L.shadow_soft_size = 3
        lo = bpy.data.objects.new("FireLight", L)
        lo.location = P(FIRE_C[0] + (i - 1.5) * 9, FIRE_C[1] + (i % 2) * 6 - 3, 6)
        c.objects.link(lo)
        key(L, "energy", 1, 0.0, "CONSTANT")
        key(L, "energy", ign + i * 15, 0.0)
        key(L, "energy", ign + i * 15 + 50, 5000.0, "CONSTANT")
        key(L, "energy", out, 0.0, "CONSTANT")
    # the smoke column leans toward the village (wind from the south)
    for i in range(6):
        b = P(FIRE_C[0] + (i - 2.5) * 7, FIRE_C[1] + (i % 3 - 1) * 6, 6)
        smoke_plume(c, f"Smoke{i}", b, (ign + 20 + i * 10, out - 1), height=40, sz=5, drift=(-6, 14))
    # replay: one small fire near FIR3, found early; the cloudburst puts it out
    p = P(36, -18.5)
    small = flame(c, "SmallFire", p, 0.9)
    key(small, "scale", 1, (0.0001,) * 3, "CONSTANT")
    key(small, "scale", EV["strike2"], (0.0001,) * 3)
    key(small, "scale", EV["strike2"] + 25, (0.9,) * 3, "CONSTANT")
    key(small, "scale", EV["rain2"] - 1, (0.0001,) * 3, "CONSTANT")
    smoke_plume(c, "SmallSmoke", p + Vector((0, 0, 1)), (EV["strike2"] + 10, EV["rain2"] - 1), height=18, n=5,
                sz=1.8, col=(0.25, 0.25, 0.27), drift=(-3, 6))
    return root


# ---------------------------------------------------------------------------------------------
# landslide above the west houses
# ---------------------------------------------------------------------------------------------
def anim_slide(c):
    f0 = EV["slide"]
    rnd = random.Random(3)
    movers = [(o, 1.0) for o in SLIDE["rocks"]] + [(o, 0.8) for o in SLIDE["clods"]] + [(o, 0.6) for o in SLIDE["trees"]]
    for o, reach in movers:
        p0, r0 = o.location.copy(), o.rotation_euler.copy()
        d0 = p0.y - river_y(p0.x)
        d1 = max(17.5, d0 - (d0 - 18) * reach * rnd.uniform(0.75, 1.0))
        p1 = P(p0.x + rnd.uniform(-2, 2), d1, 0.3)
        delay = int((BW.LANDSLIDE[3] - d0) * 1.3) + rnd.randint(0, 10)
        dur = int(40 + (d0 - d1) * 2.2)
        key(o, "location", 1, p0, "CONSTANT")
        key(o, "rotation_euler", 1, r0, "CONSTANT")
        key(o, "location", f0 + delay, p0, "BEZIER")
        key(o, "rotation_euler", f0 + delay, r0, "BEZIER")
        mid = p0.lerp(p1, 0.5)
        mid.z = H(mid.x, mid.y) + 0.8
        key(o, "location", f0 + delay + dur // 2, mid, "BEZIER")
        is_tree = o.name.startswith("SlidePine")
        tumble = (r0.x + (rnd.uniform(0.9, 1.4) if is_tree else rnd.uniform(4, 9)),
                  r0.y + rnd.uniform(-2, 2) * (0.2 if is_tree else 1), r0.z)
        key(o, "location", f0 + delay + dur, p1, "CONSTANT")
        key(o, "rotation_euler", f0 + delay + dur, tumble, "CONSTANT")
        key(o, "location", RESET, p0, "CONSTANT")
        key(o, "rotation_euler", RESET, r0, "CONSTANT")
    sk = SLIDE["key"]
    key(sk, "value", 1, 0.0, "CONSTANT")
    key(sk, "value", f0, 0.0, "BEZIER")
    key(sk, "value", f0 + 110, 1.0, "CONSTANT")
    key(sk, "value", RESET, 0.0, "CONSTANT")
    scale_vis(SLIDE["mud"], [(f0, RESET - 1)])
    for i in range(6):
        smoke_plume(c, f"Dust{i}", P(-52 + i * 3, 24 + i * 4, 0.5), (f0 + 10, end("slide")), height=12, n=5,
                    col=(0.42, 0.32, 0.22), sz=3.5, drift=(2, -6))
    # replay: a few clods creep while the SLD2 node feels the tilt
    for o in SLIDE["clods"][:8]:
        p = o.location.copy()
        key(o, "location", start("sld2"), p, "LINEAR")
        key(o, "location", end("sld2"), p - Vector((0, 1.2, 0.3)), "CONSTANT")
        key(o, "location", end("sld2") + 1, p, "CONSTANT")


# ---------------------------------------------------------------------------------------------
# village details
# ---------------------------------------------------------------------------------------------
def anim_windows():
    rnd = random.Random(2)
    lit = set(rnd.sample(range(len(WINDOWS)), 7))
    for i, g in enumerate(WINDOWS):
        k = lambda f, v: key(g, '["glow"]', f, v, "CONSTANT")
        on = 1.0 if i in lit else 0.0
        k(1, on)
        if i in lit:
            k(EV["flood1"] + rnd.randint(10, 40), 0.0)        # power dies in the flood
        k(RESET, on)
        k(EV["sms"] + rnd.randint(0, 60), 1.0)              # everyone wakes to the alert
        k(EV["flood2"] + rnd.randint(30, 80), 0.0)


def anim_cart(cart):
    p0, r0 = cart.location.copy(), cart.rotation_euler.copy()
    key(cart, "location", 1, p0, "CONSTANT")
    key(cart, "rotation_euler", 1, r0, "CONSTANT")
    f = EV["flood1"] + 20
    key(cart, "location", f, p0, "LINEAR")
    key(cart, "rotation_euler", f, r0, "LINEAR")
    for i in range(1, 9):
        t = i / 8
        q = p0 + Vector((18 * t, 1.5 * math.sin(t * 3), 1.6 * min(1, t * 3)))
        key(cart, "location", f + i * 12, q, "LINEAR")
        key(cart, "rotation_euler", f + i * 12, (0.15 * math.sin(i * 1.7), 0.2 * math.cos(i), r0.z + 0.25 * i), "LINEAR")
    key(cart, "location", RESET, p0, "CONSTANT")
    key(cart, "rotation_euler", RESET, r0, "CONSTANT")


def anim_siren(scn):
    key(scn, '["siren"]', 1, 0, "CONSTANT")
    key(scn, '["siren"]', EV["siren"], 1, "CONSTANT")
    key(scn, '["siren"]', end("safe"), 0, "CONSTANT")
    for i, (bulb, lo) in enumerate(SIREN["lights"]):
        expr = f"siren*(((frame//5)+{i})%2)"
        em = bulb.data.materials[0].node_tree.nodes["Emission"]
        driver(em.inputs["Strength"], "default_value", "0.6+40*" + expr, vars=[("siren", "SCENE", scn, '["siren"]')])  # faint when off, never black
        driver(lo.data, "energy", "4000*" + expr, vars=[("siren", "SCENE", scn, '["siren"]')])


# ---------------------------------------------------------------------------------------------
# sensor nodes
# ---------------------------------------------------------------------------------------------
LABEL_TEXT = {"FLD1": "FLD1 · FLOOD", "SLD2": "SLD2 · LANDSLIDE", "FIR3": "FIR3 · FIRE", "POL4": "POL4 · AIR"}


def node_world():
    bpy.context.view_layer.update()
    return {k: v["node"].matrix_world.translation.copy() for k, v in NODES.items()}


def anim_nodes(c, scn, nodepos):
    pops = dict(zip(("POL4", "FLD1", "FIR3", "SLD2"), EV["pops"]))
    alarms = {"FIR3": EV["fir3_alarm"], "POL4": EV["pol4_alarm"], "FLD1": EV["fld1_alarm"], "SLD2": EV["sld2_alarm"]}
    labels = []
    for kind, n in NODES.items():
        st = n["station"]
        key(st, "scale", 0, (0.0001,) * 3, "CONSTANT")
        key(st, "scale", pops[kind], (0.0001,) * 3, "BACK")
        key(st, "scale", pops[kind] + 14, (1, 1, 1), "CONSTANT")
        em = n["led"].data.materials[0].node_tree.nodes["Emission"]
        driver(em.inputs["Strength"], "default_value", f"40*(((frame+{len(kind) * 7})//20)%2)")
        col = BW.NODE_COL[kind]
        lab = empty(f"Label_{kind}", n["top"] + Vector((0, 0, 2.6)), c, 0.3)
        pill = prim("cube", f"LabelPill_{kind}", c, scale=(len(LABEL_TEXT[kind]) * 0.42 + 0.8, 1.05, 0.05),
                    mat=mat_emit(f"M_pill_{kind}", col, 2.5))
        bv = pill.modifiers.new("round", "BEVEL")
        bv.width = 0.5
        bv.segments = 6
        bv.affect = "VERTICES"
        pill.parent = lab
        t = text3d(f"LabelText_{kind}", LABEL_TEXT[kind], c, loc=(0, 0, 0.06), rot=(0, 0, 0), size=0.7,
                   mat=mat_emit("M_labeltext", (1, 1, 1), 3), fontpath=FONT_UNI)
        t.parent = lab
        key(lab, "scale", 0, (0.0001,) * 3, "CONSTANT")
        key(lab, "scale", pops[kind] + 6, (0.0001,) * 3, "BACK")
        key(lab, "scale", pops[kind] + 20, (1, 1, 1), "CONSTANT")
        key(lab, "scale", end("nodes") + 1, (0.0001,) * 3, "CONSTANT")
        key(lab, "scale", start("outro"), (0.0001,) * 3, "BACK")
        key(lab, "scale", start("outro") + 14, (1.8,) * 3, "CONSTANT")
        labels.append(lab)
        bc = prim("ico", f"Beacon_{kind}", c, loc=nodepos[kind] + Vector((0, 0, 1.4)), scale=(0.22,) * 3,
                  mat=mat_emit(f"M_beacon_{kind}", (1, 0.15, 0.05) if kind != "SLD2" else (1, 0.6, 0.05), 0))
        bem = bc.data.materials[0].node_tree.nodes["Emission"]
        scn[f"alarm_{kind}"] = 0.0
        driver(bem.inputs["Strength"], "default_value", "a*(6+54*((frame//6)%2))", vars=[("a", "SCENE", scn, f'["alarm_{kind}"]')])
        vis(bc, [(alarms[kind], end("safe") - 1)])   # only while alarming: switched off it reads as a black blob
        key(scn, f'["alarm_{kind}"]', 1, 0.0, "CONSTANT")
        key(scn, f'["alarm_{kind}"]', alarms[kind], 1.0, "CONSTANT")
        key(scn, f'["alarm_{kind}"]', end("safe"), 0.0, "CONSTANT")
    st = NODES["SLD2"]["station"]
    r0 = st.rotation_euler.copy()
    key(st, "rotation_euler", 1, r0, "CONSTANT")
    key(st, "rotation_euler", start("sld2", 0.8), r0)
    key(st, "rotation_euler", end("sld2"), (math.radians(7), 0, r0.z), "CONSTANT")
    return labels


def anim_ultrasonic(c, nodepos):
    p = nodepos["FLD1"]
    top = p.z - 0.75
    m = mat_emit("M_sonar", (0.3, 0.9, 1.0), 8, alpha=0.8)
    a, b = RANGES["fld1"]
    for i in range(5):
        o = prim("torus", f"Sonar{i}", c, loc=(p.x, p.y, top), R=0.5, r=0.04, mat=m)
        ph = i * 8
        for f, t in ((a - 40 + ph, 0.0), (a + ph, 1.0)):
            key(o, "location", f, (p.x, p.y, top + (-0.3 - top) * t), "LINEAR")
            key(o, "scale", f, (0.4 + 1.4 * t,) * 3, "LINEAR")
        for fc in fcurves(o):
            fc.modifiers.new("CYCLES")
        vis(o, [(a, b)])
    beam = prim("cyl", "SonarBeam", c, loc=(p.x, p.y, (top - 0.55) / 2), scale=(0.08, 0.08, top + 0.55),
                mat=mat_emit("M_beam", (0.3, 0.9, 1.0), 4, alpha=0.35))
    vis(beam, [(a, b)])


def anim_lora(c, nodepos):
    mast = RELIEF["mast_top"]
    m_ring = mat_emit("M_loraring", (0.25, 0.95, 1.0), 10, alpha=0.7)
    m_line = mat_emit("M_loraline", (0.25, 0.8, 1.0), 2.5, alpha=0.6)
    m_pulse = mat_emit("M_lorapulse", (0.7, 1.0, 1.0), 30)
    shows = [RANGES["lora"], (start("outro"), end("end"))]
    s0 = start("lora")
    for k, (kind, p) in enumerate(nodepos.items()):
        src = p + Vector((0, 0, 1.6))
        for i in range(3):
            o = prim("torus", f"Ring_{kind}{i}", c, loc=src, R=0.5, r=0.05, mat=m_ring, seg=32)
            ph = i * 15 + k * 5
            for f, t in ((s0 - 45 + ph, 0.0), (s0 + ph, 1.0)):
                key(o, "scale", f, (0.5 + 22 * t, 0.5 + 22 * t, 1 + 6 * t), "LINEAR")
            for fc in fcurves(o):
                fc.modifiers.new("CYCLES")
            vis(o, shows)
        mid = (src + mast) / 2 + Vector((0, 0, 22 + 6 * k))
        for nm, mat, depth in (("line", m_line, 0.12), ("pulse", m_pulse, 0.35)):
            cu = bpy.data.curves.new(f"arc_{kind}_{nm}", "CURVE")
            cu.dimensions = "3D"
            sp = cu.splines.new("BEZIER")
            sp.bezier_points.add(1)
            for bp, pt in ((sp.bezier_points[0], src), (sp.bezier_points[1], mast)):
                bp.co = pt
                bp.handle_left = bp.handle_right = pt + (mid - pt) * 0.7
            cu.bevel_depth = depth
            cu.materials.append(mat)
            o = bpy.data.objects.new(f"Arc_{kind}_{nm}", cu)
            c.objects.link(o)
            if nm == "line":
                key(cu, "bevel_factor_end", s0, 0.0)
                key(cu, "bevel_factor_end", s0 + 45, 1.0, "CONSTANT")
            else:
                ph = k * 9
                for f, t in ((s0 - 40 + ph, 0.0), (s0 + ph, 1.0)):
                    key(cu, "bevel_factor_start", f, max(0.0, t - 0.12), "LINEAR")
                    key(cu, "bevel_factor_end", f, min(1.0, t + 0.0001), "LINEAR")
                for fc in fcurves(cu):
                    fc.modifiers.new("CYCLES")
            vis(o, shows)


# ---------------------------------------------------------------------------------------------
# interiors
# ---------------------------------------------------------------------------------------------
def anim_relief_interior(rin):
    driver(rin["brain"], "rotation_euler", "frame*0.02", index=2)
    driver(rin["core"], "rotation_euler", "-frame*0.03", index=2)
    cu = rin["curve"].data
    key(cu, "bevel_factor_end", 1, 0.0, "CONSTANT")
    key(cu, "bevel_factor_end", phrase("ai", 1) - 10, 0.0)
    key(cu, "bevel_factor_end", EV["forecast"], 1.0, "CONSTANT")
    span = EV["forecast"] - phrase("ai", 1)
    for (dot, lbl), u in zip(rin["markers"], (0.45, 0.72, 1.0)):
        f = int(phrase("ai", 1) - 10 + span * u)
        for o in (dot, lbl):
            s0 = o.scale.copy()
            key(o, "scale", 1, (0.0001,) * 3, "CONSTANT")
            key(o, "scale", f, (0.0001,) * 3, "BACK")
            key(o, "scale", f + 10, s0, "CONSTANT")


def phone_screens(c, hin):
    ph = hin["phone"]
    dark = prim("plane", "ScreenDark", c, loc=(0, 0, 0.0102), scale=(0.068, 0.146, 1),
                mat=mat_emit("M_scr_dark", (0.01, 0.012, 0.02), 1))
    dark.parent = ph
    bright = prim("plane", "ScreenOn", c, loc=(0, 0, 0.0103), scale=(0.068, 0.146, 1),
                  mat=mat_emit("M_scr_on", (0.08, 0.12, 0.25), 3))
    bright.parent = ph
    bpy.data.objects.remove(hin["screen"])
    on = (EV["sms"] - 6, end("alert"))
    vis(bright, [on])
    m_w = mat_emit("M_scrtext", (1, 1, 1), 4)
    for txt, rng in (("2:47", RANGES["silent"]), ("2:21", on)):
        for body, y, sz in ((txt, 0.048, 0.017), ("Tuesday, 14 July", 0.034, 0.0045)):
            t = text3d("Clock", body, c, loc=(0, y, 0.0106), rot=(0, 0, 0), size=sz, mat=m_w)
            t.parent = ph
            vis(t, [rng])
    bub = prim("cube", "Bubble", c, loc=(0, -0.008, 0.0106), scale=(0.062, 0.046, 0.0004),
               mat=mat_emit("M_bubble", (0.96, 0.96, 0.98), 2.2))
    bv = bub.modifiers.new("round", "BEVEL")
    bv.width = 0.006
    bv.segments = 5
    bv.affect = "VERTICES"
    bub.parent = ph
    items = [bub]
    m_dark = mat_emit("M_bubtext", (0.05, 0.05, 0.07), 1)
    m_red = mat_emit("M_bubred", (0.85, 0.08, 0.05), 3)
    for txt, y, sz, mt in (("DISASTER SENTINEL · now", 0.0085, 0.0031, m_dark), ("⚠ FLOOD ALERT", 0.0005, 0.0060, m_red),
                           ("River rising fast. Move", -0.0085, 0.0036, m_dark), ("to higher ground now.", -0.0140, 0.0036, m_dark),
                           ("Shelter: Hill Relief Centre", -0.0215, 0.0032, m_dark)):
        t = text3d("SMS", txt, c, loc=(-0.0265, y, 0.0110), rot=(0, 0, 0), size=sz, mat=mt, fontpath=FONT_UNI, align="LEFT")
        t.parent = ph
        items.append(t)
    for o in items:
        vis(o, [(EV["sms"], end("alert"))])
    r0 = ph.rotation_euler.copy()
    key(ph, "rotation_euler", 1, r0, "CONSTANT")
    for i in range(16):
        key(ph, "rotation_euler", EV["sms"] + i * 2, (r0.x, r0.y, r0.z + (0.05 if i % 2 else -0.05)), "LINEAR")
    key(ph, "rotation_euler", EV["sms"] + 34, r0, "CONSTANT")


# ---------------------------------------------------------------------------------------------
# people
# ---------------------------------------------------------------------------------------------
_POOL_I = {}


def villager(c, name, rnd, sex=None, kid=False, outfit=None):
    """A Rocketbox villager; cycles through each pool so neighbours look different."""
    sex = sex or rnd.choice("MF")
    pool = ("kid" + sex) if kid else sex
    k = _POOL_I.get(pool, 0)
    _POOL_I[pool] = k + 1
    return make_person(name, c, pool, k)


def place(arm, p, f, toward=None):
    arm.location = p
    if toward is not None:
        d = Vector(toward) - Vector(p)
        arm.rotation_euler = (0, 0, face_dir(arm, d.x, d.y))
    key(arm, "location", f, None, "CONSTANT")
    key(arm, "rotation_euler", f, None, "CONSTANT")


def clear_keys_after(obj, f):
    for fc in fcurves(obj):
        if fc.data_path in ("location", "rotation_euler"):
            for kp in reversed(list(fc.keyframe_points)):
                if kp.co.x > f:
                    fc.keyframe_points.remove(kp)


def ground(p):
    p = Vector(p)
    return Vector((p.x, p.y, H(p.x, p.y)))


def anim_people(c, hin, rin):
    rnd = random.Random(7)
    # --- village: a kid by the river throwing stones, mother calling from the house -----------------
    kid = make_person("Kid", c, "kidM", 0)
    a, b = RANGES["village"]
    arrive = walk_path(kid, [P(-11.5, 7.4), P(-6.5, 7.6)], a, WALK * 0.85, H)
    play(kid, [("Walk_Loop", 1, arrive, 0.85), ("OverhandThrow", arrive + 1, arrive + 40), ("Idle_Loop", arrive + 41, b)])
    scale_vis(kid, [(1, end("village"))], 1.0)
    mom = make_person("Mother", c, "F", 1)
    place(mom, P(-2.4, 8.5), 1, toward=P(-8, 7.5))
    play(mom, [("Idle_Rail_Call", 1, b)])
    scale_vis(mom, [(1, end("village"))])
    # --- smoke: neighbours outside, covering their mouths -----------------------------------------
    s0, s1 = RANGES["smoke"]
    for i, (x, d, act) in enumerate(((-18, 13.2, "Consume"), (-15.5, 12.4, "Consume"), (-11, 14.0, "Idle_Lantern_Loop"),
                                     (-21, 14.4, "Consume"), (-8, 12.8, "Consume"))):
        v = villager(c, f"Smoker{i}", rnd)
        place(v, P(x, d), 1, toward=P(x + rnd.uniform(-4, 4), 18))
        play(v, [(act, 1, s1, rnd.uniform(0.8, 1.0))])
        scale_vis(v, [(s0, s1)], v.scale[0])
    walker = villager(c, "SmokeWalker", rnd, sex="M")
    walk_path(walker, [P(-19, 13.0), P(-2, 13.4)], s0, WALK, H)
    play(walker, [("Walk_Loop", 1, s1)])
    scale_vis(walker, [(s0, s1)], walker.scale[0])
    # --- grandma (silent + alert) -------------------------------------------------------------------
    o = hin["o"]
    gma = make_person("Grandma", c, "grandma", 0)
    place(gma, o + Vector((-1.0, 1.35, 0.0)), 1, toward=o + Vector((0.5, -2, 0)))
    play(gma, [("Sitting_Idle_Loop", 1, EV["sms"] + 12), ("Sitting_Exit", EV["sms"] + 13, EV["sms"] + 42, 0.8),
               ("Idle_Loop", EV["sms"] + 43, FRAME_END)])
    # a wooden bench exactly under her seated hips
    bpy.context.scene.frame_set(start("silent", 1.0))
    rig = bpy.data.objects[gma["arm"]]
    hip = rig.matrix_world @ rig.pose.bones[0].head
    top = hip.z - 0.11
    wood = mat_basic("M_bench", (0.36, 0.22, 0.12), 0.7)
    prim("cube", "Bench", c, loc=(hip.x, hip.y, top - 0.03), scale=(1.1, 0.42, 0.06), mat=wood)
    for dx in (-0.48, 0.48):
        for dy in (-0.16, 0.16):
            prim("cube", "BenchLeg", c, loc=(hip.x + dx, hip.y + dy, (top - 0.06) / 2), scale=(0.05, 0.05, top - 0.06), mat=wood)
    # --- operator on the phone at the relief centre ---------------------------------------------------
    op = make_person("Operator", c, "M", 0)
    place(op, rin["stool"].location + Vector((0.6, -0.3, 0)), 1, toward=rin["stool"].location + Vector((-2, 4, 0)))
    play(op, [("Idle_TalkingPhone_Loop", 1, FRAME_END)])
    # --- pol4 (replay): families heading indoors ------------------------------------------------------
    p0, p1 = RANGES["pol4"]
    for i in range(4):
        v = villager(c, f"Indoors{i}", rnd)
        dp, dv = DOORS[(i * 3) % len(DOORS)]
        st = P(dp.x + rnd.choice((-5, 5)), 13.2)
        arr = walk_path(v, [st, ground(dp)], p0 + rnd.randint(0, 20), WALK, H)
        play(v, [("Walk_Loop", 1, p1)])
        scale_vis(v, [(p0, min(arr, p1))], v.scale[0])
    # --- alert street + evacuation + safe on the hill -------------------------------------------------
    gather = [P(x, d) for x, d in ((4, 54.5), (6, 55.5), (8, 54.2), (10, 55.8), (12, 54.6), (14, 56.2), (16, 54.8),
                                   (18, 56.4), (20, 55.0), (7, 57.4), (11, 57.8), (15, 58.0), (19, 58.2), (3, 56.6),
                                   (22, 56.8), (9, 52.8))]
    view_pt = P(0, 12, 0)
    sa = (EV["siren"], end("alert"))
    ev0, ev1 = RANGES["evac"]
    path = [Vector(p) for p in HILL_PATH]
    for i in range(16):
        kidp = i in (2, 6, 10, 13)
        v = villager(c, f"Villager{i:02d}", rnd, kid=kidp)
        dp, dvec = DOORS[i % len(DOORS)]
        s0_ = ground(dp + Vector((rnd.uniform(-0.6, 0.6), 0, 0)))
        out = walk_path(v, [s0_, P(s0_.x * 0.8, 13.5)], sa[0] + rnd.randint(0, 45), WALK, H)
        off = 3.0 + i * 1.9
        pts, acc = [], 0.0
        for k in range(len(path) - 1):
            Lk = (path[k + 1] - path[k]).length
            if acc + Lk > off and not pts:
                pts.append(path[k].lerp(path[k + 1], (off - acc) / Lk))
            if pts:
                pts.append(path[k + 1])
            acc += Lk
        side = Vector((rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6), 0))
        carry = (not kidp) and i % 4 == 1
        sp = (WALK_CARRY if carry else WALK) * (1.12 if kidp else 1.0)
        clear_keys_after(v, ev0 - 1)
        out = min(out, ev0 - 2)
        walk_path(v, [p + side for p in pts], ev0, sp, H)
        clear_keys_after(v, start("safe") - 1)
        place(v, gather[i], start("safe"), toward=view_pt)
        sc = 1.0
        scale_vis(v, [(sa[0], FRAME_END)], sc)
        idle = rnd.choice(["Idle_Rail_Loop", "Idle_FoldArms_Loop", "Idle_Loop", "Idle_Talking_Loop"]) if not kidp else "Idle_Loop"
        segs = [("Idle_Loop", 1, sa[0] - 1)]
        if out < ev0 - 24:
            segs += [("Walk_Loop", sa[0], out), ("Idle_Lantern_Loop" if i % 3 == 0 else "Idle_Loop", out + 1, ev0 - 1)]
        else:
            segs += [("Walk_Loop", sa[0], ev0 - 1)]
        segs += [("Walk_Carry_Loop" if carry else "Walk_Loop", ev0, ev1, 1.12 if kidp else 1.0), (idle, start("safe"), FRAME_END)]
        play(v, segs)


# ---------------------------------------------------------------------------------------------
# rain cards + cameras
# ---------------------------------------------------------------------------------------------
def rain_cards(cam, scn):
    m = bpy.data.materials.get("M_Rain")
    if not m:
        m = bpy.data.materials.new("M_Rain")
        m.use_nodes = True
        m.surface_render_method = "BLENDED"
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (260, 1.2, 1)
        info = nt.nodes.new("ShaderNodeObjectInfo")
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        driver(mp.inputs["Location"], "default_value", "frame*0.09", index=1)
        add = nt.nodes.new("ShaderNodeVectorMath")
        add.operation = "ADD"
        nt.links.new(mp.outputs["Vector"], add.inputs[0])
        nt.links.new(info.outputs["Random"], add.inputs[1])
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 1.0
        nz.inputs["Detail"].default_value = 0.0
        nt.links.new(add.outputs["Vector"], nz.inputs["Vector"])
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.70
        ramp.color_ramp.elements[1].position = 0.75
        nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
        val = nt.nodes.new("ShaderNodeValue")
        driver(val.outputs[0], "default_value", "rain*0.22", vars=[("rain", "SCENE", scn, '["rain"]')])
        mul = nt.nodes.new("ShaderNodeMath")
        mul.operation = "MULTIPLY"
        nt.links.new(ramp.outputs["Color"], mul.inputs[0])
        nt.links.new(val.outputs[0], mul.inputs[1])
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = (0.75, 0.82, 1.0, 1)
        em.inputs["Strength"].default_value = 1.4
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mix = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(mul.outputs[0], mix.inputs[0])
        nt.links.new(tr.outputs[0], mix.inputs[1])
        nt.links.new(em.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs["Surface"])
    half = math.atan(18 / cam.data.lens)
    for dist in (5.0, 14.0):
        hgt = 2 * dist * math.tan(half) * 1.15
        p = prim("plane", f"{cam.name}_rain", cam.users_collection[0], loc=(0, 0, -dist), rot=(0, 0, 0.08),
                 scale=(hgt * 9 / 16 * 1.2, hgt, 1), mat=m)
        p.parent = cam
        p.visible_shadow = False


def _fc_eval(obj, path, f):
    return Vector([fc.evaluate(f) for fc in sorted((fc for fc in fcurves(obj) if fc.data_path == path),
                                                     key=lambda fc: fc.array_index)])


def camera(scn, name, keys, lens=28, focus=None, fstop=2.8, rain=True, interp="BEZIER", shake=0.04,
           lens_keys=None, whip_in=None, whip_out=None, whip_len=7):
    """keys: [(frame, cam location, look-at point)]. shake = handheld noise (m) on both.
    lens_keys: [(frame, mm)] for zoom punches. whip_in / whip_out: a direction (-1 left, +1 right) for a
    fast whip pan settling into the first key / leaving after the last one (it keeps going through the
    crossfade handle frames, and motion blur smears it)."""
    c = coll("Cameras")
    cam = bpy.data.objects.new(name, bpy.data.cameras.new(name))
    c.objects.link(cam)
    cam.data.lens = lens
    cam.data.clip_start = 0.02
    cam.data.clip_end = 4000
    tgt = empty(name + "_tgt", c=c)
    con = cam.constraints.new("TRACK_TO")
    con.target = tgt
    con.track_axis = "TRACK_NEGATIVE_Z"
    con.up_axis = "UP_Y"
    for f, loc, look in keys:
        key(cam, "location", f, Vector(loc), interp)
        key(tgt, "location", f, Vector(look), interp)
    for f, mm in (lens_keys or []):
        key(cam.data, "lens", f, mm, "BEZIER")

    def side_offset(f, d):
        cp, tp = _fc_eval(cam, "location", f), _fc_eval(tgt, "location", f)
        v = tp - cp
        side = v.cross(Vector((0, 0, 1))).normalized()
        return side * (v.length * 1.1 * d)

    if whip_in:
        f0 = keys[0][0]
        settle = _fc_eval(tgt, "location", f0 + whip_len)
        start = Vector(keys[0][2]) + side_offset(f0, -whip_in)
        key(tgt, "location", f0, start, "BEZIER")
        key(tgt, "location", f0 + whip_len, settle, "BEZIER")
    if whip_out:
        f1 = keys[-1][0]
        hold = _fc_eval(tgt, "location", f1 - whip_len)
        key(tgt, "location", f1 - whip_len, hold, "BEZIER")
        key(tgt, "location", f1, Vector(keys[-1][2]) + side_offset(f1, whip_out * 0.6), "LINEAR")
        key(tgt, "location", f1 + 12, Vector(keys[-1][2]) + side_offset(f1, whip_out * 1.8), "LINEAR")
    if shake:
        add_noise(cam, "location", shake, 30.0)
        add_noise(tgt, "location", shake * 1.6, 22.0)
    if focus is not None:
        cam.data.dof.use_dof = True
        cam.data.dof.focus_object = focus
        cam.data.dof.aperture_fstop = fstop
    if rain:
        rain_cards(cam, scn)
    return cam


def cut(scn, cam, frame, label):
    m = scn.timeline_markers.new(label, frame=frame)
    m.camera = cam
    CAMS[label] = cam


def orbit(center, r0, r1, a0, a1, z0, z1, f0, f1, look=None, n=6):
    """Keys for an arc around center: radius, angle (deg) and height eased from start to end values."""
    out = []
    for i in range(n):
        t = i / (n - 1)
        e = t * t * (3 - 2 * t)
        r, a, z = r0 + (r1 - r0) * e, math.radians(a0 + (a1 - a0) * e), z0 + (z1 - z0) * e
        out.append((round(f0 + (f1 - f0) * t), Vector((center.x + r * math.cos(a), center.y + r * math.sin(a), center.z + z)),
                    look if look is not None else center))
    return out


def build_cameras(scn, W_, nodepos, labels):
    rin, hin = W_["rin"], W_["hin"]
    R = RANGES
    ph = hin["phone"]
    y0 = river_y

    # --- the night before: big sweeping moves ------------------------------------------------------
    a, b = R["hook"]
    # drone dive down the valley: starts on the moonlit peaks, tilts down as it drops toward the village
    cut(scn, camera(scn, "C_hook", [(a, (-250, -14, 125), (60, 30, 135)), (mid("hook", 0.45), (-185, -4, 86), (20, 18, 40)),
                                    (b, (-108, 6, 30), (0, 14, 1))], 22, shake=0.25,
                    lens_keys=[(a, 20), (b, 28)]), a, "hook")
    a, b = R["village"]
    # low tracking shot along the river bank, parallax past the houses, keeping pace with the walker
    cut(scn, camera(scn, "C_village", [(a, (-23.0, y0(-23.0) + 5.3, 1.2), P(-12.5, 7.6, 1.2)),
                                       (b, (-12.5, y0(-12.5) + 5.2, 1.6), P(-1.5, 8.2, 1.0))], 32, shake=0.03,
                    lens_keys=[(a, 30), (b, 36)]), a, "village")
    a, b = R["fire"]
    m = phrase("fire", 2) - 4
    fc = P(*FIRE_C, 4)
    # crane up over the roofs to reveal the ridge as the lightning hits
    cut(scn, camera(scn, "C_fire_a", [(a, P(-4.5, 14.0, 8.0), fc + Vector((0, 0, 2))),
                                      (m - 1, P(-2.5, 12.5, 12.5), fc + Vector((0, 0, 10)))], 24,
                    lens_keys=[(a, 24), (m - 1, 32)]), a, "fire")
    # sweeping orbit round the burning slope, closing in, then whip away toward the village
    cut(scn, camera(scn, "C_fire_b", orbit(fc, 58, 36, 55, 135, 16, 9, m, b, look=fc + Vector((0, 0, 3))), 28,
                    shake=0.12, whip_out=-1), m, "fire_b")
    a, b = R["smoke"]
    # push through the smoky street into the coughing crowd
    cut(scn, camera(scn, "C_smoke", [(a, P(-31, 13.4, 2.3), P(-12, 13.6, 1.6)), (b, P(-21.0, 13.2, 1.5), P(-9, 13.4, 1.4))], 30,
                    shake=0.05, whip_in=-1, lens_keys=[(a, 26), (b, 34)]), a, "smoke")
    a, b = R["burst"]
    # looking up into the storm, then craning down into the downpour
    cut(scn, camera(scn, "C_burst", [(a, P(2, 8.8, 1.2), (10, -60, 90)), (mid("burst", 0.5), P(2.2, 8.7, 2.0), (9, -40, 40)),
                                     (b, P(2.5, 8.6, 2.6), (8, -10, 1))], 20, shake=0.08, whip_out=1), a, "burst")
    a, b = R["flood"]
    # the camera rises as the water comes, sliding along the bank
    cut(scn, camera(scn, "C_flood", [(a, (14, y0(14) + 12.4, 2.0), P(-12, 12, 0.6)), (b, (11, y0(11) + 12.9, 4.2), P(-14, 11, 0.0))],
                    24, shake=0.14, whip_out=-1), a, "flood")   # no whip in: it would swing past a house window
    a, b = R["slide"]
    # zoom punch onto the slope as it lets go
    cut(scn, camera(scn, "C_slide", [(a, P(-16, 12.5, 2.6), P(-46, 46, 12)), (b, P(-19.5, 13.2, 3.4), P(-38, 24, 1.5))],
                    24, shake=0.22, whip_in=-1, lens_keys=[(a, 22), (EV["slide"], 24), (EV["slide"] + 25, 38), (b, 32)]), a, "slide")
    a, b = R["silent"]
    # slow macro arc round the silent phone
    cut(scn, camera(scn, "C_silent", [(a, ph.location + Vector((0.62, -0.30, 0.36)), ph.location + Vector((-0.40, 0.45, 0.16))),
                                      (mid("silent"), ph.location + Vector((0.42, -0.50, 0.30)), ph.location + Vector((-0.30, 0.36, 0.10))),
                                      (b, ph.location + Vector((0.18, -0.48, 0.24)), ph.location + Vector((-0.10, 0.30, 0.06)))],
                    30, focus=ph, fstop=2.8, rain=False, shake=0.004), a, "silent")
    # --- the replay: the system at work --------------------------------------------------------------
    a, b = R["nodes"]
    pol = NODES["POL4"]["station"].location
    # from the sensor on its pole, rocket up into a high aerial of the whole valley
    cut(scn, camera(scn, "C_nodes", [(a, pol + Vector((2.0, -3.0, 1.6)), pol + Vector((0, 0, 3))),
                                     (phrase("nodes", 3), pol + Vector((5, -8, 6)), pol + Vector((0, 0, 3.5))),
                                     (b, Vector((-6, -34, 44)), Vector((-10, 8, 4)))], 24, shake=0.05,
                    lens_keys=[(a, 30), (phrase("nodes", 3), 24)]), a, "nodes")

    def closeup(name, kind, dist, up, a0, a1, lens=(30, 40), whip=None):
        """orbit round a sensor node with a slow push-in"""
        n = nodepos[kind]
        st = NODES[kind]["station"]
        face = math.degrees(st.rotation_euler.z) - 90            # node front faces the station's -Y
        a, b = R[name]
        keys = orbit(n, dist, dist * 0.72, face + a0, face + a1, up, up * 0.5, a, b, look=n + Vector((0, 0, 0.05)))
        return camera(scn, "C_" + name, keys, lens[0], shake=0.03, lens_keys=[(a, lens[0]), (b, lens[1])], whip_in=whip)
    cut(scn, closeup("fir3", "FIR3", 3.6, 0.5, -35, 25), R["fir3"][0], "fir3")
    n = nodepos["POL4"]
    a, b = R["pol4"]
    cut(scn, camera(scn, "C_pol4", [(a, P(-20, 13.0, 1.8), n + Vector((0, 0, -0.3))), (mid("pol4"), P(-18.2, 12.4, 2.6), n + Vector((0, 0, -0.4))),
                                    (b, P(-15.5, 12.2, 3.4), n + Vector((0, 0, -0.8)))], 28, shake=0.03,
                    lens_keys=[(a, 26), (b, 34)]), a, "pol4")
    n = nodepos["FLD1"]
    a, b = R["fld1"]
    # crane down past the flood node to the rising river
    cut(scn, camera(scn, "C_fld1", [(a, n + Vector((-2.4, -2.2, 1.6)), n + Vector((0, 0, -0.2))),
                                    (b, n + Vector((1.6, -2.9, -1.0)), n + Vector((0, 0, -1.2)))], 28, shake=0.03,
                    whip_in=1), a, "fld1")
    cut(scn, closeup("sld2", "SLD2", 5.5, 1.8, -5, 35, (28, 36)), R["sld2"][0], "sld2")
    a, b = R["lora"]
    # high orbit over the valley while the radio links light up
    vc = Vector((0, 20, 0))
    cut(scn, camera(scn, "C_lora", orbit(vc, 110, 95, 200, 238, 62, 82, a, b, look=Vector((2, 22, 6))), 24, shake=0.15,
                    whip_in=1), a, "lora")
    a, b = R["ai"]
    o = BW.SET_RELIEF
    cut(scn, camera(scn, "C_ai", [(a, o + Vector((0.8, -5.2, 2.2)), o + Vector((0, 2, 2.2))),
                                  (phrase("ai", 1), o + Vector((0.0, -3.2, 1.9)), o + Vector((-0.4, 0.8, 1.8))),
                                  (b, o + Vector((-0.9, -2.3, 1.7)), o + Vector((-0.9, 0.4, 1.6)))], 28, rain=False, shake=0.01,
                    lens_keys=[(a, 26), (b, 34)]), a, "ai")
    a, b = R["alert"]
    m = EV["siren"]
    cut(scn, camera(scn, "C_alert_a", [(a, ph.location + Vector((0.40, -0.45, 0.32)), ph.location + Vector((-0.35, 0.40, 0.14))),
                                       (m - 1, ph.location + Vector((0.10, -0.24, 0.30)), ph.location)], 32,
                    focus=ph, fstop=2.2, rain=False, shake=0.004, whip_out=1), a, "alert")
    sp = SIREN["p"]
    # low angle on the wailing siren, then tilt down to the street as doors open
    cut(scn, camera(scn, "C_alert_b", [(m, sp + Vector((-6, -4.5, 0.8)), sp + Vector((0, 0, 7.0))),
                                       (b, P(-5, 13.2, 1.8), sp + Vector((2, 1, 2.0)))], 20, shake=0.08, whip_in=1,
                    lens_keys=[(m, 18), (b, 26)]), m, "alert_b")
    a, b = R["evac"]
    hp = HILL_PATH
    # drone follows the families up the hill, rising and swinging round them
    cut(scn, camera(scn, "C_evac", [(a, P(6.5, 17.5, 3.0), hp[3] + Vector((0, 0, 1.5))),
                                    (mid("evac"), P(8.5, 22.0, 5.0), hp[4] + Vector((0, 0, 1.5))),
                                    (b, P(2.0, 28.0, 7.5), hp[5] + Vector((0, 0, 1.5)))], 26, shake=0.04), a, "evac")
    a, b = R["safe"]
    # from the families on the hill, pull back and up to the empty, flooded village
    cut(scn, camera(scn, "C_safe", [(a, P(12, 60.6, 4.6), P(4, 16, 0)), (b, P(15, 70.0, 16.0), P(2, 12, -1))], 24, shake=0.03,
                    lens_keys=[(a, 30), (b, 24)]), a, "safe")
    a, b = R["outro"]
    # big arcing pull-back over the valley
    cut(scn, camera(scn, "C_outro", [(a, (-30, 2, 28), (5, 22, 2)), (mid("outro"), (-85, -30, 62), (5, 22, 1)),
                                     (b, (-150, -6, 105), (5, 22, 0))], 26, shake=0.12), a, "outro")
    a, b = R["end"]
    cut(scn, camera(scn, "C_end", [(a, (-150, -6, 105), (5, 22, 0)), (b, (-175, -8, 125), (5, 22, 45))], 26, shake=0.1), a, "end")
    for lab in labels:
        for lbl, cam in CAMS.items():
            con = lab.constraints.new("TRACK_TO")
            con.target = cam
            con.track_axis = "TRACK_Z"
            con.up_axis = "UP_Y"
            mk = [m_ for m_ in scn.timeline_markers if m_.name == lbl][0]
            nxt = min([m_.frame for m_ in scn.timeline_markers if m_.frame > mk.frame] + [FRAME_END + 1])
            key(con, "influence", 0, 0.0, "CONSTANT")
            key(con, "influence", mk.frame, 1.0, "CONSTANT")
            key(con, "influence", nxt, 0.0, "CONSTANT")


# ---------------------------------------------------------------------------------------------
def animate(scn, W_):
    random.seed(4)
    nodepos = node_world()
    fx = coll("FX")
    anim_state(scn, W_["water"])
    bolt(fx, P(FIRE_C[0] + 4, FIRE_C[1] - 6, 120), P(FIRE_C[0], FIRE_C[1], 6), EV["strike1"])
    bolt(fx, (-120, -150, 140), (-110, -140, 60), EV["rain1"] + 40, "Bolt2")
    bolt(fx, P(38, -24, 110), P(36, -18.5, 2), EV["strike2"], "Bolt3")
    anim_clouds(fx, scn)
    anim_fire(fx)
    anim_slide(fx)
    anim_windows()
    anim_cart(W_["cart"])
    scn["siren"] = 0
    anim_siren(scn)
    labels = anim_nodes(fx, scn, nodepos)
    anim_ultrasonic(fx, nodepos)
    anim_lora(fx, nodepos)
    anim_relief_interior(W_["rin"])
    phone_screens(coll("Interiors"), W_["hin"])
    anim_people(coll("People"), W_["hin"], W_["rin"])
    build_cameras(scn, W_, nodepos, labels)
    scn.camera = CAMS["hook"]
    scn.render.filepath = "//frames/f_"
    scn.render.image_settings.file_format = "PNG"
    scn.render.use_overwrite = False
    scn.render.use_placeholder = True
