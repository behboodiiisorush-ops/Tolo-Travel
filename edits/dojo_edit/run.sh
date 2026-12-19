#!/bin/bash
# full render in 3 parallel parts, then join with the score
cd "$(dirname "$0")"
python3 audio.py
N=$(python3 -c "from timeline import plan; print(len(plan()))")
A=$((N/3)); B=$((2*N/3))
python3 render.py --range 0:$A out/p1.mp4 > out/r1.log 2>&1 &
python3 render.py --range $A:$B out/p2.mp4 > out/r2.log 2>&1 &
python3 render.py --range $B:$N out/p3.mp4 > out/r3.log 2>&1 &
wait
printf "file p1.mp4\nfile p2.mp4\nfile p3.mp4\n" > out/list.txt
ffmpeg -y -v error -f concat -safe 0 -i out/list.txt -i audio/mix.wav -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart out/dojo_edit.mp4
rm -f out/p?.mp4 out/list.txt
ffprobe -v error -show_entries format=duration -of csv=p=0 out/dojo_edit.mp4
