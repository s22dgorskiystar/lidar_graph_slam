param(
    [string]$OutputPrefix = "D:\lidar\maps\slam_room"
)

. "$PSScriptRoot\win_ros_common.ps1"

$outputDir = Split-Path -Parent $OutputPrefix
if (-not (Test-Path -LiteralPath $outputDir)) {
    New-Item -ItemType Directory -Path $outputDir | Out-Null
}

Invoke-WinRosCommand @(
    "ros2",
    "service",
    "call",
    "/slam_toolbox/save_map",
    "slam_toolbox/srv/SaveMap",
    "{name: {data: '$OutputPrefix'}}"
)

$pgmPath = "$OutputPrefix.pgm"
if (Test-Path -LiteralPath $pgmPath) {
    $convertScript = Join-Path $PSScriptRoot "convert_map_to_png.ps1"
    $bmpPath = "$OutputPrefix.bmp"
    & powershell -ExecutionPolicy Bypass -File $convertScript -InputPath $pgmPath -OutputPath $bmpPath
}
