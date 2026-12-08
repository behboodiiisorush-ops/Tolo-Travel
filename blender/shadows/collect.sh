#!/bin/bash
# collect the workers' frames (claude/shadows2-frames-b..d) until all 444 odd frames 1..887 are here
cd "$(dirname "$0")/../.."
while true; do
  for x in b c d; do
    timeout 300 git fetch -q origin claude/shadows2-frames-$x 2>/dev/null && \
      git archive FETCH_HEAD blender/shadows/frames 2>/dev/null | tar -x -k 2>/dev/null
  done
  n=$(ls blender/shadows/frames/f_*.png 2>/dev/null | wc -l)
  echo "$(date +%H:%M) $n" >> /tmp/claude-0/shadows_collect.log
  [ "$n" -ge 444 ] && { echo ALL_FRAMES >> /tmp/claude-0/shadows_collect.log; break; }
  sleep 180
done
