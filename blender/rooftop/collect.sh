#!/bin/bash
# collect the workers' frames (frames/ and the re-rendered fight in frames_kick/) until everything is here
cd "$(dirname "$0")/../.."
while true; do
  for x in b c d e f g h i; do
    timeout 300 git fetch -q origin claude/roof-frames-$x 2>/dev/null && \
      git archive FETCH_HEAD blender/rooftop 2>/dev/null | tar -x -k --wildcards 'blender/rooftop/frames*/*.png' 2>/dev/null
  done
  n=$(ls blender/rooftop/frames/f_*.png 2>/dev/null | wc -l)
  k=$(ls blender/rooftop/frames_kick/f_*.png 2>/dev/null | wc -l)
  echo "$(date +%H:%M) $n kick $k" >> /tmp/claude-0/roof_collect.log
  [ "$n" -ge 504 ] && [ "$k" -ge 101 ] && { echo ALL_FRAMES >> /tmp/claude-0/roof_collect.log; break; }
  sleep 240
done
