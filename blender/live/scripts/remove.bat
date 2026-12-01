@echo off
schtasks /delete /tn "ToloLive" /f
echo The nightly live is turned off.
pause
