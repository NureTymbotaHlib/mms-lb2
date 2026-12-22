@echo off
chcp 65001 >nul
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
cls
echo ^> python 2_detection.py
.venv\Scripts\python.exe run.py 2_detection.py
pause
