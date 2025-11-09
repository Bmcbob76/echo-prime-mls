@echo off
echo 🎖️ WINDOWS API ULTIMATE - Starting Server...
echo Authority Level: 11.0
echo Commander: Bobby Don McWilliams II
echo Mission: Complete Windows API with 250+ endpoints
echo.

REM Check if Python executable exists
if not exist "H:\Tools\python.exe" (
    echo ERROR: Python executable not found at H:\Tools\python.exe
    echo Please ensure the Python executable is available at the specified path.
    pause
    exit /b 1
)

REM Change to script directory
cd /d "%~dp0"

REM Install dependencies if requirements.txt exists
if exist "requirements.txt" (
    echo Installing dependencies...
    "H:\Tools\python.exe" -m pip install -r requirements.txt
    if errorlevel 1 (
        echo ERROR: Failed to install dependencies
        pause
        exit /b 1
    )
)

REM Start the Windows API Ultimate server
echo Starting Windows API Ultimate server on port 8000...
echo API Documentation: http://localhost:8000/docs
echo Health Check: http://localhost:8000/health
echo.

"H:\Tools\python.exe" windows_api_ultimate.py

if errorlevel 1 (
    echo ERROR: Failed to start server
    echo Check if port 8000 is available and dependencies are installed.
    pause
    exit /b 1
)
