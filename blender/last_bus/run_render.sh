#!/usr/bin/env bash
# Render all story frames (resumes: frames on disk are skipped), restarting if Blender dies.
cd "$(dirname "$0")"
A=${1:-1}; B=${2:-1248}
for k in 1 2 3 4 5; do
  ../cast/vendor/venv/bin/python scene.py --save --render --range $A $B >> render.log 2>&1
  n=$(for i in $(seq $A $B); do [ -s frames/f_$(printf %04d $i).png ] || echo x; done | wc -l)
  echo "missing: $n" >> render.log
  [ "$n" = 0 ] && break
done
