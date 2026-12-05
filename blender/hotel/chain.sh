#!/bin/bash
# render every part of «هتل هزار اتاق» on twos; restarts the renderer whenever it stops
cd "$(dirname "$0")"
exec 9>.chain.lock; flock -n 9 || { echo "already running"; exit 0; }
mkdir -p frames
for part in ${PARTS:-hook arrive room trial dark}; do
  [ -f blend/$part.blend ] || continue
  for i in $(seq 1 200); do
    n0=$(ls frames | wc -l)
    ../cast/bpy.sh render.py $part 1-99999 >> render.log 2>&1
    n1=$(ls frames | wc -l)
    find frames -size 0 -delete 2>/dev/null
    [ "$n0" = "$n1" ] && break
  done
  echo "PART_DONE $part" >> render.log
done
echo CHAIN_DONE >> render.log
