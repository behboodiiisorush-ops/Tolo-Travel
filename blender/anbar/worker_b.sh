#!/bin/bash
# One render worker for «انبار آتش‌گرفته» v2 (POV): ./worker_b.sh JOB A B  -> out/anbarb_JOB.mp4 (frames A..B)
cd "$(dirname "$0")"
J=$1; A=$2; B=$3
[ -x ../cast/vendor/venv/bin/python ] || bash ../cast/setup.sh
if [ ! -s b.blend ]; then git fetch -q origin claude/anbar-blend-b2 && git show FETCH_HEAD:blender/anbar/b.blend.xz | xz -d > b.blend; fi
mkdir -p frames/B out
LOG=/tmp/anbarb_$J.log
missing() { local m=0; for f in $(seq $A $B); do [ -s frames/B/f_$(printf %04d $f).png ] || m=$((m+1)); done; echo $m; }
for i in $(seq 1 50); do
  [ "$(missing)" -eq 0 ] && break
  find frames/B -size 0 -delete 2>/dev/null
  ../cast/bpy.sh render_b.py $A-$B >> $LOG 2>&1
done
[ "$(missing)" -eq 0 ] || { echo "MISSING FRAMES: $(missing)"; exit 1; }
ffmpeg -v error -y -framerate 24 -start_number $A -i frames/B/f_%04d.png -frames:v $((B - A + 1)) \
  -c:v libx264 -crf 12 -pix_fmt yuv420p out/anbarb_$J.mp4
echo "PART_DONE out/anbarb_$J.mp4 frames $A-$B"
