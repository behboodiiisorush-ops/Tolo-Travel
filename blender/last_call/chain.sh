#!/bin/bash
# build the scene once (cast + Mixamo), then render odd frames A..B; restarts the renderer if it crashes
# usage: ./chain.sh [A B]
cd "$(dirname "$0")"
mkdir -p /tmp/claude-0
N=$(python3 -c "import sys; sys.path.insert(0,'.'); from times import END; print(int(END*24)+1)")
A=${1:-1}; B=${2:-$N}
[ -f last_call.blend ] || SAMPLES=${SAMPLES:-10} ../cast/bpy.sh scene.py --save > /tmp/claude-0/lc_build.log 2>&1
missing() { local m=0; for f in $(seq $A $B); do [ $((f % 2)) -eq 1 ] || continue; [ -s frames/f_$(printf %04d $f).png ] || m=$((m+1)); done; echo $m; }
mkdir -p frames
for i in $(seq 1 300); do
  [ "$(missing)" -eq 0 ] && break
  find frames -size 0 -delete 2>/dev/null
  ../cast/bpy.sh render.py $A-$B >> /tmp/claude-0/lc_render.log 2>&1
done
echo CHAIN_DONE >> /tmp/claude-0/lc_render.log
