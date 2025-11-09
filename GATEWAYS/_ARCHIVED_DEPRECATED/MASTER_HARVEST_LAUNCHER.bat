@echo off
echo ===============================================================================
echo ECHO XV4 - MASTER HARVESTING SYSTEM LAUNCHER
echo Multi-GPU Swarm with Qwen2.5-Coder-32B-AWQ
echo Authority Level 11.0
echo ===============================================================================
echo.

echo [1/4] Checking vLLM instances...
curl -s http://localhost:8001/v1/models >nul 2>&1
if %errorlevel% neq 0 (
    echo   vLLM NOT RUNNING - Starting swarm...
    start "vLLM Swarm" cmd /k "P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\GATEWAYS\start_vllm_swarm_wsl.bat"
    echo   Waiting 60 seconds for models to load...
    timeout /t 60 /nobreak >nul
) else (
    echo   vLLM already running
)

echo.
echo [2/4] Starting Harvest Monitor...
start "Harvest Monitor" cmd /k "H:\Tools\python.exe P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\GATEWAYS\harvest_monitor.py"
timeout /t 2 /nobreak >nul

echo.
echo [3/4] Starting Swarm Harvester...
start "Swarm Harvester" cmd /k "H:\Tools\python.exe P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\GATEWAYS\swarm_harvester.py --batch 50 --workers 15"

echo.
echo [4/4] System Status...
echo   Monitor: http://localhost (PowerShell window)
echo   vLLM 1:  http://localhost:8001/v1/models
echo   vLLM 2:  http://localhost:8002/v1/models
echo   vLLM 3:  http://localhost:8003/v1/models
echo.
echo ===============================================================================
echo HARVESTING SYSTEM ACTIVE
echo Target: 10,000 EKMs
echo Current: Check monitor window
echo ===============================================================================
echo.
echo Press any key to view system status...
pause >nul

echo.
echo Checking vLLM instances...
curl http://localhost:8001/v1/models
echo.
curl http://localhost:8002/v1/models
echo.
curl http://localhost:8003/v1/models
echo.
pause
