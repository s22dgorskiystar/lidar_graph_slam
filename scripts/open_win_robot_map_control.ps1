$Viewer = "D:\lidar\results\maps\robot_map_control.html"

if (-not (Test-Path -LiteralPath $Viewer)) {
    throw "Viewer not found: $Viewer"
}

Start-Process $Viewer
Write-Host "Opened robot map control:"
Write-Host "  $Viewer"
