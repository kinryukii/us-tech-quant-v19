$ErrorActionPreference = "Stop"

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RepoRoot = (Resolve-Path (Join-Path $ScriptDir "..\..")).Path
$PythonScript = Join-Path $RepoRoot "scripts\v19\v19_20_r10_signal_outcome_benchmark_scaffold_dry_run_or_blocker_review.py"

if (-not (Test-Path -LiteralPath $PythonScript)) {
    Write-Error "Python script not found: $PythonScript"
    exit 1
}

Write-Host "Running V19.20-R10 signal/outcome/benchmark scaffold dry-run or blocker review..."
& python $PythonScript --root $RepoRoot
$ExitCode = $LASTEXITCODE
if ($ExitCode -ne 0) {
    Write-Error "V19.20-R10 Python script failed with exit code $ExitCode"
    exit $ExitCode
}

$ReadFirstPath = Join-Path $RepoRoot "outputs\v19\ops\V19_20_R10_READ_FIRST.txt"
Write-Host "V19.20-R10 completed."
Write-Host "READ_FIRST: $ReadFirstPath"
exit 0
