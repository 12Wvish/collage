@echo off
:: ─────────────────────────────────────────────
::  Auto Git Commit & Push — runs daily at 7 AM
::  Repo   : https://github.com/12Wvish/collage
::  Folder : C:\Users\dipan\offi
:: ─────────────────────────────────────────────

cd /d "C:\Users\dipan\offi"

:: Disable Git Credential Manager for this session
:: Token is in the URL so we don't need it — it was causing push failures
set GIT_TERMINAL_PROMPT=0
git config credential.helper ""

:: Load token from hidden file
set /p GITHUB_TOKEN=<"C:\Users\dipan\offi\.github_token"

:: Build authenticated URL with token inside
set REPO_URL=https://12Wvish:%GITHUB_TOKEN%@github.com/12Wvish/collage.git

:: Get date using PowerShell (reliable on all Windows versions)
for /f "delims=" %%i in ('powershell -Command "Get-Date -Format \"dd-MM-yyyy HH:mm\""') do set DATESTR=%%i
set COMMIT_MSG=Auto commit - %DATESTR%

:: Log file path
set LOGFILE=C:\Users\dipan\offi\auto_commit.log
echo. >> "%LOGFILE%"
echo [%DATESTR%] Starting auto commit... >> "%LOGFILE%"

:: Pull latest from GitHub first (avoid conflicts)
git -c credential.helper="" pull %REPO_URL% main --rebase >> "%LOGFILE%" 2>&1

:: Stage ALL changed files
git add -A >> "%LOGFILE%" 2>&1

:: Check if there is anything to commit
:: ERRORLEVEL 0 = nothing staged (skip)
:: ERRORLEVEL 1 = files staged (continue)
git diff --cached --quiet
if %ERRORLEVEL% == 0 (
    echo [%DATESTR%] Nothing to commit - skipped >> "%LOGFILE%"
    set GITHUB_TOKEN=
    set REPO_URL=
    exit /b 0
)

:: Commit with date as message
git commit -m "%COMMIT_MSG%" >> "%LOGFILE%" 2>&1

:: Push — use -c to override credential helper inline
git -c credential.helper="" push %REPO_URL% main >> "%LOGFILE%" 2>&1

if %ERRORLEVEL% == 0 (
    echo [%DATESTR%] SUCCESS: %COMMIT_MSG% >> "%LOGFILE%"
) else (
    echo [%DATESTR%] FAILED - check internet connection >> "%LOGFILE%"
)

:: Clear token from memory immediately
set GITHUB_TOKEN=
set REPO_URL=
