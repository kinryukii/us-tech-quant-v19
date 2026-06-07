[CmdletBinding()]
param(
    [string]$Root = "D:\us-tech-quant"
)

$ErrorActionPreference = "Stop"
$manifestPath = Join-Path $PSScriptRoot "MANIFEST.csv"
$manifest = Import-Csv $manifestPath
foreach ($row in $manifest) {
    if ($row.backup_status -eq "BACKED_UP") {
        Copy-Item -Path $row.backup_path -Destination $row.source_path -Force
        Write-Host "Restored $($row.backup_item): $($row.source_path)"
    }
}
