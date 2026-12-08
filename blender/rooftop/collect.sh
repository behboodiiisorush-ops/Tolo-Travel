#!/bin/bash
# collect the workers' frames until all 504 odd frames are here
cd "$(dirname "$0")/../.."
while true; do
  for x in b c d e f g; do
    timeout 300 git fetch -q origin claude/roof-frames-$x 2>/dev/null && git archive FETCH_HEAD blender/rooftop/frames 2>/dev/null | tar -x -k 2>/dev/null
  done
  n=$(ls blender/rooftop/frames/f_*.png 2>/dev/null | wc -l)
  echo "$(date +%H:%M) $n" >> /tmp/claude-0/roof_collect.log
  [ "$n" -ge 504 ] && { echo ALL_FRAMES >> /tmp/claude-0/roof_collect.log; break; }
  sleep 240
done
