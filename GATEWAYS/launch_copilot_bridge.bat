@echo off
REM COPILOT MCP BRIDGE - Quick Launch Script
REM Commander Bobby Don McWilliams II - Authority 11.0

echo.
echo ========================================================
echo    COPILOT MCP BRIDGE - GATEWAY LAUNCHER
echo    Authority Level: 11.0
echo ========================================================
echo.

:MENU
echo.
echo Select an option:
echo.
echo  [1] Setup/Configure Bridge
echo  [2] Check Bridge Status
echo  [3] Verify Installation
echo  [4] Launch Ultimate Sensory Server
echo  [5] Launch Unified MCP Master
echo  [6] Launch Windows Gateway
echo  [7] Launch All Core Servers
echo  [8] View Documentation
echo  [9] Exit
echo.

set /p choice="Enter choice (1-9): "

if "%choice%"=="1" goto SETUP
if "%choice%"=="2" goto STATUS
if "%choice%"=="3" goto VERIFY
if "%choice%"=="4" goto SENSORY
if "%choice%"=="5" goto MASTER
if "%choice%"=="6" goto WINDOWS
if "%choice%"=="7" goto ALL
if "%choice%"=="8" goto DOCS
if "%choice%"=="9" goto EXIT

echo Invalid choice. Please try again.
goto MENU

:SETUP
echo.
echo Running Copilot MCP Bridge setup...
python setup_copilot_bridge.py
pause
goto MENU

:STATUS
echo.
echo Checking bridge status...
python setup_copilot_bridge.py status
pause
goto MENU

:VERIFY
echo.
echo Verifying installation...
python setup_copilot_bridge.py verify
pause
goto MENU

:SENSORY
echo.
echo Launching Ultimate Sensory Server...
echo Press Ctrl+C to stop
echo.
python ultimate_sensory_server.py
pause
goto MENU

:MASTER
echo.
echo Launching Unified MCP Master...
echo Press Ctrl+C to stop
echo.
python UNIFIED_MCP_MASTER\unified_mcp_master_mcp.py
pause
goto MENU

:WINDOWS
echo.
echo Launching Windows Gateway...
echo Press Ctrl+C to stop
echo.
python WINDOWS_GATEWAY\windows_gateway_mcp.py
pause
goto MENU

:ALL
echo.
echo Launching all core servers...
echo This will open multiple windows
echo.
start "Ultimate Sensory" python ultimate_sensory_server.py
start "Unified MCP Master" python UNIFIED_MCP_MASTER\unified_mcp_master_mcp.py
start "Windows Gateway" python WINDOWS_GATEWAY\windows_gateway_mcp.py
echo.
echo Core servers launched in separate windows
pause
goto MENU

:DOCS
echo.
echo Opening documentation...
start COPILOT_MCP_BRIDGE_README.md
start QUICK_START.md
start INSTALLATION_SUMMARY.md
goto MENU

:EXIT
echo.
echo Exiting Copilot MCP Bridge Launcher
echo.
exit /b 0
