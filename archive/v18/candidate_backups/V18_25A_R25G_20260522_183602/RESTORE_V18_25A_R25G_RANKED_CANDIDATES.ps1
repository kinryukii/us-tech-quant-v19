[CmdletBinding()]
param(
    [string]$Root = "D:\us-tech-quant"
)

$ErrorActionPreference = "Stop"
$backupDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Copy-Item -LiteralPath (Join-Path $backupDir "V18_CURRENT_RANKED_CANDIDATES.csv") -Destination (Join-Path $Root "outputs\v18\candidates\V18_CURRENT_RANKED_CANDIDATES.csv") -Force
Write-Host "Restored V18.25A-R25G ranked candidates backup."
