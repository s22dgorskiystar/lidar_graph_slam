param(
    [string]$MapPng = "",
    [string]$OutPath = "D:\lidar\.win-gz-generated\slam_room_slam_visual.sdf",
    [string]$WorldPath = "D:\lidar\ros2_ws\src\lidar_slam_robot\worlds\slam_room.sdf"
)

$ErrorActionPreference = "Stop"
$InvariantCulture = [System.Globalization.CultureInfo]::InvariantCulture

if ([string]::IsNullOrWhiteSpace($MapPng)) {
    $latestMap = Get-ChildItem -LiteralPath "D:\lidar\results\maps" -Filter "wsl*_map_*.png" |
        Sort-Object LastWriteTime -Descending |
        Select-Object -First 1
    if ($null -eq $latestMap) {
        $latestMap = Get-ChildItem -LiteralPath "D:\lidar\results\maps" -Filter "live_wsl_slam_map.png" |
            Sort-Object LastWriteTime -Descending |
            Select-Object -First 1
    }
    if ($null -eq $latestMap) {
        throw "No SLAM PNG map found in D:\lidar\results\maps"
    }
    $MapPng = $latestMap.FullName
}

function Format-Number {
    param([double]$Value)
    return $Value.ToString("0.######", $InvariantCulture)
}

$outDir = Split-Path -Parent $OutPath
if (-not (Test-Path -LiteralPath $outDir)) {
    New-Item -ItemType Directory -Path $outDir | Out-Null
}

$textureDir = Join-Path $outDir "textures"
if (-not (Test-Path -LiteralPath $textureDir)) {
    New-Item -ItemType Directory -Path $textureDir | Out-Null
}
$texturePath = Join-Path $textureDir "slam_live_map.png"
Copy-Item -LiteralPath $MapPng -Destination $texturePath -Force
$textureUri = ($texturePath -replace '\\', '/')

$route = @(
    @(-8.8, -8.2),
    @(-8.8, -5.6),
    @(-8.8, -2.0),
    @(-8.7, 1.6),
    @(-8.6, 8.5),
    @(-5.8, 8.5),
    @(-2.0, 7.8),
    @(-2.0, 3.0),
    @(-1.0, 1.8),
    @(2.0, 1.8),
    @(2.0, -2.2),
    @(2.0, -7.8),
    @(5.0, -7.8),
    @(8.4, -7.4),
    @(8.5, -2.2),
    @(8.7, 1.8),
    @(8.8, 4.6),
    @(8.8, 8.6),
    @(6.0, 8.6),
    @(2.2, 8.2),
    @(2.2, 5.8),
    @(8.8, 5.8),
    @(8.8, 2.0),
    @(2.0, 2.0),
    @(-1.5, 2.0),
    @(-5.5, 2.0),
    @(-8.7, 2.0)
)

$visual = New-Object System.Collections.Generic.List[string]

