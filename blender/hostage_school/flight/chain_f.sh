#!/bin/bash
# build sf.blend once, then render frames A..B; restarts the renderer if Blender dies.  ./chain_f.sh [A B]
cd "$(dirname "$0")"
N=4134
A=${1:-1}; B=${2:-$N}
LOG=${LOG:-/tmp/fl_render.log}
[ -f sf.blend ] || { ../../cast/bpy.sh scene_f.py --save > /tmp/fl_build.log 2>&1 && ../../cast/bpy.sh patch_cam_f.py >> /tmp/fl_build.log 2>&1 && ../../cast/bpy.sh patch_face_f.py >> /tmp/fl_build.log 2>&1 && ../../cast/bpy.sh patch_mem_f.py >> /tmp/fl_build.log 2>&1 && ../../cast/bpy.sh patch_light_f.py >> /tmp/fl_build.log 2>&1 && ../../cast/bpy.sh patch_masks_f.py >> /tmp/fl_build.log 2>&1; }
missing() { local m=0; for f in $(seq $A $B); do [ -s frames/f_$(printf %04d $f).png ] || m=$((m+1)); done; echo $m; }
for i in $(seq 1 100); do
  [ "$(missing)" -eq 0 ] && break
  find frames -size 0 -delete 2>/dev/null
  ../../cast/bpy.sh render_f.py $A-$B >> $LOG 2>&1
done
echo CHAIN_DONE $A $B >> $LOG
