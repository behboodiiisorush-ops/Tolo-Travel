#!/bin/bash
# Collect ep2 parts from the worker branches claude/hs-ep2-part-KK into frames/ (frames on disk win).
# (part 05 was re-rendered after the Sara fix: 965-1050 here, 08-10 by workers; old part 05 is no longer collected)
cd "$(dirname "$0")"
mkdir -p frames
declare -A START=([02]=242 [03]=483 [04]=724 [05]=965 [06]=1206 [07]=1447 [08]=1051 [09]=1106 [10]=1161)
for K in ${PARTS:-02 03 04 08 09 10 06 07}; do
  git fetch -q origin claude/hs-ep2-part-$K 2>/dev/null || { echo "part $K: not yet"; continue; }
  git show FETCH_HEAD:blender/hostage_school/ep2/out/part2_$K.mp4 > /tmp/part2_$K.mp4 || continue
  A=${START[$K]}
  rm -rf /tmp/hs2_part; mkdir -p /tmp/hs2_part
  ffmpeg -v error -i /tmp/part2_$K.mp4 -start_number $A /tmp/hs2_part/f_%04d.png
  for f in /tmp/hs2_part/*.png; do b=$(basename $f); [ -s frames/$b ] || mv $f frames/$b; done
  echo "part $K: from frame $A"
done
echo "frames: $(ls frames | wc -l) / 1680"
