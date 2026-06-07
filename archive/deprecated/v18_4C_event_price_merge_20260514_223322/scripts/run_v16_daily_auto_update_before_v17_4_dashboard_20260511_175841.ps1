$ErrorActionPreference = "Stop"
chcp 65001 > $null

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$Root = Split-Path -Parent $ScriptDir
Set-Location $Root

$StartedAt = Get-Date
$OutDir = Join-Path $Root "outputs\v17\factor_effectiveness"
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null

$BasePathFile = Join-Path $Root "state\v17_2_base_official_daily_path.txt"
$V17Tracker = Join-Path $Root "scripts\run_v17_1_1_factor_effectiveness_tracker.ps1"

$SummaryPath = Join-Path $OutDir "V17_2D_OFFICIAL_DAILY_INTEGRATION_SUMMARY.md"
$StepsPath = Join-Path $OutDir "V17_2D_OFFICIAL_DAILY_INTEGRATION_STEPS.csv"
$ReadFirstPath = Join-Path $OutDir "V17_2D_READ_FIRST.txt"

$TrackerSummary = Join-Path $OutDir "V17_1_1_FACTOR_EFFECTIVENESS_TRACKER_SUMMARY.md"
$TrackerCsv = Join-Path $Root "state\v17_factor_effectiveness_tracking.csv"
$TrackerValidation = Join-Path $OutDir "V17_1_1_FACTOR_EFFECTIVENESS_VALIDATION.md"
$ClassicBrief = Join-Path $Root "outputs\v16\read_center\V16_24_2B_CLASSIC_DAILY_BRIEF.md"
$HealthJson = Join-Path $Root "outputs\v16\health\V16_HEALTH_CHECK.json"

$StepRows = New-Object System.Collections.Generic.List[object]

function Add-StepRow {
  param(
    [string]$step,
    [string]$status,
    [int]$exit_code,
    [string]$target,
    [string]$message
  )

  [void]$StepRows.Add([pscustomobject]@{
    generated_at = (Get-Date -Format "yyyy-MM-dd HH:mm:ss")
    step = $step
    status = $status
    exit_code = $exit_code
    target = $target
    message = $message
  })
}

function Get-V16HealthStatus {
  if (!(Test-Path $HealthJson)) {
    return [pscustomobject]@{
      ok = $false
      status = "MISSING_HEALTH_JSON"
      message = "V16 health json missing"
    }
  }

  try {
    $Obj = Get-Content $HealthJson -Raw | ConvertFrom-Json
    $Status = [string]$Obj.status
    return [pscustomobject]@{
      ok = ($Status -eq "OK")
      status = $Status
      message = "health json status=$Status"
    }
  } catch {
    return [pscustomobject]@{
      ok = $false
      status = "HEALTH_JSON_PARSE_ERROR"
      message = $_.Exception.Message
    }
  }
}
function Get-ClassicFreshCheck {
  if (!(Test-Path $ClassicBrief)) {
    return [pscustomobject]@{
      ok = $false
      exists = $false
      age_minutes = ""
      last_write_time = ""
      message = "classic brief missing"
    }
  }

  $File = Get-Item $ClassicBrief
  $AgeMinutes = [math]::Round(((Get-Date) - $File.LastWriteTime).TotalMinutes, 1)
  $Ok = ($AgeMinutes -le 120)

  $Msg = "classic brief exists and is recent"
  if (!$Ok) {
    $Msg = "classic brief exists but is too old"
  }

  return [pscustomobject]@{
    ok = $Ok
    exists = $true
    age_minutes = $AgeMinutes
    last_write_time = $File.LastWriteTime.ToString("yyyy-MM-dd HH:mm:ss")
    message = $Msg
  }
}

