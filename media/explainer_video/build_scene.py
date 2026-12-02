"""Builds build/explainer.blend: the whole 3D world, every animation and one camera per shot.

    Blender -b --python build_scene.py                 # build + save
    Blender -b --python build_scene.py -- --views      # also render quick test views of the world
"""
import bpy, sys, os, math, random, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shots, scene_lib, build_world
for m in (shots, scene_lib, build_world):
    importlib.reload(m)
from shots import *
from scene_lib import *
from build_world import *

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
BUILD = os.path.join(HERE, "build")
os.makedirs(BUILD, exist_ok=True)
random.seed(1)


def setup_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scn = bpy.context.scene
    scn.name = "World"
    scn.render.engine = "BLENDER_EEVEE"
    scn.render.resolution_x, scn.render.resolution_y = RES_W, RES_H
    scn.render.fps = FPS
    scn.frame_start, scn.frame_end = 1, FRAME_END
    ee = scn.eevee
    ee.taa_render_samples = 24
    if hasattr(ee, "shadow_pool_size"):
        ee.shadow_pool_size = "2048"   # the forest needs more than 1024 MB
    for attr, val in (("use_raytracing", False), ("use_shadows", True), ("use_volumetric_shadows", False)):
        if hasattr(ee, attr):
            setattr(ee, attr, val)
    vs = scn.view_settings
    vs.view_transform = "AgX"
    for look in ("AgX - Punchy", "Punchy"):
        try:
            vs.look = look
            break
        except TypeError:
            pass
    vs.exposure = 0.55
    # motion blur + cinematic post (bloom, vignette) like the reference
    scn.render.use_motion_blur = True
    scn.render.motion_blur_shutter = 0.8          # longer than film's 180 deg: moves and whips smear more
    if hasattr(ee, "motion_blur_steps"):
        ee.motion_blur_steps = 1
    if hasattr(ee, "motion_blur_max"):
        ee.motion_blur_max = 128                   # px; the default 32 clips the blur of fast whips
    scn.render.film_transparent = False
    scn["rain"] = 0.0
    # sky: Poly Haven night HDRI, tinted toward a cartoon blue hour
    w = bpy.data.worlds.new("Night")
    scn.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(os.path.join(A, "hdri/qwantani_moonrise_puresky_2k.hdr"))
    tint = nt.nodes.new("ShaderNodeMix")
    tint.data_type = "RGBA"
    tint.blend_type = "MULTIPLY"
    tint.inputs["Factor"].default_value = 0.85
    tint.inputs["B"].default_value = (0.25, 0.4, 1.0, 1)
    nt.links.new(env.outputs["Color"], tint.inputs["A"])
    nt.links.new(tint.outputs["Result"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 0.7
    scn["sky"] = 0.7
    driver(bg.inputs["Strength"], "default_value", "sky", vars=[("sky", "SCENE", scn, '["sky"]')])
    # moonlight + cool fill
    for nm, en, rot, col in (("Moon", 4.2, (52, 0, -30), (0.64, 0.74, 1.0)),
                             ("Fill", 0.8, (65, 0, 150), (0.45, 0.42, 0.95))):
        L = bpy.data.lights.new(nm, "SUN")
        L.energy = en
        L.color = col
        L.angle = math.radians(3)
        o = bpy.data.objects.new(nm, L)
        o.rotation_euler = [math.radians(v) for v in rot]
        scn.collection.objects.link(o)
    setup_post(scn)
    lt = bpy.data.lights.new("Lightning", "SUN")
    lt.energy = 0
    lt.color = (0.8, 0.85, 1.0)
    lo = bpy.data.objects.new("Lightning", lt)
    lo.rotation_euler = (math.radians(20), 0, math.radians(60))
    scn.collection.objects.link(lo)
    return scn


def setup_post(scn):
    """Compositor (Blender 5 node-group API): bloom on lights and fire, soft vignette."""
    tree = bpy.data.node_groups.new("Post", "CompositorNodeTree")
    tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    scn.compositing_node_group = tree
    scn.render.use_compositing = True
    N, Lk = tree.nodes, tree.links.new
    out = N.new("NodeGroupOutput")
    rl = N.new("CompositorNodeRLayers")
    # aerial perspective: geometry fades into a night-blue haze with distance (the sky is left alone)
    vl = scn.view_layers[0]
    vl.use_pass_mist = True
    vl.use_pass_z = True
    ms = scn.world.mist_settings
    ms.start, ms.depth, ms.falloff = 140.0, 1700.0, "QUADRATIC"
    geo = N.new("ShaderNodeMath")
    geo.operation = "LESS_THAN"
    geo.inputs[1].default_value = 1.0e5
    Lk(rl.outputs["Depth"], geo.inputs[0])
    amt = N.new("ShaderNodeMath")
    amt.operation = "MULTIPLY"
    Lk(rl.outputs["Mist"], amt.inputs[0])
    Lk(geo.outputs[0], amt.inputs[1])
    amt2 = N.new("ShaderNodeMath")
    amt2.operation = "MULTIPLY"
    amt2.inputs[1].default_value = 0.6
    Lk(amt.outputs[0], amt2.inputs[0])
    haze = N.new("ShaderNodeMix")
    haze.data_type = "RGBA"
    haze.inputs["B"].default_value = (0.075, 0.105, 0.20, 1)
    Lk(amt2.outputs[0], haze.inputs["Factor"])
    Lk(rl.outputs["Image"], haze.inputs["A"])
    gl = N.new("CompositorNodeGlare")
    for nm, v in (("Type", "Bloom"), ("Quality", "Medium"), ("Threshold", 0.85), ("Strength", 0.55), ("Size", 0.6)):
        try:
            gl.inputs[nm].default_value = v
        except Exception as e:
            print("glare", nm, e)
    Lk(haze.outputs["Result"], gl.inputs["Image"])
    em = N.new("CompositorNodeEllipseMask")
    em.inputs["Size"].default_value = (0.95, 0.82)
    bl = N.new("CompositorNodeBlur")
    bl.inputs["Size"].default_value = (260, 260)
    Lk(em.outputs[0], bl.inputs["Image"])
    mr = N.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.6
    Lk(bl.outputs[0], mr.inputs["Value"])
    mx = N.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.blend_type = "MULTIPLY"
    mx.inputs["Factor"].default_value = 1.0
    Lk(gl.outputs["Image"], mx.inputs["A"])
    Lk(mr.outputs["Result"], mx.inputs["B"])
    Lk(mx.outputs["Result"], out.inputs[0])


def build_all(scn):
    cw = coll("World")
    build_terrain(cw)
    build_far(cw)
    water = build_water(cw, scn)
    cv = coll("Village")
    cart, lamps = build_village(cv)
    scn["wind"] = 0.2
    scn["haze"] = 0.0
    cf = coll("Forest")
    build_forest(cf, scn)
    slide = build_slide(coll("Slide"))
    haze = build_haze(coll("Haze"), scn)
    cn = coll("Nodes")
    build_nodes(cn)
    cr = coll("Relief")
    build_relief(cr)
    build_siren(cv)
    ci = coll("Interiors")
    rin = build_relief_interior(ci)
    hin = build_home_interior(ci)
    return dict(water=water, cart=cart, lamps=lamps, slide=slide, haze=haze, rin=rin, hin=hin)


def test_views(scn):
    """Low-res stills of the static world from a few angles."""
    views = {
        "aerial": ((-150, 4, 48), (0, 14, 0)),
        "village": ((-18, -2, 4.5), (0, 16, 2)),
        "slope": ((10, 20, 12), (-30, -25, 8)),
        "node": ((4.5, 2.2, 3.4), (6, 5, 3.8)),
        "hill": ((-10, 30, 10), (16, 64, 6)),
        "relief_int": ((SET_RELIEF.x + 0.5, SET_RELIEF.y - 4.5, 1.9), (SET_RELIEF.x - 0.2, SET_RELIEF.y + 1, 1.8)),
        "home_int": ((SET_HOME.x + 1.0, SET_HOME.y - 1.3, 0.95), (SET_HOME.x + 0.4, SET_HOME.y - 0.2, 0.6)),
        "slide": (tuple(P(-16, 12, 3.5)), tuple(P(-46, 40, 6))),
        "terraces": (tuple(P(10, 30, 8)), tuple(P(45, 45, 8))),
        "street": (tuple(P(-22, 13, 1.7)), tuple(P(-2, 13.5, 2.5))),
        "bridge": (tuple(P(20, 12, 3)), tuple(P(30, -4, 2))),
    }
    scn["haze"] = 1.0 if "haze" in ARGS else 0.0
    cam = bpy.data.objects.new("TestCam", bpy.data.cameras.new("TestCam"))
    scn.collection.objects.link(cam)
    tgt = empty("TestTarget")
    con = cam.constraints.new("TRACK_TO")
    con.target = tgt
    scn.camera = cam
    cam.data.lens = 24
    scn.render.resolution_percentage = 30
    scn.eevee.taa_render_samples = 8
    os.makedirs(os.path.join(BUILD, "views"), exist_ok=True)
    only = [a for a in ARGS if a in views]
    for name, (loc, look) in views.items():
        if only and name not in only:
            continue
        cam.location = loc
        tgt.location = look
        scn.render.filepath = os.path.join(BUILD, "views", name + ".png")
        bpy.ops.render.render(write_still=True)
        print("VIEW", scn.render.filepath)


if __name__ == "__main__":
    scn = setup_scene()
    W_ = build_all(scn)
    if "--views" in ARGS:
        test_views(scn)
    else:
        import build_anim
        importlib.reload(build_anim)
        build_anim.animate(scn, W_)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BUILD, "explainer.blend"))
        print("SAVED", os.path.join(BUILD, "explainer.blend"))
