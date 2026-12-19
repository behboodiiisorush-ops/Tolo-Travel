#!/bin/bash
# «صدای طبقه‌ی بالا»: build scene.blend once (if missing), then render the odd frames A..B with Cycles;
# restarts the renderer if it crashes.   ./chain.sh 1 2736
cd "$(dirname "$0")"
A=${1:-1}; B=${2:?give the last frame}
LOG=${LOG:-/tmp/claude-0}
mkdir -p "$LOG" frames
[ -f scene.blend ] || ../cast/bpy.sh scene.py --save > "$LOG/up_build.log" 2>&1
for i in $(seq 1 200); do
  missing=0
  for f in $(seq $((A | 1)) 2 $B); do [ -s frames/$(printf 'f_%04d.jpg' $f) ] || { missing=1; break; }; done
  [ $missing = 0 ] && break
  find frames -size 0 -delete 2>/dev/null
  ../cast/bpy.sh render.py $A-$B >> "$LOG/up_render_$A.log" 2>&1
done
echo CHAIN_DONE >> "$LOG/up_render_$A.log"
