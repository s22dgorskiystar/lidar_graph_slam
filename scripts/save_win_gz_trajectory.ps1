param(
    [double]$DurationSec = 30.0,
    [string]$OutDir = "D:\lidar\results\trajectory",
    [double]$MinDistance = 0.02,
    [double]$WorldExtent = 10.0,
    [switch]$NoGrid,
    [switch]$NoMap
)

. "$PSScriptRoot\win_gz_common.ps1"

Set-WinGazeboEnv

if (-not (Test-Path -LiteralPath $OutDir)) {
    New-Item -ItemType Directory -Path $OutDir | Out-Null
}

$timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
$rawPath = Join-Path $OutDir "trajectory_$timestamp.raw.txt"
$csvPath = Join-Path $OutDir "trajectory_$timestamp.csv"
$svgPath = Join-Path $OutDir "trajectory_$timestamp.svg"
$InvariantCulture = [System.Globalization.CultureInfo]::InvariantCulture

Write-Host ("Recording /odom for {0:N1} seconds..." -f $DurationSec)
$rawOutput = & $Script:GzTopicExe -e -t /odom -d $DurationSec 2>$null
$rawOutput | Set-Content -LiteralPath $rawPath -Encoding UTF8

$text = $rawOutput -join "`n"
$pattern = "header\s*\{[\s\S]*?stamp\s*\{[\s\S]*?sec:\s*(?<sec>-?\d+)[\s\S]*?nsec:\s*(?<nsec>-?\d+)[\s\S]*?pose\s*\{[\s\S]*?position\s*\{[\s\S]*?x:\s*(?<x>[-+0-9.eE]+)[\s\S]*?y:\s*(?<y>[-+0-9.eE]+)"
$matches = [regex]::Matches($text, $pattern)

$points = New-Object System.Collections.Generic.List[object]
$lastX = $null
$lastY = $null

foreach ($match in $matches) {
    $sec = [double]$match.Groups["sec"].Value
    $nsec = [double]$match.Groups["nsec"].Value
    $x = [double]::Parse($match.Groups["x"].Value, [System.Globalization.CultureInfo]::InvariantCulture)
    $y = [double]::Parse($match.Groups["y"].Value, [System.Globalization.CultureInfo]::InvariantCulture)
    $t = $sec + ($nsec / 1000000000.0)

    $keep = $false
    if ($null -eq $lastX) {
        $keep = $true
    } else {
        $step = [Math]::Sqrt([Math]::Pow($x - $lastX, 2) + [Math]::Pow($y - $lastY, 2))
        if ($step -ge $MinDistance) {
            $keep = $true
        }
    }

    if ($keep) {
        $points.Add([pscustomobject]@{
            t = $t
            x = $x
            y = $y
        })
        $lastX = $x
        $lastY = $y
    }
}

if ($points.Count -lt 2) {
    throw "Not enough odometry points were recorded. Start Gazebo, move the robot during recording, and run this script again."
}

$distance = 0.0
for ($i = 1; $i -lt $points.Count; $i++) {
    $distance += [Math]::Sqrt(
        [Math]::Pow($points[$i].x - $points[$i - 1].x, 2) +
        [Math]::Pow($points[$i].y - $points[$i - 1].y, 2)
    )
}

$csvLines = New-Object System.Collections.Generic.List[string]
$csvLines.Add("index,time_sec,x_m,y_m")
for ($i = 0; $i -lt $points.Count; $i++) {
    $csvLines.Add([string]::Format($InvariantCulture, "{0},{1:F3},{2:F4},{3:F4}", $i, $points[$i].t, $points[$i].x, $points[$i].y))
}
$csvLines | Set-Content -LiteralPath $csvPath -Encoding UTF8

$width = 1200
$height = 900
$margin = 82
$plotWidth = $width - 2 * $margin
$plotHeight = $height - 2 * $margin
$extent = [Math]::Max($WorldExtent, 1.0)

function Convert-X {
    param([double]$X)
    return $margin + (($X + $extent) / (2.0 * $extent)) * $plotWidth
}

function Convert-Y {
    param([double]$Y)
    return $height - $margin - (($Y + $extent) / (2.0 * $extent)) * $plotHeight
}

