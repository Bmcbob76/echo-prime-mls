@echo off
echo ===============================================================================
echo VLLM DOCKER SWARM LAUNCHER
echo Qwen2.5-Coder-32B-AWQ via Docker
echo Authority Level 11.0
echo ===============================================================================
echo.

echo [1/5] Starting Docker Desktop...
start "" "C:\Program Files\Docker\Docker\Docker Desktop.exe"
timeout /t 15 /nobreak >nul

echo.
echo [2/5] Pulling vLLM image (first time only)...
docker pull vllm/vllm-openai:latest

echo.
echo [3/5] Cleaning old containers...
docker stop vllm-gpu0-1 vllm-gpu0-2 vllm-gpu1-1 2>nul
docker rm vllm-gpu0-1 vllm-gpu0-2 vllm-gpu1-1 2>nul

echo.
echo [4/5] Starting vLLM instances...
echo   Instance 1: GPU 0, Port 8001...
docker run -d --name vllm-gpu0-1 --gpus "device=0" -v O:\ECHO_XV4_MODELS:/models -p 8001:8000 vllm/vllm-openai:latest --model /models/Qwen2.5-Coder-32B-Instruct-AWQ --gpu-memory-utilization 0.7

timeout /t 3 /nobreak >nul
echo   Instance 2: GPU 0, Port 8002...
docker run -d --name vllm-gpu0-2 --gpus "device=0" -v O:\ECHO_XV4_MODELS:/models -p 8002:8000 vllm/vllm-openai:latest --model /models/Qwen2.5-Coder-32B-Instruct-AWQ --gpu-memory-utilization 0.7

timeout /t 3 /nobreak >nul
echo   Instance 3: GPU 1, Port 8003...
docker run -d --name vllm-gpu1-1 --gpus "device=1" -v O:\ECHO_XV4_MODELS:/models -p 8003:8000 vllm/vllm-openai:latest --model /models/Qwen2.5-Coder-32B-Instruct-AWQ --gpu-memory-utilization 0.9

echo.
echo [5/5] Containers launched!
echo Wait 60 seconds for models to load...
timeout /t 60 /nobreak >nul

echo.
echo ===============================================================================
echo Testing instances...
curl http://localhost:8001/v1/models
echo.
curl http://localhost:8002/v1/models
echo.
curl http://localhost:8003/v1/models
echo.
echo ===============================================================================
echo VLLM SWARM READY
echo.
echo Stop: docker stop vllm-gpu0-1 vllm-gpu0-2 vllm-gpu1-1
echo Logs: docker logs vllm-gpu0-1
echo ===============================================================================
pause
