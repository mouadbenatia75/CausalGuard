@echo off
setlocal
cd /d "%~dp0"
title CausalGuard - Local dashboard

echo.
echo  CAUSALGUARD - Starting local dashboard
echo  --------------------------------------

if not exist ".venv\Scripts\python.exe" (
    echo [1/3] Creating local Python environment...
    py -3 -m venv .venv
    if errorlevel 1 goto :error
) else (
    echo [1/3] Python environment found.
)

echo [2/3] Installing or checking requirements...
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto :error

echo [3/3] Launching CausalGuard...
".venv\Scripts\python.exe" -m streamlit run app.py
if errorlevel 1 goto :error

goto :eof

:error
echo.
echo CausalGuard could not start. Read the error above.
echo Check that Python 3.11+ is installed and that Internet is available for the first dependency installation.
pause
exit /b 1
