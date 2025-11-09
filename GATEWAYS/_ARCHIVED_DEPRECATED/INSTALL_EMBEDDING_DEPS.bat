@echo off
echo ========================================
echo INSTALLING GTX 1650 EMBEDDING DEPENDENCIES
echo ========================================
echo.
echo Installing sentence-transformers + dependencies...
echo.

H:\Tools\python.exe -m pip install --break-system-packages sentence-transformers torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

echo.
echo ========================================
echo INSTALLATION COMPLETE
echo ========================================
echo.
echo GTX 1650 ready for embedding generation!
echo.
pause
