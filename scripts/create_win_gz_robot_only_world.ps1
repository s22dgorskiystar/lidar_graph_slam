param(
    [string]$OutPath = "D:\lidar\.win-gz-generated\robot_only.sdf",
    [string]$ModelPath = "D:\lidar\ros2_ws\src\lidar_slam_robot\models\lidar_bot\model.sdf"
)

$ErrorActionPreference = "Stop"

if (-not (Test-Path -LiteralPath $ModelPath)) {
    throw "Robot model not found: $ModelPath"
}

$outDir = Split-Path -Parent $OutPath
if (-not (Test-Path -LiteralPath $outDir)) {
    New-Item -ItemType Directory -Path $outDir | Out-Null
}

$modelText = Get-Content -LiteralPath $ModelPath -Raw
$modelMatch = [regex]::Match($modelText, '<model\b[^>]*>[\s\S]*</model>')
if (-not $modelMatch.Success) {
    throw "Unable to extract robot <model> from: $ModelPath"
}

$robotModel = $modelMatch.Value
$robotModel = [regex]::Replace(
    $robotModel,
    '\s*<sensor\b[^>]*>[\s\S]*?</sensor>',
    '',
    [System.Text.RegularExpressions.RegexOptions]::Singleline
)
$robotModel = $robotModel -replace '<model([^>]*)>', "<model`$1>`r`n      <pose>0 0 0.20 0 0 0</pose>"

$world = @"
<?xml version="1.0"?>
<sdf version="1.9">
  <world name="robot_only">
    <physics name="fast_physics" type="ignored">
      <max_step_size>0.002</max_step_size>
      <real_time_factor>1.0</real_time_factor>
      <real_time_update_rate>500</real_time_update_rate>
    </physics>

    <plugin filename="ignition-gazebo-physics-system" name="ignition::gazebo::systems::Physics"/>
    <plugin filename="ignition-gazebo-user-commands-system" name="ignition::gazebo::systems::UserCommands"/>
    <plugin filename="ignition-gazebo-scene-broadcaster-system" name="ignition::gazebo::systems::SceneBroadcaster"/>

    <scene>
      <ambient>0.65 0.65 0.65 1</ambient>
      <background>0.95 0.95 0.95 1</background>
      <grid>true</grid>
    </scene>

    <gui fullscreen="0">
      <plugin filename="MinimalScene" name="3D View">
        <engine>ogre</engine>
        <scene>scene</scene>
        <ambient_light>0.65 0.65 0.65</ambient_light>
        <background_color>0.95 0.95 0.95</background_color>
        <camera_pose>3.0 -5.0 3.0 0 0.55 2.2</camera_pose>
      </plugin>
      <plugin filename="GzSceneManager" name="Scene Manager"/>
      <plugin filename="InteractiveViewControl" name="Interactive View Control"/>
      <plugin filename="SelectEntities" name="Select entities"/>
      <plugin filename="WorldControl" name="World control"/>
    </gui>

    <light name="sun" type="directional">
      <pose>0 0 8 0 0 0</pose>
      <diffuse>0.9 0.9 0.9 1</diffuse>
      <specular>0.2 0.2 0.2 1</specular>
      <direction>-0.5 0.5 -1</direction>
    </light>

    <model name="floor">
      <static>true</static>
      <link name="link">
        <collision name="collision">
          <geometry><box><size>8 8 0.04</size></box></geometry>
        </collision>
        <visual name="visual">
          <geometry><box><size>8 8 0.04</size></box></geometry>
          <material>
            <ambient>0.82 0.82 0.82 1</ambient>
            <diffuse>0.82 0.82 0.82 1</diffuse>
          </material>
        </visual>
      </link>
    </model>

    $robotModel
  </world>
</sdf>
"@

Set-Content -LiteralPath $OutPath -Value $world -Encoding UTF8
Write-Host "Saved robot-only Windows Gazebo world: $OutPath"
