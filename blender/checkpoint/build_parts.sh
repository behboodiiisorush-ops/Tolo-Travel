#!/bin/bash
cd "$(dirname "$0")"
for P in "$@"; do SAMPLES=16 ../cast/bpy.sh film.py --part $P --save > /tmp/claude-0/cp_build_$P.log 2>&1; echo built $P $(ls -la parts/part$P.blend 2>/dev/null | awk '{print $5}'); done
