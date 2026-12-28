@echo off
REM Video Optimizer — runs on Python 3.12 with RTX 2050 GPU
REM Usage: drag a video file onto this .bat file
REM     OR: run_optimizer.bat "C:\path\to\video.mp4"
REM     OR: run_optimizer.bat "C:\path\to\video.mp4" --engine ai

cd /d "%~dp0"
py -3.12 optimizer.py %* --gpu
pause
