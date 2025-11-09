@echo off
REM AUTONOMOUS LEARNING SYSTEM - 24/7 LAUNCHER
REM Starts harvesters and trainers in background
REM Makes ECHO smarter continuously

echo ========================================
echo  ECHO AUTONOMOUS LEARNING SYSTEM
echo  Making ECHO smarter 24/7...
echo ========================================
echo.

cd /d "P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\GATEWAYS"

echo Starting Autonomous Learning System...
start "ECHO_AUTONOMOUS_LEARNING" /MIN H:\Tools\python.exe LAUNCH_AUTONOMOUS_LEARNING.py

echo.
echo ✅ Autonomous Learning System started!
echo.
echo Harvesters: Web knowledge gathering every 30 min
echo Trainers: Conversation analysis every 60 min
echo Output: ekm_output directory
echo.
echo Press any key to view status...
pause

echo.
echo Checking process status...
tasklist | findstr python.exe

echo.
echo ========================================
echo System is running in background
echo Check logs: P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\logs\
echo ========================================
pause
