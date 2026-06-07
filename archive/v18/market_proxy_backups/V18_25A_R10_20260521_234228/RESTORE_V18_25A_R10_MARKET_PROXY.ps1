$ErrorActionPreference = "Stop"
Write-Host "===== RESTORE V18.25A-R10 MARKET PROXY START ====="
Write-Host "ROOT: D:\us-tech-quant"
Write-Host "OFFICIAL_MARKET_PROXY_PATH: D:\us-tech-quant\state\v18\market_proxy_cache\VIX.csv"
Write-Host "EXISTED_BEFORE_INTEGRATION: FALSE"
if (Test-Path -LiteralPath "D:\us-tech-quant\state\v18\market_proxy_cache\VIX.csv") {
    Remove-Item -LiteralPath "D:\us-tech-quant\state\v18\market_proxy_cache\VIX.csv" -Force
    Write-Host "REMOVED_NEW_FILE: D:\us-tech-quant\state\v18\market_proxy_cache\VIX.csv"
} else {
    Write-Host "NO_FILE_TO_REMOVE: D:\us-tech-quant\state\v18\market_proxy_cache\VIX.csv"
}
Write-Host "===== RESTORE V18.25A-R10 MARKET PROXY END ====="
