#!/bin/bash
# render all frames of five_sec.blend on twos; restarts the renderer whenever EEVEE crashes
cd "$(dirname "$0")"
exec 9>.chain.lock; flock -n 9 || { echo "already running"; exit 0; }
A=${1:-1}; B=${2:-1920}
mkdir -p frames
for i in $(seq 1 300); do
  missing=0
  for f in $(seq $((A | 1)) 2 $B); do [ -s frames/$(printf 'f_%04d.png' $f) ] || { missing=1; break; }; done
  [ $missing = 0 ] && break
  find frames -size 0 -delete 2>/dev/null
  ../cast/bpy.sh render.py $A-$B >> render.log 2>&1
done
echo CHAIN_DONE >> render.log
