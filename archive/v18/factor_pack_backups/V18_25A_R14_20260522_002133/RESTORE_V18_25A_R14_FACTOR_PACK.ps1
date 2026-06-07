$ErrorActionPreference = "Stop"
Write-Host "===== RESTORE V18.25A-R14 FACTOR PACK START ====="
if (-not (Test-Path -LiteralPath "D:\us-tech-quant\archive\v18\factor_pack_backups\V18_25A_R14_20260522_002133\V18_CURRENT_RAW105_FACTOR_PACK_RANKING.before_V18_25A_R14.csv")) {
    throw "Backup file missing: D:\us-tech-quant\archive\v18\factor_pack_backups\V18_25A_R14_20260522_002133\V18_CURRENT_RAW105_FACTOR_PACK_RANKING.before_V18_25A_R14.csv"
}
New-Item -ItemType Directory -Force -Path (Split-Path -Parent "D:\us-tech-quant\outputs\v18\factor_pack\V18_CURRENT_RAW105_FACTOR_PACK_RANKING.csv") | Out-Null
Copy-Item -LiteralPath "D:\us-tech-quant\archive\v18\factor_pack_backups\V18_25A_R14_20260522_002133\V18_CURRENT_RAW105_FACTOR_PACK_RANKING.before_V18_25A_R14.csv" -Destination "D:\us-tech-quant\outputs\v18\factor_pack\V18_CURRENT_RAW105_FACTOR_PACK_RANKING.csv" -Force
Write-Host "RESTORED: D:\us-tech-quant\outputs\v18\factor_pack\V18_CURRENT_RAW105_FACTOR_PACK_RANKING.csv"
Write-Host "===== RESTORE V18.25A-R14 FACTOR PACK END ====="
