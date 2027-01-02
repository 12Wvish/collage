# Permanent fix for GitAutoCommit task
# Changes logon type so it runs even when screen is locked

# Remove old task
Unregister-ScheduledTask -TaskName "GitAutoCommit_Offi" -Confirm:$false -ErrorAction SilentlyContinue
Write-Host "Old task removed"

# Action — run the bat file
$action = New-ScheduledTaskAction `
    -Execute "cmd.exe" `
    -Argument '/c "C:\Users\dipan\offi\auto_commit.bat"'

# Trigger — every day at 7 AM
# Also add a second trigger — at logon (catches missed runs)
$trigger1 = New-ScheduledTaskTrigger -Daily -At "07:00"
$trigger2 = New-ScheduledTaskTrigger -AtLogOn -User "dipan"

# Settings — most important part
$settings = New-ScheduledTaskSettingsSet `
    -ExecutionTimeLimit      (New-TimeSpan -Minutes 15) `
    -StartWhenAvailable `
    -RunOnlyIfNetworkAvailable `
    -WakeToRun               $false `
    -MultipleInstances       IgnoreNew

# Principal — S4U = runs whether logged in or not
# This is the KEY fix — no longer needs interactive session
$principal = New-ScheduledTaskPrincipal `
    -UserId    "dipan" `
    -LogonType S4U `
    -RunLevel  Highest

Register-ScheduledTask `
    -TaskName   "GitAutoCommit_Offi" `
    -Action     $action `
    -Trigger    $trigger1, $trigger2 `
    -Settings   $settings `
    -Principal  $principal `
    -Force

Write-Host "New task registered with S4U logon type"
Write-Host ""
$info = Get-ScheduledTaskInfo -TaskName "GitAutoCommit_Offi"
$task = Get-ScheduledTask    -TaskName "GitAutoCommit_Offi"
Write-Host "Task Name    : $($info.TaskName)"
Write-Host "Next Run     : $($info.NextRunTime)"
Write-Host "Logon Type   : $($task.Principal.LogonType)"
Write-Host "Run Level    : $($task.Principal.RunLevel)"
