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

:: Build commit message using PowerShell for reliable date format
for /f "delims=" %%i in ('powershell -Command "Get-Date -Format \"dd-MM-yyyy HH:mm\""') do set DATESTR=%%i
set COMMIT_MSG=Auto commit - %DATESTR%

:: Log file
set LOGFILE=C:\Users\dipan\offi\auto_commit.log
echo. >> "%LOGFILE%"
echo [%DATESTR%] Starting auto commit... >> "%LOGFILE%"

:: Pull latest from GitHub first
git pull %REPO_URL% main --rebase >> "%LOGFILE%" 2>&1

:: Stage ALL changed files
git add -A >> "%LOGFILE%" 2>&1

:: Check if there is anything new to commit
:: git diff --cached returns 0 = nothing staged, 1 = something staged
git diff --cached --quiet
if %ERRORLEVEL% == 0 (
    echo [%DATESTR%] Nothing to commit - skipped >> "%LOGFILE%"
    exit /b 0
)

:: Commit with today's date as message
git commit -m "%COMMIT_MSG%" >> "%LOGFILE%" 2>&1

:: Push to GitHub
git push %REPO_URL% main >> "%LOGFILE%" 2>&1

if %ERRORLEVEL% == 0 (
    echo [%DATESTR%] SUCCESS: %COMMIT_MSG% >> "%LOGFILE%"
) else (
    echo [%DATESTR%] FAILED - check credentials or internet >> "%LOGFILE%"
)

:: Clear sensitive data from memory
set GITHUB_TOKEN=
set REPO_URL=
