[CmdletBinding()]
param(
    [string]$Root = "D:\us-tech-quant"
)
$ErrorActionPreference = "Stop"
$manifestPath = Join-Path $PSScriptRoot "MANIFEST.csv"
$manifest = Import-Csv $manifestPath
foreach ($row in $manifest) {
    $target = $row.target_file
    if ($row.backup_status -eq "BACKED_UP_EXISTING_FILE") {
        Copy-Item -Path $row.backup_file -Destination $target -Force
        Write-Host "Restored $target"
    } elseif ($row.backup_status -eq "NEW_TARGET_FILE") {
        if (Test-Path $target) {
            Remove-Item -Path $target -Force
            Write-Host "Removed new target $target"
        }
    }
}
