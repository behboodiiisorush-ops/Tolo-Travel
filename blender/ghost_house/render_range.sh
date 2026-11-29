#!/bin/bash
# Render frames A..B of «خونه‌ی مادربزرگ» (film.py, 1–1680) into ghost_house/frames/, restarting Blender if it
# dies, until every frame exists.   usage: render_range.sh A B   (540x960, Cycles 24 spp)
set -u
cd "$(dirname "$0")"
A=$1; B=$2
exec 9>/tmp/gh_render.lock
flock -n 9 || { echo "already running"; exit 0; }
[ -d ../cast/vendor ] || bash ../cast/setup.sh > /tmp/gh_setup.log 2>&1
[ -f assets/moonless_golf.hdr ] || python3 fetch_assets.py > /tmp/gh_fetch.log 2>&1
mkdir -p frames
missing() { local m=0; for f in $(seq $A $B); do [ -s frames/f_$(printf %04d $f).png ] || m=$((m+1)); done; echo $m; }
for i in $(seq 1 60); do
  [ "$(missing)" -eq 0 ] && break
  first=""; for f in $(seq $A $B); do [ -s frames/f_$(printf %04d $f).png ] || { first=$f; break; }; done
  find frames -name 'f_*.png' -size 0 -delete
  PREV_START=$first PREV_END=$B ../cast/bpy.sh film.py final >> /tmp/gh_render.log 2>&1
done
echo "missing: $(missing)"
