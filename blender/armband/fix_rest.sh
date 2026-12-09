#!/bin/bash
# re-render the patched frames of parts 3-5 (body hidden where I look back, steady band shot), then the post.
cd "$(dirname "$0")"
LOG=/tmp/claude-0/ab_fixrest.log
if [ ! -f /tmp/claude-0/ab_fixrest_deleted ]; then
  for f in $(cat parts/part3_bad.txt parts/part5_bad.txt) $(seq 1333 1550); do rm -f frames/f_$(printf %04d $f).png; done
  touch /tmp/claude-0/ab_fixrest_deleted
fi
for p in 3 4 5; do ./chain.sh $p >> $LOG 2>&1; done
python3 post.py >> $LOG 2>&1
echo FIXREST_DONE >> $LOG
