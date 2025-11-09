@echo off
REM ============================================================
REM GIT ACCOUNT SWITCHER - ECHO_XV4
REM Switch between GitHub accounts per repository
REM Authority Level: 11.0
REM ============================================================

echo.
echo ============================================================
echo    GIT ACCOUNT SWITCHER
echo    Configure repo for specific GitHub account
echo ============================================================
echo.

if "%1"=="" (
    echo Usage: git-account-switcher.bat [bmcbob76^|gs343]
    echo.
    echo Current global config:
    git config --global user.name
    git config --global user.email
    echo.
    echo Available accounts:
    echo   bmcbob76 - Bmcbob76 / bmcii1976@gmail.com
    echo   gs343    - GS343 / bobmcwilliams4@outlook.com
    echo.
    goto :end
)

if /i "%1"=="bmcbob76" (
    echo [*] Setting repo to: Bmcbob76
    git config user.name "Bmcbob76"
    git config user.email "bmcii1976@gmail.com"
    echo [+] Done! This repo now uses: Bmcbob76 ^(bmcii1976@gmail.com^)
    echo.
    echo To clone repos with this account:
    echo git clone git@github.com-bmcbob76:username/repo.git
    goto :end
)

if /i "%1"=="gs343" (
    echo [*] Setting repo to: GS343
    git config user.name "GS343"
    git config user.email "bobmcwilliams4@outlook.com"
    echo [+] Done! This repo now uses: GS343 ^(bobmcwilliams4@outlook.com^)
    echo.
    echo To clone repos with this account:
    echo git clone git@github.com-gs343:username/repo.git
    goto :end
)

echo [!] Unknown account: %1
echo Available: bmcbob76, gs343

:end
pause
