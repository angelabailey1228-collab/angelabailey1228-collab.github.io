@echo off
setlocal
cd /d "%~dp0"
python -B portfolio.py build && python -B portfolio.py check
pause
endlocal
