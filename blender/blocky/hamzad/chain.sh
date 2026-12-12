#!/bin/bash
# Render every frame of «همزاد» in chunks (resumable: frames on disk are skipped). Logs: chain.log
cd "$(dirname "$0")"
N=$(python3 -c "import lines; print(lines.fr(lines.END))")
for a in $(seq 1 200 $N); do
  b=$((a + 199)); [ $b -gt $N ] && b=$N
  for try in 1 2 3; do
    RES=${RES:-0.5} SAMPLES=${SAMPLES:-14} ../../cast/bpy.sh scene.py --frames $a-$b >> render.log 2>&1 && break
  done
  echo "chunk $a-$b done $(ls frames | wc -l)" >> chain.log
done
echo ALLDONE >> chain.log
