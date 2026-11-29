#!/bin/bash
# Render frames A..B of «پرواز ۴۱۷» (whatever scenes they fall in) into flight417/frames/, restarting Blender
# if it dies, until every frame exists.   usage: render_range.sh A B
# cabin 1-336 · beach 337-912 · jungle 913-1680   (540x960, Cycles 24 spp; ~65-80 s per frame on 4 CPUs)
set -u
cd "$(dirname "$0")"
A=$1; B=$2
exec 9>/tmp/f417_render.lock
flock -n 9 || { echo "already running"; exit 0; }
[ -d ../cast/vendor ] || bash ../cast/setup.sh > /tmp/f417_setup.log 2>&1
[ -f assets/fish_hoek_beach.hdr ] || python3 fetch_assets.py > /tmp/f417_fetch.log 2>&1
missing() { local m=0; for f in $(seq $A $B); do [ -s frames/f_$(printf %04d $f).png ] || m=$((m+1)); done; echo $m; }
for i in $(seq 1 60); do
  [ "$(missing)" -eq 0 ] && break
  for spec in "cabin.py 1 336" "beach.py 337 912" "jungle.py 913 1680"; do
    set -- $spec; s=$2; e=$3
    lo=$(( A > s ? A : s )); hi=$(( B < e ? B : e ))
    [ $lo -gt $hi ] && continue
    first=""; for f in $(seq $lo $hi); do [ -s frames/f_$(printf %04d $f).png ] || { first=$f; break; }; done
    [ -z "$first" ] && continue
    find frames -name 'f_*.png' -size 0 -delete
    PREV_START=$first PREV_END=$hi ../cast/bpy.sh $1 final >> /tmp/f417_render.log 2>&1
  done
done
echo "missing: $(missing)"
