@echo off
echo ========================================
echo OPTIMIZED GPU HARVESTER LAUNCHER
echo ========================================
echo.
echo Optimizations Active:
echo - Virtual environment with CUDA 12.6
echo - GPU memory pre-clearing
echo - High priority process
echo - Optimized CUDA settings
echo.

set VENV_PYTHON=P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\GATEWAYS\venv_gpu\Scripts\python.exe
set HARVESTER=P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\GATEWAYS\gpu_accelerated_harvester.py

REM Check if venv exists
if not exist %VENV_PYTHON% (
    echo ERROR: Virtual environment not found!
    echo Please run CREATE_GPU_VENV.bat first
    pause
    exit /b 1
)

echo [1/3] Setting CUDA environment variables...
set CUDA_VISIBLE_DEVICES=0,1
set CUDA_LAUNCH_BLOCKING=0
set PYTORCH_CUDA_ALLOC_CONF=max_split_size_mb:512

echo [2/3] Clearing GPU memory (restarting any stuck processes)...
taskkill /F /IM python.exe >nul 2>&1

echo [3/3] Starting GPU harvester with optimizations...
echo.
echo ========================================
echo GPU HARVESTER RUNNING
echo ========================================
echo.

REM Start with high priority and CUDA optimizations
start "ECHO GPU Harvester" /HIGH %VENV_PYTHON% %HARVESTER% --target 10000000 --batch 100 --workers 12 --organize-every 100

echo.
echo Harvester launched in new window!
echo Monitor GPU usage with: nvidia-smi
echo.
pause
