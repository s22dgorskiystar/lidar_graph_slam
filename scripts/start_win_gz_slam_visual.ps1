param(
    [string]$MapPng = ""
)

. "$PSScriptRoot\win_gz_common.ps1"

Set-WinGazeboEnv

$world = "D:\lidar\.win-gz-generated\slam_room_slam_visual.sdf"
$args = @(
    "-ExecutionPolicy", "Bypass",
    "-File", "$PSScriptRoot\create_win_gz_slam_visual_world.ps1",
    "-OutPath", $world
)
if (-not [string]::IsNullOrWhiteSpace($MapPng)) {
    $args += @("-MapPng", $MapPng)
}

& powershell @args

& powershell -ExecutionPolicy Bypass -File "$PSScriptRoot\stop_win_gz.ps1"
Start-Sleep -Seconds 1

Start-Process powershell -ArgumentList @(
    "-ExecutionPolicy", "Bypass",
    "-Command", "& 'D:\lidar\.win-gz\Library\bin\gz.bat' sim 'D:\lidar\.win-gz-generated\slam_room_slam_visual.sdf' -v 3"
) -WindowStyle Hidden

Write-Host "Started Windows Gazebo visual scene:"
Write-Host "  $world"
