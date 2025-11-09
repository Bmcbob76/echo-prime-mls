@echo off
echo ===============================================================================
echo FOUNDATION HARVESTER - Wikipedia Based (Your Working System)
echo Math + Basic Knowledge - 30,000 EKMs
echo Authority Level 11.0
echo ===============================================================================
echo.

echo Starting 3-Worker Wikipedia Harvester...
echo   Worker 0: Topics 1-17
echo   Worker 1: Topics 18-34
echo   Worker 2: Topics 35-50
echo   vLLM Enhancement: Auto-detect (optional)
echo.

H:\Tools\python.exe P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\GATEWAYS\foundation_wiki_harvester.py

echo.
echo ===============================================================================
echo HARVEST COMPLETE - Check output in:
echo P:\ECHO_PRIME\MLS_CLEAN\ekm_output\foundation\
echo ===============================================================================
pause
