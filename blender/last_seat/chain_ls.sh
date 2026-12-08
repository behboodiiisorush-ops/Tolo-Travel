#!/bin/bash
# render frames A..B of ls.blend; restarts the renderer if Blender dies.  ./chain_t1.sh A B
cd "$(dirname "$0")"
A=$1; B=$2
LOG=${LOG:-/tmp/ls_render.log}
missing() { local m=0; for f in $(seq $A $B); do [ -s frames/f_$(printf %04d $f).png ] || m=$((m+1)); done; echo $m; }
for i in $(seq 1 100); do
  [ "$(missing)" -eq 0 ] && break
  find frames -size 0 -delete 2>/dev/null
  ../cast/bpy.sh render_ls.py $A-$B >> $LOG 2>&1
done
echo CHAIN_DONE $A $B >> $LOG
