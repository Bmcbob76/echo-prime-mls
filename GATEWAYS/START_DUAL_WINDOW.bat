@echo off
REM ========================================
REM 10M EKM HARVESTER - DUAL WINDOW MODE
REM Commander: Bobby Don McWilliams II
REM Authority: 11.0
REM ========================================

echo.
echo ========================================
echo  10M EKM HARVESTER - DUAL WINDOW
echo ========================================
echo  Commander: Bobby Don McWilliams II
echo  Authority: 11.0
echo ========================================
echo.

set PYTHON=H:\Tools\python.exe
set HARVESTER=P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\GATEWAYS\gpu_accelerated_harvester.py
set MONITOR=P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\GATEWAYS\harvest_monitor_10m.py

echo [1/2] Starting harvester in new window...
start "10M EKM HARVESTER" "%PYTHON%" "%HARVESTER%"
timeout /t 3 /nobreak >nul

echo [2/2] Starting monitor in new window...
start "HARVESTER MONITOR" "%PYTHON%" "%MONITOR%"
timeout /t 2 /nobreak >nul

echo.
echo ========================================
echo  BOTH WINDOWS LAUNCHED
echo ========================================
echo  Window 1: EKM Harvester (GPU active)
echo  Window 2: Real-time Monitor + IQ
echo ========================================
echo.
echo Press any key to close this launcher...
pause >nul
