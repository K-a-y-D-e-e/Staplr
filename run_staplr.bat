@echo off
rem Double-click to start Staplr. The first run installs what it needs.
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo Setting up Staplr for the first time...
    py -3 -m venv .venv 2>nul || python -m venv .venv
)
if not exist ".venv\Scripts\python.exe" (
    echo.
    echo Python was not found. Install it from https://www.python.org/downloads/
    pause
    exit /b 1
)

".venv\Scripts\python.exe" -c "import pandas, matplotlib, seaborn, customtkinter, pyttsx3, docx" 2>nul
if errorlevel 1 (
    echo Installing required packages, this can take a few minutes...
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt
    if errorlevel 1 (
        echo.
        echo Installation failed. See the message above.
        pause
        exit /b 1
    )
)

".venv\Scripts\python.exe" staplr_ui.py
if errorlevel 1 (
    echo.
    echo Staplr stopped because of an error. See the message above.
    pause
    exit /b 1
)
