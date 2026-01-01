@echo off
title Packing Recording System - FFMPEG Version
cd /d D:\REKAMVIDEOAYZARA
echo ============================================
echo   PACKING RECORDING SYSTEM - FFMPEG VERSION
echo ============================================
echo.
echo Running pre-flight check...
python check_ffmpeg.py
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ============================================
    echo   PRE-FLIGHT CHECK FAILED
    echo   Fix issues above before running recorder
    echo ============================================
    pause
    exit /b 1
)
echo.
echo Starting FFmpeg recorder...
echo.
python packing_recorder_ffmpeg.py
echo.
echo ============================================
echo   APPLICATION STOPPED
echo ============================================
pause
