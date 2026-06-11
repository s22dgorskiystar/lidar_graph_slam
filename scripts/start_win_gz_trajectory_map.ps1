. "$PSScriptRoot\win_gz_common.ps1"

Set-WinGazeboEnv

$trajectoryCsv = Get-ChildItem -LiteralPath "D:\lidar\results\trajectory" -Filter "trajectory_*.csv" |
    Sort-Object LastWriteTime -Descending |
    Select-Object -First 1

if ($null -eq $trajectoryCsv) {
    throw "No trajectory CSV found in D:\lidar\results\trajectory"
}

$world = "D:\lidar\.win-gz-generated\slam_room_trajectory_map.sdf"
& powershell -ExecutionPolicy Bypass -File "$PSScriptRoot\create_win_gz_trajectory_world.ps1" `
    -TrajectoryCsv $trajectoryCsv.FullName `
    -OutPath $world

& powershell -ExecutionPolicy Bypass -File "$PSScriptRoot\stop_win_gz.ps1"
Start-Sleep -Seconds 1

Start-Process powershell -ArgumentList @(
    "-ExecutionPolicy", "Bypass",
    "-Command", "& 'D:\lidar\.win-gz\Library\bin\gz.bat' sim 'D:\lidar\.win-gz-generated\slam_room_trajectory_map.sdf' -v 3"
) -WindowStyle Hidden
