@echo off
echo ===================================================
echo   STARTING VELOX BACKEND (DIAGNOSTIC MODE)
echo ===================================================

set "PROJECT_ROOT=%~dp0"

set "ACTIVATE_BAT=%CONDA_ACTIVATE_BAT%"
if "%ACTIVATE_BAT%"=="" set "ACTIVATE_BAT=%USERPROFILE%\anaconda3\Scripts\activate.bat"
if not exist "%ACTIVATE_BAT%" set "ACTIVATE_BAT=%USERPROFILE%\miniconda3\Scripts\activate.bat"
if not exist "%ACTIVATE_BAT%" set "ACTIVATE_BAT=C:\ProgramData\anaconda3\Scripts\activate.bat"
if not exist "%ACTIVATE_BAT%" set "ACTIVATE_BAT=C:\ProgramData\miniconda3\Scripts\activate.bat"

if not exist "%ACTIVATE_BAT%" (
	echo [ERROR] Conda activate.bat not found.
	echo Please install Anaconda/Miniconda or update this script with your conda path.
	pause
	exit /b 1
)

echo 1. Activating Conda Environment...
call "%ACTIVATE_BAT%" velox

echo 2. Navigating to Backend...
cd /d "%PROJECT_ROOT%backend"

echo 3. Launching Server...
python -m uvicorn server:app --host 0.0.0.0 --port 8000 --reload

echo.
echo ===================================================
echo   SERVER STOPPED / CRASHED
echo ===================================================
echo Please copy the error message above (if any).
pause
