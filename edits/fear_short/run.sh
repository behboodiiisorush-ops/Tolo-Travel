#!/bin/bash
# render the Short in 4 parallel parts, then join with the sound
cd "$(dirname "$0")"
python3 audio.py
NF=$(python3 -c "from timeline import NF;print(NF)")
P=$(( (NF+3)/4 ))
for i in 0 1 2 3; do
  a=$((i*P)); b=$(((i+1)*P))
  python3 render.py $a $b | ffmpeg -y -loglevel error -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - \
    -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p out/part$i.mp4 &
done
wait
printf "file 'part0.mp4'\nfile 'part1.mp4'\nfile 'part2.mp4'\nfile 'part3.mp4'\n" > out/list.txt
ffmpeg -y -loglevel error -f concat -safe 0 -i out/list.txt -i audio/final.wav -map 0:v -map 1:a \
  -c:v libx264 -preset slow -b:v 12M -maxrate 15M -bufsize 24M -pix_fmt yuv420p -c:a aac -b:a 256k \
  -movflags +faststart -shortest out/fear_is_the_brother_of_death.mp4
rm -f out/part*.mp4 out/list.txt
