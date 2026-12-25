@echo off
setlocal
cd /d "%~dp0"
set "LAB_PYTHON=python"
if exist ".venv\Scripts\python.exe" set "LAB_PYTHON=.venv\Scripts\python.exe"
"%LAB_PYTHON%" -c "import streamlit, pandas, numpy, PIL, matplotlib" >nul 2>&1
if errorlevel 1 (
    echo Install the app dependencies from this folder with:
    echo   "%LAB_PYTHON%" -m pip install -r requirements.txt
    pause
    exit /b 1
)
if not defined KVASIR_ARCHIVE if exist "..\kvasir-v1.zip" set "KVASIR_ARCHIVE=%~dp0..\kvasir-v1.zip"
echo Starting KVASIR / IMAGE LAB. Keep this window open while using the app.
"%LAB_PYTHON%" -m streamlit run app.py --server.address=127.0.0.1 --browser.serverAddress=localhost %*
if errorlevel 1 pause
