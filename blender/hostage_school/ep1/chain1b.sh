#!/bin/bash
# build s1b.blend once, then render frames A..B; restarts the renderer if Blender dies.  ./chain.sh [A B]
cd "$(dirname "$0")"
N=864
A=${1:-1}; B=${2:-$N}
LOG=${LOG:-/tmp/hs_s1b_render.log}
[ -f s1b.blend ] || ../../cast/bpy.sh scene1b.py --save > /tmp/hs_s1b_build.log 2>&1
missing() { local m=0; for f in $(seq $A $B); do [ -s framesb/f_$(printf %04d $f).png ] || m=$((m+1)); done; echo $m; }
for i in $(seq 1 100); do
  [ "$(missing)" -eq 0 ] && break
  find framesb -size 0 -delete 2>/dev/null
  ../../cast/bpy.sh render1b.py $A-$B >> $LOG 2>&1
done
echo CHAIN_DONE $A $B >> $LOG
