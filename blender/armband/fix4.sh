#!/bin/bash
# rebuild part 4 (camera no longer spins while I show the band), hide my body where I look back (parts 3+4),
# then after fix1: re-render those frames and redo the post.
cd "$(dirname "$0")"
LOG=/tmp/claude-0/ab_fix4.log
rm -f parts/part4.blend
SAMPLES=16 ../cast/bpy.sh film.py --part 4 --save > /tmp/claude-0/ab_build_4b.log 2>&1
../cast/bpy.sh fix_body.py -- 4 --apply >> $LOG 2>&1
echo BUILT4 >> $LOG
until grep -q FIX1_DONE /tmp/claude-0/ab_fix1.log 2>/dev/null; do sleep 30; done
for f in $(cat parts/part3_bad.txt); do rm -f frames/f_$(printf %04d $f).png; done
for f in $(seq 1333 1550); do rm -f frames/f_$(printf %04d $f).png; done
./chain.sh 3 >> $LOG 2>&1
./chain.sh 4 >> $LOG 2>&1
python3 post.py >> $LOG 2>&1
echo FIX4_DONE >> $LOG
