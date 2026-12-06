#!/bin/bash
# after fix_run.sh: same look-back patch for part 7 (the back seat), re-render, rebuild the final film
cd "$(dirname "$0")"
while ! grep -q FIX_DONE /tmp/claude-0/nb_fix.log 2>/dev/null; do sleep 60; done
../cast/bpy.sh fix_lookback.py -- 7 > /tmp/claude-0/nb_fix7.log 2>&1
for f in $(seq 2539 2651); do rm -f frames/$(printf "f_%04d.png" $f); done
./chain_full.sh 7 >> /tmp/claude-0/nb_fix7.log 2>&1
python3 post_full.py >> /tmp/claude-0/nb_fix7.log 2>&1
echo FIX7_DONE >> /tmp/claude-0/nb_fix7.log