function Write-IntegrationSummary {
  param(
    [string]$FinalStatus,
    [string]$BaseStatus,
    [int]$BaseExitCode,
    [string]$V17Status,
    [string]$BaseScript,
    [string]$V17Message,
    [object]$ClassicFreshCheck
  )

  $EndedAt = Get-Date
  $DurationSec = [math]::Round(($EndedAt - $StartedAt).TotalSeconds, 1)

  $SummaryLines = @(
    "# V17.2D Official Daily Integration Summary",
    "",
    "生成时间：$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')",
    "",
    "## 1. 今日结论",
    "",
    "- FINAL_STATUS: $FinalStatus",
    "- BASE_OFFICIAL_DAILY: $BaseStatus",
    "- BASE_EXIT_CODE: $BaseExitCode",
    "- RAW_BASE_EXIT_CODE: $RawBaseExit",
    "- BASE_HEALTH_STATUS: $($V16Health.status)",
    "- V17_FACTOR_TRACKER: $V17Status",
    "- DURATION_SECONDS: $DurationSec",
    "",
    "## 2. V16 classic brief freshness check",
    "",
    "- CLASSIC_BRIEF_EXISTS: $($ClassicFreshCheck.exists)",
    "- CLASSIC_BRIEF_RECENT: $($ClassicFreshCheck.ok)",
    "- CLASSIC_BRIEF_AGE_MINUTES: $($ClassicFreshCheck.age_minutes)",
    "- CLASSIC_BRIEF_LAST_WRITE_TIME: $($ClassicFreshCheck.last_write_time)",
    "- CLASSIC_BRIEF_MESSAGE: $($ClassicFreshCheck.message)",
    "",
    "## 3. 当前 official daily 结构",
    "",
    "现在运行官方 daily 时，会依次执行：",
    "",
    "1. V16 base official daily: $BaseScript",
    "2. V17.1.1 factor effectiveness tracker: $V17Tracker",
    "",
    "## 4. 关键文件",
    "",
    "- V17.2D SUMMARY: $SummaryPath",
    "- V17.2D STEPS: $StepsPath",
    "- V17 TRACKING CSV: $TrackerCsv",
    "- V17.1.1 TRACKER SUMMARY: $TrackerSummary",
    "- V17.1.1 VALIDATION: $TrackerValidation",
    "- V16 CLASSIC BRIEF: $ClassicBrief",
    "- READ FIRST: $ReadFirstPath",
    "",
    "## 5. 正常每日命令",
    "",
    'powershell -NoProfile -ExecutionPolicy Bypass -File "D:\us-tech-quant\scripts\run_v16_daily_auto_update.ps1"',
    "",
    "## 6. V17 message",
    "",
    $V17Message,
    ""
  )

  Set-Content -Path $SummaryPath -Value $SummaryLines -Encoding UTF8

  $ReadFirstLines = @(
    "=== V17.2D OFFICIAL DAILY INTEGRATION READ FIRST ===",
    "",
    "START HERE:",
    $SummaryPath,
    "",
    "V16 CLASSIC DAILY BRIEF:",
    $ClassicBrief,
    "",
    "V17 FACTOR TRACKER SUMMARY:",
    $TrackerSummary,
    "",
    "V17 TRACKING CSV:",
    $TrackerCsv,
    "",
    "V17 VALIDATION:",
    $TrackerValidation,
    "",
    "NORMAL DAILY COMMAND:",
    'powershell -NoProfile -ExecutionPolicy Bypass -File "D:\us-tech-quant\scripts\run_v16_daily_auto_update.ps1"',
    ""
  )

  Set-Content -Path $ReadFirstPath -Value $ReadFirstLines -Encoding UTF8
}

Write-Host ""
Write-Host "=== V17.2D OFFICIAL DAILY WITH FACTOR TRACKER START ==="
Write-Host "ROOT: $Root"
Write-Host ""

if (!(Test-Path $BasePathFile)) {
  Add-StepRow -step "base_official_daily" -status "FAIL" -exit_code 1 -target $BasePathFile -message "base path file missing"
  $StepRows | Export-Csv -Path $StepsPath -NoTypeInformation -Encoding UTF8

  $DummyFresh = [pscustomobject]@{
    ok = $false
    exists = $false
    age_minutes = ""
    last_write_time = ""
    message = "base path file missing"
  }

  Write-IntegrationSummary -FinalStatus "FAIL_BASE_PATH_MISSING" -BaseStatus "FAIL" -BaseExitCode 1 -V17Status "SKIPPED" -BaseScript "" -V17Message "Base path file missing." -ClassicFreshCheck $DummyFresh
  throw "Base path file missing: $BasePathFile"
}

$BaseScript = (Get-Content $BasePathFile -Raw).Trim()

if (!(Test-Path $BaseScript)) {
  Add-StepRow -step "base_official_daily" -status "FAIL" -exit_code 1 -target $BaseScript -message "base script missing"
  $StepRows | Export-Csv -Path $StepsPath -NoTypeInformation -Encoding UTF8

  $DummyFresh = [pscustomobject]@{
    ok = $false
    exists = $false
    age_minutes = ""
    last_write_time = ""
    message = "base script missing"
  }

  Write-IntegrationSummary -FinalStatus "FAIL_BASE_MISSING" -BaseStatus "FAIL" -BaseExitCode 1 -V17Status "SKIPPED" -BaseScript $BaseScript -V17Message "Base official daily script missing." -ClassicFreshCheck $DummyFresh
  throw "Base official daily script missing: $BaseScript"
}

Write-Host "=== STEP 1/2: RUN BASE V16 OFFICIAL DAILY ==="
powershell -NoProfile -ExecutionPolicy Bypass -File $BaseScript
$BaseExit = $LASTEXITCODE
$RawBaseExit = $BaseExit

