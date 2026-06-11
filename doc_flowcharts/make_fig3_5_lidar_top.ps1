Add-Type -AssemblyName System.Drawing

$OutDir = 'D:\lidar\doc_flowcharts'
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
$path = Join-Path $OutDir 'fig3_5_lidar_top_view.png'

$bmp = [System.Drawing.Bitmap]::new(1400, 900)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
$g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAliasGridFit
$g.Clear([System.Drawing.Color]::White)

$font = [System.Drawing.Font]::new('Times New Roman', 26, [System.Drawing.FontStyle]::Regular, [System.Drawing.GraphicsUnit]::Pixel)
$small = [System.Drawing.Font]::new('Times New Roman', 22, [System.Drawing.FontStyle]::Regular, [System.Drawing.GraphicsUnit]::Pixel)
$title = [System.Drawing.Font]::new('Times New Roman', 34, [System.Drawing.FontStyle]::Regular, [System.Drawing.GraphicsUnit]::Pixel)
$pen = [System.Drawing.Pen]::new([System.Drawing.Color]::Black, 3)
$thin = [System.Drawing.Pen]::new([System.Drawing.Color]::FromArgb(80, 80, 80), 2)
$blue = [System.Drawing.Pen]::new([System.Drawing.Color]::FromArgb(0, 90, 210), 3)
$blueDash = [System.Drawing.Pen]::new([System.Drawing.Color]::FromArgb(0, 110, 230), 2)
$blueDash.DashStyle = [System.Drawing.Drawing2D.DashStyle]::Dash
$scanBrush = [System.Drawing.SolidBrush]::new([System.Drawing.Color]::FromArgb(28, 0, 110, 230))
$bodyBrush = [System.Drawing.SolidBrush]::new([System.Drawing.Color]::FromArgb(232, 238, 246))
$wheelBrush = [System.Drawing.SolidBrush]::new([System.Drawing.Color]::FromArgb(55, 55, 55))
$lidarBrush = [System.Drawing.SolidBrush]::new([System.Drawing.Color]::FromArgb(30, 30, 30))

function CenterText($g, $text, $font, $x, $y, $w, $h) {
  $sf = [System.Drawing.StringFormat]::new()
  $sf.Alignment = 'Center'
  $sf.LineAlignment = 'Center'
  $g.DrawString($text, $font, [System.Drawing.Brushes]::Black, [System.Drawing.RectangleF]::new([single]$x, [single]$y, [single]$w, [single]$h), $sf)
}

function Draw-Arrow($g, $pen, $x1, $y1, $x2, $y2) {
  $g.DrawLine($pen, [single]$x1, [single]$y1, [single]$x2, [single]$y2)
  $angle = [Math]::Atan2(($y2 - $y1), ($x2 - $x1))
  $len = 16
  $a1 = $angle + [Math]::PI * 0.82
  $a2 = $angle - [Math]::PI * 0.82
  $pts = @(
    [System.Drawing.PointF]::new([single]$x2, [single]$y2),
    [System.Drawing.PointF]::new([single]($x2 + $len * [Math]::Cos($a1)), [single]($y2 + $len * [Math]::Sin($a1))),
    [System.Drawing.PointF]::new([single]($x2 + $len * [Math]::Cos($a2)), [single]($y2 + $len * [Math]::Sin($a2)))
  )
  $g.FillPolygon([System.Drawing.Brushes]::Black, $pts)
}

CenterText $g 'Вид сверху: расположение лидара на корпусе робота' $title 0 25 1400 55

$cx = 700
$cy = 450

# Scan plane
$g.FillEllipse($scanBrush, 290, 90, 820, 820)
$g.DrawEllipse($blueDash, 290, 90, 820, 820)
for ($i = 0; $i -lt 360; $i += 30) {
  $rad = $i * [Math]::PI / 180
  $x2 = $cx + 385 * [Math]::Cos($rad)
  $y2 = $cy + 385 * [Math]::Sin($rad)
  $g.DrawLine($blueDash, [single]$cx, [single]$cy, [single]$x2, [single]$y2)
}
CenterText $g 'круговая зона сканирования' $small 520 835 360 35

# Robot body
$body = [System.Drawing.RectangleF]::new(500, 290, 400, 320)
$g.FillRectangle($bodyBrush, $body)
$g.DrawRectangle($pen, 500, 290, 400, 320)

# Wheels
$g.FillRectangle($wheelBrush, 440, 330, 55, 240)
$g.FillRectangle($wheelBrush, 905, 330, 55, 240)
$g.DrawRectangle($pen, 440, 330, 55, 240)
$g.DrawRectangle($pen, 905, 330, 55, 240)
CenterText $g 'левое колесо' $small 315 420 120 40
CenterText $g 'правое колесо' $small 970 420 135 40

# Body labels
CenterText $g 'корпус робота' $font 570 350 260 40
$g.DrawLine($thin, 700, 290, 700, 610)
CenterText $g 'продольная ось корпуса' $small 540 625 320 35

# Lidar
$g.FillEllipse($lidarBrush, 660, 410, 80, 80)
$g.DrawEllipse($pen, 660, 410, 80, 80)
$sfLidar = [System.Drawing.StringFormat]::new()
$sfLidar.Alignment = 'Center'
$sfLidar.LineAlignment = 'Center'
$g.DrawString('LiDAR', $small, [System.Drawing.Brushes]::White, [System.Drawing.RectangleF]::new(656, 432, 88, 35), $sfLidar)
Draw-Arrow $g $thin 545 210 678 420
CenterText $g 'датчик установлен над осью корпуса' $small 330 165 370 45

# Sensor frame axes
Draw-Arrow $g $pen 700 450 700 250
Draw-Arrow $g $pen 700 450 515 450
CenterText $g 'X датчика' $small 725 235 110 35
CenterText $g 'Y датчика' $small 500 465 110 35

# Forward direction
Draw-Arrow $g $blue 700 710 700 610
CenterText $g 'направление движения' $small 585 730 230 35

$bmp.Save($path, [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose()
$bmp.Dispose()

Get-Item $path | Select-Object FullName, Length, LastWriteTime
