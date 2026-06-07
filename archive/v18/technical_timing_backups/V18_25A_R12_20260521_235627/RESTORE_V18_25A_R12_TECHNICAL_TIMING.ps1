$ErrorActionPreference = "Stop"
Write-Host "===== RESTORE V18.25A-R12 TECHNICAL TIMING START ====="
if (-not (Test-Path -LiteralPath "D:\us-tech-quant\archive\v18\technical_timing_backups\V18_25A_R12_20260521_235627\V18_6A_CURRENT_TECHNICAL_TIMING.before_V18_25A_R12.csv")) {
    throw "Backup file missing: D:\us-tech-quant\archive\v18\technical_timing_backups\V18_25A_R12_20260521_235627\V18_6A_CURRENT_TECHNICAL_TIMING.before_V18_25A_R12.csv"
}
New-Item -ItemType Directory -Force -Path (Split-Path -Parent "D:\us-tech-quant\outputs\v18\technical_timing\V18_6A_CURRENT_TECHNICAL_TIMING.csv") | Out-Null
Copy-Item -LiteralPath "D:\us-tech-quant\archive\v18\technical_timing_backups\V18_25A_R12_20260521_235627\V18_6A_CURRENT_TECHNICAL_TIMING.before_V18_25A_R12.csv" -Destination "D:\us-tech-quant\outputs\v18\technical_timing\V18_6A_CURRENT_TECHNICAL_TIMING.csv" -Force
Write-Host "RESTORED: D:\us-tech-quant\outputs\v18\technical_timing\V18_6A_CURRENT_TECHNICAL_TIMING.csv"
Write-Host "===== RESTORE V18.25A-R12 TECHNICAL TIMING END ====="
