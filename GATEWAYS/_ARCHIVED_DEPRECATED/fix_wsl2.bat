@echo off
echo ===============================================================================
echo WSL2 USER DATABASE FIX
echo Authority Level 11.0
echo ===============================================================================
echo.

echo Step 1: Fixing user database...
wsl -d Ubuntu-22.04 -u root bash -c "pwck -r && grpck -r"

echo.
echo Step 2: Restarting WSL2...
wsl --shutdown
timeout /t 3 /nobreak >nul

echo.
echo Step 3: Testing fix...
wsl -d Ubuntu-22.04 whoami

echo.
echo ===============================================================================
echo If you see your username above, WSL2 is fixed!
echo Next: Install vLLM
echo ===============================================================================
pause
