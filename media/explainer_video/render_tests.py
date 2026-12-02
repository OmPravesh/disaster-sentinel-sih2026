"""Test renders of the 3D scene.

    Blender -b build/explainer.blend --python render_tests.py -- PCT SAMPLES OUTDIR FRAME [FRAME ...]

Writes OUTDIR/f_####.png (same names as the real frames, so edit.py --frames OUTDIR can overlay them).
"""
import bpy, sys, os, time

args = sys.argv[sys.argv.index("--") + 1:]
pct, samples, out = int(args[0]), int(args[1]), args[2]
frames = [int(a) for a in args[3:]]
scn = bpy.context.scene
scn.render.resolution_percentage = pct
scn.eevee.taa_render_samples = samples
scn.render.use_overwrite = True
scn.render.use_placeholder = False
os.makedirs(out, exist_ok=True)
markers = sorted(scn.timeline_markers, key=lambda m: m.frame)
for f in frames:
    t = time.time()
    scn.frame_set(f)
    scn.camera = [m for m in markers if m.frame <= f][-1].camera
    scn.render.filepath = os.path.join(out, f"f_{f:04d}.png")
    bpy.ops.render.render(write_still=True)
    print("TEST", f, scn.camera.name, "%.1fs" % (time.time() - t))
