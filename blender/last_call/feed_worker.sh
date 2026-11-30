#!/bin/bash
# Render one CCTV feed of «آخرین تماس» on a helper machine: blender/last_call/feed_worker.sh 4|5|stills
cd "$(dirname "$0")"
if [ ! -x ../cast/vendor/venv/bin/python ] || [ ! -d ../cast/vendor/assets ]; then bash ../cast/setup.sh; fi
mkdir -p /tmp/claude-0
for i in 1 2 3 4 5 6; do
  FEED=$1 FEED_RANGE=${2:-1-99999} SAMPLES=8 ../cast/bpy.sh scene.py >> /tmp/claude-0/lc_feed$1.log 2>&1 && grep -q "FEED_DONE" /tmp/claude-0/lc_feed$1.log && break
done
echo FEED_WORKER_DONE
