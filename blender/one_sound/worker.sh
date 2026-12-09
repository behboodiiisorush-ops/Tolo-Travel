#!/bin/bash
# One render worker for «فقط یک صدا»: ./worker.sh X A B -> renders A..B, pushes only those frames to claude/onesound-frames-X
set -e
cd "$(dirname "$0")"
X=$1; A=$2; B=$3
LOG=/tmp/os_render_$X.log ./chain.sh $A $B
n=$(for f in $(seq $A $B); do [ -s frames/f_$(printf %04d $f).png ] && echo x; done | wc -l)
[ "$n" -eq $((B - A + 1)) ] || { echo "MISSING FRAMES: $n of $((B - A + 1))"; exit 1; }
cd ../..
git checkout -B claude/onesound-frames-$X
git add -f $(for f in $(seq $A $B); do echo blender/one_sound/frames/f_$(printf %04d $f).png; done)
git commit -qm "«فقط یک صدا» frames $A-$B"
for k in 1 2 3 4; do git push -u origin claude/onesound-frames-$X && break; sleep $((k * 5)); done
echo "WORKER_DONE $X $A $B"
