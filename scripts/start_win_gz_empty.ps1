$stopScript = Join-Path $PSScriptRoot "stop_win_gz.ps1"
$serverScript = Join-Path $PSScriptRoot "run_win_gz_empty_server.ps1"
$guiScript = Join-Path $PSScriptRoot "run_win_gz_empty_gui.ps1"

& powershell -ExecutionPolicy Bypass -File $stopScript

Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-ExecutionPolicy", "Bypass",
    "-File", $serverScript
)

Start-Sleep -Seconds 3

Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-ExecutionPolicy", "Bypass",
    "-File", $guiScript
)
