#!/bin/bash
# build every part: motion check + saved .blend
cd "$(dirname "$0")"
for part in ${PARTS:-hook arrive room trial dark}; do
  SAMPLES=4 ../cast/bpy.sh scene.py --part $part --check --save > build_$part.log 2>&1
  echo "BUILT $part $(grep -c Traceback build_$part.log) errors" >> build.log
done
echo BUILD_DONE >> build.log
