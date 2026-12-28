@echo off
:: ─────────────────────────────────────────────
::  Auto Git Commit & Push — runs daily at 10 PM
::  Repo   : https://github.com/12Wvish/collage
::  Folder : C:\Users\dipan\offi
:: ─────────────────────────────────────────────

cd /d "C:\Users\dipan\offi"

:: Load token from hidden file (never committed to GitHub)
set /p GITHUB_TOKEN=<"C:\Users\dipan\offi\.github_token"

:: Build authenticated URL
set REPO_URL=https://12Wvish:%GITHUB_TOKEN%@github.com/12Wvish/collage.git

:: Commit message with date
set COMMIT_MSG=Auto commit - %date% %time:~0,5%

:: Log file
set LOGFILE=C:\Users\dipan\offi\auto_commit.log
echo. >> "%LOGFILE%"
echo [%date% %time%] Starting auto commit... >> "%LOGFILE%"

:: Pull latest
git pull %REPO_URL% main --rebase >> "%LOGFILE%" 2>&1

:: Stage all
git add -A >> "%LOGFILE%" 2>&1

:: Check if anything to commit
git diff --cached --quiet
if %ERRORLEVEL% == 0 (
    echo [%date% %time%] Nothing to commit — skipped >> "%LOGFILE%"
    exit /b 0
)

:: Commit
git commit -m "%COMMIT_MSG%" >> "%LOGFILE%" 2>&1

:: Push
git push %REPO_URL% main >> "%LOGFILE%" 2>&1

if %ERRORLEVEL% == 0 (
    echo [%date% %time%] SUCCESS: %COMMIT_MSG% >> "%LOGFILE%"
) else (
    echo [%date% %time%] FAILED — check log >> "%LOGFILE%"
)

:: Clear token from memory
set GITHUB_TOKEN=
set REPO_URL=
