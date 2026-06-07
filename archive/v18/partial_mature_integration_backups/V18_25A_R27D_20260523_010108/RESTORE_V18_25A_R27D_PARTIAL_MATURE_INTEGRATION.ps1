[CmdletBinding()]
param(
    [string]$Root = "D:\us-tech-quant"
)

$ErrorActionPreference = "Stop"
$manifestPath = Join-Path $PSScriptRoot "MANIFEST.csv"
$manifest = Import-Csv $manifestPath
foreach ($row in $manifest) {
    if ($row.backup_item -eq "ROLLING_LEDGER") {
        Copy-Item -Path $row.backup_path -Destination $row.source_path -Force
        Write-Host "Restored rolling ledger: $($row.source_path)"
    } elseif ($row.backup_item -eq "PRICE_CACHE") {
        if ($row.backup_status -eq "BACKED_UP_EXISTING_FILE") {
            Copy-Item -Path $row.backup_path -Destination $row.source_path -Force
            Write-Host "Restored price cache: $($row.source_path)"
        } elseif ($row.backup_status -eq "MISSING_BEFORE_APPLY") {
            if (Test-Path $row.source_path) {
                Remove-Item -Path $row.source_path -Force
                Write-Host "Removed R27D-created price cache: $($row.source_path)"
            }
        }
    }
}
