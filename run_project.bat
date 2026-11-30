
@echo off
title Nirman Portal - Project Launcher

cd /d "%~dp0"

echo ==================================
echo       NIRMAN PORTAL STARTING
echo ==================================

if not exist "venv\Scripts\python.exe" (
    echo ERROR: Virtual environment not found!
    pause
    exit /b 1
)

call venv\Scripts\activate.bat

python app.py

pause
