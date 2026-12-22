@echo off
chcp 65001 >nul
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
title LB2 ImageAI
if exist .venv\Scripts\python.exe goto ready
py -3.7 --version >nul 2>&1
if errorlevel 1 goto nopython
echo Creating .venv ...
py -3.7 -m venv .venv
if errorlevel 1 goto fail
:ready
set PY=.venv\Scripts\python.exe
%PY% setup.py
if errorlevel 1 goto fail
echo.
echo ===== 1. Classification =====
%PY% run.py 1_classification.py
if errorlevel 1 goto fail
echo.
echo ===== 2. Detection =====
%PY% run.py 2_detection.py
if errorlevel 1 goto fail
echo.
echo ===== 3. Compare: photo =====
%PY% run.py compare.py photo
if errorlevel 1 goto fail
echo.
echo ===== 4. Compare: video =====
%PY% run.py compare.py video
if errorlevel 1 goto fail
echo.
echo ===== 5. Video =====
%PY% run.py 3_video.py
if errorlevel 1 goto fail
%PY% pack.py
if errorlevel 1 goto fail
echo.
echo ALL DONE. Send rezultaty.zip
pause
exit /b 0
:nopython
echo Python 3.7 (64-bit) not found. Install it:
echo https://www.python.org/ftp/python/3.7.9/python-3.7.9-amd64.exe
pause
exit /b 1
:fail
echo.
echo STOPPED. Send a photo of this window.
pause
exit /b 1
