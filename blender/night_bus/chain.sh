#!/bin/bash
# build the scene once (if needed), then render frames A..B, restarting Blender if it crashes
cd "$(dirname "$0")"
[ -f night_bus.blend ] || SAMPLES=16 ../cast/bpy.sh scene.py --save > /tmp/claude-0/nb_build.log 2>&1
A=${1:-1}; B=${2:-240}
for i in $(seq 1 60); do
  left=$(python3 -c "import os;print(sum(1 for f in range($A,$B+1) if not (os.path.exists(f'frames/f_{f:04d}.png') and os.path.getsize(f'frames/f_{f:04d}.png')>0)))")
  [ "$left" = 0 ] && break
  find frames -size 0 -delete 2>/dev/null
  ../cast/bpy.sh render.py $A-$B >> /tmp/claude-0/nb_render_$A.log 2>&1
done
echo CHAIN_DONE $A-$B
