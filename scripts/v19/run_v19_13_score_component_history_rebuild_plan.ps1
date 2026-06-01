$ErrorActionPreference = "Stop"

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RepoRoot = (Resolve-Path (Join-Path $ScriptDir "..\..")).Path
$PythonScript = Join-Path $RepoRoot "scripts\v19\v19_13_score_component_history_rebuild_plan.py"

if (-not (Test-Path -LiteralPath $PythonScript)) {
    Write-Error "Python script not found: $PythonScript"
    exit 1
}

Write-Host "Running V19.13 score component history rebuild plan..."
& python $PythonScript
$ExitCode = $LASTEXITCODE
if ($ExitCode -ne 0) {
    Write-Error "V19.13 Python script failed with exit code $ExitCode"
    exit $ExitCode
}

$ReadFirstPath = Join-Path $RepoRoot "outputs\v19\ops\V19_13_READ_FIRST.txt"
Write-Host "V19.13 completed."
Write-Host "READ_FIRST: $ReadFirstPath"
exit 0
