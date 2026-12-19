#!/bin/bash
# One render worker for «انبار آتش‌گرفته»: ./worker_a.sh JOB CAM A B  -> out/anbar_JOB.mp4 (frames A..B of camera K|A)
cd "$(dirname "$0")"
J=$1; C=$2; A=$3; B=$4
[ -x ../cast/vendor/venv/bin/python ] || bash ../cast/setup.sh
if [ ! -s a.blend ]; then git fetch -q origin claude/anbar-blend && git show FETCH_HEAD:blender/anbar/a.blend.xz | xz -d > a.blend; fi
mkdir -p frames/$C out
LOG=/tmp/anbar_$J.log
missing() { local m=0; for f in $(seq $A $B); do [ -s frames/$C/f_$(printf %04d $f).png ] || m=$((m+1)); done; echo $m; }
for i in $(seq 1 50); do                      # restart Blender if it dies; finished frames are skipped
  [ "$(missing)" -eq 0 ] && break
  find frames/$C -size 0 -delete 2>/dev/null
  ../cast/bpy.sh render_a.py $C $A-$B >> $LOG 2>&1
done
[ "$(missing)" -eq 0 ] || { echo "MISSING FRAMES: $(missing)"; exit 1; }
ffmpeg -v error -y -framerate 24 -start_number $A -i frames/$C/f_%04d.png -frames:v $((B - A + 1)) \
  -c:v libx264 -crf 12 -pix_fmt yuv420p out/anbar_$J.mp4
echo "PART_DONE out/anbar_$J.mp4 frames $C $A-$B"
