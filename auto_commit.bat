@echo off
:: ─────────────────────────────────────────────
::  Auto Git Commit & Push — runs daily at 10 PM
::  Repo   : https://github.com/12Wvish/collage
::  Folder : C:\Users\dipan\offi
:: ─────────────────────────────────────────────

cd /d "C:\Users\dipan\offi"

:: Get today's date and time for commit message
for /f "tokens=1-3 delims=/" %%a in ("%date%") do (
    set DAY=%%a
    set MONTH=%%b
    set YEAR=%%c
)
for /f "tokens=1-2 delims=:" %%a in ("%time%") do (
    set HOUR=%%a
    set MIN=%%b
)

set COMMIT_MSG=Auto commit - %DAY%/%MONTH%/%YEAR% %HOUR%:%MIN%

:: Log file
set LOGFILE=C:\Users\dipan\offi\auto_commit.log
echo. >> "%LOGFILE%"
echo [%date% %time%] Starting auto commit... >> "%LOGFILE%"

:: Pull latest changes first (avoid conflicts)
git pull origin main --rebase >> "%LOGFILE%" 2>&1

:: Stage all changes
git add -A >> "%LOGFILE%" 2>&1

:: Check if there is anything to commit
git diff --cached --quiet
if %ERRORLEVEL% == 0 (
    echo [%date% %time%] Nothing to commit — skipped >> "%LOGFILE%"
    exit /b 0
)

:: Commit
git commit -m "%COMMIT_MSG%" >> "%LOGFILE%" 2>&1

:: Push
git push origin main >> "%LOGFILE%" 2>&1

if %ERRORLEVEL% == 0 (
    echo [%date% %time%] ✅ Push successful: %COMMIT_MSG% >> "%LOGFILE%"
) else (
    echo [%date% %time%] ❌ Push failed — check credentials >> "%LOGFILE%"
)
