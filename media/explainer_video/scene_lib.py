"""Helpers shared by build_scene.py: materials, asset import, keyframes, characters."""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix, noise

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
A = os.path.join(HERE, "assets")
KEN_TOWN = os.path.join(A, "kenney/fantasy-town-kit/Models/GLB format")
KEN_CAR = os.path.join(A, "kenney/car-kit/Models/GLB format")
KEN_NAT = os.path.join(A, "kenney/nature-kit/Models/GLTF format")
Q_NAT = os.path.join(A, "quaternius_nature/glTF")
Q_CHAR = os.path.join(A, "quaternius_base_characters/Universal Base Characters[Standard]")
Q_ANIM = os.path.join(A, "quaternius_animation_library/Universal Animation Library[Standard]/Unreal-Godot/UAL1_Standard.glb")
STL = os.path.join(ROOT, "hardware/enclosures/stl")
IMG = os.path.join(ROOT, "project_images")
FONT_BOLD = "/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf"
FONT_UNI = "/Library/Fonts/Arial Unicode.ttf"


# ---------------------------------------------------------------------------------------------
# collections / objects
# ---------------------------------------------------------------------------------------------
def coll(name, parent=None):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    p = parent or bpy.context.scene.collection
    if c.name not in [x.name for x in p.children]:
        p.children.link(c)
    return c


def link(obj, c):
    for uc in list(obj.users_collection):
        uc.objects.unlink(obj)
    c.objects.link(obj)
    return obj


def empty(name, loc=(0, 0, 0), c=None, size=0.5):
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = size
    e.location = loc
    (c or bpy.context.scene.collection).objects.link(e)
    return e


