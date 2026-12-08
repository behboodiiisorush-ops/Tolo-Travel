#!/bin/bash
# a few test stills from every part (low samples), one Blender at a time
cd "$(dirname "$0")"
for spec in "1 2.6,16.5" "2 25.0,27.8,30.5,37.8" "3 47.0,53.0" "4 58.0,63.0,76.0" "5 79.6,84.0,92.0" "6 98.5,103.0"; do
  set -- $spec
  SAMPLES=8 ../cast/bpy.sh film.py --part $1 --still $2 > /tmp/claude-0/ti_test_$1.log 2>&1
  echo "PART $1 $(grep -c 'Saved' /tmp/claude-0/ti_test_$1.log) $(grep -m1 -i 'error' /tmp/claude-0/ti_test_$1.log)"
done
echo TEST_DONE
