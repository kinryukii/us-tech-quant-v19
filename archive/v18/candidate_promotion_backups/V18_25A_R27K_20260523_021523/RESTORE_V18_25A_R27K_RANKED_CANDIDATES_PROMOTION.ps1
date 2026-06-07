[CmdletBinding()]
param(
    [string]$Root = "D:\us-tech-quant"
)

$ErrorActionPreference = "Stop"
$manifestPath = Join-Path $PSScriptRoot "MANIFEST.csv"
$manifest = Import-Csv $manifestPath
foreach ($row in $manifest) {
    if ($row.backup_item -eq "CURRENT_RANKED_CANDIDATES" -and $row.backup_status -eq "BACKED_UP") {
        Copy-Item -Path $row.backup_path -Destination $row.source_path -Force
        Write-Host "Restored current ranked candidates: $($row.source_path)"
    }
}
