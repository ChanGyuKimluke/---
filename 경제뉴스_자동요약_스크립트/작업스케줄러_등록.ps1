# 경제뉴스 자동 수집 — Windows 작업 스케줄러 등록
# 관리자 권한으로 실행하거나, 일반 사용자 세션으로 실행 가능

$ScriptDir  = Split-Path -Parent $MyInvocation.MyCommand.Path
$PythonExe  = (Get-Command python -ErrorAction SilentlyContinue).Source
$ScriptPath = Join-Path $ScriptDir "경제뉴스_수집.py"
$TaskName   = "경제뉴스_자동요약"

if (-not $PythonExe) {
    Write-Host "[오류] Python을 찾을 수 없습니다. Python 설치 후 다시 실행하세요." -ForegroundColor Red
    exit 1
}

Write-Host "Python 경로: $PythonExe"
Write-Host "스크립트:    $ScriptPath"

# 기존 작업 제거 (재등록 시)
if (Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue) {
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
    Write-Host "기존 작업 제거 완료"
}

# 트리거: 매일 오전 8시
$Trigger = New-ScheduledTaskTrigger -Daily -At "08:00"

# 실행 액션: python 경제뉴스_수집.py
$Action = New-ScheduledTaskAction `
    -Execute $PythonExe `
    -Argument "`"$ScriptPath`"" `
    -WorkingDirectory $ScriptDir

# 설정: 로그온 여부 무관, 최대 1시간 실행
$Settings = New-ScheduledTaskSettingsSet `
    -ExecutionTimeLimit (New-TimeSpan -Hours 1) `
    -StartWhenAvailable `
    -RunOnlyIfNetworkAvailable

Register-ScheduledTask `
    -TaskName $TaskName `
    -Trigger   $Trigger `
    -Action    $Action `
    -Settings  $Settings `
    -RunLevel  Limited `
    -Force | Out-Null

Write-Host ""
Write-Host "[완료] 작업 등록 성공!" -ForegroundColor Green
Write-Host "  이름    : $TaskName"
Write-Host "  실행 시각: 매일 오전 8:00"
Write-Host "  저장 위치: C:\Users\L2404161\Desktop\경제뉴스_자동요약\"
Write-Host ""
Write-Host "지금 바로 테스트 실행하려면 Y를 누르세요."
$run = Read-Host "(Y/N)"
if ($run -eq "Y" -or $run -eq "y") {
    Start-ScheduledTask -TaskName $TaskName
    Write-Host "실행 중... 잠시 후 저장 폴더를 확인하세요."
}
