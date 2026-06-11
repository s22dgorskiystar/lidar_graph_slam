$stopScript = Join-Path $PSScriptRoot "stop_win_gz.ps1"
$serverScript = Join-Path $PSScriptRoot "run_win_gz_project_server.ps1"
$guiScript = Join-Path $PSScriptRoot "run_win_gz_project_gui.ps1"

& powershell -ExecutionPolicy Bypass -File $stopScript

Start-Process powershell -ArgumentList @(
    "-ExecutionPolicy", "Bypass",
    "-File", $serverScript
) -WindowStyle Hidden

Start-Sleep -Seconds 3

Start-Process powershell -ArgumentList @(
    "-ExecutionPolicy", "Bypass",
    "-File", $guiScript
)
