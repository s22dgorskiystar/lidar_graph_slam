param(
    [string]$TrajectoryCsv = "",
    [string]$WorldPath = "D:\lidar\ros2_ws\src\lidar_slam_robot\worlds\slam_room.sdf",
    [string]$OutPath = "",
    [double]$StartX = -8.2,
    [double]$StartY = -8.2,
    [double]$MinX = -10.4,
    [double]$MaxX = 10.4,
    [double]$MinY = -10.4,
    [double]$MaxY = 10.4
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

if ([string]::IsNullOrWhiteSpace($OutPath)) {
    $baseName = [System.IO.Path]::GetFileNameWithoutExtension($TrajectoryCsv)
    $OutPath = Join-Path (Split-Path -Parent $TrajectoryCsv) ($baseName + "_map.svg")
}

function Parse-DoubleInvariant {
    param([string]$Value)
    return [double]::Parse($Value, $InvariantCulture)
}

function Parse-Pose {
    param($Node)
    $pose = @(0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
    if ($null -ne $Node.pose) {
        $parts = ([string]$Node.pose).Trim() -split "\s+"
        for ($i = 0; $i -lt [Math]::Min(6, $parts.Count); $i++) {
            $pose[$i] = Parse-DoubleInvariant $parts[$i]
        }
    }
    return $pose
}

function Convert-X {
    param([double]$X)
    return $script:Margin + (($X - $script:MinX) / ($script:MaxX - $script:MinX)) * $script:PlotWidth
}

function Convert-Y {
    param([double]$Y)
    return $script:Height - $script:Margin - (($Y - $script:MinY) / ($script:MaxY - $script:MinY)) * $script:PlotHeight
}

function Escape-Xml {
    param([string]$Text)
    return [System.Security.SecurityElement]::Escape($Text)
}

[xml]$worldXml = Get-Content -LiteralPath $WorldPath -Raw
$world = $worldXml.sdf.world

$script:Width = 1200
$script:Height = 1200
$script:Margin = 70
$script:PlotWidth = $script:Width - 2 * $script:Margin
$script:PlotHeight = $script:Height - 2 * $script:Margin
$script:MinX = $MinX
$script:MaxX = $MaxX
$script:MinY = $MinY
$script:MaxY = $MaxY

$objectsSvg = New-Object System.Collections.Generic.List[string]

foreach ($model in $world.model) {
    $modelName = [string]$model.name
    $modelPose = Parse-Pose $model

    if ($modelName -eq "floor") {
        continue
    }

    foreach ($link in $model.link) {
        $linkPose = Parse-Pose $link
        $items = @($link.collision)
        if ($modelName -eq "start_marker") {
            $items = @($link.visual)
        }

        foreach ($item in $items) {
            if ($null -eq $item) {
                continue
            }

            $itemPose = Parse-Pose $item
            $x = $modelPose[0] + $linkPose[0] + $itemPose[0]
            $y = $modelPose[1] + $linkPose[1] + $itemPose[1]
            $yaw = $modelPose[5] + $linkPose[5] + $itemPose[5]
            $cx = Convert-X $x
            $cy = Convert-Y $y
            $yawDeg = -1.0 * $yaw * 180.0 / [Math]::PI

            if ($null -ne $item.geometry.box) {
                $size = ([string]$item.geometry.box.size).Trim() -split "\s+"
                $sx = Parse-DoubleInvariant $size[0]
                $sy = Parse-DoubleInvariant $size[1]
                $w = $sx / ($MaxX - $MinX) * $script:PlotWidth
                $h = $sy / ($MaxY - $MinY) * $script:PlotHeight
                $rx = $cx - $w / 2.0
                $ry = $cy - $h / 2.0

                $class = "wall"
                if ($modelName -like "crate*") { $class = "crate" }
                if ($modelName -eq "start_marker") { $class = "start-zone" }

                $objectsSvg.Add([string]::Format(
                    $InvariantCulture,
                    '<rect x="{0:F2}" y="{1:F2}" width="{2:F2}" height="{3:F2}" transform="rotate({4:F2} {5:F2} {6:F2})" class="{7}"><title>{8}</title></rect>',
                    $rx, $ry, $w, $h, $yawDeg, $cx, $cy, $class, (Escape-Xml $modelName)
                ))
            }

            if ($null -ne $item.geometry.cylinder) {
                $radius = Parse-DoubleInvariant ([string]$item.geometry.cylinder.radius)
                $r = $radius / ($MaxX - $MinX) * $script:PlotWidth
                $objectsSvg.Add([string]::Format(
                    $InvariantCulture,
                    '<circle cx="{0:F2}" cy="{1:F2}" r="{2:F2}" class="pillar"><title>{3}</title></circle>',
                    $cx, $cy, $r, (Escape-Xml $modelName)
                ))
            }
        }
    }
}

$trajectoryRows = Import-Csv -LiteralPath $TrajectoryCsv
if ($trajectoryRows.Count -lt 2) {
    throw "Trajectory CSV has too few points: $TrajectoryCsv"
}

$trajectoryPoints = New-Object System.Collections.Generic.List[object]
foreach ($row in $trajectoryRows) {
    $trajectoryPoints.Add([pscustomobject]@{
        x = $StartX + (Parse-DoubleInvariant $row.x_m)
        y = $StartY + (Parse-DoubleInvariant $row.y_m)
    })
}

$polyline = ($trajectoryPoints | ForEach-Object {
    [string]::Format($InvariantCulture, "{0:F2},{1:F2}", (Convert-X $_.x), (Convert-Y $_.y))
}) -join " "

$start = $trajectoryPoints[0]
$finish = $trajectoryPoints[$trajectoryPoints.Count - 1]
$startPx = Convert-X $start.x
$startPy = Convert-Y $start.y
$finishPx = Convert-X $finish.x
$finishPy = Convert-Y $finish.y

$distance = 0.0
for ($i = 1; $i -lt $trajectoryPoints.Count; $i++) {
    $distance += [Math]::Sqrt(
        [Math]::Pow($trajectoryPoints[$i].x - $trajectoryPoints[$i - 1].x, 2) +
        [Math]::Pow($trajectoryPoints[$i].y - $trajectoryPoints[$i - 1].y, 2)
    )
}

$gridSvg = New-Object System.Collections.Generic.List[string]
for ($v = -10; $v -le 10; $v += 2) {
    $gx = Convert-X $v
    $gy = Convert-Y $v
    $gridSvg.Add([string]::Format($InvariantCulture, '<line x1="{0:F2}" y1="{1}" x2="{0:F2}" y2="{2}" class="grid"/>', $gx, $script:Margin, ($script:Height - $script:Margin)))
    $gridSvg.Add([string]::Format($InvariantCulture, '<line x1="{0}" y1="{1:F2}" x2="{2}" y2="{1:F2}" class="grid"/>', $script:Margin, $gy, ($script:Width - $script:Margin)))
}

$objectsText = $objectsSvg -join "`n    "
$gridText = $gridSvg -join "`n    "
$pathLengthText = [string]::Format($InvariantCulture, "{0:F2}", $distance)
$startText = [string]::Format($InvariantCulture, "start ({0:F1}; {1:F1})", $start.x, $start.y)
$finishText = [string]::Format($InvariantCulture, "finish ({0:F1}; {1:F1})", $finish.x, $finish.y)

$svg = @"
<svg xmlns="http://www.w3.org/2000/svg" width="$script:Width" height="$script:Height" viewBox="0 0 $script:Width $script:Height">
  <style>
    .bg { fill: #ffffff; }
    .floor { fill: #f6f8fa; stroke: #24292f; stroke-width: 2; }
    .grid { stroke: #d8dee6; stroke-width: 1; }
    .axis { stroke: #8c959f; stroke-width: 1.5; }
    .wall { fill: #9aa4b2; stroke: #5f6b7a; stroke-width: 1.5; }
    .crate { fill: #9a6848; stroke: #65412e; stroke-width: 1.5; }
    .pillar { fill: #6b7280; stroke: #3d444d; stroke-width: 1.5; }
    .start-zone { fill: #c7f0d2; stroke: #1a7f37; stroke-width: 2; }
    .trajectory { fill: none; stroke: #d1242f; stroke-width: 7; stroke-linejoin: round; stroke-linecap: round; }
    .trajectory-shadow { fill: none; stroke: #ffffff; stroke-width: 12; stroke-linejoin: round; stroke-linecap: round; opacity: 0.95; }
    .start-point { fill: #1a7f37; stroke: #ffffff; stroke-width: 3; }
    .finish-point { fill: #d1242f; stroke: #ffffff; stroke-width: 3; }
    .title { fill: #24292f; font-family: Arial, sans-serif; font-size: 28px; font-weight: 700; }
    .label { fill: #24292f; font-family: Arial, sans-serif; font-size: 19px; }
    .muted { fill: #57606a; font-family: Arial, sans-serif; font-size: 17px; }
    .legend-box { fill: #ffffff; stroke: #d0d7de; stroke-width: 1.5; }
  </style>
  <rect class="bg" x="0" y="0" width="$script:Width" height="$script:Height"/>
  <text class="title" x="70" y="38">Top-down Gazebo map with robot trajectory</text>
  <text class="muted" x="70" y="64">world: slam_room, trajectory source: /odom, path length: $pathLengthText m</text>
  <rect class="floor" x="$script:Margin" y="$script:Margin" width="$script:PlotWidth" height="$script:PlotHeight"/>
  <g>
    $gridText
    <line x1="$(Convert-X 0)" y1="$script:Margin" x2="$(Convert-X 0)" y2="$($script:Height - $script:Margin)" class="axis"/>
    <line x1="$script:Margin" y1="$(Convert-Y 0)" x2="$($script:Width - $script:Margin)" y2="$(Convert-Y 0)" class="axis"/>
    $objectsText
    <polyline points="$polyline" class="trajectory-shadow"/>
    <polyline points="$polyline" class="trajectory"/>
    <circle cx="$([string]::Format($InvariantCulture, "{0:F2}", $startPx))" cy="$([string]::Format($InvariantCulture, "{0:F2}", $startPy))" r="12" class="start-point"/>
    <circle cx="$([string]::Format($InvariantCulture, "{0:F2}", $finishPx))" cy="$([string]::Format($InvariantCulture, "{0:F2}", $finishPy))" r="12" class="finish-point"/>
    <text class="label" x="$([string]::Format($InvariantCulture, "{0:F2}", $startPx + 16))" y="$([string]::Format($InvariantCulture, "{0:F2}", $startPy - 12))">$startText</text>
    <text class="label" x="$([string]::Format($InvariantCulture, "{0:F2}", $finishPx + 16))" y="$([string]::Format($InvariantCulture, "{0:F2}", $finishPy - 12))">$finishText</text>
  </g>
  <g transform="translate(815, 86)">
    <rect class="legend-box" x="0" y="0" width="305" height="154" rx="6"/>
    <rect x="18" y="20" width="30" height="16" class="wall"/><text class="label" x="60" y="35">walls / partitions</text>
    <rect x="18" y="54" width="30" height="16" class="crate"/><text class="label" x="60" y="69">boxes</text>
    <circle cx="33" cy="98" r="10" class="pillar"/><text class="label" x="60" y="104">columns</text>
    <line x1="18" y1="130" x2="48" y2="130" class="trajectory"/><text class="label" x="60" y="136">robot trajectory</text>
  </g>
</svg>
"@

$svg | Set-Content -LiteralPath $OutPath -Encoding UTF8
Write-Host "Saved top-down trajectory map: $OutPath"
