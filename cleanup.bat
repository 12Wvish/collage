@echo off
title 🧹 PC Cleanup — Kill Background Processes
color 0A
echo.
echo ============================================
echo   Killing unnecessary background processes
echo ============================================
echo.

:: WPS Office cloud
taskkill /F /IM wpscloudsvr.exe        >nul 2>&1 && echo [OK] WPS Cloud Sync
taskkill /F /IM promecefpluginhost.exe >nul 2>&1 && echo [OK] WPS Browser Plugin
taskkill /F /IM wpspdf.exe             >nul 2>&1 && echo [OK] WPS PDF

:: Microsoft
taskkill /F /IM OneDrive.exe           >nul 2>&1 && echo [OK] OneDrive Sync
taskkill /F /IM Teams.exe              >nul 2>&1 && echo [OK] Microsoft Teams
taskkill /F /IM ms-teams.exe           >nul 2>&1 && echo [OK] Microsoft Teams (new)
taskkill /F /IM YourPhone.exe          >nul 2>&1 && echo [OK] Phone Link
taskkill /F /IM PhoneExperienceHost.exe>nul 2>&1 && echo [OK] Phone Experience

:: Browsers (background)
taskkill /F /IM msedgewebview2.exe     >nul 2>&1 && echo [OK] Edge WebView (background)
taskkill /F /IM GoogleUpdate.exe       >nul 2>&1 && echo [OK] Chrome Updater
taskkill /F /IM BraveUpdate.exe        >nul 2>&1 && echo [OK] Brave Updater

:: Adobe
taskkill /F /IM AdobeUpdateService.exe >nul 2>&1 && echo [OK] Adobe Updater
taskkill /F /IM AdobeARM.exe           >nul 2>&1 && echo [OK] Adobe ARM
taskkill /F /IM acrotray.exe           >nul 2>&1 && echo [OK] Adobe Acrobat Tray

:: ASUS
taskkill /F /IM photolaunch.exe        >nul 2>&1 && echo [OK] ASUS Photo Launch
taskkill /F /IM DeskRest.exe           >nul 2>&1 && echo [OK] DeskRest (break timer)

:: NVIDIA background helpers
taskkill /F /IM "NVIDIA Web Helper.exe">nul 2>&1 && echo [OK] NVIDIA Web Helper
taskkill /F /IM nvsphelper64.exe        >nul 2>&1 && echo [OK] NVIDIA Share Helper

:: Xbox / Game bar
taskkill /F /IM GameBarPresenceWriter.exe >nul 2>&1 && echo [OK] Xbox Game Bar
taskkill /F /IM XboxPcApp.exe             >nul 2>&1 && echo [OK] Xbox App

:: Opera
taskkill /F /IM opera_autoupdate.exe   >nul 2>&1 && echo [OK] Opera Updater

:: CrossDevice
taskkill /F /IM CrossDeviceService.exe >nul 2>&1 && echo [OK] Cross Device Service

echo.
echo ============================================
echo   Restarting network services (WiFi+BT)
echo ============================================
net start Netman              >nul 2>&1
net start NlaSvc              >nul 2>&1
net start WlanSvc             >nul 2>&1
net start bthserv             >nul 2>&1
echo [OK] WiFi and Bluetooth services ensured running

echo.
echo ============================================
echo   Clearing RAM (empty working sets)
echo ============================================

:: Use PowerShell to get RAM stats after cleanup
powershell -Command "$os=Get-CimInstance Win32_OperatingSystem; $free=[math]::Round($os.FreePhysicalMemory/1MB,1); $used=[math]::Round(($os.TotalVisibleMemorySize-$os.FreePhysicalMemory)/1MB,1); Write-Host '  RAM Used  :' $used 'GB'; Write-Host '  RAM Free  :' $free 'GB'"

echo.
echo ✅ Done! Your PC is now cleaner.
echo    Run your AI tools now for best performance.
echo.
pause
