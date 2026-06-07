[CmdletBinding()]
param(
    [string]$Root = "D:\us-tech-quant"
)
$ErrorActionPreference = "Stop"
$source = Join-Path $PSScriptRoot "V18_23B_ROLLING_SCAN_LEDGER.csv"
$target = Join-Path $Root "state\v18\rolling_coverage\V18_23B_ROLLING_SCAN_LEDGER.csv"
Copy-Item -Path $source -Destination $target -Force
Write-Host "Restored R23E rolling ledger backup to $target"
