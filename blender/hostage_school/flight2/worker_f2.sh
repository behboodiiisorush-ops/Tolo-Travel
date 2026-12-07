#!/bin/bash
# One render worker for «پرواز بی‌بازگشت ۲»: ./worker_f.sh K A B  -> out/partf2_KK.mp4 (frame A first, crf 12)
set -e
cd "$(dirname "$0")"
K=$(printf %02d $1); A=$2; B=$3
[ -x ../../cast/vendor/venv/bin/python ] || bash ../../cast/setup.sh
mkdir -p frames
# the built scene comes ready from the branch claude/hs-flight2-blend (building it takes hours)
if [ ! -f sf2.blend ] && git fetch -q origin claude/hs-flight2-blend 2>/dev/null; then
  { for p in 00 01 02 03; do git show FETCH_HEAD:blender/hostage_school/flight2/blend/sf2.blend.xz.$p 2>/dev/null; done; } \
    | xz -d > sf2.blend || rm -f sf2.blend
fi
LOG=/tmp/fl2_render_$K.log ./chain_f2.sh $A $B
n=$(for f in $(seq $A $B); do [ -s frames/f_$(printf %04d $f).png ] && echo x; done | wc -l)
[ "$n" -eq $((B - A + 1)) ] || { echo "MISSING FRAMES: $n of $((B - A + 1))"; exit 1; }
mkdir -p out
ffmpeg -v error -y -framerate 24 -start_number $A -i frames/f_%04d.png -frames:v $((B - A + 1)) \
  -c:v libx264 -crf 12 -pix_fmt yuv420p out/partf2_$K.mp4
echo "PART_DONE out/partf2_$K.mp4 frames $A-$B"
