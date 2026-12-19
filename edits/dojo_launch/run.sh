#!/bin/bash
# full render in 4 parallel parts + score -> out/kyokushin_karate.mp4
cd "$(dirname "$0")"
python3 audio.py
for p in 0 1 2 3; do python3 render.py --range $((p*300)):$((p*300+300)) out/p$p.mp4 > out/r$p.log 2>&1 & done
wait
printf "file p0.mp4\nfile p1.mp4\nfile p2.mp4\nfile p3.mp4\n" > out/list.txt
ffmpeg -y -v error -f concat -safe 0 -i out/list.txt -i audio/mix.wav -c:v libx264 -b:v 11M -maxrate 14M -bufsize 20M -preset slow -pix_fmt yuv420p \
  -af loudnorm=I=-12:TP=-1 -c:a aac -b:a 256k -shortest -movflags +faststart out/kyokushin_karate.mp4
rm -f out/p?.mp4 out/list.txt out/r?.log
ffprobe -v error -show_entries format=duration -of csv=p=0 out/kyokushin_karate.mp4
