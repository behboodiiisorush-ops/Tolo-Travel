#!/bin/bash
# Collect the v2 parts from the worker branches into framesb/ (frames on disk win: re-rendered ones are kept).
cd "$(dirname "$0")"
mkdir -p framesb
for K in 02 03 04 05 06 07 08; do
  git fetch -q origin claude/hs-s1b-part-$K 2>/dev/null || { echo "part $K: not yet"; continue; }
  git show FETCH_HEAD:blender/hostage_school/ep1/out/partb_$K.mp4 > /tmp/partb_$K.mp4 || continue
  declare -A START=([02]=1 [03]=125 [04]=249 [05]=373 [06]=497 [07]=621 [08]=743); A=${START[$K]}
  rm -rf /tmp/hsb_part; mkdir -p /tmp/hsb_part
  ffmpeg -v error -i /tmp/partb_$K.mp4 -start_number $A /tmp/hsb_part/f_%04d.png
  for f in /tmp/hsb_part/*.png; do b=$(basename $f); [ -s framesb/$b ] || mv $f framesb/$b; done
  echo "part $K: $(ls /tmp/partb_$K.mp4) from frame $A"
done
echo "framesb: $(ls framesb | wc -l) / 864"
