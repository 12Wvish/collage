@echo off
REM ── Script + Images → Video
REM
REM Edit the lines below then double-click this file.
REM
REM --script   : your script text file (one line per scene)
REM --images   : folder with scene images (1.jpg 2.jpg ...)
REM --voice    : voice sample video or WAV (10-20 sec)
REM --language : hi=Hindi  en=English  (default hi)
REM --hook     : text shown on screen for first 4 seconds
REM --title    : video title (used on thumbnail)
REM --tts      : use built-in Windows voice (remove --voice line)

cd /d "%~dp0"

py -3.12 make_video.py ^
  --script  "sample_script.txt" ^
  --images  "images" ^
  --voice   "voice_sample.mp4" ^
  --language hi ^
  --hook    "आगे जो होगा वो आपने सोचा नहीं होगा..." ^
  --title   "सदन कसाई की कथा" ^
  --thumb-text "सदन कसाई भगवान" ^
  --outdir  "output"

pause
