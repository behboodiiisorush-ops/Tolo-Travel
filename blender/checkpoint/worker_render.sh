#!/bin/bash
# Worker: render one part of «ایست بازرسی» from parts/partN.blend (packed) and push only its frames.
#   bash blender/checkpoint/worker_render.sh N BRANCH
set -e
cd "$(dirname "$0")"
P=$1; BR=$2
if [ ! -x /tmp/bpyv/bin/python ]; then python3 -m venv /tmp/bpyv && /tmp/bpyv/bin/pip install -q bpy==5.3.0 numpy; fi
mkdir -p frames
for i in $(seq 1 40); do
  /tmp/bpyv/bin/python render_part.py $P >> /tmp/cp_render_$P.log 2>&1 && break || sleep 5
done
echo RENDER_DONE $P
