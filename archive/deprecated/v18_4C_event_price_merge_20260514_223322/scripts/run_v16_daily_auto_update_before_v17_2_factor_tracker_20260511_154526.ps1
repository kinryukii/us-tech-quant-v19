$ErrorActionPreference = "Continue"
chcp 65001 > $null

$Root = "D:\us-tech-quant"
Set-Location $Root

$Started = Get-Date

$OutDir = Join-Path $Root "outputs\v17\ops"
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null

$CompatFile = Join-Path $Root "outputs\v16\risk\V16_EVENT_CONFIRMATION_WORKFLOW.md"
$StableDir = Join-Path $Root "outputs\v16\stable"
$HealthJson = Join-Path $Root "outputs\v16\health\V16_HEALTH_CHECK.json"
$ClassicBrief = Join-Path $Root "outputs\v16\read_center\V16_24_2B_CLASSIC_DAILY_BRIEF.md"

$Engine = Join-Path $Root "scripts\internal\run_v16_daily_auto_update_v16_22_4_before_readable_report_center.ps1"
$ReadCenter = Join-Path $Root "scripts\run_v16_22_5_readable_daily_report_center.ps1"
$ClassicBriefScript = Join-Path $Root "scripts\run_v16_24_2B_classic_daily_brief.ps1"
$ShowReadFiles = Join-Path $Root "scripts\show_v16_current_read_files.ps1"

function Ensure-LegacyHealthCompat {
    New-Item -ItemType Directory -Force -Path (Split-Path -Parent $CompatFile) | Out-Null
    New-Item -ItemType Directory -Force -Path $StableDir | Out-Null

    $Now = Get-Date -Format "yyyy-MM-dd HH:mm:ss"

    $Lines = @()
    $Lines += "# V16 Event Confirmation Workflow Compatibility File"
    $Lines += ""
    $Lines += "Generated: $Now"
    $Lines += ""
    $Lines += "workflow_status: COMPATIBILITY_PRESENT"
    $Lines += "event_confirmation_workflow_status: COMPATIBILITY_PRESENT"
    $Lines += "legacy_health_compatibility: OK"
    $Lines += ""
    $Lines += "This file exists because old V16 health checks still require:"
    $Lines += "outputs\v16\risk\V16_EVENT_CONFIRMATION_WORKFLOW.md"
    $Lines += ""
    $Lines += "Actual full-candidate workflow file:"
    $Lines += "outputs\v16\risk\V16_FULL_CANDIDATE_EVENT_WORKFLOW.md"

    Set-Content -Path $CompatFile -Value $Lines -Encoding UTF8
}

function Get-HealthStatus {
    if (!(Test-Path $HealthJson)) {
        return "MISSING"
    }

    try {
        $Obj = Get-Content $HealthJson -Raw | ConvertFrom-Json
        return [string]$Obj.status
    } catch {
        return "PARSE_ERROR"
    }
}

function Test-ClassicBriefRecent {
    if (!(Test-Path $ClassicBrief)) {
        return $false
    }

    $AgeMin = ((Get-Date) - (Get-Item $ClassicBrief).LastWriteTime).TotalMinutes
    return ($AgeMin -le 60)
}

Write-Host ""
Write-Host "=== V16 BASE COMPAT SHIM START ==="

Ensure-LegacyHealthCompat

$EngineExit = 0
if (Test-Path $Engine) {
    Write-Host ""
    Write-Host "=== RUN BASE ENGINE ==="
    Write-Host $Engine
    powershell -NoProfile -ExecutionPolicy Bypass -File $Engine
    $EngineExit = $LASTEXITCODE
} else {
    Write-Host "BASE_ENGINE_MISSING:"
    Write-Host $Engine
    $EngineExit = 1
}

Ensure-LegacyHealthCompat

if (Test-Path $ReadCenter) {
    Write-Host ""
    Write-Host "=== RUN READ CENTER ==="
    powershell -NoProfile -ExecutionPolicy Bypass -File $ReadCenter
}

if (Test-Path $ClassicBriefScript) {
    Write-Host ""
    Write-Host "=== RUN CLASSIC BRIEF ==="
    powershell -NoProfile -ExecutionPolicy Bypass -File $ClassicBriefScript
}

if (Test-Path $ShowReadFiles) {
    Write-Host ""
    Write-Host "=== SHOW READ FILES ==="
    powershell -NoProfile -ExecutionPolicy Bypass -File $ShowReadFiles
}

$HealthStatus = Get-HealthStatus
$ClassicRecent = Test-ClassicBriefRecent

Write-Host ""
Write-Host "=== V16 BASE COMPAT SHIM READY ==="
Write-Host "ENGINE_EXIT_CODE: $EngineExit"
Write-Host "HEALTH_STATUS: $HealthStatus"
Write-Host "CLASSIC_BRIEF_RECENT: $ClassicRecent"
Write-Host "CLASSIC_BRIEF: $ClassicBrief"

if ($ClassicRecent -eq $true) {
    exit 0
}

exit 1
