param(
    [string]$Root = "D:\us-tech-quant"
)

$ErrorActionPreference = "Stop"

if ([string]::IsNullOrWhiteSpace($Root)) {
    $Root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
}
if (-not (Test-Path $Root)) {
    $Root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
}

$Python = Join-Path $Root ".venv\Scripts\python.exe"
if (-not (Test-Path $Python)) { $Python = "python" }

$Script = Join-Path $Root "scripts\v19\v19_3_historical_replay_engine_design.py"
$ReadFirst = Join-Path $Root "outputs\v19\ops\V19_3_READ_FIRST.txt"

Write-Host "DELEGATING_TO: $Script"
Write-Host "PATCH_VERSION: V19.3"
Write-Host "PATCH_NAME: HISTORICAL_REPLAY_ENGINE_DESIGN"
Write-Host "REPORTING_ONLY: TRUE"
Write-Host "DESIGN_ONLY: TRUE"
Write-Host "NO_REPLAY_RESULTS: TRUE"
Write-Host "NO_DYNAMIC_WEIGHTS: TRUE"
Write-Host "NO_SIMULATED_BUY_SELL: TRUE"

if (-not (Test-Path $Script)) { throw "Missing script: $Script" }

& $Python $Script --root $Root
$ExitCode = $LASTEXITCODE

Write-Host "SCRIPT_EXIT_CODE: $ExitCode"
Write-Host "READ_FIRST_PATH: $ReadFirst"
if (Test-Path $ReadFirst) {
    Write-Host "--- V19_3 READ_FIRST ---"
    Get-Content -Path $ReadFirst | ForEach-Object { Write-Host $_ }
}

if ($ExitCode -ne 0) { exit $ExitCode }
exit 0

