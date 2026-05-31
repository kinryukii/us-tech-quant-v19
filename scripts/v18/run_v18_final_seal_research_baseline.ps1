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

$Script = Join-Path $Root "scripts\v18\v18_final_seal_research_baseline.py"
$ReadFirst = Join-Path $Root "outputs\v18\ops\V18_FINAL_SEAL_READ_FIRST.txt"

Write-Host "DELEGATING_TO: $Script"
Write-Host "PATCH_VERSION: V18_FINAL_SEAL"
Write-Host "PATCH_NAME: FINAL_RESEARCH_BASELINE_SEAL"
Write-Host "REPORTING_ONLY: TRUE"
Write-Host "NO_STRATEGY_LOGIC_CHANGE: TRUE"
Write-Host "NO_RANKING_LOGIC_CHANGE: TRUE"
Write-Host "NO_TRADING_ENABLEMENT: TRUE"
Write-Host "NO_BROKER_API: TRUE"
Write-Host "NO_ORDER_EXECUTION: TRUE"

if (-not (Test-Path $Script)) { throw "Missing script: $Script" }

& $Python $Script --root $Root
$ExitCode = $LASTEXITCODE

Write-Host "SCRIPT_EXIT_CODE: $ExitCode"
Write-Host "READ_FIRST_PATH: $ReadFirst"
if (Test-Path $ReadFirst) {
    Write-Host "--- V18_FINAL_SEAL READ_FIRST ---"
    Get-Content -Path $ReadFirst | ForEach-Object { Write-Host $_ }
}

if ($ExitCode -ne 0) { exit $ExitCode }
exit 0
