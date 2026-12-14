#!/bin/bash
# One render worker for «یخ‌زدگی»: [FILM=yakh2] ./yakh_worker.sh K A B -> out/<FILM>_part_KK.mp4 (frames A..B, crf 14)
cd "$(dirname "$0")"
K=$(printf %02d $((10#$1))); A=$2; B=$3; F=${FILM:-yakh1}
[ -x ../cast/vendor/venv/bin/python ] || bash ../cast/setup.sh
mkdir -p frames/$F out
LOG=/tmp/${F}_$K.log
missing() { local m=0; for f in $(seq $A $B); do [ -s frames/$F/f_$(printf %04d $f).png ] || m=$((m+1)); done; echo $m; }
for i in $(seq 1 50); do                      # restart Blender if it dies; finished frames are skipped
  [ "$(missing)" -eq 0 ] && break
  find frames/$F -size 0 -delete 2>/dev/null
  ../cast/bpy.sh $F.py anim $A $B >> $LOG 2>&1
done
[ "$(missing)" -eq 0 ] || { echo "MISSING FRAMES: $(missing)"; exit 1; }
ffmpeg -v error -y -framerate 24 -start_number $A -i frames/$F/f_%04d.png -frames:v $((B - A + 1)) \
  -c:v libx264 -crf 14 -pix_fmt yuv420p out/${F}_part_$K.mp4
echo "PART_DONE out/${F}_part_$K.mp4 frames $A-$B"
