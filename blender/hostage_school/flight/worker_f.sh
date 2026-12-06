#!/bin/bash
# One render worker for «پرواز بی‌بازگشت»: ./worker_f.sh K A B  -> out/partf_KK.mp4 (frame A first, crf 12)
set -e
cd "$(dirname "$0")"
K=$(printf %02d $1); A=$2; B=$3
[ -x ../../cast/vendor/venv/bin/python ] || bash ../../cast/setup.sh
mkdir -p frames
LOG=/tmp/fl_render_$K.log ./chain_f.sh $A $B
n=$(for f in $(seq $A $B); do [ -s frames/f_$(printf %04d $f).png ] && echo x; done | wc -l)
[ "$n" -eq $((B - A + 1)) ] || { echo "MISSING FRAMES: $n of $((B - A + 1))"; exit 1; }
mkdir -p out
ffmpeg -v error -y -framerate 24 -start_number $A -i frames/f_%04d.png -frames:v $((B - A + 1)) \
  -c:v libx264 -crf 12 -pix_fmt yuv420p out/partf_$K.mp4
echo "PART_DONE out/partf_$K.mp4 frames $A-$B"
