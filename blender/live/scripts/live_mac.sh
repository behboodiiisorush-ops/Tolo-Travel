#!/bin/bash
cd "$(dirname "$0")"
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
KEY=$(cat key.txt)
echo "$(date) start" >> live_log.txt
ffmpeg -hide_banner -loglevel warning -re -f concat -safe 0 -stream_loop -1 -i list.txt -t "${1:-3600}" -c copy -f flv \
  "rtmp://a.rtmp.youtube.com/live2/$KEY" 2>> live_log.txt
echo "$(date) end" >> live_log.txt
