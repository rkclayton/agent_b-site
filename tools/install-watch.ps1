param(
    [Parameter(Mandatory)][string]$WindowsRoot,
    [Parameter(Mandatory)][string]$AndroidRoot,
    [Parameter(Mandatory)][string]$IPhoneRoot
)
$ErrorActionPreference = 'Stop'
$python = (Get-Command pythonw.exe).Source
$script = Join-Path $PSScriptRoot 'captures.py'
$arguments = '-B "{0}" --windows "{1}" --android "{2}" --iphone "{3}"' -f $script,$WindowsRoot,$AndroidRoot,$IPhoneRoot
$action = New-ScheduledTaskAction -Execute $python -Argument $arguments -WorkingDirectory (Split-Path $PSScriptRoot)
$trigger = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(15) -RepetitionInterval (New-TimeSpan -Minutes 15)
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -MultipleInstances IgnoreNew -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit (New-TimeSpan -Minutes 14)
$principal = New-ScheduledTaskPrincipal -UserId ([Security.Principal.WindowsIdentity]::GetCurrent().Name) -LogonType Interactive -RunLevel Limited
$name = 'AgentB-Website-Captures'
Register-ScheduledTask -TaskName $name -Action $action -Trigger $trigger -Principal $principal -Settings $settings -Force
Start-ScheduledTask -TaskName $name
