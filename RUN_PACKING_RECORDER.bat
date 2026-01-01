@echo off
title Packing Recording System - Smart Agent Mode
cd /d D:\REKAMVIDEOAYZARA
echo ============================================
echo   PACKING RECORDING SYSTEM - STARTING...
echo ============================================
echo.
echo Choose version:
echo   1. OpenCV (packing_recorder_main.py)
echo   2. FFmpeg (packing_recorder_ffmpeg.py) - RECOMMENDED
echo.
set /p choice="Enter 1 or 2 (default=2): "
if "%choice%"=="1" (
    python packing_recorder_main.py
) else (
    python check_ffmpeg.py
    if %ERRORLEVEL% EQU 0 (
        python packing_recorder_ffmpeg.py
    ) else (
        echo.
        echo FFmpeg check failed. Using OpenCV version...
        python packing_recorder_main.py
    )
)
echo.
echo ============================================
echo   APPLICATION STOPPED
echo ============================================
pause
