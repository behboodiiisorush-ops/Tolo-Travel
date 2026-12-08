#!/bin/bash
# collect the workers' frames (claude/redcoat-frames-b..d) until all 720 odd frames 1..1439 are here
cd "$(dirname "$0")/../.."
while true; do
  for x in b c d e; do
    timeout 300 git fetch -q origin claude/redcoat-frames-$x 2>/dev/null && \
      git archive FETCH_HEAD blender/redcoat/frames 2>/dev/null | tar -x -k 2>/dev/null
  done
  n=$(ls blender/redcoat/frames/f_*.png 2>/dev/null | wc -l)
  echo "$(date +%H:%M) $n" >> /tmp/claude-0/redcoat_collect.log
  [ "$n" -ge 720 ] && { echo ALL_FRAMES >> /tmp/claude-0/redcoat_collect.log; break; }
  sleep 180
done
