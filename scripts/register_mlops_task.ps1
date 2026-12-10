[CmdletBinding(SupportsShouldProcess)]
param(

    [ValidatePattern(
        "^([01][0-9]|2[0-3]):[0-5][0-9]$"
    )]
    [string]$DailyTime = "06:00"

)

$ErrorActionPreference = "Stop"

$taskName = "SmartRecruit-AI-MLOps"

$projectRoot = Split-Path -Parent $PSScriptRoot

$runner = Join-Path `
    $PSScriptRoot `
    "run_mlops_pipeline.ps1"

$pythonPath = Join-Path `
    $projectRoot `
    ".venv\Scripts\python.exe"

if (-not (Test-Path $runner -PathType Leaf)) {

    throw "Pipeline runner unavailable."
}

if (-not (Test-Path $pythonPath -PathType Leaf)) {

    throw "Python environment unavailable."
}

$existing = Get-ScheduledTask `
    -TaskName $taskName `
    -TaskPath "\" `
    -ErrorAction SilentlyContinue

if ($existing) {

    throw "Task already exists. Remove it explicitly first."
}

$powerShellPath = Join-Path `
    $PSHOME `
    "powershell.exe"

$arguments = (
    '-NoProfile -NonInteractive ' +
    '-ExecutionPolicy RemoteSigned ' +
    '-File "' + $runner + '"'
)

$action = New-ScheduledTaskAction `
    -Execute $powerShellPath `
    -Argument $arguments `
    -WorkingDirectory $projectRoot

$scheduledTime = [DateTime]::Today.Add(
    [TimeSpan]::ParseExact(
        $DailyTime,
        "hh\:mm",
        [Globalization.CultureInfo]::InvariantCulture
    )
)

$trigger = New-ScheduledTaskTrigger `
    -Daily `
    -At $scheduledTime

$settings = New-ScheduledTaskSettingsSet `
    -StartWhenAvailable `
    -MultipleInstances IgnoreNew `
    -ExecutionTimeLimit (New-TimeSpan -Minutes 15)

$currentUser = (
    [Security.Principal.WindowsIdentity]::GetCurrent()
).Name

$principal = New-ScheduledTaskPrincipal `
    -UserId $currentUser `
    -LogonType Interactive `
    -RunLevel Limited

Write-Host "TASK NAME: $taskName"

Write-Host "DAILY TIME: $DailyTime"

Write-Host "RUN LEVEL: LIMITED"

Write-Host "LOGON TYPE: INTERACTIVE"

Write-Host "CONCURRENCY POLICY: IGNORE NEW"

if ($PSCmdlet.ShouldProcess(
    $taskName,
    "Register daily academic MLOps pipeline"
)) {

    Register-ScheduledTask `
        -TaskName $taskName `
        -TaskPath "\" `
        -Action $action `
        -Trigger $trigger `
        -Settings $settings `
        -Principal $principal `
        -Description "SmartRecruit AI academic monitoring and integrity pipeline. No automatic retraining or promotion." |
        Out-Null

    Write-Host "TASK REGISTRATION: PASS"
}
