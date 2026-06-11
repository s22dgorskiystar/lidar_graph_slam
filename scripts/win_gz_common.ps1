$Script:Micromamba = "C:\Users\gorsk\AppData\Local\Microsoft\WinGet\Packages\Mamba.Micromamba_Microsoft.Winget.Source_8wekyb3d8bbwe\micromamba.exe"
$Script:GzEnv = "D:\lidar\.win-gz"
$Script:GzBat = "D:\lidar\.win-gz\Library\bin\gz.bat"
$Script:GzTopicExe = "D:\lidar\.win-gz\Library\libexec\gz\transport15\gz-transport-topic.exe"
$Script:GzServiceExe = "D:\lidar\.win-gz\Library\libexec\gz\transport15\gz-transport-service.exe"
$Script:DefaultWorld = "D:\lidar\.win-gz\Library\share\gz\gz-sim\worlds\empty.sdf"
$Script:ProjectRoot = "D:\lidar"
$Script:ProjectWorld = "D:\lidar\ros2_ws\src\lidar_slam_robot\worlds\slam_room.sdf"
$Script:ProjectModels = "D:\lidar\ros2_ws\src\lidar_slam_robot\models"
$Script:ProjectModelSdf = "D:\lidar\ros2_ws\src\lidar_slam_robot\models\lidar_bot\model.sdf"
$Script:GeneratedWorldDir = "D:\lidar\.win-gz-generated"

if (-not (Test-Path -LiteralPath $Script:Micromamba)) {
    throw "micromamba not found: $Script:Micromamba"
}

if (-not (Test-Path -LiteralPath $Script:GzEnv)) {
    throw "Gazebo Windows env not found: $Script:GzEnv"
}

if (-not (Test-Path -LiteralPath $Script:GzBat)) {
    throw "gz.bat not found: $Script:GzBat"
}
if (-not (Test-Path -LiteralPath $Script:GzTopicExe)) {
    throw "topic exe not found: $Script:GzTopicExe"
}
if (-not (Test-Path -LiteralPath $Script:GzServiceExe)) {
    throw "service exe not found: $Script:GzServiceExe"
}

function Initialize-WinGzShell {
    $env:PATH = @(
        "$Script:GzEnv\bin"
        $Script:GzEnv
        "$Script:GzEnv\Library\bin"
        "$Script:GzEnv\Scripts"
        "$Script:GzEnv\Library\usr\bin"
        $env:PATH
    ) -join ';'
}

function Set-WinGazeboEnv {
    Initialize-WinGzShell
    $env:GZ_SIM_RESOURCE_PATH = @(
        $Script:ProjectModels
        (Split-Path -Parent $Script:ProjectWorld)
    ) -join ';'
}

function Enable-WinGzRobot {
    & $Script:GzTopicExe -t /model/lidar_bot/enable -m gz.msgs.Boolean -p 'data: true' 2>$null | Out-Null
}

function Send-WinGzTwist {
    param(
        [double]$LinearX = 0.0,
        [double]$AngularZ = 0.0
    )

    $linear = $LinearX.ToString("0.######", [System.Globalization.CultureInfo]::InvariantCulture)
    $angular = $AngularZ.ToString("0.######", [System.Globalization.CultureInfo]::InvariantCulture)
    $msg = "linear: { x: $linear } angular: { z: $angular }"
    & $Script:GzTopicExe -t /cmd_vel -m gz.msgs.Twist -p $msg 2>$null | Out-Null
}

function Reset-WinGzWorld {
    & $Script:GzServiceExe `
        -s /world/slam_room/control `
        --reqtype gz.msgs.WorldControl `
        --reptype gz.msgs.Boolean `
        --timeout 2000 `
        --req 'reset: { all: true }' 2>$null | Out-Null
    Enable-WinGzRobot
}

function New-WinGazeboProjectWorld {
    if (-not (Test-Path -LiteralPath $Script:ProjectWorld)) {
        throw "Project world not found: $Script:ProjectWorld"
    }
    if (-not (Test-Path -LiteralPath $Script:ProjectModelSdf)) {
        throw "Project model not found: $Script:ProjectModelSdf"
    }

    if (-not (Test-Path -LiteralPath $Script:GeneratedWorldDir)) {
        New-Item -ItemType Directory -Path $Script:GeneratedWorldDir | Out-Null
    }

    $worldText = Get-Content -LiteralPath $Script:ProjectWorld -Raw
    $modelText = Get-Content -LiteralPath $Script:ProjectModelSdf -Raw
    $modelMatch = [regex]::Match($modelText, '<model\b[^>]*>[\s\S]*</model>')
    if (-not $modelMatch.Success) {
        throw "Unable to extract <model> block from: $Script:ProjectModelSdf"
    }

    $embeddedModel = $modelMatch.Value -replace '<model([^>]*)>', "<model`$1>`r`n      <pose>-8.2 -8.2 0.20 0 0 0</pose>"
    $generated = $worldText -replace '</world>', "$embeddedModel`r`n  </world>"
    $generatedPath = Join-Path $Script:GeneratedWorldDir "slam_room_with_robot.sdf"
    Set-Content -LiteralPath $generatedPath -Value $generated -Encoding UTF8
    return $generatedPath
}