$ClassicFresh = Get-ClassicFreshCheck
$V16Health = Get-V16HealthStatus

$BaseStatus = "FAIL"
$BaseMessage = ""

if ($BaseExit -eq 0) {
  $BaseStatus = "OK"
  $BaseMessage = "base official daily completed with exit 0"
} elseif (($ClassicFresh.ok -eq $true) -and ($V16Health.ok -eq $true)) {
  $BaseStatus = "OK_HEALTH_COMPAT"
  $BaseMessage = "raw base exit=$RawBaseExit, but V16 health is OK and classic brief is recent; normalized base exit to 0"
  $BaseExit = 0
} elseif ($ClassicFresh.ok -eq $true) {
  $BaseStatus = "SOFT_OK_EXIT_$RawBaseExit"
  $BaseMessage = "base returned nonzero and classic brief is recent, but V16 health is not OK: $($V16Health.message)"
} else {
  $BaseStatus = "FAIL_EXIT_$BaseExit"
  $BaseMessage = "base returned nonzero and V16 classic brief freshness check failed: $($ClassicFresh.message)"
}

Add-StepRow -step "base_official_daily" -status $BaseStatus -exit_code $BaseExit -target $BaseScript -message $BaseMessage

if ($BaseStatus -like "FAIL*") {
  $StepRows | Export-Csv -Path $StepsPath -NoTypeInformation -Encoding UTF8
  Write-IntegrationSummary -FinalStatus "FAIL_BASE_OFFICIAL_DAILY" -BaseStatus $BaseStatus -BaseExitCode $BaseExit -V17Status "SKIPPED" -BaseScript $BaseScript -V17Message "Base official daily failed." -ClassicFreshCheck $ClassicFresh
  throw "Base official daily failed with exit code $BaseExit and classic brief freshness check failed: $($ClassicFresh.message)"
}

Write-Host ""
Write-Host "BASE_OFFICIAL_DAILY: $BaseStatus"
Write-Host "CLASSIC_BRIEF_EXISTS: $($ClassicFresh.exists)"
Write-Host "CLASSIC_BRIEF_RECENT: $($ClassicFresh.ok)"
Write-Host "CLASSIC_BRIEF_AGE_MINUTES: $($ClassicFresh.age_minutes)"
Write-Host ""

Write-Host "=== STEP 2/2: RUN V17.1.1 FACTOR EFFECTIVENESS TRACKER ==="

$V17Exit = 1
$V17Status = "WARN"
$V17Message = ""

if (Test-Path $V17Tracker) {
  powershell -NoProfile -ExecutionPolicy Bypass -File $V17Tracker
  $V17Exit = $LASTEXITCODE

  if ($V17Exit -eq 0) {
    $V17Status = "OK"
    $V17Message = "V17.1.1 tracker completed."
  } else {
    $V17Status = "WARN"
    $V17Message = "V17.1.1 tracker failed after base official daily completed."
  }
} else {
  $V17Status = "WARN"
  $V17Message = "V17.1.1 tracker script missing."
}

Add-StepRow -step "v17_factor_effectiveness_tracker" -status $V17Status -exit_code $V17Exit -target $V17Tracker -message $V17Message

$StepRows | Export-Csv -Path $StepsPath -NoTypeInformation -Encoding UTF8

$FinalStatus = "OK"
if ($V17Status -ne "OK") {
  $FinalStatus = "WARN_V17_TRACKER"
}

Write-IntegrationSummary -FinalStatus $FinalStatus -BaseStatus $BaseStatus -BaseExitCode $BaseExit -V17Status $V17Status -BaseScript $BaseScript -V17Message $V17Message -ClassicFreshCheck $ClassicFresh

Write-Host ""
Write-Host "=== V17.2D OFFICIAL DAILY WITH FACTOR TRACKER READY ==="
Write-Host "FINAL_STATUS: $FinalStatus"
Write-Host "BASE_OFFICIAL_DAILY: $BaseStatus"
Write-Host "BASE_EXIT_CODE: $BaseExit"
Write-Host "RAW_BASE_EXIT_CODE: $RawBaseExit"
Write-Host "BASE_HEALTH_STATUS: $($V16Health.status)"
Write-Host "CLASSIC_BRIEF_RECENT: $($ClassicFresh.ok)"
Write-Host "V17_FACTOR_TRACKER: $V17Status"
Write-Host ""
Write-Host "START HERE:"
Write-Host $SummaryPath
Write-Host ""
Write-Host "V17 TRACKING CSV:"
Write-Host $TrackerCsv
Write-Host ""
Write-Host "READ FIRST:"
Write-Host $ReadFirstPath
Write-Host ""
Write-Host "=== V17.2D OFFICIAL DAILY WITH FACTOR TRACKER DONE ==="

exit 0

