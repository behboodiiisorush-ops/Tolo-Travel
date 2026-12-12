#!/bin/bash
# waits for chain.sh to finish (ALLDONE in chain.log), then assembles the film -> post.log
cd "$(dirname "$0")"
until grep -q ALLDONE chain.log 2>/dev/null; do sleep 60; done
python3 post.py > post.log 2>&1 && echo POSTDONE >> post.log
