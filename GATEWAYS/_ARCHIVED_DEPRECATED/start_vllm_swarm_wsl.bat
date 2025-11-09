@echo off
echo ===============================================================================
echo WSL2 VLLM MULTI-GPU SWARM LAUNCHER
echo Qwen2.5-Coder-32B-Instruct-AWQ via WSL2
echo Authority Level 11.0
echo ===============================================================================
echo.

wsl -d Ubuntu-22.04 sh /mnt/l/WSL/start_vllm_swarm.sh

echo.
echo ===============================================================================
echo vLLM instances running in WSL2
echo.
echo Check status from Windows:
echo   curl http://localhost:8001/v1/models
echo   curl http://localhost:8002/v1/models
echo   curl http://localhost:8003/v1/models
echo.
echo Stop all instances:
echo   wsl pkill -f vllm.entrypoints.openai.api_server
echo ===============================================================================
echo.
pause
