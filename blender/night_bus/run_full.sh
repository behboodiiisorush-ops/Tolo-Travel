#!/bin/bash
# the whole film: every part built + rendered one after another (one Blender at a time: memory), then sound + post
cd "$(dirname "$0")"
for P in 4 1 2 3 5 6 7; do ./chain_full.sh $P; done
python3 sound_full.py && python3 post_full.py
echo RUN_FULL_DONE
