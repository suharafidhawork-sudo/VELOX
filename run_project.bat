@echo off
setlocal enabledelayedexpansion

echo ===================================================
echo   STARTING VELOX SYSTEM
echo ===================================================

set "PROJECT_ROOT=%~dp0"

REM Check for .venv first (has torch installed)
if exist "!PROJECT_ROOT!.venv\Scripts\activate.bat" (
	echo Using local .venv environment (where torch is installed)
	set "PYTHON_CMD=!PROJECT_ROOT!.venv\Scripts\python.exe"
	set "USE_VENV=1"
) else (
	echo [WARNING] .venv not found. Trying conda...
	set "USE_VENV=0"
	set "PYTHON_CMD=python.exe"
)

echo.
echo 1. Starting Backend on Port 8000...
if "!USE_VENV!"=="1" (
	start "VELOX Backend" cmd /k cd /d "!PROJECT_ROOT!backend" ^&^& "!PYTHON_CMD!" -m uvicorn server:app --host 0.0.0.0 --port 8000 --reload
) else (
	start "VELOX Backend" cmd /k cd /d "!PROJECT_ROOT!backend" ^&^& python -m uvicorn server:app --host 0.0.0.0 --port 8000 --reload
)

echo 2. Starting Frontend on Port 5173...
start "VELOX Frontend" cmd /k cd /d "!PROJECT_ROOT!frontend" ^&^& npm run dev

echo.
echo ===================================================
echo   SYSTEM LAUNCHED
echo ===================================================
echo.
echo Backend API: http://10.215.23.30:8000
echo Frontend Dashboard: http://localhost:5173
echo.
echo [NEXT STEPS]
echo 1. Wait 10 seconds for services to initialize.
echo 2. Open Chrome and go to: chrome://extensions
echo 3. Enable "Developer Mode" (toggle in top right).
echo 4. Click "Load unpacked" and select the "chrome_extension" folder.
echo 5. Go to https://meet.google.com to test the extension overlay.
echo.
pause
