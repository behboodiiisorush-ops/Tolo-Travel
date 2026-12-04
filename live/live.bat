@echo off
rem Nightly YouTube live (22:00-24:00): loops every mp4 in the "videos" folder next to this file.
rem Put your YouTube stream key (YouTube Studio > Go live > Stream) in key.txt next to this file.
cd /d "%~dp0"
set /p KEY=<key.txt
(for %%f in (videos\*.mp4) do @echo file '%%~ff') > list.txt
ffmpeg -re -stream_loop -1 -f concat -safe 0 -i list.txt -t 7200 ^
  -c:v libx264 -preset veryfast -b:v 4500k -maxrate 4500k -bufsize 9000k -pix_fmt yuv420p -g 60 -r 30 ^
  -c:a aac -b:a 128k -ar 44100 -ac 2 ^
  -f flv "rtmp://a.rtmp.youtube.com/live2/%KEY%"
