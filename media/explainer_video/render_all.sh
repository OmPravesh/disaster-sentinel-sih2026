#!/bin/bash
# Full build: voice + sound -> scene -> 3D frames (resumable) -> final MP4.
#   ./render_all.sh            everything
#   SKIP_BUILD=1 ./render_all.sh   reuse build/explainer.blend and build/audio
set -euo pipefail
cd "$(dirname "$0")"
B=/Applications/Blender.app/Contents/MacOS/Blender
SAMPLES=${SAMPLES:-16}

if [ -z "${SKIP_BUILD:-}" ]; then
  $B -b --python-exit-code 1 --python make_audio.py
  $B -b --python-exit-code 1 --python build_scene.py
fi

# frame ranges to render (everything except the rewind, which edit.py builds from earlier frames)
RANGES=$(python3 -c "from shots import *; a,b=RANGES['rewind']; print(f'1 {a-1} {b+1} {FRAME_END}')")
read -r A1 B1 A2 B2 <<< "$RANGES"
echo "rendering frames $A1-$B1 and $A2-$B2 at $SAMPLES samples"

# existing PNGs are skipped (use_overwrite off, placeholders on), so this resumes after a stop
caffeinate -i $B -b build/explainer.blend \
  --python-expr "import bpy; bpy.context.scene.eevee.taa_render_samples=$SAMPLES; bpy.context.scene.render.resolution_percentage=100" \
  -s "$A1" -e "$B1" -a -s "$A2" -e "$B2" -a

# remove zero-byte placeholders a crash may have left, then report anything missing
find build/frames -name 'f_*.png' -size 0 -delete
MISSING=$(python3 -c "
import os
from shots import *
a,b=RANGES['rewind']
print(sum(1 for f in list(range(1,a))+list(range(b+1,FRAME_END+1)) if not os.path.exists(f'build/frames/f_{f:04d}.png')))")
if [ "$MISSING" != "0" ]; then echo "$MISSING frames missing - run again to finish"; exit 1; fi

# crossfade handles (outgoing camera rolling a few frames past each cut)
caffeinate -i $B -b build/explainer.blend --python-exit-code 1 --python render_handles.py -- "$SAMPLES" 100 build/handles

caffeinate -i $B -b --python-exit-code 1 --python edit.py -- --frames build/frames --pct 100
echo "done: $(pwd)/disaster_sentinel_explainer.mp4"
