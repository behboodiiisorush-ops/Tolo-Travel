#!/bin/bash
# render all frames of «واگن آخر ۶»; restarts the renderer whenever it stops (frames on disk are skipped)
cd "$(dirname "$0")"
exec 9>.chain.lock; flock -n 9 || { echo "already running"; exit 0; }
mkdir -p frames
for i in $(seq 1 200); do
  n0=$(ls frames | wc -l)
  SAMPLES=${SAMPLES:-8} ../cast/bpy.sh render.py 1-99999 >> render.log 2>&1
  n1=$(ls frames | wc -l)
  find frames -size 0 -delete 2>/dev/null
  [ "$n0" = "$n1" ] && break
done
echo CHAIN_DONE >> render.log
