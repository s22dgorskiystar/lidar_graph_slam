param(
    [string]$OutPath = "D:\lidar\.win-gz-generated\slam_room_robot_control.sdf",
    [string]$WorldPath = "D:\lidar\ros2_ws\src\lidar_slam_robot\worlds\slam_room.sdf",
    [string]$ModelPath = "D:\lidar\ros2_ws\src\lidar_slam_robot\models\lidar_bot\model.sdf"
)

$ErrorActionPreference = "Stop"

if (-not (Test-Path -LiteralPath $WorldPath)) {
    throw "World not found: $WorldPath"
}
if (-not (Test-Path -LiteralPath $ModelPath)) {
    throw "Robot model not found: $ModelPath"
}

$outDir = Split-Path -Parent $OutPath
if (-not (Test-Path -LiteralPath $outDir)) {
    New-Item -ItemType Directory -Path $outDir | Out-Null
}

$worldText = Get-Content -LiteralPath $WorldPath -Raw
$modelText = Get-Content -LiteralPath $ModelPath -Raw

$modelMatch = [regex]::Match($modelText, '<model\b[^>]*>[\s\S]*</model>')
if (-not $modelMatch.Success) {
    throw "Unable to extract robot <model> from: $ModelPath"
}

$robotModel = $modelMatch.Value

# Keep the robot drivable, but remove sensors for a stable Windows Gazebo GUI.
$robotModel = [regex]::Replace(
    $robotModel,
    '\s*<sensor\b[^>]*>[\s\S]*?</sensor>',
    '',
    [System.Text.RegularExpressions.RegexOptions]::Singleline
)
$robotModel = $robotModel -replace '<model([^>]*)>', "<model`$1>`r`n      <pose>-8.2 -8.2 0.20 0 0 0</pose>"

$worldText = [regex]::Replace(
    $worldText,
    '\s*<plugin\s+filename="ignition-gazebo-sensors-system"[\s\S]*?</plugin>',
    '',
    [System.Text.RegularExpressions.RegexOptions]::Singleline
)

$worldText = $worldText -replace '<camera_pose>[^<]+</camera_pose>', '<camera_pose>-14 -14 14 0 0.7 0.78</camera_pose>'
$worldText = $worldText -replace '<engine>ogre2</engine>', '<engine>ogre</engine>'
$worldText = $worldText -replace '<grid>false</grid>', '<grid>true</grid>'
$worldText = $worldText -replace '</world>', "$robotModel`r`n  </world>"

Set-Content -LiteralPath $OutPath -Value $worldText -Encoding UTF8
Write-Host "Saved Windows Gazebo robot control world: $OutPath"
