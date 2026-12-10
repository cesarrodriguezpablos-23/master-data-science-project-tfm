[CmdletBinding(SupportsShouldProcess)]
param()

$ErrorActionPreference = "Stop"

$taskName = "SmartRecruit-AI-MLOps"

$task = Get-ScheduledTask `
    -TaskName $taskName `
    -TaskPath "\" `
    -ErrorAction SilentlyContinue

if (-not $task) {

    Write-Host "TASK NOT REGISTERED"

    return
}

if ($task.State -eq "Running") {

    throw "Cannot remove an active pipeline task."
}

if ($PSCmdlet.ShouldProcess(
    $taskName,
    "Unregister academic MLOps task"
)) {

    Unregister-ScheduledTask `
        -TaskName $taskName `
        -TaskPath "\" `
        -Confirm:$false

    Write-Host "TASK REMOVAL: PASS"
}
