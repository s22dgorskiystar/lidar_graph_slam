$Script:Micromamba = "C:\Users\gorsk\AppData\Local\Microsoft\WinGet\Packages\Mamba.Micromamba_Microsoft.Winget.Source_8wekyb3d8bbwe\micromamba.exe"
$Script:RosEnv = "D:\lidar\.win-ros-jazzy"
$Script:ProjectRoot = "D:\lidar"
$Script:PackageRoot = "D:\lidar\ros2_ws\src\lidar_slam_robot"
$Script:SlamConfig = "D:\lidar\ros2_ws\src\lidar_slam_robot\config\slam_toolbox.yaml"
$Script:MapOutputDir = "D:\lidar\maps"

if (-not (Test-Path -LiteralPath $Script:Micromamba)) {
    throw "micromamba not found: $Script:Micromamba"
}

if (-not (Test-Path -LiteralPath $Script:RosEnv)) {
    throw "ROS env not found: $Script:RosEnv"
}

function Initialize-WinRosShell {
    $env:PATH = @(
        $Script:RosEnv
        (Join-Path $Script:RosEnv "Library\bin")
        (Join-Path $Script:RosEnv "Scripts")
        $env:PATH
    ) -join ';'
    $env:RMW_IMPLEMENTATION = "rmw_cyclonedds_cpp"
    $env:PYTHONPATH = @(
        $Script:PackageRoot
        $env:PYTHONPATH
    ) -join ';'
}

function Invoke-WinRosCommand {
    param(
        [Parameter(Mandatory = $true)]
        [string[]]$Arguments
    )

    Initialize-WinRosShell
    & $Script:Micromamba run -p $Script:RosEnv @Arguments
}

function Get-WinRosPythonPath {
    return Join-Path $Script:RosEnv "python.exe"
}
