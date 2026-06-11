param(
    [string]$TrajectoryCsv = "",
    [string]$OutPath = "D:\lidar\.win-gz-generated\slam_room_trajectory_map.sdf",
    [string]$WorldPath = "D:\lidar\ros2_ws\src\lidar_slam_robot\worlds\slam_room.sdf",
    [double]$StartX = -8.2,
    [double]$StartY = -8.2
)

$ErrorActionPreference = "Stop"
$InvariantCulture = [System.Globalization.CultureInfo]::InvariantCulture

if ([string]::IsNullOrWhiteSpace($TrajectoryCsv)) {
    $latestCsv = Get-ChildItem -LiteralPath "D:\lidar\results\trajectory" -Filter "trajectory_*.csv" |
        Sort-Object LastWriteTime -Descending |
        Select-Object -First 1
    if ($null -eq $latestCsv) {
        throw "No trajectory CSV found. Run save_win_gz_trajectory.ps1 first."
    }
    $TrajectoryCsv = $latestCsv.FullName
}

function Parse-DoubleInvariant {
    param([string]$Value)
    return [double]::Parse($Value, $InvariantCulture)
}

function Format-Number {
    param([double]$Value)
    return $Value.ToString("0.######", $InvariantCulture)
}

$rows = Import-Csv -LiteralPath $TrajectoryCsv
if ($rows.Count -lt 2) {
    throw "Trajectory CSV has too few points: $TrajectoryCsv"
}

$points = New-Object System.Collections.Generic.List[object]
foreach ($row in $rows) {
    $points.Add([pscustomobject]@{
        x = $StartX + (Parse-DoubleInvariant $row.x_m)
        y = $StartY + (Parse-DoubleInvariant $row.y_m)
    })
}

$overlay = New-Object System.Collections.Generic.List[string]
$overlay.Add('    <model name="trajectory_overlay">')
$overlay.Add('      <static>true</static>')
$overlay.Add('      <link name="trajectory_link">')

$segmentIndex = 0
for ($i = 1; $i -lt $points.Count; $i++) {
    $x1 = $points[$i - 1].x
    $y1 = $points[$i - 1].y
    $x2 = $points[$i].x
    $y2 = $points[$i].y
    $dx = $x2 - $x1
    $dy = $y2 - $y1
    $length = [Math]::Sqrt($dx * $dx + $dy * $dy)
    if ($length -lt 0.015) {
        continue
    }

    $cx = ($x1 + $x2) / 2.0
    $cy = ($y1 + $y2) / 2.0
    $yaw = [Math]::Atan2($dy, $dx)

    $overlay.Add(("        <visual name=""trajectory_segment_{0}"">" -f $segmentIndex))
    $overlay.Add(("          <pose>{0} {1} 0.035 0 0 {2}</pose>" -f (Format-Number $cx), (Format-Number $cy), (Format-Number $yaw)))
    $overlay.Add("          <geometry>")
    $overlay.Add("            <box>")
    $overlay.Add(("              <size>{0} 0.08 0.025</size>" -f (Format-Number $length)))
    $overlay.Add("            </box>")
    $overlay.Add("          </geometry>")
    $overlay.Add("          <material>")
    $overlay.Add("            <ambient>0.95 0.02 0.04 1</ambient>")
    $overlay.Add("            <diffuse>0.95 0.02 0.04 1</diffuse>")
    $overlay.Add("            <emissive>0.35 0 0 1</emissive>")
    $overlay.Add("          </material>")
    $overlay.Add("        </visual>")
    $segmentIndex++
}

$first = $points[0]
$last = $points[$points.Count - 1]
$markers = @(
    @{ name = "start_marker_disk"; x = $first.x; y = $first.y; color = "0.00 0.65 0.18 1"; emissive = "0.00 0.25 0.08 1" },
    @{ name = "finish_marker_disk"; x = $last.x; y = $last.y; color = "0.02 0.16 0.95 1"; emissive = "0.00 0.06 0.35 1" }
)

foreach ($marker in $markers) {
    $overlay.Add(("        <visual name=""{0}"">" -f $marker.name))
    $overlay.Add(("          <pose>{0} {1} 0.055 0 0 0</pose>" -f (Format-Number $marker.x), (Format-Number $marker.y)))
    $overlay.Add("          <geometry>")
    $overlay.Add("            <cylinder>")
    $overlay.Add("              <radius>0.22</radius>")
    $overlay.Add("              <length>0.035</length>")
    $overlay.Add("            </cylinder>")
    $overlay.Add("          </geometry>")
    $overlay.Add("          <material>")
    $overlay.Add(("            <ambient>{0}</ambient>" -f $marker.color))
    $overlay.Add(("            <diffuse>{0}</diffuse>" -f $marker.color))
    $overlay.Add(("            <emissive>{0}</emissive>" -f $marker.emissive))
    $overlay.Add("          </material>")
    $overlay.Add("        </visual>")
}

$overlay.Add("      </link>")
$overlay.Add("    </model>")

$robotMarker = @"
    <model name="robot_marker_static">
      <static>true</static>
      <pose>$StartX $StartY 0.13 0 0 0</pose>
      <link name="link">
        <visual name="base">
          <geometry>
            <box>
              <size>0.58 0.34 0.14</size>
            </box>
          </geometry>
          <material>
            <ambient>0.10 0.12 0.14 1</ambient>
            <diffuse>0.10 0.12 0.14 1</diffuse>
          </material>
        </visual>
        <visual name="top">
          <pose>0.04 0 0.11 0 0 0</pose>
          <geometry>
            <box>
              <size>0.42 0.27 0.07</size>
            </box>
          </geometry>
          <material>
            <ambient>0.78 0.82 0.84 1</ambient>
            <diffuse>0.78 0.82 0.84 1</diffuse>
          </material>
        </visual>
        <visual name="lidar">
          <pose>0.08 0 0.23 0 0 0</pose>
          <geometry>
            <cylinder>
              <radius>0.07</radius>
              <length>0.08</length>
            </cylinder>
          </geometry>
          <material>
            <ambient>0.03 0.04 0.05 1</ambient>
            <diffuse>0.03 0.04 0.05 1</diffuse>
          </material>
        </visual>
      </link>
    </model>
"@

$overlayText = $overlay -join "`r`n"

$worldText = Get-Content -LiteralPath $WorldPath -Raw
$worldText = $worldText -replace '<camera_pose>[^<]+</camera_pose>', '<camera_pose>0 -18 24 0 0.88 1.5708</camera_pose>'
$worldText = [regex]::Replace(
    $worldText,
    '\s*<plugin\s+filename="ignition-gazebo-sensors-system"[\s\S]*?</plugin>',
    '',
    [System.Text.RegularExpressions.RegexOptions]::Singleline
)
$worldText = $worldText -replace '</world>', "$robotMarker`r`n$overlayText`r`n  </world>"

$outDir = Split-Path -Parent $OutPath
if (-not (Test-Path -LiteralPath $outDir)) {
    New-Item -ItemType Directory -Path $outDir | Out-Null
}

Set-Content -LiteralPath $OutPath -Value $worldText -Encoding UTF8
Write-Host "Saved Gazebo trajectory world: $OutPath"
