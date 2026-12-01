@echo off
rem Streams tolo_live.mp4 to YouTube in a loop for one hour (or %1 seconds). Started by Windows Task Scheduler.
cd /d "%~dp0"
set /p KEY=<key.txt
set DUR=3600
if not "%~1"=="" set DUR=%~1
set "FF=ffmpeg"
where ffmpeg >nul 2>nul
if errorlevel 1 (
  for /r "%LOCALAPPDATA%\Microsoft\WinGet" %%f in (ffmpeg.exe) do if exist "%%f" set "FF=%%f"
)
echo %date% %time% start >> live_log.txt
"%FF%" -hide_banner -loglevel warning -re -f concat -safe 0 -stream_loop -1 -i list.txt -t %DUR% -c copy -f flv "rtmp://a.rtmp.youtube.com/live2/%KEY%" 2>> live_log.txt
echo %date% %time% end >> live_log.txt
