@echo off
REM ECHO SHELL ORCHESTRATOR LAUNCHER
REM HTTP/WebSocket Server on Port 9500
REM Commander Bobby Don McWilliams II - Authority 11.0

cd /d P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\GATEWAYS

echo.
echo ╔══════════════════════════════════════════════════════╗
echo ║  ECHO SHELL ORCHESTRATOR - LAUNCHING                 ║
echo ╚══════════════════════════════════════════════════════╝
echo.

REM Check Python
H:\Tools\python.exe --version
if errorlevel 1 (
    echo ERROR: Python not found at H:\Tools\python.exe
    pause
    exit /b 1
)

echo.
echo [1/3] Installing dependencies...
H:\Tools\python.exe -m pip install fastapi uvicorn[standard] websockets requests --break-system-packages --quiet

echo [2/3] Starting HTTP/WebSocket server (port 9500)...
start "ECHO Shell HTTP" /MIN H:\Tools\python.exe echo_shell_server.py

echo [3/3] Waiting for server startup...
timeout /t 3 /nobreak >nul

echo.
echo ═══════════════════════════════════════════════════════
echo  ✅ ECHO SHELL ORCHESTRATOR RUNNING
echo ═══════════════════════════════════════════════════════
echo.
echo  HTTP API:    http://localhost:9500
echo  WebSocket:   ws://localhost:9500/ws
echo  Master GUI:  TABS/ECHO_SHELL/index.html
echo.
echo  Voice:       → Voice System Hub (port 9401)
echo  Sensory:     → Multimodal Server (port 9402)
echo  Memory:      → Memory Orchestration (MCP)
echo.
echo Press any key to close launcher (server stays running)
pause >nul
