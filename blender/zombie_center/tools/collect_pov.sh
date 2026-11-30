#!/bin/bash
# Collect EP01 POV final frames from worker branches claude/zc-ep01-pov-01..NN (ascending: later fix branches override)
# and report missing frames per scene.   usage: collect_pov.sh [N=60]
cd "$(dirname "$0")/../../.."
N=${1:-60}
for i in $(seq -w 1 $N); do
  b=claude/zc-ep01-pov-$i
  git fetch -q origin "$b" 2>/dev/null || { echo "$b: not pushed yet"; continue; }
  git checkout FETCH_HEAD -- blender/zombie_center/episodes/ep01/out 2>/dev/null && git reset -q blender/zombie_center/episodes/ep01/out
done
O=blender/zombie_center/episodes/ep01/out
miss() { local n=0 l=""; for f in $(seq $2 $3); do [ -s "$O/$1/f_$(printf %04d $f).png" ] || { n=$((n+1)); l="$l $f"; }; done; echo "$1 $2-$3 missing $n$( [ $n -gt 0 ] && [ $n -lt 40 ] && echo ":$l")"; }
miss sc001_pov 1 1080; miss sc002_pov 1081 2684; miss sc003_pov 2685 3252; miss sc004_pov 3253 4332; miss sc005_pov 1 1919