$visual.Add(@"
    <model name="slam_map_floor_overlay">
      <static>true</static>
      <pose>0 0 0.012 0 0 0</pose>
      <link name="link">
        <visual name="map_texture">
          <geometry>
            <plane>
              <normal>0 0 1</normal>
              <size>19.9 19.95</size>
            </plane>
          </geometry>
          <material>
            <ambient>1 1 1 0.72</ambient>
            <diffuse>1 1 1 0.72</diffuse>
            <pbr>
              <metal>
                <albedo_map>$textureUri</albedo_map>
                <roughness>0.85</roughness>
                <metalness>0</metalness>
              </metal>
            </pbr>
          </material>
        </visual>
      </link>
    </model>
"@)

$visual.Add(@"
    <model name="robot_visual_static">
      <static>true</static>
      <pose>-8.8 -8.2 0.18 0 0 1.5708</pose>
      <link name="link">
        <visual name="base">
          <geometry><box><size>0.62 0.42 0.16</size></box></geometry>
          <material><ambient>0.08 0.10 0.12 1</ambient><diffuse>0.08 0.10 0.12 1</diffuse></material>
        </visual>
        <visual name="top_cover">
          <pose>0.04 0 0.12 0 0 0</pose>
          <geometry><box><size>0.44 0.30 0.08</size></box></geometry>
          <material><ambient>0.78 0.84 0.86 1</ambient><diffuse>0.78 0.84 0.86 1</diffuse></material>
        </visual>
        <visual name="left_wheel">
          <pose>0 0.25 -0.02 1.5708 0 0</pose>
          <geometry><cylinder><radius>0.105</radius><length>0.07</length></cylinder></geometry>
          <material><ambient>0.02 0.02 0.025 1</ambient><diffuse>0.02 0.02 0.025 1</diffuse></material>
        </visual>
        <visual name="right_wheel">
          <pose>0 -0.25 -0.02 1.5708 0 0</pose>
          <geometry><cylinder><radius>0.105</radius><length>0.07</length></cylinder></geometry>
          <material><ambient>0.02 0.02 0.025 1</ambient><diffuse>0.02 0.02 0.025 1</diffuse></material>
        </visual>
        <visual name="lidar">
          <pose>0.08 0 0.25 0 0 0</pose>
          <geometry><cylinder><radius>0.08</radius><length>0.085</length></cylinder></geometry>
          <material><ambient>0.02 0.03 0.04 1</ambient><diffuse>0.02 0.03 0.04 1</diffuse><emissive>0 0.05 0.08 1</emissive></material>
        </visual>
      </link>
    </model>
"@)

$visual.Add('    <model name="coverage_route_visual">')
$visual.Add('      <static>true</static>')
$visual.Add('      <link name="link">')

for ($i = 1; $i -lt $route.Count; $i++) {
    $x1 = [double]$route[$i - 1][0]
    $y1 = [double]$route[$i - 1][1]
    $x2 = [double]$route[$i][0]
    $y2 = [double]$route[$i][1]
    $dx = $x2 - $x1
    $dy = $y2 - $y1
    $length = [Math]::Sqrt($dx * $dx + $dy * $dy)
    $cx = ($x1 + $x2) / 2.0
    $cy = ($y1 + $y2) / 2.0
    $yaw = [Math]::Atan2($dy, $dx)

    $visual.Add(("        <visual name=""route_segment_{0}"">" -f $i))
    $visual.Add(("          <pose>{0} {1} 0.085 0 0 {2}</pose>" -f (Format-Number $cx), (Format-Number $cy), (Format-Number $yaw)))
    $visual.Add("          <geometry><box><size>$(Format-Number $length) 0.105 0.035</size></box></geometry>")
    $visual.Add("          <material><ambient>0.95 0.02 0.04 1</ambient><diffuse>0.95 0.02 0.04 1</diffuse><emissive>0.35 0 0 1</emissive></material>")
    $visual.Add("        </visual>")
}

for ($i = 0; $i -lt $route.Count; $i++) {
    $x = [double]$route[$i][0]
    $y = [double]$route[$i][1]
    $color = "0.05 0.24 0.95 1"
    $emissive = "0 0.04 0.28 1"
    $radius = "0.105"
    if ($i -eq 0) {
        $color = "0.00 0.65 0.18 1"
        $emissive = "0.00 0.22 0.06 1"
        $radius = "0.18"
    } elseif ($i -eq ($route.Count - 1)) {
        $color = "0.95 0.52 0.02 1"
        $emissive = "0.28 0.12 0 1"
        $radius = "0.18"
    }
    $visual.Add(("        <visual name=""waypoint_{0}"">" -f ($i + 1)))
    $visual.Add(("          <pose>{0} {1} 0.12 0 0 0</pose>" -f (Format-Number $x), (Format-Number $y)))
    $visual.Add("          <geometry><cylinder><radius>$radius</radius><length>0.055</length></cylinder></geometry>")
    $visual.Add("          <material><ambient>$color</ambient><diffuse>$color</diffuse><emissive>$emissive</emissive></material>")
    $visual.Add("        </visual>")
}

$visual.Add('      </link>')
$visual.Add('    </model>')

$visualText = $visual -join "`r`n"

$worldText = Get-Content -LiteralPath $WorldPath -Raw
$worldText = $worldText -replace '<camera_pose>[^<]+</camera_pose>', '<camera_pose>0 -18 24 0 0.88 1.5708</camera_pose>'
$worldText = $worldText -replace '<grid>false</grid>', '<grid>true</grid>'
$worldText = [regex]::Replace(
    $worldText,
    '\s*<plugin\s+filename="ignition-gazebo-sensors-system"[\s\S]*?</plugin>',
    '',
    [System.Text.RegularExpressions.RegexOptions]::Singleline
)
$worldText = $worldText -replace '</world>', "$visualText`r`n  </world>"

Set-Content -LiteralPath $OutPath -Value $worldText -Encoding UTF8
Write-Host "Saved Windows Gazebo SLAM visual world: $OutPath"
Write-Host "Map texture: $texturePath"
