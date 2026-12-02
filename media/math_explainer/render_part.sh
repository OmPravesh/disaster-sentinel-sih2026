#!/bin/zsh
# Render every scene of a part at 1080p60, check margins, then assemble out/<part>.mp4 (+ .srt).
#   ./render_part.sh part1
set -e
cd "$(dirname "$0")"
part=$1
mkdir -p renders/$part
for f in $part/s0*.py; do
  stem=${f:t:r}
  cls=$(grep -m1 -oE "^class [A-Za-z0-9_]+" $f | cut -d' ' -f2)
  echo "== $stem ($cls)"
  .venv/bin/manimgx render $f $cls -r 1920x1080 --fps 60 -o renders/$part/${stem[1,3]}.mp4 2>&1 | grep -E "mp4|rror" || true
done
.venv/bin/python check_margins.py renders/$part/s0?.mp4 --margin 0.04 || echo "!! margin check found content near the edge"
.venv/bin/python assemble.py $part
