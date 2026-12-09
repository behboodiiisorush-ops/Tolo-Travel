#!/bin/bash
# collect the workers' frames (claude/dancelong-frames-b..g) until all odd frames 1..N are here
cd "$(dirname "$0")/../.."
N=$(cd blender/dance_long && python3 -c "from times import END; print((int(END*24)+2)//2)")
while true; do
  for x in b c d e f g; do
    timeout 300 git fetch -q origin claude/dancelong-frames-$x 2>/dev/null && \
      git archive FETCH_HEAD blender/dance_long/frames 2>/dev/null | tar -x -k 2>/dev/null
  done
  n=$(ls blender/dance_long/frames/f_*.png 2>/dev/null | wc -l)
  echo "$(date +%H:%M) $n / $N" >> /tmp/claude-0/dance_long_collect.log
  [ "$n" -ge "$N" ] && { echo ALL_FRAMES >> /tmp/claude-0/dance_long_collect.log; break; }
  sleep 180
done
