#!/bin/bash
# render frames A..B on twos (A must be odd); restarts Blender until every frame is on disk
# usage: ./chain.sh A B      (SAMPLES=12 by default)
cd "$(dirname "$0")"
A=$1; B=$2
export SAMPLES=${SAMPLES:-12}
mkdir -p frames
missing() { local m=0; for f in $(seq $A 2 $B); do [ -s frames/f_$(printf %04d $f).jpg ] || m=$((m+1)); done; echo $m; }
for i in $(seq 1 50); do
  [ "$(missing)" -eq 0 ] && break
  find frames -size 0 -delete 2>/dev/null
  ../cast/bpy.sh scene2.py --render $A-$B >> /tmp/kian2_render_$A.log 2>&1
done
echo CHAIN_DONE >> /tmp/kian2_render_$A.log
