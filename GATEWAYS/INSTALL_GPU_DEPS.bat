@echo off
echo ========================================
echo INSTALLING GTX 1080 + 1650 DEPENDENCIES
echo ========================================
echo.
echo This will install:
echo - sentence-transformers (GTX 1650 embeddings)
echo - faiss-gpu (GTX 1080 duplicate detection)
echo - transformers + Phi-2 (GTX 1080 quality scoring)
echo.
pause

echo.
echo [1/4] Installing PyTorch with CUDA 11.8...
H:\Tools\python.exe -m pip install --break-system-packages torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

echo.
echo [2/4] Installing sentence-transformers (GTX 1650)...
H:\Tools\python.exe -m pip install --break-system-packages sentence-transformers

echo.
echo [3/4] Installing faiss-gpu (GTX 1080 duplicate detection)...
H:\Tools\python.exe -m pip install --break-system-packages faiss-gpu

echo.
echo [4/4] Installing transformers + Phi-2 dependencies (GTX 1080 quality scoring)...
H:\Tools\python.exe -m pip install --break-system-packages transformers accelerate bitsandbytes

echo.
echo ========================================
echo INSTALLATION COMPLETE
echo ========================================
echo.
echo GTX 1650: Embeddings (sentence-transformers)
echo GTX 1080: Duplicate Detection (FAISS) + Quality Scoring (Phi-2)
echo.
echo NOTE: First run will download Phi-2 model (2.7GB)
echo Model cache: C:\Users\%USERNAME%\.cache\huggingface
echo.
pause
