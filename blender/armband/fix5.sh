#!/bin/bash
# part 5: hide my body on the frames where I look back at Lena, re-render them after fix4, redo the post.
cd "$(dirname "$0")"
LOG=/tmp/claude-0/ab_fix5.log
until grep -q "CHAIN_DONE part 5" /tmp/claude-0/ab_runall.log 2>/dev/null; do sleep 30; done
../cast/bpy.sh fix_body.py -- 5 --apply >> $LOG 2>&1
echo PATCHED5 >> $LOG
until grep -q FIX4_DONE /tmp/claude-0/ab_fix4.log 2>/dev/null; do sleep 30; done
for f in $(cat parts/part5_bad.txt); do rm -f frames/f_$(printf %04d $f).png; done
./chain.sh 5 >> $LOG 2>&1
python3 post.py >> $LOG 2>&1
echo FIX5_DONE >> $LOG
