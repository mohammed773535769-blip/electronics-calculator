@echo off
setlocal EnableExtensions
cd /d "%~dp0"

set "PYTHON=python"
if exist ".venv\Scripts\python.exe" set "PYTHON=.venv\Scripts\python.exe"

echo Installing build dependencies for the debug build...
"%PYTHON%" -m pip install -r requirements-build.txt
if errorlevel 1 goto failed

echo Building the console-enabled debug executable...
set "ELECTRONICS_CALC_DEBUG=1"
"%PYTHON%" -m PyInstaller --noconfirm --clean --workpath build\debug --distpath dist\debug packaging\ElectronicsCalculator.spec
if errorlevel 1 goto failed

if not exist "dist\debug\Electronics Calculator Debug.exe" (
    echo ERROR: The debug executable was not created.
    goto failed
)
echo.
echo Debug build completed successfully.
echo EXE: %CD%\dist\debug\Electronics Calculator Debug.exe
exit /b 0

:failed
echo.
echo DEBUG BUILD FAILED. Review the messages above.
exit /b 1

