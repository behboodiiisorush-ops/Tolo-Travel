#!/bin/bash
# collect the realistic re-make's frames from the workers' branches claude/roof-real-b..i until all 504 are here
cd "$(dirname "$0")/../.."
while true; do
  for x in b c d e f g h i j; do
    timeout 300 git fetch -q origin claude/roof-real-$x 2>/dev/null && \
      git archive FETCH_HEAD blender/rooftop/frames_real 2>/dev/null | tar -x -k 2>/dev/null
  done
  n=$(ls blender/rooftop/frames_real/f_*.png 2>/dev/null | wc -l)
  echo "$(date +%H:%M) $n" >> /tmp/claude-0/roof_real_collect.log
  [ "$n" -ge 504 ] && { echo ALL_FRAMES >> /tmp/claude-0/roof_real_collect.log; break; }
  sleep 240
done
