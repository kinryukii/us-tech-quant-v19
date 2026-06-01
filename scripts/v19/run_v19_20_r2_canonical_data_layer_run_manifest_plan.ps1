$ErrorActionPreference = "Stop"

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RepoRoot = (Resolve-Path (Join-Path $ScriptDir "..\..")).Path
$PythonScript = Join-Path $RepoRoot "scripts\v19\v19_20_r2_canonical_data_layer_run_manifest_plan.py"

if (-not (Test-Path -LiteralPath $PythonScript)) {
    Write-Error "Python script not found: $PythonScript"
    exit 1
}

Write-Host "Running V19.20-R2 canonical data layer and run manifest plan..."
& python $PythonScript --root $RepoRoot
$ExitCode = $LASTEXITCODE
if ($ExitCode -ne 0) {
    Write-Error "V19.20-R2 Python script failed with exit code $ExitCode"
    exit $ExitCode
}

$ReadFirstPath = Join-Path $RepoRoot "outputs\v19\ops\V19_20_R2_READ_FIRST.txt"
Write-Host "V19.20-R2 completed."
Write-Host "READ_FIRST: $ReadFirstPath"
exit 0
