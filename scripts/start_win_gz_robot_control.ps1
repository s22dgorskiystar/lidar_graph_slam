. "$PSScriptRoot\win_gz_common.ps1"

Set-WinGazeboEnv

$world = "D:\lidar\.win-gz-generated\slam_room_robot_control.sdf"

& powershell -ExecutionPolicy Bypass -File "$PSScriptRoot\create_win_gz_robot_control_world.ps1" -OutPath $world
& powershell -ExecutionPolicy Bypass -File "$PSScriptRoot\stop_win_gz.ps1"

Start-Sleep -Seconds 1

$gzBin = "D:\lidar\.win-gz\Library\bin"
$gzCommand = @"
`$env:PATH = 'D:\lidar\.win-gz\Library\bin;D:\lidar\.win-gz\Library\usr\bin;D:\lidar\.win-gz\Scripts;D:\lidar\.win-gz;' + `$env:PATH
`$env:OGRE_PLUGIN_DIR = '$gzBin'
`$env:QT_OPENGL = 'desktop'
Set-Location '$gzBin'
& '$gzBin\gz.bat' sim '$world' -v 4
"@

Start-Process powershell -ArgumentList @(
    "-ExecutionPolicy", "Bypass",
    "-Command", $gzCommand
) -WorkingDirectory $gzBin

Start-Sleep -Seconds 6

Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-ExecutionPolicy", "Bypass",
    "-File", "$PSScriptRoot\run_win_gz_project_teleop.ps1"
)

Write-Host "Started Windows Gazebo robot control scene:"
Write-Host "  $world"
Write-Host ""
Write-Host "Control in the teleop PowerShell window:"
Write-Host "  W/S - forward/backward"
Write-Host "  A/D - turn"
Write-Host "  Space/X - stop"
Write-Host "  R - reset"
