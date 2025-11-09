@echo off
echo ===============================================================================
echo SIMPLE EKM RESPONDER - Test While Harvesting
echo Authority Level 11.0
echo ===============================================================================
echo.

echo Loading 70K+ existing EKMs...
echo This will index your current EKM collection for instant retrieval
echo.

H:\Tools\python.exe P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\GATEWAYS\simple_ekm_responder.py

pause
