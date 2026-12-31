Unregister-ScheduledTask -TaskName "GitAutoCommit_Offi" -Confirm:$false -ErrorAction SilentlyContinue

$action = New-ScheduledTaskAction `
    -Execute "cmd.exe" `
    -Argument '/c "C:\Users\dipan\offi\auto_commit.bat"'

$trigger = New-ScheduledTaskTrigger -Daily -At "07:00"

$settings = New-ScheduledTaskSettingsSet `
    -ExecutionTimeLimit (New-TimeSpan -Minutes 10) `
    -StartWhenAvailable `
    -RunOnlyIfNetworkAvailable

Register-ScheduledTask `
    -TaskName "GitAutoCommit_Offi" `
    -Action   $action `
    -Trigger  $trigger `
    -Settings $settings `
    -RunLevel Highest `
    -Force

Write-Host "✅ Done - new time: 7:00 AM daily"
Get-ScheduledTaskInfo -TaskName "GitAutoCommit_Offi" | Select-Object TaskName, NextRunTime
