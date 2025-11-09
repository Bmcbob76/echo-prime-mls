@echo off
echo ===============================================================================
echo WSL2 VLLM INSTALLATION
echo Authority Level 11.0
echo ===============================================================================
echo.

echo Step 1: Update package list...
wsl -d Ubuntu-22.04 sudo apt update

echo.
echo Step 2: Install Python3-pip...
wsl -d Ubuntu-22.04 sudo apt install -y python3-pip

echo.
echo Step 3: Install vLLM...
wsl -d Ubuntu-22.04 pip3 install vllm

echo.
echo Step 4: Verify installation...
wsl -d Ubuntu-22.04 python3 -c "import vllm; print('vLLM installed:', vllm.__version__)"

echo.
echo ===============================================================================
echo Installation complete!
echo Next: Launch vLLM swarm
echo ===============================================================================
pause
