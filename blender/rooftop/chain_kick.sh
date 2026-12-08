#!/bin/bash
# rebuild roof.blend with the taekwondo kicks, re-render the fight (289-489) into frames_kick/, then finish 1-144
cd "$(dirname "$0")"
../cast/bpy.sh scene.py --save > /tmp/claude-0/roof_build.log 2>&1
FR=frames_kick ./chain.sh 289 489
./chain.sh 1 144
echo KICK_DONE >> /tmp/claude-0/roof_render.log
