#!/bin/bash
# render the missing frames, the bunny fix, then mix + post
cd "$(dirname "$0")"
PY=../cast/vendor/venv/bin/python
for i in 1 2 3; do
  $PY render.py 1-1245 >> /tmp/claude-0/finish.log 2>&1 &
  $PY render.py 7471-8717 >> /tmp/claude-0/finish.log 2>&1
  wait
done
[ -f fix.blend ] || $PY film.py --frames $(python3 -c "print(','.join(str(f) for f in range(5310,5566,8)))") --saveas fix.blend >> /tmp/claude-0/finish.log 2>&1
BLEND=fix.blend OUTDIR=frames_fix $PY render.py 5318-5556 >> /tmp/claude-0/finish.log 2>&1
cp -f frames_fix/f_*.png frames/
python3 mix.py >> /tmp/claude-0/finish.log 2>&1
python3 post.py >> /tmp/claude-0/finish.log 2>&1
echo FINISHED >> /tmp/claude-0/finish.log
