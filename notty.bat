@echo off
REM Launch NOTTY background desktop assistant using pythonw (no terminal window)
cd /d "%~dp0backend"
start "" ".\venv\Scripts\pythonw.exe" "notty_launcher.py"
echo NOTTY desktop background assistant started in system tray.
