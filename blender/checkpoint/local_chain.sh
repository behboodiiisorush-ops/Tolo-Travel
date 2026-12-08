#!/bin/bash
cd "$(dirname "$0")"
starts=0
while true; do
  n=$(python3 -c "import os;print(sum(1 for f in range(865,1153) if not os.path.exists(f'frames/f_{f:04d}.png')))")
  [ "$n" = 0 ] && break
  if ! pgrep -f "render_part.py 4" >/dev/null; then
    starts=$((starts+1)); [ $starts -gt 30 ] && break
    ../cast/bpy.sh render_part.py 4 >> /tmp/claude-0/cp_r4.log 2>&1
  fi
  sleep 20
done
echo LOCAL_DONE left=$n
