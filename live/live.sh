#!/bin/bash
# Nightly YouTube live (22:00-24:00) for Mac/Linux: loops every mp4 in ./videos.
# Stream key in ./key.txt.  Schedule:  crontab -e  ->  0 22 * * * /full/path/live.sh
cd "$(dirname "$0")"
KEY=$(cat key.txt)
for f in videos/*.mp4; do echo "file '$PWD/$f'"; done > list.txt
ffmpeg -re -stream_loop -1 -f concat -safe 0 -i list.txt -t 7200 \
  -c:v libx264 -preset veryfast -b:v 4500k -maxrate 4500k -bufsize 9000k -pix_fmt yuv420p -g 60 -r 30 \
  -c:a aac -b:a 128k -ar 44100 -ac 2 \
  -f flv "rtmp://a.rtmp.youtube.com/live2/$KEY"