$polyline = ($points | ForEach-Object {
    "{0:F2},{1:F2}" -f (Convert-X $_.x), (Convert-Y $_.y)
}) -join " "

$start = $points[0]
$finish = $points[$points.Count - 1]
$startX = Convert-X $start.x
$startY = Convert-Y $start.y
$finishX = Convert-X $finish.x
$finishY = Convert-Y $finish.y

$gridSvg = ""
if (-not $NoGrid) {
    $gridLines = New-Object System.Collections.Generic.List[string]
    for ($v = -1 * [int]$extent; $v -le [int]$extent; $v += 2) {
        $gx = Convert-X $v
        $gy = Convert-Y $v
        $gridLines.Add(("<line x1=""{0:F2}"" y1=""{1}"" x2=""{0:F2}"" y2=""{2}"" class=""grid""/>" -f $gx, $margin, ($height - $margin)))
        $gridLines.Add(("<line x1=""{0}"" y1=""{1:F2}"" x2=""{2}"" y2=""{1:F2}"" class=""grid""/>" -f $margin, $gy, ($width - $margin)))
    }
    $gridSvg = $gridLines -join "`n    "
}

$svg = @"
<svg xmlns="http://www.w3.org/2000/svg" width="$width" height="$height" viewBox="0 0 $width $height">
  <style>
    .bg { fill: #ffffff; }
    .frame { fill: none; stroke: #24292f; stroke-width: 2; }
    .grid { stroke: #d8dee6; stroke-width: 1; }
    .axis { stroke: #8c959f; stroke-width: 1.5; }
    .path { fill: none; stroke: #0969da; stroke-width: 6; stroke-linejoin: round; stroke-linecap: round; }
    .start { fill: #1a7f37; stroke: #ffffff; stroke-width: 3; }
    .finish { fill: #cf222e; stroke: #ffffff; stroke-width: 3; }
    .label { fill: #24292f; font-family: Arial, sans-serif; font-size: 28px; font-weight: 600; }
    .small { fill: #57606a; font-family: Arial, sans-serif; font-size: 20px; }
  </style>
  <rect class="bg" x="0" y="0" width="$width" height="$height"/>
  <text class="label" x="$margin" y="44">Robot trajectory from Gazebo odometry</text>
  <text class="small" x="$margin" y="72">points: $($points.Count), path length: $("{0:F2}" -f $distance) m, topic: /odom</text>
  <g>
    $gridSvg
    <line x1="$(Convert-X 0)" y1="$margin" x2="$(Convert-X 0)" y2="$($height - $margin)" class="axis"/>
    <line x1="$margin" y1="$(Convert-Y 0)" x2="$($width - $margin)" y2="$(Convert-Y 0)" class="axis"/>
    <rect x="$margin" y="$margin" width="$plotWidth" height="$plotHeight" class="frame"/>
    <polyline points="$polyline" class="path"/>
    <circle cx="$("{0:F2}" -f $startX)" cy="$("{0:F2}" -f $startY)" r="12" class="start"/>
    <circle cx="$("{0:F2}" -f $finishX)" cy="$("{0:F2}" -f $finishY)" r="12" class="finish"/>
    <text class="small" x="$("{0:F2}" -f ($startX + 16))" y="$("{0:F2}" -f ($startY - 12))">start</text>
    <text class="small" x="$("{0:F2}" -f ($finishX + 16))" y="$("{0:F2}" -f ($finishY - 12))">finish</text>
    <text class="small" x="$($width - $margin - 56)" y="$($height - $margin + 38)">x, m</text>
    <text class="small" x="$($margin - 56)" y="$($margin - 18)">y, m</text>
  </g>
</svg>
"@

$svg | Set-Content -LiteralPath $svgPath -Encoding UTF8

Write-Host "Saved trajectory CSV: $csvPath"
Write-Host "Saved report-ready SVG: $svgPath"
Write-Host ("Recorded {0} filtered points, path length {1:N2} m." -f $points.Count, $distance)

if (-not $NoMap) {
    $mapScript = Join-Path $PSScriptRoot "render_win_gz_trajectory_map.ps1"
    if (Test-Path -LiteralPath $mapScript) {
        & $mapScript -TrajectoryCsv $csvPath
    }
}
