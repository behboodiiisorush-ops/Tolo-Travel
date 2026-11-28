#!/bin/bash
# Collect worker parts (branches claude/hs-s1-part-KK) into frames/f_%04d.png
cd "$(dirname "$0")"; mkdir -p frames out
for K in $(seq 2 12); do
  KK=$(printf %02d $K); A=$(( (K-1)*134 + 1 ))
  [ -f out/part_$KK.mp4 ] || { git fetch -q origin claude/hs-s1-part-$KK && git show FETCH_HEAD:blender/hostage_school/ep1/out/part_$KK.mp4 > out/part_$KK.mp4 || { rm -f out/part_$KK.mp4; echo "missing $KK"; continue; }; }
  ffmpeg -v error -y -i out/part_$KK.mp4 -start_number $A frames/f_%04d.png && echo "part $KK -> $A.."
done
ls frames | wc -l
