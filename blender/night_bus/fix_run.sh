#!/bin/bash
# after run_full.sh: patch part 6 (my neck seen when I look back), re-render those frames, rebuild the final film
cd "$(dirname "$0")"
while ! grep -q RUN_FULL_DONE /tmp/claude-0/nb_runfull.log; do sleep 60; done
../cast/bpy.sh fix_lookback.py > /tmp/claude-0/nb_fix.log 2>&1
for f in $(seq 2018 2120); do rm -f frames/$(printf "f_%04d.png" $f); done
./chain_full.sh 6 >> /tmp/claude-0/nb_fix.log 2>&1
python3 post_full.py >> /tmp/claude-0/nb_fix.log 2>&1
echo FIX_DONE >> /tmp/claude-0/nb_fix.log
