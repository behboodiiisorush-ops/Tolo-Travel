@echo off
rem Run once (right-click > Run as administrator): starts live.bat every night at 22:00.
schtasks /create /tn "YouTube Live 22-24" /tr "\"%~dp0live.bat\"" /sc daily /st 22:00 /f
echo Done. The live starts every night at 22:00 and stops by itself at 24:00.
pause
