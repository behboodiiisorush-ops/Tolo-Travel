#!/bin/bash
# Collect the v3 (POV) parts from the worker branches into framesc/ (frames on disk win: re-rendered ones are kept).
cd "$(dirname "$0")"
mkdir -p framesc
for K in ${PARTS:-02 03 04 05 06 07 08 09 10 11 12 13 14 15}; do
  git fetch -q origin claude/hs-s1c-part-$K 2>/dev/null || { echo "part $K: not yet"; continue; }
  git show FETCH_HEAD:blender/hostage_school/ep1/out/partc_$K.mp4 > /tmp/partc_$K.mp4 || continue
  declare -A START=([02]=1 [03]=125 [04]=249 [05]=373 [06]=497 [07]=621 [08]=743 [09]=865 [10]=982 [11]=1099 [12]=1216 [13]=1333 [14]=1450 [15]=1567); A=${START[$K]}
  rm -rf /tmp/hsc_part; mkdir -p /tmp/hsc_part
  ffmpeg -v error -i /tmp/partc_$K.mp4 -start_number $A /tmp/hsc_part/f_%04d.png
  for f in /tmp/hsc_part/*.png; do b=$(basename $f); [ -s framesc/$b ] || mv $f framesc/$b; done
  echo "part $K: $(ls /tmp/partc_$K.mp4) from frame $A"
done
echo "framesc: $(ls framesc | wc -l) / 1680"
