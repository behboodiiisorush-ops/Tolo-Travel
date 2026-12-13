#!/bin/bash
# build film.blend if needed, then render odd frames A..B; restarts Blender until every frame is on disk
# usage: ./chain.sh A B
cd "$(dirname "$0")"
A=$1; B=$2
[ -f cast_liar.blend ] || ../cast/bpy.sh build_cast_liar.py > /tmp/liar_cast.log 2>&1
[ -f film.blend ] || ../cast/bpy.sh scene.py --save > /tmp/liar_build.log 2>&1
mkdir -p frames
missing() { local m=0; for f in $(seq $((A|1)) 2 $B); do [ -s frames/f_$(printf %04d $f).jpg ] || m=$((m+1)); done; echo $m; }
for i in $(seq 1 50); do
  [ "$(missing)" -eq 0 ] && break
  find frames -size 0 -delete 2>/dev/null
  ../cast/bpy.sh render.py $A-$B >> /tmp/liar_render_$A.log 2>&1
done
echo CHAIN_DONE >> /tmp/liar_render_$A.log
