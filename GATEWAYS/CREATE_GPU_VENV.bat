@echo off
echo ========================================
echo CREATING OPTIMIZED GPU VENV
echo ========================================
echo.
echo This will create a virtual environment with:
echo - Python 3.10
echo - PyTorch CUDA 12.6 (matches your system)
echo - FAISS-GPU for CUDA 12.6
echo - All optimized dependencies
echo.
pause

set VENV_PATH=P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\GATEWAYS\venv_gpu

echo.
echo [1/6] Creating virtual environment...
H:\Tools\python.exe -m venv %VENV_PATH%

echo.
echo [2/6] Activating venv...
call %VENV_PATH%\Scripts\activate.bat

echo.
echo [3/6] Upgrading pip...
python -m pip install --upgrade pip

echo.
echo [4/6] Installing PyTorch CUDA 12.6...
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu126

echo.
echo [5/6] Installing sentence-transformers...
pip install sentence-transformers

echo.
echo [6/6] Installing FAISS-GPU + Transformers...
echo Trying FAISS-GPU for CUDA 12...
pip install faiss-gpu
if errorlevel 1 (
    echo FAISS-GPU failed, installing CPU version...
    pip install faiss-cpu
)

pip install transformers accelerate bitsandbytes

echo.
echo [7/6] Installing additional dependencies...
pip install requests numpy pathlib duckduckgo-search

echo.
echo ========================================
echo VENV CREATION COMPLETE
echo ========================================
echo.
echo Location: %VENV_PATH%
echo Python: %VENV_PATH%\Scripts\python.exe
echo.
echo To use this venv in scripts:
echo %VENV_PATH%\Scripts\python.exe your_script.py
echo.
pause
