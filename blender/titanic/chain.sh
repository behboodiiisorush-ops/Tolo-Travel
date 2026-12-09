#!/bin/bash
# build (if needed) and render one part, restarting Blender if it dies.   ./chain.sh 3
cd "$(dirname "$0")"
P=$1
mkdir -p parts frames
if [ ! -f parts/part$P.blend ]; then
  SAMPLES=16 ../cast/bpy.sh film.py --part $P --save > /tmp/claude-0/ti_build_$P.log 2>&1
  ../cast/bpy.sh fix_body.py -- $P --apply >> /tmp/claude-0/ti_build_$P.log 2>&1     # hide my body where I look back
fi
range=$(python3 -c "
import captions as C
T0,T1=C.PARTS[$P]
F0=int(round(T0*24))+1; F1=int(round(T1*24)) if $P<max(C.PARTS) else int(round(C.FILM_END*24))+1
print(F0,F1)")
set -- $range
for i in $(seq 1 60); do
  left=$(python3 -c "import os;print(sum(1 for f in range($1,$2+1) if (f-1)%2==0 and not (os.path.exists(f'frames/f_{f:04d}.png') and os.path.getsize(f'frames/f_{f:04d}.png')>0)))")
  [ "$left" = 0 ] && break
  find frames -size 0 -delete 2>/dev/null
  ../cast/bpy.sh render_part.py $P >> /tmp/claude-0/ti_render_$P.log 2>&1
done
echo CHAIN_DONE part $P
