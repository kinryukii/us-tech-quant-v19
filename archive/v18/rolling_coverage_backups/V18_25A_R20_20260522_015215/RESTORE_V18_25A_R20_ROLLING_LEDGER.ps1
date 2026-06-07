$ErrorActionPreference = "Stop"
$BackupDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$Root = Resolve-Path (Join-Path $BackupDir "..\..\..\..")
$BackupFile = Join-Path $BackupDir "V18_23B_ROLLING_SCAN_LEDGER.csv"
$LedgerPath = Join-Path $Root "state/v18/rolling_coverage/V18_23B_ROLLING_SCAN_LEDGER.csv"
if (-not (Test-Path -LiteralPath $BackupFile)) {
    throw "Backup ledger missing: $BackupFile"
}
New-Item -ItemType Directory -Force -Path (Split-Path -Parent $LedgerPath) | Out-Null
Copy-Item -LiteralPath $BackupFile -Destination $LedgerPath -Force
Write-Host "RESTORED: $LedgerPath"
