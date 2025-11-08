@echo off
REM Meet AI Launcher Script
REM Double-click this file to launch the application

echo ================================================
echo           Meet AI - Launcher
echo ================================================
echo.

REM Check if virtual environment exists
if not exist ".venv\Scripts\activate.bat" (
    echo Error: Virtual environment not found!
    echo Please run: uv venv
    echo.
    pause
    exit /b 1
)

REM Activate virtual environment
echo Activating virtual environment...
call .venv\Scripts\activate.bat

REM Check if API key is configured
findstr /C:"GEMINI_API_KEY=" .env >nul 2>&1
if errorlevel 1 (
    echo.
    echo Warning: .env file not found or empty
    echo Please create .env file with your Gemini API key
    echo See .env.example for format
    echo.
)

REM Launch application
echo.
echo Starting Meet AI...
echo.
python main.py

REM Keep window open if there's an error
if errorlevel 1 (
    echo.
    echo Application exited with error
    pause
)
