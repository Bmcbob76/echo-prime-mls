@echo off
REM STOP AUTONOMOUS LEARNING SYSTEM

echo ========================================
echo  STOPPING AUTONOMOUS LEARNING SYSTEM
echo ========================================
echo.

echo Killing all autonomous learning processes...

taskkill /FI "WINDOWTITLE eq ECHO_AUTONOMOUS_LEARNING*" /F 2>nul
H:\Tools\python.exe -c "import psutil; [p.kill() for p in psutil.process_iter() if 'autonomous' in ' '.join(p.cmdline()).lower()]" 2>nul

echo.
echo ✅ Autonomous Learning System stopped
echo.

pause
