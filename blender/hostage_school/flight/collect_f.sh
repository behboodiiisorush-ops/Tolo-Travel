#!/bin/bash
# Collect «پرواز بی‌بازگشت» parts from the worker branches claude/hs-flight-part-KK into frames/ (frames on disk win).
#   PARTS="02 03" STARTS="518 1035" ./collect_f.sh   (defaults come from parts.txt: "KK A B" per line)
cd "$(dirname "$0")"
mkdir -p frames
while read K A B; do
  [ -z "$K" ] && continue
  if [ -n "$PARTS" ] && ! echo " $PARTS " | grep -q " $K "; then continue; fi
  git fetch -q origin claude/hs-flight-part-$K 2>/dev/null || { echo "part $K: not yet"; continue; }
  git show FETCH_HEAD:blender/hostage_school/flight/out/partf_$K.mp4 > /tmp/partf_$K.mp4 2>/dev/null || { echo "part $K: no mp4"; continue; }
  T=/tmp/fl_part_$K; mkdir -p $T; find $T -name '*.png' -delete
  ffmpeg -nostdin -v error -i /tmp/partf_$K.mp4 -start_number $A $T/f_%04d.png
  for f in $T/*.png; do b=$(basename $f); [ -s frames/$b ] || mv $f frames/$b; done
  echo "part $K: frames $A-$B"
done < parts.txt
echo "frames: $(ls frames | wc -l) / 4134"
