#!/bin/bash
# One render worker for «۱۲ دقیقه» ep1: ./worker_t1.sh K A B  -> out/part_t1_KK.mp4 (frame A first, crf 14)
set -e
cd "$(dirname "$0")"
K=$(printf %02d $1); A=$2; B=$3
[ -x ../../cast/vendor/venv/bin/python ] || bash ../../cast/setup.sh
mkdir -p frames out
# the built scene comes ready from the branch claude/t1-blend (xz pieces)
if [ ! -f t1.blend ]; then
  git fetch -q origin claude/t1-blend
  { for p in 00 01 02 03 04 05; do git show FETCH_HEAD:blender/twelve/ep1/blend/t1.blend.xz.$p 2>/dev/null || true; done; } | xz -d > t1.blend
fi
LOG=/tmp/t1_render_$K.log ./chain_t1.sh $A $B
n=$(for f in $(seq $A $B); do [ -s frames/f_$(printf %04d $f).png ] && echo x; done | wc -l)
[ "$n" -eq $((B - A + 1)) ] || { echo "MISSING FRAMES: $n of $((B - A + 1))"; exit 1; }
ffmpeg -v error -y -framerate 24 -start_number $A -i frames/f_%04d.png -frames:v $((B - A + 1)) \
  -c:v libx264 -crf 14 -pix_fmt yuv420p out/part_t1_$K.mp4
echo "PART_DONE out/part_t1_$K.mp4 frames $A-$B"
