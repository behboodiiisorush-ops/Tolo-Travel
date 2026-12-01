@echo off
cd /d "%~dp0"
echo ===================================
echo   Tolo Live - one-time setup
echo ===================================
where ffmpeg >nul 2>nul
if errorlevel 1 (
  echo Installing ffmpeg ^(free^)... please wait
  winget install -e --id Gyan.FFmpeg --accept-source-agreements --accept-package-agreements
)
echo.
set /p KEY=Paste your YouTube Stream key, then press Enter: 
> key.txt echo %KEY%
echo.
set /p T=Start time every night, 24-hour clock (example 21:00): 
schtasks /create /tn "ToloLive" /tr "\"%~dp0live.bat\"" /sc daily /st %T% /f
echo.
echo DONE. Every night at %T% the live starts by itself and stops after one hour.
echo Keep the computer ON (not sleeping) at that time.
echo To try it now for 2 minutes, double-click test.bat
pause
