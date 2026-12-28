# ─────────────────────────────────────────────────────
#  WiFi Heat Fix — ASUS TUF Gaming F15
#  Prevents WiFi from disappearing due to overheating
#  Runs automatically at Windows startup
# ─────────────────────────────────────────────────────

$LOG = "C:\Users\dipan\offi\wifi_fix.log"
$TIME = Get-Date -Format "dd-MM-yyyy HH:mm:ss"

function Log($msg) {
    Add-Content $LOG "[$TIME] $msg"
    Write-Host $msg
}

Log "=== WiFi Fix Script Started ==="

# ── Fix 1 — Disable Windows power saving over WiFi adapter
# Windows turns off WiFi to save battery — this causes disappearing WiFi
try {
    $regPath = "HKLM:\SYSTEM\CurrentControlSet\Control\Class\{4D36E972-E325-11CE-BFC1-08002BE10318}"
    $subkeys = Get-ChildItem $regPath -ErrorAction Stop
    foreach ($key in $subkeys) {
        $desc = (Get-ItemProperty $key.PSPath -ErrorAction SilentlyContinue).DriverDesc
        if ($desc -like "*MediaTek*" -or $desc -like "*Wi-Fi*" -or $desc -like "*Wireless*") {
            # PnPCapabilities 24 = disable power management completely
            Set-ItemProperty $key.PSPath -Name "PnPCapabilities" -Value 24 -ErrorAction SilentlyContinue
            Log "Fix 1 OK — Power save disabled for: $desc"
        }
    }
} catch { Log "Fix 1 ERROR: $_" }


# ── Fix 2 — Set Roaming Aggressiveness to Lowest
# High roaming = adapter keeps disconnecting to search for better signal
# Under heat stress this makes WiFi disappear completely
try {
    Set-NetAdapterAdvancedProperty -Name "Wi-Fi" `
        -DisplayName "Roaming Aggressiveness" `
        -DisplayValue "1. Lowest" `
        -ErrorAction Stop
    Log "Fix 2 OK — Roaming Aggressiveness = Lowest"
} catch { Log "Fix 2 ERROR: $_" }


# ── Fix 3 — Transmit Power = Highest
# Heat throttling reduces transmit power → weak signal → drops WiFi
# Forcing highest ensures connection stays even under thermal throttle
try {
    Set-NetAdapterAdvancedProperty -Name "Wi-Fi" `
        -DisplayName "Transmit Power Level" `
        -DisplayValue "1. Highest" `
        -ErrorAction Stop
    Log "Fix 3 OK — Transmit Power = Highest"
} catch { Log "Fix 3 ERROR: $_" }


# ── Fix 4 — Prefer 5GHz band
# 5GHz = less interference, more stable under load
try {
    Set-NetAdapterAdvancedProperty -Name "Wi-Fi" `
        -DisplayName "Preferred Band" `
        -DisplayValue "3. Prefer 5GHz band" `
        -ErrorAction Stop
    Log "Fix 4 OK — Preferred Band = 5GHz"
} catch { Log "Fix 4 ERROR: $_" }


# ── Fix 5 — WiFi Maximum Performance in Power Plan
# Prevents Windows power plan from throttling WiFi during battery use
try {
    # Wireless adapter power saving mode:
    # 0 = Maximum Performance (never sleep)
    # 1 = Low Power Saving
    # 2 = Medium Power Saving
    # 3 = Maximum Power Saving
    powercfg -setacvalueindex SCHEME_CURRENT `
        19cbb8fa-5279-450e-9fac-8a3d5fedd0c1 `
        12bbebe6-58d6-4636-95bb-3217ef867c1a 0
    powercfg -setdcvalueindex SCHEME_CURRENT `
        19cbb8fa-5279-450e-9fac-8a3d5fedd0c1 `
        12bbebe6-58d6-4636-95bb-3217ef867c1a 0
    powercfg -setactive SCHEME_CURRENT
    Log "Fix 5 OK — WiFi Power Plan = Maximum Performance"
} catch { Log "Fix 5 ERROR: $_" }


# ── Fix 6 — Restart WiFi services to apply all changes
try {
    Restart-Service WlanSvc -Force -ErrorAction Stop
    Log "Fix 6 OK — WlanSvc restarted"
} catch { Log "Fix 6 ERROR: $_" }


# ── Fix 7 — Restart Bluetooth services
try {
    Restart-Service bthserv    -Force -ErrorAction SilentlyContinue
    Restart-Service BTAGService -Force -ErrorAction SilentlyContinue
    Restart-Service BthAvctpSvc -Force -ErrorAction SilentlyContinue
    Log "Fix 7 OK — Bluetooth services restarted"
} catch { Log "Fix 7 ERROR: $_" }


# ── Fix 8 — Make sure network services are running
# These show WiFi/BT options in taskbar
$netServices = @("Netman", "NlaSvc")
foreach ($svc in $netServices) {
    try {
        $s = Get-Service $svc -ErrorAction Stop
        if ($s.Status -ne "Running") {
            Start-Service $svc -ErrorAction Stop
            Log "Fix 8 OK — Started: $svc"
        } else {
            Log "Fix 8 OK — Already running: $svc"
        }
    } catch { Log "Fix 8 ERROR ($svc): $_" }
}


# ── Final status check
Start-Sleep -Seconds 2
$wifi = Get-NetAdapter -Name "Wi-Fi" -ErrorAction SilentlyContinue
if ($wifi) {
    Log "DONE — WiFi Status: $($wifi.Status) | Speed: $($wifi.LinkSpeed)"
} else {
    Log "WARNING — WiFi adapter not found"
}

Log "=== WiFi Fix Script Finished ==="
