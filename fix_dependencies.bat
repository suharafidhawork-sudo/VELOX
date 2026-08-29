@echo off
echo ===================================================
echo   FIXING VELOX DEPENDENCIES
echo ===================================================

echo 1. Activating Conda Environment...
call conda activate velox

echo 2. Fixing MediaPipe and Protobuf...
@REM MediaPipe 0.10.x uses newer protobuf wheels than 0.9.x
pip install "protobuf>=4.25,<5"
pip install "mediapipe==0.10.35" --upgrade --force-reinstall

echo 3. Upgrading Scikit-Learn (to match model version)...
pip install scikit-learn --upgrade

echo.
echo ===================================================
echo   FIX COMPLETE
echo ===================================================
echo Please close ALL other Python windows and run "run_all.bat" again.
pause
