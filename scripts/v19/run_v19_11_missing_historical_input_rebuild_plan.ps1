$ErrorActionPreference = "Stop"

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RepoRoot = (Resolve-Path (Join-Path $ScriptDir "..\..")).Path
$PythonScript = Join-Path $RepoRoot "scripts\v19\v19_11_missing_historical_input_rebuild_plan.py"

if (-not (Test-Path -LiteralPath $PythonScript)) {
    Write-Error "Python script not found: $PythonScript"
    exit 1
}

Write-Host "Running V19.11 missing historical input rebuild plan..."
& python $PythonScript
$ExitCode = $LASTEXITCODE
if ($ExitCode -ne 0) {
    Write-Error "V19.11 Python script failed with exit code $ExitCode"
    exit $ExitCode
}

$ReadFirstPath = Join-Path $RepoRoot "outputs\v19\ops\V19_11_READ_FIRST.txt"
Write-Host "V19.11 completed."
Write-Host "READ_FIRST: $ReadFirstPath"
exit 0
