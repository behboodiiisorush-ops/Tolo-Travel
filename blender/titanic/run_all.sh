#!/bin/bash
# the whole film: every part (built, body-fixed, rendered with restarts), then sound and post.
#   nohup ./run_all.sh > /tmp/claude-0/ti_runall.log 2>&1 &
cd "$(dirname "$0")"
until grep -q TEST_DONE /tmp/claude-0/ti_test.log 2>/dev/null; do sleep 20; done
for p in 1 2 3 4 5 6; do ./chain.sh $p; done
python3 sound.py && python3 post.py
echo RUN_ALL_DONE
