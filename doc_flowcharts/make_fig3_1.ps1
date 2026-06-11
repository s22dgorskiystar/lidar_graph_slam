Add-Type -AssemblyName System.Drawing
$OutDir = 'D:\lidar\doc_flowcharts'
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
$path = Join-Path $OutDir 'fig3_1_system_structure.png'
$w = 1500
$h = 920
$bmp = [System.Drawing.Bitmap]::new($w, $h)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
$g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAliasGridFit
$g.Clear([System.Drawing.Color]::White)

$font = [System.Drawing.Font]::new('Times New Roman', 28, [System.Drawing.FontStyle]::Regular, [System.Drawing.GraphicsUnit]::Pixel)
$small = [System.Drawing.Font]::new('Times New Roman', 24, [System.Drawing.FontStyle]::Regular, [System.Drawing.GraphicsUnit]::Pixel)
$titleFont = [System.Drawing.Font]::new('Times New Roman', 32, [System.Drawing.FontStyle]::Regular, [System.Drawing.GraphicsUnit]::Pixel)
$pen = [System.Drawing.Pen]::new([System.Drawing.Color]::FromArgb(25,25,25), 3)
$arrowPen = [System.Drawing.Pen]::new([System.Drawing.Color]::FromArgb(25,25,25), 3)
$fillMain = [System.Drawing.SolidBrush]::new([System.Drawing.Color]::FromArgb(238,244,252))
$fillSensor = [System.Drawing.SolidBrush]::new([System.Drawing.Color]::FromArgb(244,248,242))
$fillResult = [System.Drawing.SolidBrush]::new([System.Drawing.Color]::FromArgb(250,246,235))
$fillCtrl = [System.Drawing.SolidBrush]::new([System.Drawing.Color]::FromArgb(245,242,250))
$textBrush = [System.Drawing.SolidBrush]::new([System.Drawing.Color]::FromArgb(15,15,15))
$sf = [System.Drawing.StringFormat]::new()
$sf.Alignment = [System.Drawing.StringAlignment]::Center
$sf.LineAlignment = [System.Drawing.StringAlignment]::Center

function Wrap-Text($g, $text, $font, $maxWidth) {
  $words = $text -split ' '
  $lines = [System.Collections.Generic.List[string]]::new()
  $line = ''
  foreach ($word in $words) {
    $candidate = if ($line.Length -eq 0) { $word } else { "$line $word" }
    if ($g.MeasureString($candidate, $font).Width -le $maxWidth) { $line = $candidate }
    else { if ($line.Length -gt 0) { $lines.Add($line) }; $line = $word }
  }
  if ($line.Length -gt 0) { $lines.Add($line) }
  return [string]::Join("`n", $lines.ToArray())
}
function Draw-Box($x, $y, $bw, $bh, $text, $brush, $fontToUse) {
  $rect = [System.Drawing.RectangleF]::new([single]$x,[single]$y,[single]$bw,[single]$bh)
  $g.FillRectangle($brush, $rect)
  $g.DrawRectangle($pen, [single]$x,[single]$y,[single]$bw,[single]$bh)
  $wrapped = Wrap-Text $g $text $fontToUse ($bw - 30)
  $g.DrawString($wrapped, $fontToUse, $textBrush, $rect, $sf)
}
function Draw-Arrow($x1,$y1,$x2,$y2) {
  $g.DrawLine($arrowPen, [single]$x1,[single]$y1,[single]$x2,[single]$y2)
  $angle = [Math]::Atan2(($y2-$y1),($x2-$x1))
  $len = 18
  $a1 = $angle + [Math]::PI * 0.82
  $a2 = $angle - [Math]::PI * 0.82
  $p1 = [System.Drawing.PointF]::new([single]$x2,[single]$y2)
  $p2 = [System.Drawing.PointF]::new([single]($x2 + $len * [Math]::Cos($a1)), [single]($y2 + $len * [Math]::Sin($a1)))
  $p3 = [System.Drawing.PointF]::new([single]($x2 + $len * [Math]::Cos($a2)), [single]($y2 + $len * [Math]::Sin($a2)))
  $g.FillPolygon([System.Drawing.Brushes]::Black, @($p1,$p2,$p3))
}
function Draw-Label($text,$x,$y,$ww,$hh) {
  $rect = [System.Drawing.RectangleF]::new([single]$x,[single]$y,[single]$ww,[single]$hh)
  $g.DrawString($text, $small, $textBrush, $rect, $sf)
}

$g.DrawString('Обобщенная структура информационно-управляющей системы', $titleFont, $textBrush, [System.Drawing.RectangleF]::new(0,20,$w,50), $sf)

Draw-Box 60 130 250 105 'Виртуальная сцена Gazebo' $fillMain $font
Draw-Box 390 130 250 105 'Модель мобильного робота' $fillMain $font
Draw-Box 720 80 250 105 'Лазерный дальномер' $fillSensor $font
Draw-Box 720 220 250 105 'Одометрия робота' $fillSensor $font
Draw-Box 1050 130 330 105 'ROS 2: прием и синхронизация данных' $fillMain $font

Draw-Box 390 430 250 105 'Модуль управления движением' $fillCtrl $font
Draw-Box 720 410 270 135 'Алгоритм локализации и построения карты' $fillMain $small
Draw-Box 1050 390 330 90 'Карта занятости помещения' $fillResult $font
Draw-Box 1050 555 330 90 'Траектория и экспериментальные данные' $fillResult $font

Draw-Arrow 310 182 390 182
Draw-Arrow 640 182 720 132
Draw-Arrow 640 182 720 272
Draw-Arrow 970 132 1050 182
Draw-Arrow 970 272 1050 182
Draw-Arrow 1215 235 1215 390
Draw-Arrow 1050 435 990 477
Draw-Arrow 640 482 720 477
Draw-Arrow 990 477 1050 435
Draw-Arrow 990 477 1050 600
Draw-Arrow 390 482 310 235

Draw-Label 'геометрия сцены и физика движения' 85 250 420 40
Draw-Label 'сканы и оценка перемещения' 720 335 540 40
Draw-Label 'команды скорости' 315 365 350 40
Draw-Label 'карта и положение используются для анализа результата' 800 665 560 55

$bmp.Save($path, [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose(); $bmp.Dispose()
Write-Output $path
