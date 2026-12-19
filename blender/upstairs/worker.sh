#!/bin/bash
# One render worker for «صدای طبقه‌ی بالا»: ./worker.sh X A B -> renders the odd frames A..B,
# pushes only those to claude/upstairs-frames-X
set -e
cd "$(dirname "$0")"
X=$1; A=$2; B=$3
LOG=/tmp/up_$X ./chain.sh $A $B
n=0; want=0
for f in $(seq $((A | 1)) 2 $B); do want=$((want + 1)); [ -s frames/f_$(printf %04d $f).jpg ] && n=$((n + 1)); done
[ "$n" -eq "$want" ] || { echo "MISSING FRAMES: $n of $want"; exit 1; }
cd ../..
git checkout -B claude/upstairs-frames-$X
git add -f $(for f in $(seq $((A | 1)) 2 $B); do echo blender/upstairs/frames/f_$(printf %04d $f).jpg; done)
git commit -qm "«صدای طبقه‌ی بالا» frames $A-$B"
for k in 1 2 3 4; do git push -u origin claude/upstairs-frames-$X && break; sleep $((k * 5)); done
echo "WORKER_DONE $X $A $B"
