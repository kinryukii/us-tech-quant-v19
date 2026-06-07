[CmdletBinding()]
param(
    [string]$Root = "D:\us-tech-quant"
)

$ErrorActionPreference = "Stop"
$backupDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Copy-Item -LiteralPath (Join-Path $backupDir "V18_CURRENT_RAW105_FACTOR_PACK_RANKING.csv") -Destination (Join-Path $Root "outputs\v18\factor_pack\V18_CURRENT_RAW105_FACTOR_PACK_RANKING.csv") -Force
Copy-Item -LiteralPath (Join-Path $backupDir "V18_6A_CURRENT_TECHNICAL_TIMING.csv") -Destination (Join-Path $Root "outputs\v18\technical_timing\V18_6A_CURRENT_TECHNICAL_TIMING.csv") -Force
Write-Host "Restored V18.25A-R25D factor pack and technical timing backups."
