@echo off
REM ========================================
REM 10M EKM HARVESTER WITH REAL-TIME MONITOR
REM Commander: Bobby Don McWilliams II
REM Authority: 11.0
REM ========================================

echo.
echo ========================================
echo  10M EKM HARVESTER + MONITOR
echo ========================================
echo  Commander: Bobby Don McWilliams II
echo  Authority: 11.0
echo  Target: 10,000,000 EKMs
echo ========================================
echo.

REM Set paths
set PYTHON=H:\Tools\python.exe
set MONITOR=P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\GATEWAYS\harvest_monitor_10m.py

REM Check if Python exists
if not exist "%PYTHON%" (
    echo [ERROR] Python not found: %PYTHON%
    pause
    exit /b 1
)

REM Check if monitor exists
if not exist "%MONITOR%" (
    echo [ERROR] Monitor script not found: %MONITOR%
    pause
    exit /b 1
)

echo [START] Launching harvester with monitor...
echo [INFO] Monitor will auto-launch harvester
echo [INFO] Both GPUs active:
echo         - GTX 1080 ^(CUDA:1^): Phi-2 + FAISS
echo         - GTX 1650 ^(CUDA:0^): Embeddings
echo.

REM Launch monitor with --launch flag (auto-starts harvester)
"%PYTHON%" "%MONITOR%" --launch

echo.
echo ========================================
echo  MONITOR STOPPED
echo ========================================
echo.
pause
