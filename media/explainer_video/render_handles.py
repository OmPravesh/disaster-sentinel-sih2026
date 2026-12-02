"""Renders the crossfade "handles": at every camera cut, the outgoing camera keeps rolling for K more
frames, so the edit can dissolve from it into the new shot instead of hard-cutting.

    Blender -b build/explainer.blend --python render_handles.py -- SAMPLES PCT OUTDIR

Writes OUTDIR/h_####.png (frame numbers on the main timeline). Existing files are skipped, so it resumes.
"""
import bpy, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shots import *

K = 10                                  # dissolve length in frames
SKIP = {"hook", "nodes", "end"}         # first shot; after the rewind (built in the edit); end continues the outro move

samples, pct, outdir = sys.argv[sys.argv.index("--") + 1:][:3]
scn = bpy.context.scene
scn.eevee.taa_render_samples = int(samples)
scn.render.resolution_percentage = int(pct)
scn.render.image_settings.file_format = "PNG"
os.makedirs(outdir, exist_ok=True)

marks = sorted(scn.timeline_markers, key=lambda m: m.frame)
jobs = [(m.frame, prev.camera) for prev, m in zip(marks, marks[1:]) if m.name not in SKIP]
for m in marks:
    m.camera = None                     # otherwise the markers switch back to the new shot's camera
for f0, cam in jobs:
    scn.camera = cam
    for f in range(f0, f0 + K):
        out = os.path.join(outdir, f"h_{f:04d}.png")
        if os.path.exists(out):
            continue
        scn.frame_set(f)
        scn.render.filepath = out
        bpy.ops.render.render(write_still=True)
        print("HANDLE", f, cam.name, flush=True)
