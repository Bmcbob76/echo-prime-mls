@echo off
echo ===============================================================================
echo WSL2 UBUNTU REINSTALL (CLEAN SLATE)
echo Authority Level 11.0
echo ===============================================================================
echo.
echo WARNING: This will DELETE Ubuntu-22.04 and reinstall it fresh
echo.
pause

echo.
echo Step 1: Unregistering Ubuntu-22.04...
wsl --unregister Ubuntu-22.04

echo.
echo Step 2: Installing fresh Ubuntu-22.04...
wsl --install -d Ubuntu-22.04

echo.
echo ===============================================================================
echo Fresh Ubuntu-22.04 installed!
echo You'll be prompted to create a new user/password
echo Then run: install_vllm_wsl2.bat
echo ===============================================================================
pause
