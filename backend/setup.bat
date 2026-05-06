@echo off
REM ============================================================
REM  Email Intelligence System — Backend Setup Script
REM  Run this once to install packages, generate data, and train
REM ============================================================

echo [1/4] Checking Python...
py -3 --version
IF ERRORLEVEL 1 (
    echo ERROR: Python not found. Please install Python 3.8+ from https://python.org
    pause
    exit /b 1
)

echo.
echo [2/4] Installing Python packages...
py -3 -m pip install -r requirements.txt
IF ERRORLEVEL 1 (
    echo ERROR: pip install failed.
    pause
    exit /b 1
)

echo.
echo [3/4] Generating dataset...
py -3 data/generate_dataset.py
IF ERRORLEVEL 1 (
    echo ERROR: Dataset generation failed.
    pause
    exit /b 1
)

echo.
echo [4/4] Training ML models...
py -3 train_model.py
IF ERRORLEVEL 1 (
    echo ERROR: Training failed.
    pause
    exit /b 1
)

echo.
echo ============================================================
echo  Setup complete! Start the backend server with:
echo    py -3 -m uvicorn app:app --reload --port 8000
echo ============================================================
pause
