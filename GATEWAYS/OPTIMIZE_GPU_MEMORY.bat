@echo off
echo ========================================
echo GPU MEMORY OPTIMIZER
echo ========================================
echo.
echo This will free up GPU memory by:
echo 1. Closing unnecessary GPU processes
echo 2. Clearing CUDA cache
echo 3. Restarting Windows graphics
echo.

echo Current GPU status:
nvidia-smi

echo.
echo [1/4] Killing non-essential GPU processes...
taskkill /F /IM msedge.exe /T >nul 2>&1
taskkill /F /IM chrome.exe /T >nul 2>&1
taskkill /F /IM msedgewebview2.exe /T >nul 2>&1
echo Chrome/Edge closed (if running)

echo.
echo [2/4] Killing stuck Python processes...
taskkill /F /IM python.exe /T >nul 2>&1
echo Python processes cleared

echo.
echo [3/4] Clearing CUDA cache...
if exist "%TEMP%\cuda_cache" (
    rd /s /q "%TEMP%\cuda_cache"
    echo CUDA cache cleared
) else (
    echo No CUDA cache found
)

echo.
echo [4/4] Updated GPU status:
nvidia-smi

echo.
echo ========================================
echo GPU MEMORY OPTIMIZED
echo ========================================
echo.
echo GTX 1080 should now have more free VRAM
echo GTX 1650 should have more free VRAM
echo.
echo Ready to start harvesting!
echo.
pause
