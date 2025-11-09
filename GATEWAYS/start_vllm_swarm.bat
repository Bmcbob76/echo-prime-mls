@echo off
echo ===============================================================================
echo VLLM MULTI-GPU SWARM LAUNCHER
echo Qwen2.5-Coder-32B-Instruct-AWQ
echo Authority Level 11.0
echo ===============================================================================

set MODEL_PATH=O:\ECHO_XV4_MODELS\Qwen2.5-Coder-32B-Instruct-AWQ
set VLLM_CMD=H:\Tools\python.exe -m vllm.entrypoints.openai.api_server

echo.
echo Starting vLLM instances on both GPUs...
echo.

REM Instance 1 - GTX 1080 (Primary)
echo [1/3] Starting GPU0 Instance 1 (Port 8001)...
start "vLLM-GPU0-Inst1" cmd /k "%VLLM_CMD% --model %MODEL_PATH% --port 8001 --gpu-memory-utilization 0.7 --tensor-parallel-size 1 --device cuda:0"
timeout /t 5 /nobreak >nul

REM Instance 2 - GTX 1080 (Secondary)
echo [2/3] Starting GPU0 Instance 2 (Port 8002)...
start "vLLM-GPU0-Inst2" cmd /k "%VLLM_CMD% --model %MODEL_PATH% --port 8002 --gpu-memory-utilization 0.7 --tensor-parallel-size 1 --device cuda:0"
timeout /t 5 /nobreak >nul

REM Instance 3 - GTX 1650
echo [3/3] Starting GPU1 Instance 1 (Port 8003)...
start "vLLM-GPU1-Inst1" cmd /k "%VLLM_CMD% --model %MODEL_PATH% --port 8003 --gpu-memory-utilization 0.9 --tensor-parallel-size 1 --device cuda:1"

echo.
echo ===============================================================================
echo All instances launching...
echo Wait 30-60 seconds for models to load
echo Check status: http://localhost:8001/v1/models
echo               http://localhost:8002/v1/models
echo               http://localhost:8003/v1/models
echo ===============================================================================
echo.
echo Press any key to return to menu...
pause >nul
