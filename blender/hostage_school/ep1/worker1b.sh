#!/bin/bash
# One render worker for «مدرسه‌ی گروگان‌ها» ep1 scene 1 v2: ./worker.sh K A B  -> out/part_KK.mp4 (frame A first, crf 12)
set -e
cd "$(dirname "$0")"
K=$(printf %02d $1); A=$2; B=$3
[ -x ../../cast/vendor/venv/bin/python ] || bash ../../cast/setup.sh
LOG=/tmp/hs_s1b_render_$K.log ./chain1b.sh $A $B
n=$(for f in $(seq $A $B); do [ -s framesb/f_$(printf %04d $f).png ] && echo x; done | wc -l)
[ "$n" -eq $((B - A + 1)) ] || { echo "MISSING FRAMES: $n of $((B - A + 1))"; exit 1; }
mkdir -p out
ffmpeg -v error -y -framerate 24 -start_number $A -i framesb/f_%04d.png -frames:v $((B - A + 1)) \
  -c:v libx264 -crf 12 -pix_fmt yuv420p out/partb_$K.mp4
echo "PART_DONE out/partb_$K.mp4 frames $A-$B"
