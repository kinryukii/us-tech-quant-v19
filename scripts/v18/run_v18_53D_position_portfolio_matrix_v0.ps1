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

$Script = Join-Path $Root "scripts\v18\v18_53D_position_portfolio_matrix_v0.py"
$ReadFirst = Join-Path $Root "outputs\v18\ops\V18_53D_READ_FIRST.txt"

Write-Host "DELEGATING_TO: $Script"
Write-Host "PATCH_VERSION: V18.53D"
Write-Host "PATCH_NAME: POSITION_PORTFOLIO_MATRIX_V0"
Write-Host "REPORTING_ONLY: TRUE"
Write-Host "RESEARCH_ONLY: TRUE"
Write-Host "POSITION_MATRIX_CREATED: TRUE"
Write-Host "OFFICIAL_POSITION_SIZE_CREATED: FALSE"
Write-Host "OFFICIAL_PORTFOLIO_WEIGHT_CREATED: FALSE"
Write-Host "PORTFOLIO_BACKTEST_CREATED: FALSE"
Write-Host "EQUITY_CURVE_CREATED: FALSE"
Write-Host "PERFORMANCE_CLAIMS_CREATED: FALSE"
Write-Host "OFFICIAL_BUY_SELL_RECOMMENDATION_CREATED: FALSE"
Write-Host "OFFICIAL_SELL_RECOMMENDATION_CREATED: FALSE"
Write-Host "OFFICIAL_TRIM_RECOMMENDATION_CREATED: FALSE"
Write-Host "OFFICIAL_RANKING_CHANGED: FALSE"
Write-Host "FACTOR_WEIGHTS_CHANGED: FALSE"
Write-Host "TRADING_EXECUTION_ALLOWED: FALSE"
Write-Host "AUTO_TRADE: DISABLED"
Write-Host "AUTO_SELL: DISABLED"
Write-Host "BROKER_API_USED: FALSE"
Write-Host "ORDER_EXECUTION_USED: FALSE"

if (-not (Test-Path $Script)) { throw "Missing script: $Script" }

& $Python $Script --root $Root
$ExitCode = $LASTEXITCODE

Write-Host "SCRIPT_EXIT_CODE: $ExitCode"
Write-Host "READ_FIRST_PATH: $ReadFirst"
if (Test-Path $ReadFirst) {
    Write-Host "--- V18.53D READ_FIRST ---"
    Get-Content -Path $ReadFirst | ForEach-Object { Write-Host $_ }
}

if ($ExitCode -ne 0) { exit $ExitCode }
exit 0
