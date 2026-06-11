$startProject = Join-Path $PSScriptRoot "start_win_gz_project.ps1"
$teleopScript = Join-Path $PSScriptRoot "run_win_gz_project_teleop.ps1"

& powershell -ExecutionPolicy Bypass -File $startProject

Start-Sleep -Seconds 5

Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-ExecutionPolicy", "Bypass",
    "-File", $teleopScript
)
