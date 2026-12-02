#!/bin/bash
# «پهلوان‌ها ۱»: build scene.blend once (if missing), then render odd frames A..B; restarts the renderer if it crashes.
cd "$(dirname "$0")"
A=${1:-1}; B=${2:?give the last frame}
LOG=${LOG:-/tmp/claude-0}
mkdir -p "$LOG" frames
[ -f scene.blend ] || ../../cast/bpy.sh scene.py --save > "$LOG/pah_build.log" 2>&1
for i in $(seq 1 200); do
  missing=0
  for f in $(seq $((A | 1)) 2 $B); do [ -s frames/$(printf 'f_%04d.png' $f) ] || { missing=1; break; }; done
  [ $missing = 0 ] && break
  find frames -size 0 -delete 2>/dev/null
  ../../cast/bpy.sh render.py $A-$B >> "$LOG/pah_render_$A.log" 2>&1
done
echo CHAIN_DONE >> "$LOG/pah_render_$A.log"
