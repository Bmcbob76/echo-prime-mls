@echo off
echo ===============================================================================
echo FOUNDATION EKM HARVESTER - DUAL GPU
echo Math + Basic Knowledge - 30,000 EKMs
echo Authority Level 11.0
echo ===============================================================================
echo.

echo [1/2] Checking Ollama...
curl -s http://localhost:11434/api/tags >nul 2>&1
if %errorlevel% neq 0 (
    echo   ❌ Ollama NOT RUNNING
    echo   Start Ollama first: ollama serve
    pause
    exit /b 1
) else (
    echo   ✅ Ollama running
)

echo.
echo [2/2] Starting Dual-GPU Foundation Harvester...
echo   GPU 0: Math + Science ^(20 domains^)
echo   GPU 1: Knowledge + Practical ^(30 domains^)
echo   Target: 30,000 EKMs
echo.

H:\Tools\python.exe P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\GATEWAYS\dual_gpu_foundation_harvester.py

echo.
echo ===============================================================================
echo HARVEST COMPLETE - Check output in:
echo P:\ECHO_PRIME\MLS_CLEAN\ekm_output\foundation\
echo ===============================================================================
pause
