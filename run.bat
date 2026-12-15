@echo off
title DIAGNOSE AI - Spam Detection Server
echo ============================================================
echo   DIAGNOSE AI - Intelligent Spam Detection Web Server
echo   Detect Spam. Stay Secure.
echo ============================================================
echo.
echo Starting Flask Server...

set PYTHON_EXE=C:\Users\aarav\AppData\Local\Python\pythoncore-3.14-64\python.exe

if exist "%PYTHON_EXE%" (
    echo Using Python at %PYTHON_EXE%
    start "" http://127.0.0.1:5000/
    "%PYTHON_EXE%" app.py
) else (
    echo Using system python
    start "" http://127.0.0.1:5000/
    python app.py
)

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo An error occurred while running DIAGNOSE AI.
    pause
)
