#!/bin/zsh
# Quick 480p drafts of every scene in a part: ./draft_part.sh part1
cd "$(dirname "$0")"
part=$1
mkdir -p drafts/$part
for f in $part/s0*.py; do
  stem=${f:t:r}
  cls=$(grep -m1 -oE "^class [A-Za-z0-9_]+" $f | cut -d' ' -f2)
  .venv/bin/manimgx render $f $cls -r 854x480 --fps 30 -o drafts/$part/${stem[1,3]}.mp4 2>&1 | grep -E "^drafts.*mp4|rror|layout: [0-9]"
done
