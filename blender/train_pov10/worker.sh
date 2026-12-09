#!/bin/bash
# helper chat: render odd frames A..B of scene.blend with a plain bpy venv, then push them
cd "$(dirname "$0")"
A=$1; B=$2
[ -x /tmp/bpyv/bin/python ] || (python3 -m venv /tmp/bpyv && /tmp/bpyv/bin/pip install -q bpy==5.3.0 numpy)
mkdir -p frames
for i in $(seq 1 60); do
  missing=0
  for f in $(seq $((A | 1)) 2 $B); do [ -s frames/$(printf 'f_%04d.png' $f) ] || { missing=1; break; }; done
  [ $missing = 0 ] && break
  /tmp/bpyv/bin/python render.py $A-$B >> /tmp/w10_render.log 2>&1
done
echo WORKER_RENDER_DONE
