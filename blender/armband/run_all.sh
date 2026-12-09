#!/bin/bash
# the whole film overnight: every part, then sound and post.   nohup ./run_all.sh > /tmp/claude-0/ab_runall.log 2>&1 &
cd "$(dirname "$0")"
for p in 1 2 3 4 5; do ./chain.sh $p; done
python3 sound.py && python3 post.py
echo RUN_ALL_DONE
