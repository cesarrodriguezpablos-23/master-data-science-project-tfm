[CmdletBinding()]
param()

$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $PSScriptRoot

$pythonPath = Join-Path `
    $projectRoot `
    ".venv\Scripts\python.exe"

$logDirectory = Join-Path `
    $projectRoot `
    "logs\scheduler"

$exitCode = 1

$locationPushed = $false

try {

    New-Item `
        -ItemType Directory `
        -Path $logDirectory `
        -Force | Out-Null

    $timestamp = [DateTime]::UtcNow.ToString(
        "yyyyMMdd_HHmmss_fff"
    )

    $executionId = [Guid]::NewGuid().ToString("N")

    $logPath = Join-Path `
        $logDirectory `
        "pipeline_${timestamp}_${executionId}.log"

    "START UTC: $([DateTime]::UtcNow.ToString('o'))" |
        Set-Content $logPath -Encoding UTF8

    if (-not (Test-Path $pythonPath -PathType Leaf)) {

        throw "Python environment unavailable."
    }

    Push-Location $projectRoot

    $locationPushed = $true

    $env:PYTHONUNBUFFERED = "1"

    $env:PYTHONIOENCODING = "utf-8"

    $env:SMARTRECRUIT_MONITORING_LOG = Join-Path `
        $projectRoot `
        "logs\operations.jsonl"

    $stdoutPath = "$logPath.stdout"

    $stderrPath = "$logPath.stderr"

    $process = Start-Process `
        -FilePath $pythonPath `
        -ArgumentList @(
            "-m",
            "src.orchestration.pipeline"
        ) `
        -WorkingDirectory $projectRoot `
        -RedirectStandardOutput $stdoutPath `
        -RedirectStandardError $stderrPath `
        -NoNewWindow `
        -Wait `
        -PassThru

    $exitCode = $process.ExitCode

    foreach ($outputPath in @($stdoutPath, $stderrPath)) {

        if (Test-Path $outputPath) {

            Get-Content $outputPath -Encoding UTF8 |
                Add-Content $logPath -Encoding UTF8

            Remove-Item $outputPath
        }
    }

    "EXIT CODE: $exitCode" |
        Add-Content $logPath -Encoding UTF8

    "END UTC: $([DateTime]::UtcNow.ToString('o'))" |
        Add-Content $logPath -Encoding UTF8

    Write-Host "PIPELINE EXIT CODE: $exitCode"

    Write-Host "EXECUTION LOG: $logPath"

}
catch {

    $exitCode = 1

    Write-Error `
        "Scheduled pipeline infrastructure failure." `
        -ErrorAction Continue

    if ($logPath -and (Test-Path $logPath)) {

        "INFRASTRUCTURE FAILURE" |
            Add-Content $logPath -Encoding UTF8
    }

}
finally {

    if ($locationPushed) {

        Pop-Location
    }
}

exit $exitCode
