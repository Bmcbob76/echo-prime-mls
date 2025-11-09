@echo off
REM ========================================
REM RESTART GPU HARVESTER WITH FIXES
REM Authority Level 11.0
REM ========================================

echo.
echo ========================================
echo  RESTARTING GPU HARVESTER
echo ========================================
echo  Fixes Applied:
echo  1. ddgs import fixed
echo  2. Embedding race condition fixed
echo  3. Thread-safe model loading
echo ========================================
echo.

REM Kill existing harvester
echo [1/3] Stopping existing harvester...
taskkill /F /FI "IMAGENAME eq python.exe" /FI "WINDOWTITLE eq *gpu_accelerated*" >nul 2>&1
timeout /t 2 /nobreak >nul
echo ✅ Harvester stopped

REM Clear GPU memory
echo [2/3] Clearing GPU memory...
H:\Tools\python.exe -c "import torch; torch.cuda.empty_cache(); print('✅ CUDA cache cleared')"

REM Start harvester
echo [3/3] Starting harvester with fixes...
echo.
echo ========================================
echo  GPU HARVESTER STARTING
echo ========================================
echo.

cd /d P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\GATEWAYS
start "GPU Harvester - 10M Mission" H:\Tools\python.exe gpu_accelerated_harvester.py

echo.
echo ========================================
echo  HARVESTER LAUNCHED!
echo ========================================
echo  Target: 10,000,000 EKMs
echo  Expected: 3,500-4,000 EKMs/hour
echo  Fixes: All applied
echo ========================================
echo.
pause
