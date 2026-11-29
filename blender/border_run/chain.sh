#!/bin/bash
# build the scene once (cast + Mixamo), then render odd frames A..B; restarts the renderer if it crashes
# usage: ./chain.sh [A B]
cd "$(dirname "$0")"
mkdir -p /tmp/claude-0
N=$(python3 -c "import sys; sys.path.insert(0,'.'); from captions import END; print(int(END*24))")
A=${1:-1}; B=${2:-$N}
[ -f border_run2.blend ] || SAMPLES=${SAMPLES:-12} ../cast/bpy.sh scene2.py --save > /tmp/claude-0/br_build.log 2>&1
missing() { local m=0; for f in $(seq $A $B); do [ $((f % 2)) -eq 1 ] || continue; [ -s frames/f_$(printf %04d $f).png ] || m=$((m+1)); done; echo $m; }
mkdir -p frames
for i in $(seq 1 300); do
  [ "$(missing)" -eq 0 ] && break
  find frames -size 0 -delete 2>/dev/null
  ../cast/bpy.sh render2.py $A-$B >> /tmp/claude-0/br_render.log 2>&1
done
echo CHAIN_DONE >> /tmp/claude-0/br_render.log
