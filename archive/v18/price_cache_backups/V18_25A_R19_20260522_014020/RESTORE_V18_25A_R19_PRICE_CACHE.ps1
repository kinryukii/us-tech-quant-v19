$ErrorActionPreference = "Stop"
$BackupDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$Root = Resolve-Path (Join-Path $BackupDir "..\..\..\..")
$Manifest = Join-Path $BackupDir "BACKUP_MANIFEST.csv"
if (-not (Test-Path -LiteralPath $Manifest)) {
    throw "Backup manifest missing: $Manifest"
}
Import-Csv -LiteralPath $Manifest | ForEach-Object {
    $official = Join-Path $Root $_.official_path
    if ($_.status -eq "BACKED_UP_EXISTING") {
        $backup = Join-Path $BackupDir $_.backup_path
        if (-not (Test-Path -LiteralPath $backup)) {
            throw "Backup file missing: $backup"
        }
        New-Item -ItemType Directory -Force -Path (Split-Path -Parent $official) | Out-Null
        Copy-Item -LiteralPath $backup -Destination $official -Force
        Write-Host "RESTORED: $official"
    } elseif ($_.status -eq "MISSING_BEFORE_INTEGRATION") {
        if (Test-Path -LiteralPath $official) {
            Remove-Item -LiteralPath $official -Force
            Write-Host "REMOVED_NEW_FILE: $official"
        }
    }
}