def mesh_obj(name, me, c, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
    o = bpy.data.objects.new(name, me)
    o.location = loc
    o.rotation_euler = rot
    o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
    c.objects.link(o)
    return o


def prim(kind, name, c, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), mat=None, **kw):
    """Create a primitive with bmesh (no operator context needed)."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    if kind == "cube":
        bmesh.ops.create_cube(bm, size=1.0)
    elif kind == "cyl":
        bmesh.ops.create_cone(bm, cap_ends=True, segments=kw.get("seg", 16), radius1=0.5, radius2=0.5, depth=1.0)
    elif kind == "cone":
        bmesh.ops.create_cone(bm, cap_ends=True, segments=kw.get("seg", 8), radius1=0.5, radius2=kw.get("r2", 0.0), depth=1.0)
    elif kind == "ico":
        bmesh.ops.create_icosphere(bm, subdivisions=kw.get("sub", 1), radius=0.5)
    elif kind == "uv":
        bmesh.ops.create_uvsphere(bm, u_segments=kw.get("seg", 16), v_segments=kw.get("ring", 8), radius=0.5)
    elif kind == "plane":
        bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    elif kind == "torus":
        R, r, seg, rs = kw.get("R", 0.5), kw.get("r", 0.03), kw.get("seg", 40), kw.get("rs", 6)
        verts = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            ring = []
            for j in range(rs):
                b = 2 * math.pi * j / rs
                ring.append(bm.verts.new(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b))))
            verts.append(ring)
        for i in range(seg):
            for j in range(rs):
                bm.faces.new((verts[i][j], verts[(i + 1) % seg][j], verts[(i + 1) % seg][(j + 1) % rs], verts[i][(j + 1) % rs]))
    bm.to_mesh(me)
    bm.free()
    o = mesh_obj(name, me, c, loc, rot, scale)
    if mat:
        o.data.materials.append(mat)
    if kw.get("smooth"):
        for p in o.data.polygons:
            p.use_smooth = True
    return o


# ---------------------------------------------------------------------------------------------
# materials
# ---------------------------------------------------------------------------------------------
def mat_basic(name, color, rough=0.6, emit=None, strength=0.0, metal=0.0, alpha=1.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color[:3], 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*emit[:3], 1)
        b.inputs["Emission Strength"].default_value = strength
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
        m.surface_render_method = "BLENDED"
    m.diffuse_color = (*color[:3], 1)
    return m


def mat_emit(name, color, strength=5.0, alpha=1.0):
    """Pure emission (glows, UI, LEDs)."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color[:3], 1)
    em.inputs["Strength"].default_value = strength
    if alpha < 1:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mix = nt.nodes.new("ShaderNodeMixShader")
        mix.inputs[0].default_value = alpha
        nt.links.new(tr.outputs[0], mix.inputs[1])
        nt.links.new(em.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs["Surface"])
        m.surface_render_method = "BLENDED"
    else:
        nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def mat_image(name, path, strength=1.0, crop_top=0.0):
    """Emissive screen showing an image; crop_top trims that fraction off the top (browser bar)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(path, check_existing=True)
    em.inputs["Strength"].default_value = strength
    if crop_top:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (1, 1 - crop_top, 1)
        nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m, tex.image


def driver(target, path, expr, index=-1, vars=()):
    """vars: (name, id_type, id, data_path)"""
    fc = target.driver_add(path, index) if index >= 0 else target.driver_add(path)
    d = fc.driver
    d.type = "SCRIPTED"
    for n, idt, idb, dp in vars:
        v = d.variables.new()
        v.name = n
        v.type = "SINGLE_PROP"
        v.targets[0].id_type = idt
        v.targets[0].id = idb
        v.targets[0].data_path = dp
    d.expression = expr
    return fc


# ---------------------------------------------------------------------------------------------
# keyframes
# ---------------------------------------------------------------------------------------------
PREF = bpy.context.preferences.edit


def key(obj, path, frame, value=None, interp="BEZIER", index=-1):
    """Insert a keyframe. interp applies to the segment that starts at this key."""
    if value is not None:
        tgt = obj
        attr = path
        if path.startswith('["'):
            obj[path[2:-2]] = value
        elif index >= 0:
            getattr(obj, path)[index] = value
        else:
            setattr(obj, path, value)
    obj.keyframe_insert(path, frame=frame, index=index)
    set_interp(obj, path, frame, interp, index)


def set_interp(obj, path, frame, interp, index=-1):
    """Background Blender ignores the new-key interpolation preference, so set it on the key."""
    idb = obj.id_data
    full = path if obj == idb else obj.path_from_id(path)
    for fc in fcurves(idb):
        if fc.data_path == full and (index < 0 or fc.array_index == index):
            for kp in fc.keyframe_points:
                if abs(kp.co.x - frame) < 0.01:
                    kp.interpolation = interp
                    if interp == "BACK":
                        kp.easing = "EASE_OUT"
                        kp.back = 2.2


def vis(obj, ranges, frame_end=4000):
    """Show obj (render + viewport) only inside the given (start, end) frame ranges."""
    obj.hide_render = True
    obj.hide_viewport = False
    key(obj, "hide_render", 0, True, "CONSTANT")
    for a, b in ranges:
        key(obj, "hide_render", a, False, "CONSTANT")
        key(obj, "hide_render", b + 1, True, "CONSTANT")


def scale_vis(obj, ranges, s=1.0, pop=0):
    """Show via scale (works for whole parented hierarchies). pop>0 = overshoot pop-in frames."""
    key(obj, "scale", 0, (0.0001,) * 3, "CONSTANT")
    for a, b in ranges:
        if pop:
            key(obj, "scale", a, (0.0001,) * 3, "BACK")
            key(obj, "scale", a + pop, (s,) * 3, "CONSTANT")
        else:
            key(obj, "scale", a, (s,) * 3, "CONSTANT")
        key(obj, "scale", b + 1, (0.0001,) * 3, "CONSTANT")


def fcurves(idb):
    ad = idb.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    out = []
    if hasattr(act, "layers") and len(act.layers):
        for layer in act.layers:
            for st in layer.strips:
                cb = st.channelbag(ad.action_slot)
                if cb:
                    out += list(cb.fcurves)
    elif hasattr(act, "fcurves"):
        out = list(act.fcurves)
    return out


def add_noise(idb, path, strength, scale=8.0, phase=None):
    for fc in fcurves(idb):
        if fc.data_path == path:
            m = fc.modifiers.new("NOISE")
            m.strength = strength
            m.scale = scale
            m.phase = phase if phase is not None else random.uniform(0, 100)


# ---------------------------------------------------------------------------------------------
# asset import (cached: each file imported once, then linked duplicates)
# ---------------------------------------------------------------------------------------------
_LIB = {}
LIB_COLL = None


def lib_coll():
    global LIB_COLL
    if LIB_COLL is None:
        LIB_COLL = coll("_library")
        LIB_COLL.hide_render = True
        LIB_COLL.hide_viewport = True
    return LIB_COLL


def load_glb(path):
    """Import a glTF/GLB once into the hidden library; return its root objects joined into one mesh."""
    if path in _LIB:
        return _LIB[path]
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == "MESH"]
    # bake transforms, join into a single mesh object
    for o in meshes:
        mw = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = mw
    for o in meshes:
        o.data = o.data.copy() if o.data.users > 1 else o.data
        o.data.transform(o.matrix_world)
        o.matrix_world = Matrix()
    if len(meshes) > 1:
        ctx = {"active_object": meshes[0], "selected_editable_objects": meshes, "object": meshes[0]}
        with bpy.context.temp_override(**ctx):
            bpy.ops.object.join()
    base = meshes[0]
    for o in [x for x in bpy.data.objects if x not in before and x != base]:
        bpy.data.objects.remove(o)
    base.name = "LIB_" + os.path.splitext(os.path.basename(path))[0]
    link(base, lib_coll())
    _LIB[path] = base
    return base


def inst(path, name, c, loc=(0, 0, 0), rot_z=0.0, scale=1.0, rot=None):
    src = load_glb(path)
    o = bpy.data.objects.new(name, src.data)
    o.location = loc
    o.rotation_euler = rot if rot else (0, 0, rot_z)
    o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
    c.objects.link(o)
    return o


def town(n):
    return os.path.join(KEN_TOWN, n + ".glb")


def car(n):
    return os.path.join(KEN_CAR, n + ".glb")


def knat(n):
    return os.path.join(KEN_NAT, n + ".glb")


def qnat(n):
    return os.path.join(Q_NAT, n + ".gltf")


def load_stl(name):
    """Import an enclosure STL once (in metres) into the library."""
    p = os.path.join(STL, name + ".STL")
    if p in _LIB:
        return _LIB[p]
    before = set(bpy.data.objects)
    bpy.ops.wm.stl_import(filepath=p, global_scale=0.001)
    o = [x for x in bpy.data.objects if x not in before][0]
    o.name = "LIB_" + name
    o.data.transform(o.matrix_basis)      # importer puts the mm->m scale on the object
    o.matrix_basis = Matrix()
    for poly in o.data.polygons:
        poly.use_smooth = False
    link(o, lib_coll())
    _LIB[p] = o
    return o


# ---------------------------------------------------------------------------------------------
# 3D text
# ---------------------------------------------------------------------------------------------
_FONTS = {}


def font(path):
    if path not in _FONTS:
        _FONTS[path] = bpy.data.fonts.load(path)
    return _FONTS[path]


def text3d(name, body, c, loc=(0, 0, 0), rot=(math.radians(90), 0, 0), size=1.0, mat=None,
           fontpath=FONT_BOLD, align="CENTER", extrude=0.0):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.font = font(fontpath)
    cu.size = size
    cu.align_x = align
    cu.align_y = "CENTER"
    cu.extrude = extrude
    o = bpy.data.objects.new(name, cu)
    o.location = loc
    o.rotation_euler = rot
    c.objects.link(o)
    if mat:
        cu.materials.append(mat)
    return o


# ---------------------------------------------------------------------------------------------
# characters: Microsoft Rocketbox avatars (MIT) -- realistic, motion-captured animation library on
# the same 3ds Max biped skeleton, so the clips drive every avatar directly.
# make_person() returns a ROOT empty that is moved along paths; the armature hangs under it.
# ---------------------------------------------------------------------------------------------
RB = os.path.join(A, "rocketbox/Assets")
CHAR = {}
ACTIONS = {}         # clip name ("m_walk_neutral_01") -> action
CLIP_SPEED = {}      # walk/run clip -> m/s of its baked forward motion (before we strip it)
CLIP_REST = {}       # clip -> {bone: (parent name, rest matrix_local)} of the skeleton it was authored on
RETARGET = {}        # (avatar key, clip) -> action converted to that avatar's rest pose
WALK = 0.975         # path speed (m/s) for a normal walk
JOG = 2.6

AVATARS = {          # role pools (Rocketbox folder/name)
    "F": ["Adults/Female_Adult_03", "Adults/Female_Adult_07", "Adults/Female_Adult_09", "Adults/Female_Adult_14"],
    "M": ["Adults/Male_Adult_03", "Adults/Male_Adult_04", "Adults/Male_Adult_06", "Adults/Male_Adult_10",
          "Adults/Male_Adult_13", "Adults/Male_Adult_16"],
    "kidF": ["Children/Female_Child_01"], "kidM": ["Children/Male_Child_01"],
    "grandma": ["Adults/Female_Adult_04"], "fire": ["Professions/Fire_Male_02", "Professions/Fire_Male_05"],
}
# generic action names used by build_anim -> per-sex Rocketbox clip
GENERIC = {
    "Walk_Loop": "walk_neutral_01", "Walk_Carry_Loop": "walk_slow_01", "Jog_Fwd_Loop": "run_neutral",
    "Idle_Loop": "idle_neutral_01", "Idle_Loop2": "idle_neutral_02", "Idle_Breathe": "idle_breathe_01",
    "Idle_Talking_Loop": "gestic_talk_neutral_01", "Idle_Listen": "gestic_listen_neutral_01",
    "Idle_Rail_Call": "wave_01", "OverhandThrow": "wave_01", "Idle_Rail_Loop": "idle_look_around_01",
    "Idle_Lantern_Loop": "idle_look_around_01", "Idle_FoldArms_Loop": "idle_waiting_01",
    "Consume": "idle_cough_01", "Cough2": "idle_cough_02", "Idle_TalkingPhone_Loop": "cell_phone_talk_01",
    "Texting": "cell_phone_textmessage", "Sitting_Idle_Loop": "sit_chair_idle_neutral_01",
    "Sitting_Look": "sit_chair_idle_look_around", "Sitting_Exit": "sit_stand_up_chair_01",
    "Interact": "crouch_idle", "Sitting_Talking_Loop": "sit_chair_idle_look_around",
}
PATH_SPEED = {"walk_neutral_01": WALK, "walk_slow_01": 0.8, "walk_fast_01": 1.4, "run_neutral": JOG}


def _import_fbx(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=path, use_anim=True)
    return [o for o in bpy.data.objects if o not in before]


def _clip_actions():
    for folder in ("all_animations_max_motextr_static", "all_animations_max_motextr_xy", "all_animations_max_motextr_xyz"):
        d = os.path.join(RB, "Animations", folder)
        if not os.path.isdir(d):
            continue
        for fn in sorted(os.listdir(d)):
            if not fn.endswith(".fbx"):
                continue
            name = fn.replace(".max.fbx", "")
            a0 = set(bpy.data.actions)
            new = _import_fbx(os.path.join(d, fn))
            arm = next(o for o in new if o.type == "ARMATURE")
            act = arm.animation_data.action
            obj_speed = _object_speed(arm) if folder.endswith("_xy") else 0.0
            # keep only bone channels (the travel of the walk clips is on the armature object)
            for fc in [fc for fc in fcurves(arm) if not fc.data_path.startswith("pose.bones")]:
                _remove_fcurve(arm, fc)
            if folder.endswith("_xy"):
                CLIP_SPEED[name] = obj_speed + _strip_travel(arm)
            CLIP_REST[name] = {b.name: (b.parent.name if b.parent else None, b.matrix_local.copy())
                               for b in arm.data.bones}
            act.name = name
            act.use_fake_user = True
            ACTIONS[name] = act
            for o in new:
                bpy.data.objects.remove(o)
            for a in set(bpy.data.actions) - a0 - {act}:
                bpy.data.actions.remove(a)


def _remove_fcurve(arm, fc):
    ad = arm.animation_data
    act = ad.action
    if hasattr(act, "layers") and len(act.layers):
        for layer in act.layers:
            for st in layer.strips:
                cb = st.channelbag(ad.action_slot)
                if cb and fc in list(cb.fcurves):
                    cb.fcurves.remove(fc)
                    return
    else:
        act.fcurves.remove(fc)


def _object_speed(arm):
    from shots import FPS
    sc = bpy.context.scene
    f0, f1 = (int(v) for v in arm.animation_data.action.frame_range)
    sc.frame_set(f0)
    p0 = arm.matrix_world.translation.copy()
    sc.frame_set(f1)
    p1 = arm.matrix_world.translation.copy()
    return (p1 - p0).to_2d().length / ((f1 - f0) / FPS)


def _strip_travel(arm):
    """Walk/run clips move the pelvis forward; measure that speed, then remove the linear drift from
    the pelvis location channels so the clip walks in place (we move the root along paths)."""
    from shots import FPS
    sc = bpy.context.scene
    act = arm.animation_data.action
    f0, f1 = (int(v) for v in act.frame_range)
    pb = arm.pose.bones["Bip01 Pelvis"]
    sc.frame_set(f0)
    p0 = (arm.matrix_world @ pb.matrix).translation.copy()
    sc.frame_set(f1)
    p1 = (arm.matrix_world @ pb.matrix).translation.copy()
    speed = (p1 - p0).to_2d().length / ((f1 - f0) / FPS)
    for fc in fcurves(arm):
        if fc.data_path == 'pose.bones["Bip01 Pelvis"].location':
            kp = fc.keyframe_points
            if len(kp) < 2:
                continue
            v0, v1 = kp[0].co.y, kp[-1].co.y
            # only strip channels that actually travel (bob and sway stay)
            if abs(v1 - v0) < 5.0:
                continue
            for k in kp:
                u = (k.co.x - f0) / max(1, f1 - f0)
                d = (v1 - v0) * u
                k.co.y -= d
                k.handle_left.y -= d
                k.handle_right.y -= d
    return speed


def _channels(act):
    out = {}
    for layer in act.layers:
        for st in layer.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    out[(fc.data_path, fc.array_index)] = fc
    return out


def _parent_rel(rest, b):
    par, m = rest[b]
    return (rest[par][1].inverted() @ m) if par and par in rest else m


def retarget(key, cname):
    """Copy of clip `cname` expressed in avatar `key`'s rest pose: every bone keeps the clip's
    armature-space orientation (rotation premultiplied by the constant rest-pose difference), the
    pelvis path is scaled by avatar/clip pelvis height, other translations and scales are dropped."""
    k = (key, cname)
    if k in RETARGET:
        return RETARGET[k]
    from mathutils import Quaternion
    arm = CHAR[key]["arm"]
    av = {b.name: (b.parent.name if b.parent else None, b.matrix_local.copy()) for b in arm.data.bones}
    cl = CLIP_REST[cname]
    act = ACTIONS[cname].copy()
    act.name = f"{cname}@{key.split('/')[-1]}"
    act.use_fake_user = True
    pre = arm.data.bones[0].name.split(" ")[0]          # children are rigged as "Bip02"
    if pre != "Bip01":
        for fc in _channels(act).values():
            fc.data_path = fc.data_path.replace('"Bip01 ', f'"{pre} ')
        cl = {k.replace("Bip01 ", pre + " "): ((p.replace("Bip01 ", pre + " ") if p else None), m) for k, (p, m) in cl.items()}
    ch = _channels(act)
    bones = sorted({dp.split('"')[1] for dp, _ in ch if dp.startswith("pose.bones")})
    root = f"{pre} Pelvis"
    ratio = av[root][1].translation.z / max(1e-6, cl[root][1].translation.z) if root in av and root in cl else 1.0
    for b in bones:
        q_paths = [ch.get((f'pose.bones["{b}"].rotation_quaternion', i)) for i in range(4)]
        l_paths = [ch.get((f'pose.bones["{b}"].location', i)) for i in range(3)]
        s_paths = [ch.get((f'pose.bones["{b}"].scale', i)) for i in range(3)]
        if b not in av or b not in cl:
            continue
        if all(q_paths):
            A = (_parent_rel(av, b).to_quaternion().inverted() @ _parent_rel(cl, b).to_quaternion())
            n = len(q_paths[0].keyframe_points)
            for j in range(n):
                q = Quaternion([q_paths[i].keyframe_points[j].co.y for i in range(4)])
                q2 = A @ q
                for i in range(4):
                    kp = q_paths[i].keyframe_points[j]
                    kp.co.y = q2[i]
                    kp.interpolation = "LINEAR"
        if all(l_paths):
            if b == root:
                Rc, hc = cl[b][1].to_3x3(), cl[b][1].translation
                Ra, ha = av[b][1].to_3x3(), av[b][1].translation
                n = len(l_paths[0].keyframe_points)
                for j in range(n):
                    loc = Vector([l_paths[i].keyframe_points[j].co.y for i in range(3)])
                    pa = (hc + Rc @ loc) * ratio
                    la = Ra.inverted() @ (pa - ha)
                    for i in range(3):
                        kp = l_paths[i].keyframe_points[j]
                        kp.co.y = la[i]
                        kp.interpolation = "LINEAR"
            else:
                for fc in l_paths:
                    _remove_fc(act, fc)
        for fc in s_paths:
            if fc:
                _remove_fc(act, fc)
    for fc in _channels(act).values():
        fc.update()
    RETARGET[k] = act
    return act


def _remove_fc(act, fc):
    for layer in act.layers:
        for st in layer.strips:
            for cb in st.channelbags:
                if fc in list(cb.fcurves):
                    cb.fcurves.remove(fc)
                    return


def _materials(mesh_obj, tex_dir):
    """Rebuild the avatar materials from the colour maps (the FBX paths point at the authors' disk)."""
    for slot in mesh_obj.material_slots:
        m = slot.material
        if not m or m.get("rb_done"):
            continue
        base = m.name.split(".")[0]                    # e.g. m019_body
        img_path = os.path.join(tex_dir, base + "_color.tga")
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        b = nt.nodes.new("ShaderNodeBsdfPrincipled")
        b.inputs["Roughness"].default_value = 0.62
        if "Coat Weight" in b.inputs and "head" in base:
            b.inputs["Subsurface Weight"].default_value = 0.08
        if os.path.exists(img_path):
            tex = nt.nodes.new("ShaderNodeTexImage")
            tex.image = bpy.data.images.load(img_path, check_existing=True)
            nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
            nt.links.new(tex.outputs["Alpha"], b.inputs["Alpha"])
            m.surface_render_method = "DITHERED"
        nt.links.new(b.outputs[0], out.inputs["Surface"])
        m["rb_done"] = True


def _load_avatar(key):
    if key in CHAR:
        return CHAR[key]
    folder = os.path.join(RB, "Avatars", key)
    name = key.split("/")[-1]
    new = _import_fbx(os.path.join(folder, "Export", name + ".fbx"))
    arm = next(o for o in new if o.type == "ARMATURE")
    meshes = [o for o in new if o.type == "MESH"]
    for o in new:
        if o.type not in ("ARMATURE", "MESH"):
            bpy.data.objects.remove(o)
    arm.animation_data_clear()
    for m in meshes:
        _materials(m, os.path.join(folder, "Textures"))
        m.animation_data_clear()
    for o in [arm] + meshes:
        link(o, lib_coll())
    CHAR[key] = dict(arm=arm, meshes=meshes)
    return CHAR[key]


def load_characters():
    if not ACTIONS:
        _clip_actions()
    return CHAR


def make_person(name, c, avatar="M", idx=0, scale=1.0, **_):
    """avatar: a pool key from AVATARS (picks pool[idx % len]) or a Rocketbox path."""
    load_characters()
    key = AVATARS[avatar][idx % len(AVATARS[avatar])] if avatar in AVATARS else avatar
    ch = _load_avatar(key)
    root = bpy.data.objects.new(name, None)
    root.empty_display_size = 0.3
    c.objects.link(root)
    arm = ch["arm"].copy()
    arm.name = name + "_rig"
    arm.animation_data_clear()
    c.objects.link(arm)
    arm.parent = root
    for m in ch["meshes"]:
        x = m.copy()
        x.name = name + "_mesh"
        x.parent = arm
        for md in x.modifiers:
            if md.type == "ARMATURE":
                md.object = arm
        c.objects.link(x)
    root["arm"] = arm.name
    root["avatar"] = key
    root["sex"] = "f" if ("Female" in key or "Grand" in key) else "m"
    root["fwd"] = -1.0           # Rocketbox characters face -Y
    root.scale = (scale,) * 3
    return root


def _rig(obj):
    return bpy.data.objects[obj["arm"]] if obj.type == "EMPTY" and "arm" in obj else obj


def _clip(root, generic):
    sx = root.get("sex", "m")
    base = GENERIC.get(generic, generic)
    for cand in (f"{sx}_{base}", f"m_{base}", f"f_{base}"):
        if cand in ACTIONS:
            return cand
    raise KeyError(generic)


BLEND = 8


def play(root, segments, phase=None):
    """segments: [(generic action, first frame, last frame, speed)] in time order, cross-faded over
    BLEND frames on two NLA tracks. Walk/run clips are retimed so feet match the path speed."""
    arm = _rig(root)
    ad = arm.animation_data or arm.animation_data_create()
    lo, hi = ad.nla_tracks.new(), ad.nla_tracks.new()
    rnd = random.Random(root.name)
    for i, seg in enumerate(segments):
        gname, a, b = seg[:3]
        speed = seg[3] if len(seg) > 3 else 1.0
        cname = _clip(root, gname)
        act = retarget(root["avatar"], cname) if "avatar" in root else ACTIONS[cname]
        if cname[2:] in PATH_SPEED and cname in CLIP_SPEED and CLIP_SPEED[cname] > 0.1:
            speed = speed * PATH_SPEED[cname[2:]] / CLIP_SPEED[cname]
        L = act.frame_range[1] - act.frame_range[0]
        a0 = int(a) - (BLEND if i else 0)
        if i == 0:
            a0 -= int(rnd.uniform(0, L / speed)) if phase is None else int(phase)
        b0 = int(b) + (BLEND if i < len(segments) - 1 else 0)
        tr = hi if i % 2 else lo
        st = tr.strips.new(f"{cname}_{a}", a0, act)
        if hasattr(st, "action_slot") and st.action_slot is None and len(act.slots):
            st.action_slot = act.slots[0]
        st.scale = 1.0 / speed
        st.repeat = max(0.05, (b0 - a0 + 1) / (L / speed))
        st.use_auto_blend = False
        st.extrapolation = "HOLD_FORWARD" if i == len(segments) - 1 else "NOTHING"
        if i % 2:
            st.blend_in = BLEND
            st.blend_out = BLEND if i < len(segments) - 1 else 0
    return root


def face_dir(arm, dx, dy):
    fwd = arm.get("fwd", 1.0)
    return math.atan2(dy, dx) - math.atan2(fwd, 0)


def walk_path(arm, pts, f0, speed, height_fn, step=4, ease=0.6):
    """Key arm location/rotation along a polyline at `speed` m/s starting at frame f0, easing in and out
    over `ease` seconds; heading looks 0.8 m ahead so corners turn smoothly. Returns arrival frame."""
    from shots import FPS
    pts = [Vector(p) for p in pts]
    seg_len = [(pts[i + 1] - pts[i]).length for i in range(len(pts) - 1)]
    total = sum(seg_len)

    def at(d):
        d = max(0.0, min(total, d))
        acc = 0.0
        for i, L in enumerate(seg_len):
            if d <= acc + L or i == len(seg_len) - 1:
                return pts[i].lerp(pts[i + 1], (d - acc) / L if L else 0)
            acc += L

    # distance covered vs time with a smooth start and stop
    e = ease
    cruise = max(0.0, (total - speed * e) / speed)
    dur = cruise + 2 * e
    f, prev = f0, None
    while True:
        t = (f - f0) / FPS
        if t < e:
            d = speed * t * t / (2 * e)
        elif t < e + cruise:
            d = speed * e / 2 + speed * (t - e)
        else:
            u = min(e, t - e - cruise)
            d = speed * e / 2 + speed * cruise + speed * (u - u * u / (2 * e))
        p = at(d)
        q = at(d + 0.8)
        dv = q - p if (q - p).length > 1e-3 else (pts[-1] - pts[-2])
        rot = face_dir(arm, dv.x, dv.y)
        if prev is not None:
            while rot - prev > math.pi:
                rot -= 2 * math.pi
            while rot - prev < -math.pi:
                rot += 2 * math.pi
        prev = rot
        arm.location = (p.x, p.y, height_fn(p.x, p.y))
        arm.rotation_euler = (0, 0, rot)
        key(arm, "location", f, None, "LINEAR")
        key(arm, "rotation_euler", f, None, "LINEAR")
        if t >= dur:
            break
        f += step
    return f
