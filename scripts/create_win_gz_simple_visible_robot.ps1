param(
    [string]$OutPath = "D:\lidar\.win-gz-generated\robot_simple_visible.sdf"
)

$ErrorActionPreference = "Stop"

$outDir = Split-Path -Parent $OutPath
if (-not (Test-Path -LiteralPath $outDir)) {
    New-Item -ItemType Directory -Path $outDir | Out-Null
}

$world = @'
<?xml version="1.0" ?>
<sdf version="1.6">
  <world name="robot_visible">
    <physics name="1ms" type="ignored">
      <max_step_size>0.001</max_step_size>
      <real_time_factor>1.0</real_time_factor>
    </physics>

    <plugin filename="gz-sim-physics-system" name="gz::sim::systems::Physics"/>
    <plugin filename="gz-sim-user-commands-system" name="gz::sim::systems::UserCommands"/>
    <plugin filename="gz-sim-scene-broadcaster-system" name="gz::sim::systems::SceneBroadcaster"/>

    <gui fullscreen="0">
      <plugin filename="MinimalScene" name="3D View">
        <engine>ogre</engine>
        <scene>scene</scene>
        <ambient_light>0.65 0.65 0.65</ambient_light>
        <background_color>0.95 0.95 0.95</background_color>
        <camera_pose>2.5 -3.8 2.1 0 0.48 2.15</camera_pose>
      </plugin>
      <plugin filename="GzSceneManager" name="Scene Manager"/>
      <plugin filename="InteractiveViewControl" name="Interactive View Control"/>
      <plugin filename="SelectEntities" name="Select entities"/>
      <plugin filename="WorldControl" name="World control"/>
      <plugin filename="EntityTree" name="Entity tree"/>
    </gui>

    <light type="directional" name="sun">
      <cast_shadows>true</cast_shadows>
      <pose>0 0 10 0 0 0</pose>
      <diffuse>0.8 0.8 0.8 1</diffuse>
      <specular>0.2 0.2 0.2 1</specular>
      <direction>-0.5 0.1 -0.9</direction>
    </light>

    <model name="ground_plane">
      <static>true</static>
      <link name="link">
        <collision name="collision">
          <geometry><plane><normal>0 0 1</normal><size>8 8</size></plane></geometry>
        </collision>
        <visual name="visual">
          <geometry><plane><normal>0 0 1</normal><size>8 8</size></plane></geometry>
          <material>
            <ambient>0.78 0.78 0.78 1</ambient>
            <diffuse>0.78 0.78 0.78 1</diffuse>
          </material>
        </visual>
      </link>
    </model>

    <model name="lidar_bot_visible">
      <pose>0 0 0.18 0 0 0</pose>
      <link name="base_link">
        <inertial><mass>11.5</mass><inertia><ixx>0.18</ixx><iyy>0.31</iyy><izz>0.40</izz></inertia></inertial>
        <collision name="base_collision">
          <geometry><box><size>0.58 0.36 0.16</size></box></geometry>
        </collision>
        <visual name="base">
          <geometry><box><size>0.58 0.36 0.16</size></box></geometry>
          <material><ambient>0.05 0.08 0.10 1</ambient><diffuse>0.07 0.11 0.14 1</diffuse></material>
        </visual>
        <visual name="top_cover">
          <pose>0.04 0 0.115 0 0 0</pose>
          <geometry><box><size>0.42 0.27 0.07</size></box></geometry>
          <material><ambient>0.12 0.36 0.55 1</ambient><diffuse>0.14 0.45 0.70 1</diffuse></material>
        </visual>
        <visual name="front_marker">
          <pose>0.33 0 0.04 0 1.5708 0</pose>
          <geometry><cylinder><radius>0.045</radius><length>0.025</length></cylinder></geometry>
          <material><ambient>0.0 0.75 0.95 1</ambient><diffuse>0.0 0.8 1.0 1</diffuse></material>
        </visual>
      </link>

      <link name="left_wheel">
        <pose>0 0.235 -0.055 1.5708 0 0</pose>
        <visual name="visual">
          <geometry><cylinder><radius>0.105</radius><length>0.07</length></cylinder></geometry>
          <material><ambient>0.02 0.02 0.02 1</ambient><diffuse>0.02 0.02 0.02 1</diffuse></material>
        </visual>
      </link>
      <link name="right_wheel">
        <pose>0 -0.235 -0.055 1.5708 0 0</pose>
        <visual name="visual">
          <geometry><cylinder><radius>0.105</radius><length>0.07</length></cylinder></geometry>
          <material><ambient>0.02 0.02 0.02 1</ambient><diffuse>0.02 0.02 0.02 1</diffuse></material>
        </visual>
      </link>

      <link name="lidar">
        <pose>0.075 0 0.225 0 0 0</pose>
        <visual name="body">
          <geometry><cylinder><radius>0.085</radius><length>0.07</length></cylinder></geometry>
          <material><ambient>0.02 0.02 0.025 1</ambient><diffuse>0.02 0.02 0.025 1</diffuse></material>
        </visual>
        <visual name="scan_ring">
          <pose>0 0 0.04 0 0 0</pose>
          <geometry><cylinder><radius>0.095</radius><length>0.01</length></cylinder></geometry>
          <material><ambient>0.0 0.65 0.9 1</ambient><diffuse>0.0 0.75 1.0 1</diffuse></material>
        </visual>
      </link>
    </model>
  </world>
</sdf>
'@

Set-Content -LiteralPath $OutPath -Value $world -Encoding UTF8
Write-Host "Saved visible robot world: $OutPath"
