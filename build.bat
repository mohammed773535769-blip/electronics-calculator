@echo off
setlocal EnableExtensions
cd /d "%~dp0"

set "PYTHON=python"
if exist ".venv\Scripts\python.exe" set "PYTHON=.venv\Scripts\python.exe"

echo [1/5] Installing build dependencies...
"%PYTHON%" -m pip install --upgrade pip
if errorlevel 1 goto failed
"%PYTHON%" -m pip install -r requirements-build.txt
if errorlevel 1 goto failed

echo [2/5] Running the automated test suite...
"%PYTHON%" -m unittest discover -s tests -v
if errorlevel 1 goto failed

echo [3/5] Cleaning previous build output...
if exist "build" rmdir /s /q "build"
if exist "dist" rmdir /s /q "dist"

echo [4/5] Building the standalone Windows executable...
set "ELECTRONICS_CALC_DEBUG=0"
"%PYTHON%" -m PyInstaller --noconfirm --clean packaging\ElectronicsCalculator.spec
if errorlevel 1 goto failed

echo [5/5] Verifying the executable...
if not exist "dist\Electronics Calculator.exe" (
    echo ERROR: dist\Electronics Calculator.exe was not created.
    goto failed
)
echo.
echo Build completed successfully.
echo EXE: %CD%\dist\Electronics Calculator.exe
exit /b 0

:failed
echo.
echo BUILD FAILED. Review the messages above.
exit /b 1

