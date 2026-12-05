#!/bin/bash
# build (if needed) and render one part of the full film, restarting Blender if it dies.   ./chain_full.sh 4
cd "$(dirname "$0")"
P=$1
mkdir -p parts frames
[ -f parts/part$P.blend ] || SAMPLES=16 ../cast/bpy.sh film.py --part $P --save > /tmp/claude-0/nbf_build_$P.log 2>&1
range=$(python3 -c "
import captions_full as C
T0,T1=(0.0,10.0) if $P==1 else C.PARTS[$P]
F0=int(round(T0*24))+1; F1=int(round(T1*24)) if $P<7 else int(round(C.FILM_END*24))+1
print(F0,F1)")
set -- $range
for i in $(seq 1 60); do
  left=$(python3 -c "import os;print(sum(1 for f in range($1,$2+1) if not (os.path.exists(f'frames/f_{f:04d}.png') and os.path.getsize(f'frames/f_{f:04d}.png')>0)))")
  [ "$left" = 0 ] && break
  find frames -size 0 -delete 2>/dev/null
  ../cast/bpy.sh render_part.py $P >> /tmp/claude-0/nbf_render_$P.log 2>&1
done
echo CHAIN_DONE part $P
