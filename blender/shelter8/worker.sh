#!/bin/bash
# One render worker for «پناهگاه ۸»: ./worker.sh X A B -> renders the odd frames A..B, pushes only those to claude/shelter8-frames-X
set -e
cd "$(dirname "$0")"
X=$1; A=$2; B=$3
LOG=/tmp/s8_$X ./chain.sh $A $B
n=0; want=0
for f in $(seq $((A | 1)) 2 $B); do want=$((want + 1)); [ -s frames/f_$(printf %04d $f).png ] && n=$((n + 1)); done
[ "$n" -eq "$want" ] || { echo "MISSING FRAMES: $n of $want"; exit 1; }
cd ../..
git checkout -B claude/shelter8-frames-$X
git add -f $(for f in $(seq $((A | 1)) 2 $B); do echo blender/shelter8/frames/f_$(printf %04d $f).png; done)
git commit -qm "«پناهگاه ۸» frames $A-$B"
for k in 1 2 3 4; do git push -u origin claude/shelter8-frames-$X && break; sleep $((k * 5)); done
echo "WORKER_DONE $X $A $B"
