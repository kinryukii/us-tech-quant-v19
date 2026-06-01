$ErrorActionPreference = "Stop"

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RepoRoot = (Resolve-Path (Join-Path $ScriptDir "..\..")).Path
$PythonScript = Join-Path $RepoRoot "scripts\v19\v19_19_v20_cleanup_and_contract_freeze_plan.py"

if (-not (Test-Path -LiteralPath $PythonScript)) {
    Write-Error "Python script not found: $PythonScript"
    exit 1
}

Write-Host "Running V19.19 V20 cleanup and contract freeze plan..."
& python $PythonScript
$ExitCode = $LASTEXITCODE
if ($ExitCode -ne 0) {
    Write-Error "V19.19 Python script failed with exit code $ExitCode"
    exit $ExitCode
}

$ReadFirstPath = Join-Path $RepoRoot "outputs\v19\ops\V19_19_READ_FIRST.txt"
Write-Host "V19.19 completed."
Write-Host "READ_FIRST: $ReadFirstPath"
exit 0
