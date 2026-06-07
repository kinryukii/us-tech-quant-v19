param([string]$Root = "D:\us-tech-quant")
$ErrorActionPreference = "Stop"
Write-Host "=== RESTORE V18.23C-R7 ROLLING LEDGER START ==="
$src = "D:\us-tech-quant\archive\v18\rolling_coverage_backups\V18_23C_R7_20260521_221928\V18_23B_ROLLING_SCAN_LEDGER.csv"
$dest = "D:\us-tech-quant\state\v18\rolling_coverage\V18_23B_ROLLING_SCAN_LEDGER.csv"
if (-not (Test-Path -LiteralPath $src)) { throw "Missing backup ledger: $src" }
$parent = Split-Path -Parent $dest
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Copy-Item -LiteralPath $src -Destination $dest -Force
Write-Host "=== RESTORE V18.23C-R7 ROLLING LEDGER END ==="
exit 0
