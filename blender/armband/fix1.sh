#!/bin/bash
# after run_all.sh: part 1 rebuilt with the camera fix (no look into my own collar at 4-5.5 s), those frames
# re-rendered, then the final film assembled again
cd "$(dirname "$0")"
while ! grep -q RUN_ALL_DONE /tmp/claude-0/ab_runall.log; do sleep 60; done
rm -f parts/part1.blend
for f in $(seq 85 151); do rm -f frames/$(printf "f_%04d.png" $f); done
./chain.sh 1 > /tmp/claude-0/ab_fix1.log 2>&1
python3 post.py >> /tmp/claude-0/ab_fix1.log 2>&1
echo FIX1_DONE >> /tmp/claude-0/ab_fix1.log
