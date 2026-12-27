@echo off
cd /d "%~dp0.."
python --version >nul 2>&1
if errorlevel 1 (
  py -3 submission\windows.py %*
) else (
  python submission\windows.py %*
)
pause
