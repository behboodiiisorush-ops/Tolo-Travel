#!/bin/bash
# collect the workers' frames (claude/dance-frames-b..f) until all 859 odd frames 1..1717 are here
cd "$(dirname "$0")/../.."
while true; do
  for x in b c d e f; do
    timeout 300 git fetch -q origin claude/dance-frames-$x 2>/dev/null && \
      git archive FETCH_HEAD blender/dance_train/frames 2>/dev/null | tar -x -k 2>/dev/null
  done
  n=$(ls blender/dance_train/frames/f_*.png 2>/dev/null | wc -l)
  echo "$(date +%H:%M) $n" >> /tmp/claude-0/dance_collect.log
  [ "$n" -ge 859 ] && { echo ALL_FRAMES >> /tmp/claude-0/dance_collect.log; break; }
  sleep 180
done
