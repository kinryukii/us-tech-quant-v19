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

$Script = Join-Path $Root "scripts\v19\v19_0_active_source_and_universal_factor_registry.py"
$ReadFirst = Join-Path $Root "outputs\v19\ops\V19_0_READ_FIRST.txt"

Write-Host "DELEGATING_TO: $Script"
Write-Host "PATCH_VERSION: V19.0"
Write-Host "PATCH_NAME: ACTIVE_SOURCE_AND_UNIVERSAL_FACTOR_REGISTRY"
Write-Host "REPORTING_ONLY: TRUE"
Write-Host "INVENTORY_ONLY: TRUE"
Write-Host "NO_RANKING_CHANGE: TRUE"
Write-Host "NO_TRADING_ENABLEMENT: TRUE"

if (-not (Test-Path $Script)) { throw "Missing script: $Script" }

& $Python $Script --root $Root
$ExitCode = $LASTEXITCODE

Write-Host "SCRIPT_EXIT_CODE: $ExitCode"
Write-Host "READ_FIRST_PATH: $ReadFirst"
if (Test-Path $ReadFirst) {
    Write-Host "--- V19_0 READ_FIRST ---"
    Get-Content -Path $ReadFirst | ForEach-Object { Write-Host $_ }
}

if ($ExitCode -ne 0) { exit $ExitCode }
exit 0

