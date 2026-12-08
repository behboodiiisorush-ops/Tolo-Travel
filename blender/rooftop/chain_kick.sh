#!/bin/bash
# rebuild roof.blend with the taekwondo kicks, re-render the fight (289-489) into frames_kick/, then finish 1-144
cd "$(dirname "$0")"
FR=frames_kick ./chain.sh 289 359

echo KICK_DONE >> /tmp/claude-0/roof_render.log
