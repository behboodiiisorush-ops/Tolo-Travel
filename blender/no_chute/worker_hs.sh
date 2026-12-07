#!/bin/bash
# One render worker for «بدون چتر» (hostage-school look): ./worker_hs.sh X A B
# renders frames A..B (chain_hs.sh, restarts Blender if it dies) and pushes them to claude/nochute-frames-X
set -e
cd "$(dirname "$0")"
X=$1; A=$2; B=$3
LOG=/tmp/nc_hs_render_$X.log ./chain_hs.sh $A $B
n=$(for f in $(seq $A $B); do [ -s frames/f_$(printf %04d $f).png ] && echo x; done | wc -l)
[ "$n" -eq $((B - A + 1)) ] || { echo "MISSING FRAMES: $n of $((B - A + 1))"; exit 1; }
cd ../..
git checkout -B claude/nochute-frames-$X
git add -f $(for f in $(seq $A $B); do echo blender/no_chute/frames/f_$(printf %04d $f).png; done)
git commit -qm "«بدون چتر» frames $A-$B"
for k in 1 2 3 4; do git push -u origin claude/nochute-frames-$X && break; sleep $((k * 5)); done
echo "WORKER_DONE $X $A $B"
