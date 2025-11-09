@echo off
REM ========================================
REM UNIFIED GPU HARVESTER - MLS COMPATIBLE
REM ========================================
REM All-in-one launcher: venv setup, GPU optimization, and harvesting
REM Authority Level 11.0
REM ========================================

setlocal enabledelayedexpansion

REM Configuration
set "VENV_PATH=P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\GATEWAYS\venv_gpu"
set "VENV_PYTHON=%VENV_PATH%\Scripts\python.exe"
set "SYSTEM_PYTHON=H:\Tools\python.exe"
set "HARVESTER_SCRIPT=P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\GATEWAYS\gpu_accelerated_harvester.py"
set "MONITOR_SCRIPT=P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\GATEWAYS\harvest_monitor_10m.py"

echo.
echo ========================================
echo  GPU HARVESTER - UNIFIED LAUNCHER
echo ========================================
echo  Authority Level: 11.0
echo  Auto-setup: venv + GPU optimization
echo ========================================
echo.

REM ========================================
REM PHASE 1: VENV CHECK AND CREATION
REM ========================================

if exist "%VENV_PYTHON%" (
    echo [VENV] Virtual environment found
    echo [VENV] Location: %VENV_PATH%
    goto :gpu_optimization
)

echo [VENV] Virtual environment not found - creating now...
echo [VENV] This is a one-time setup (25 minutes)
echo.

REM Create venv
echo [1/7] Creating virtual environment...
"%SYSTEM_PYTHON%" -m venv "%VENV_PATH%"
if errorlevel 1 (
    echo [ERROR] Failed to create virtual environment
    pause
    exit /b 1
)

REM Activate and upgrade pip
echo [2/7] Activating venv and upgrading pip...
call "%VENV_PATH%\Scripts\activate.bat"
python -m pip install --upgrade pip --quiet

REM Install PyTorch CUDA 12.6
echo [3/7] Installing PyTorch with CUDA 12.6 (this takes ~10 minutes)...
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu126 --quiet
if errorlevel 1 (
    echo [WARNING] PyTorch CUDA 12.6 failed, trying CUDA 11.8...
    pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118 --quiet
)

REM Install sentence-transformers
echo [4/7] Installing sentence-transformers...
pip install sentence-transformers --quiet

REM Install FAISS
echo [5/7] Installing FAISS...
pip install faiss-gpu --quiet
if errorlevel 1 (
    echo [INFO] FAISS-GPU unavailable, using CPU version...
    pip install faiss-cpu --quiet
)

REM Install transformers and quantization
echo [6/7] Installing transformers + quantization libraries...
pip install transformers accelerate bitsandbytes --quiet

REM Install additional dependencies
echo [7/7] Installing additional dependencies...
pip install requests numpy pathlib duckduckgo-search --quiet

echo.
echo [VENV] ========================================
echo [VENV] Virtual environment setup complete!
echo [VENV] ========================================
echo.

REM ========================================
REM PHASE 2: GPU MEMORY OPTIMIZATION
REM ========================================

:gpu_optimization
echo.
echo ========================================
echo  PHASE 2: GPU MEMORY OPTIMIZATION
echo ========================================
echo.

echo [GPU] Checking current GPU status...
nvidia-smi --query-gpu=index,name,memory.used,memory.total --format=csv,noheader,nounits 2>nul
if errorlevel 1 (
    echo [WARNING] nvidia-smi not found - skipping GPU check
    goto :start_harvester
)

echo.
echo [GPU] Closing unnecessary GPU processes...
taskkill /F /IM msedge.exe /T >nul 2>&1
taskkill /F /IM chrome.exe /T >nul 2>&1
taskkill /F /IM msedgewebview2.exe /T >nul 2>&1
echo [GPU] Browser processes closed

echo [GPU] Clearing stuck Python processes...
taskkill /F /IM python.exe /T >nul 2>&1
echo [GPU] Python processes cleared

echo [GPU] Clearing CUDA cache...
if exist "%TEMP%\cuda_cache" (
    rd /s /q "%TEMP%\cuda_cache" >nul 2>&1
    echo [GPU] CUDA cache cleared
)

echo.
echo [GPU] Updated GPU status:
nvidia-smi --query-gpu=index,name,memory.used,memory.total --format=csv,noheader,nounits 2>nul

echo.
echo [GPU] ========================================
echo [GPU] GPU memory optimized!
echo [GPU] ========================================
echo.

REM ========================================
REM PHASE 3: START HARVESTER
REM ========================================

:start_harvester
echo.
echo ========================================
echo  PHASE 3: LAUNCHING HARVESTER
echo ========================================
echo.

echo [LAUNCH] Setting CUDA environment variables...
set CUDA_VISIBLE_DEVICES=0,1
set CUDA_LAUNCH_BLOCKING=0
set PYTORCH_CUDA_ALLOC_CONF=max_split_size_mb:512

echo [LAUNCH] Configuration:
echo [LAUNCH]   Python: %VENV_PYTHON%
echo [LAUNCH]   Script: %HARVESTER_SCRIPT%
echo [LAUNCH]   Target: 10,000,000 EKMs
echo [LAUNCH]   Batch: 100 topics
echo [LAUNCH]   Workers: 12 parallel
echo [LAUNCH]   Organize: Every 100 EKMs
echo.

REM Check if harvester script exists
if not exist "%HARVESTER_SCRIPT%" (
    echo [ERROR] Harvester script not found: %HARVESTER_SCRIPT%
    pause
    exit /b 1
)

echo [LAUNCH] Starting harvester with high priority...
echo.
echo ========================================
echo  GPU HARVESTER ACTIVE
echo ========================================
echo  Monitor: nvidia-smi
echo  Stop: Ctrl+C or close window
echo ========================================
echo.

REM Start harvester with optimizations
"%VENV_PYTHON%" "%HARVESTER_SCRIPT%" --target 10000000 --batch 100 --workers 12 --organize-every 100

REM If harvester exits
echo.
echo ========================================
echo  HARVESTER STOPPED
echo ========================================
echo.
pause
exit /b 0
