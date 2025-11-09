@echo off
echo ===============================================================================
echo OLLAMA MULTI-INSTANCE SWARM
echo Running 3 Ollama instances for parallel processing
echo Authority Level 11.0
echo ===============================================================================
echo.

echo [1/3] Starting Ollama Instance 1 (Port 11434 - Default)...
start "Ollama-1" cmd /k "set OLLAMA_HOST=127.0.0.1:11434 && ollama serve"
timeout /t 5 /nobreak >nul

echo [2/3] Starting Ollama Instance 2 (Port 11435)...
start "Ollama-2" cmd /k "set OLLAMA_HOST=127.0.0.1:11435 && ollama serve"
timeout /t 5 /nobreak >nul

echo [3/3] Starting Ollama Instance 3 (Port 11436)...
start "Ollama-3" cmd /k "set OLLAMA_HOST=127.0.0.1:11436 && ollama serve"
timeout /t 5 /nobreak >nul

echo.
echo ===============================================================================
echo OLLAMA SWARM LAUNCHED
echo.
echo Instances:
echo   1: http://localhost:11434
echo   2: http://localhost:11435
echo   3: http://localhost:11436
echo.
echo Model: qwen2.5-coder:latest
echo ===============================================================================
pause
