@echo off
title JARVIS Voice Assistant System - Setup
echo ====================================================================
echo             JARVIS Voice Assistant System - Installation
echo ====================================================================
echo.

:: Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not added to your system PATH.
    echo Please install Python from https://www.python.org/ before running this setup.
    pause
    exit /b 1
)

:: Create Virtual Environment
echo [1/4] Creating virtual environment (.venv)...
python -m venv .venv
if %errorlevel% neq 0 (
    echo [ERROR] Failed to create virtual environment.
    pause
    exit /b 1
)

:: Activate Virtual Environment & Upgrade pip
echo [2/4] Activating virtual environment and upgrading pip...
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip

:: Install dependencies
echo [3/4] Installing dependencies for all modules...
echo.
echo Installing JARVIS CLI Assistant requirements...
pip install -r jarvis_cli\requirements.txt

echo.
echo Installing Multilingual Streamlit Assistant requirements...
pip install -r multilingual_assistant\requirements.txt

:: Check PyAudio installation status
python -c "import pyaudio" >nul 2>&1
if %errorlevel% neq 0 (
    echo.
    echo [WARNING] PyAudio could not be initialized automatically. 
    echo Voice input for JARVIS CLI might be disabled (will fall back to keyboard typing).
    echo If you want voice recognition in the CLI, try installing it via:
    echo     pip install pipwin
    echo     pipwin install pyaudio
    echo Or download a precompiled .whl file from:
    echo     https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio
    echo.
) else (
    echo [SUCCESS] PyAudio installed successfully. Voice recognition enabled!
)

:: Setup env file
echo [4/4] Setting up environment files...
if not exist "multilingual_assistant\.env" (
    copy "multilingual_assistant\.env.example" "multilingual_assistant\.env"
    echo Created multilingual_assistant\.env from template.
) else (
    echo multilingual_assistant\.env already exists.
)

echo.
echo ====================================================================
echo                     Installation Complete!
echo ====================================================================
echo.
echo To run the JARVIS CLI Assistant:
echo   1. Run: call .venv\Scripts\activate
echo   2. Run: python jarvis_cli\jarvis.py
echo.
echo To run the Multilingual AI Streamlit Assistant:
echo   1. Edit multilingual_assistant\.env to add your GEMINI_API_KEY
echo   2. Run: call .venv\Scripts\activate
echo   3. Run: streamlit run multilingual_assistant\app.py
echo.
echo ====================================================================
pause
