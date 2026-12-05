#!/bin/bash
# build real_test.blend once, then render all frames; restarts Blender if it dies.
cd "$(dirname "$0")"
[ -f real_test.blend ] || SAMPLES=${SAMPLES:-32} ../cast/bpy.sh scene.py --save > /tmp/rt_build.log 2>&1
for i in $(seq 1 30); do
  m=0; for f in $(seq 1 120); do [ -s frames/f_$(printf %04d $f).png ] || m=1; done
  [ $m -eq 0 ] && break
  ../cast/bpy.sh render.py 1-120 >> /tmp/rt_render.log 2>&1
done
echo CHAIN_DONE >> /tmp/rt_render.log
