@echo off
chcp 65001 >nul
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
cls
echo ^> python 1_classification.py
.venv\Scripts\python.exe run.py 1_classification.py
pause
