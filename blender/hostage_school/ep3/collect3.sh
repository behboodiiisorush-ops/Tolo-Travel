#!/bin/bash
# Collect ep3 parts from the worker branches claude/hs-ep3-part-KK into frames/ (frames on disk win).
cd "$(dirname "$0")"
mkdir -p frames
declare -A START=([02]=242 [03]=483 [04]=724 [05]=965 [06]=1206 [07]=1447)
for K in ${PARTS:-02 03 04 05 06 07}; do
  git fetch -q origin claude/hs-ep3-part-$K 2>/dev/null || { echo "part $K: not yet"; continue; }
  git show FETCH_HEAD:blender/hostage_school/ep3/out/part3_$K.mp4 > /tmp/part3_$K.mp4 || continue
  A=${START[$K]}
  rm -rf /tmp/hs3_part; mkdir -p /tmp/hs3_part
  ffmpeg -v error -i /tmp/part3_$K.mp4 -start_number $A /tmp/hs3_part/f_%04d.png
  for f in /tmp/hs3_part/*.png; do b=$(basename $f); [ -s frames/$b ] || mv $f frames/$b; done
  echo "part $K: from frame $A"
done
echo "frames: $(ls frames | wc -l) / 1680"
