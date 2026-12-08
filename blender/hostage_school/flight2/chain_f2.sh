#!/bin/bash
# build sf2.blend once, then render frames A..B; restarts the renderer if Blender dies.  ./chain_f2.sh [A B]
cd "$(dirname "$0")"
N=3956
A=${1:-1}; B=${2:-$N}
LOG=${LOG:-/tmp/fl2_render.log}
[ -f sf2.blend ] || ../../cast/bpy.sh scene_f2.py --save > /tmp/fl2_build.log 2>&1
missing() { local m=0; for f in $(seq $A $B); do [ -s frames/f_$(printf %04d $f).png ] || m=$((m+1)); done; echo $m; }
for i in $(seq 1 100); do
  [ "$(missing)" -eq 0 ] && break
  find frames -size 0 -delete 2>/dev/null
  ../../cast/bpy.sh render_f2.py $A-$B >> $LOG 2>&1
done
echo CHAIN_DONE $A $B >> $LOG
