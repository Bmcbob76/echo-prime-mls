@echo off
setlocal enabledelayedexpansion

set PYTHON=H:\Tools\python.exe
set GATEWAY=P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\GATEWAYS

echo ========================================
echo CONTINUOUS AUTONOMOUS HARVESTING
echo Authority Level 11.0
echo Commander Bobby Don McWilliams II
echo ========================================
echo.

set START_ID=1
set BATCH_SIZE=50
set MAX_ID=1000

:loop
if %START_ID% gtr %MAX_ID% goto done

echo.
echo ========================================
echo Batch Starting: Topics %START_ID%-%START_ID%+%BATCH_SIZE%
echo ========================================
echo.

%PYTHON% %GATEWAY%\fully_autonomous_harvester.py --start %START_ID% --batch %BATCH_SIZE%

if errorlevel 1 (
    echo.
    echo ERROR in harvesting! Continuing anyway...
)

echo.
echo ========================================
echo Organizing harvested EKMs...
echo ========================================
%PYTHON% %GATEWAY%\process_and_organize_ekms.py

set /a START_ID=%START_ID%+%BATCH_SIZE%

echo.
echo Sleeping 30 seconds before next batch...
timeout /t 30 /nobreak

goto loop

:done
echo.
echo ========================================
echo ALL 1000+ TOPICS HARVESTED!
echo Total Batches: %START_ID%/%MAX_ID%
echo ========================================
echo.
echo Check M:\MEMORY_ORCHESTRATION\L9_EKM\ORGANIZED for results
echo.
pause
