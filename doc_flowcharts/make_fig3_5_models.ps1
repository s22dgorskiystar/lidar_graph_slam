Add-Type -AssemblyName System.Drawing
$OutDir = 'D:\lidar\doc_flowcharts'
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null

function New-Canvas($path, $w, $h) {
  $bmp = [System.Drawing.Bitmap]::new($w,$h)
  $g = [System.Drawing.Graphics]::FromImage($bmp)
  $g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
  $g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAliasGridFit
  return @($bmp,$g)
}
function Draw-Arrow($g,$pen,$x1,$y1,$x2,$y2) {
  $g.DrawLine($pen,[single]$x1,[single]$y1,[single]$x2,[single]$y2)
  $angle=[Math]::Atan2(($y2-$y1),($x2-$x1)); $len=16
  $a1=$angle+[Math]::PI*0.82; $a2=$angle-[Math]::PI*0.82
  $pts=@(
    [System.Drawing.PointF]::new([single]$x2,[single]$y2),
    [System.Drawing.PointF]::new([single]($x2+$len*[Math]::Cos($a1)),[single]($y2+$len*[Math]::Sin($a1))),
    [System.Drawing.PointF]::new([single]($x2+$len*[Math]::Cos($a2)),[single]($y2+$len*[Math]::Sin($a2)))
  )
  $g.FillPolygon([System.Drawing.Brushes]::Black,$pts)
}
function CenterText($g,$text,$font,$brush,$x,$y,$w,$h) {
  $sf=[System.Drawing.StringFormat]::new(); $sf.Alignment='Center'; $sf.LineAlignment='Center'
  $g.DrawString($text,$font,$brush,[System.Drawing.RectangleF]::new([single]$x,[single]$y,[single]$w,[single]$h),$sf)
}
function Box($g,$pen,$brush,$font,$text,$x,$y,$w,$h) {
  $g.FillRectangle($brush,[single]$x,[single]$y,[single]$w,[single]$h)
  $g.DrawRectangle($pen,[single]$x,[single]$y,[single]$w,[single]$h)
  CenterText $g $text $font ([System.Drawing.Brushes]::Black) $x $y $w $h
}

# Kinematic model
$path1 = Join-Path $OutDir 'fig3_5_kinematic_model.png'
$pair=New-Canvas $path1 1200 760; $bmp=$pair[0]; $g=$pair[1]
$g.Clear([System.Drawing.Color]::White)
$font=[System.Drawing.Font]::new('Times New Roman',26,[System.Drawing.FontStyle]::Regular,[System.Drawing.GraphicsUnit]::Pixel)
$small=[System.Drawing.Font]::new('Times New Roman',22,[System.Drawing.FontStyle]::Regular,[System.Drawing.GraphicsUnit]::Pixel)
$title=[System.Drawing.Font]::new('Times New Roman',32,[System.Drawing.FontStyle]::Regular,[System.Drawing.GraphicsUnit]::Pixel)
$pen=[System.Drawing.Pen]::new([System.Drawing.Color]::Black,3)
$dash=[System.Drawing.Pen]::new([System.Drawing.Color]::FromArgb(90,90,90),2); $dash.DashStyle='Dash'
CenterText $g 'Кинематическая модель дифференциального мобильного робота' $title ([System.Drawing.Brushes]::Black) 0 20 1200 45
# robot body
$g.FillRectangle([System.Drawing.SolidBrush]::new([System.Drawing.Color]::FromArgb(238,244,252)), 390,220,420,230)
$g.DrawRectangle($pen,390,220,420,230)
$g.FillEllipse([System.Drawing.SolidBrush]::new([System.Drawing.Color]::FromArgb(60,60,60)),350,250,70,150)
$g.FillEllipse([System.Drawing.SolidBrush]::new([System.Drawing.Color]::FromArgb(60,60,60)),780,250,70,150)
$g.DrawEllipse($pen,350,250,70,150); $g.DrawEllipse($pen,780,250,70,150)
CenterText $g 'левое колесо' $small ([System.Drawing.Brushes]::Black) 250 285 120 55
CenterText $g 'правое колесо' $small ([System.Drawing.Brushes]::Black) 840 285 135 55
CenterText $g 'корпус робота' $font ([System.Drawing.Brushes]::Black) 485 295 230 45
# axes
Draw-Arrow $g $pen 600 335 600 145
Draw-Arrow $g $pen 600 335 820 335
$g.DrawArc($pen,610,255,130,130,210,65)
CenterText $g 'v' $font ([System.Drawing.Brushes]::Black) 625 145 60 35
CenterText $g 'x' $font ([System.Drawing.Brushes]::Black) 820 315 50 35
CenterText $g 'theta' $font ([System.Drawing.Brushes]::Black) 690 265 80 35
# dimensions
$g.DrawLine($dash,385,475,385,585); $g.DrawLine($dash,815,475,815,585)
Draw-Arrow $g $pen 385 545 585 545; Draw-Arrow $g $pen 815 545 615 545
CenterText $g 'B - база между ведущими колесами' $small ([System.Drawing.Brushes]::Black) 405 575 390 35
Draw-Arrow $g $pen 300 405 300 250; CenterText $g 'vL' $font ([System.Drawing.Brushes]::Black) 250 220 70 35
Draw-Arrow $g $pen 900 405 900 250; CenterText $g 'vR' $font ([System.Drawing.Brushes]::Black) 900 220 70 35
CenterText $g 'Обозначения: v - поступательная скорость, theta - угол ориентации' $small ([System.Drawing.Brushes]::Black) 210 640 780 35
$bmp.Save($path1,[System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $bmp.Dispose()

# Drive control structure
$path2 = Join-Path $OutDir 'fig3_5_tau_drive_control.png'
$pair=New-Canvas $path2 1400 760; $bmp=$pair[0]; $g=$pair[1]
$g.Clear([System.Drawing.Color]::White)
$font=[System.Drawing.Font]::new('Times New Roman',25,[System.Drawing.FontStyle]::Regular,[System.Drawing.GraphicsUnit]::Pixel)
$small=[System.Drawing.Font]::new('Times New Roman',21,[System.Drawing.FontStyle]::Regular,[System.Drawing.GraphicsUnit]::Pixel)
$title=[System.Drawing.Font]::new('Times New Roman',32,[System.Drawing.FontStyle]::Regular,[System.Drawing.GraphicsUnit]::Pixel)
$pen=[System.Drawing.Pen]::new([System.Drawing.Color]::Black,3)
$fill=[System.Drawing.SolidBrush]::new([System.Drawing.Color]::White)
CenterText $g 'Структура системы управления приводами робота' $title ([System.Drawing.Brushes]::Black) 0 25 1400 45
# nodes
CenterText $g 'x_r = [x_r; y_r; theta_r]' $small ([System.Drawing.Brushes]::Black) 35 150 260 45
Draw-Arrow $g $pen 230 255 350 255
$g.DrawEllipse($pen,350,215,80,80)
CenterText $g '+' $font ([System.Drawing.Brushes]::Black) 345 205 40 35
CenterText $g '-' $font ([System.Drawing.Brushes]::Black) 392 294 35 35
Draw-Arrow $g $pen 430 255 545 255
CenterText $g 'e = x_r - x' $small ([System.Drawing.Brushes]::Black) 415 150 165 35
Box $g $pen $fill $font 'Контроллер' 545 200 200 110
Draw-Arrow $g $pen 745 255 885 255
CenterText $g 'v = [v_R; v_L]' $small ([System.Drawing.Brushes]::Black) 755 150 160 35
Box $g $pen $fill $font 'Мобильный
робот' 885 200 220 110
Draw-Arrow $g $pen 1105 255 1230 255
CenterText $g 'x = [x; y; theta]' $small ([System.Drawing.Brushes]::Black) 1190 150 180 40
# feedback
$g.DrawLine($pen,1165,255,1165,545)
Draw-Arrow $g $pen 1165 545 825 545
Box $g $pen $fill $font 'Навигационная
система' 595 490 230 110
Draw-Arrow $g $pen 595 545 390 545
$g.DrawLine($pen,390,545,390,320)
Draw-Arrow $g $pen 390 320 390 295
$bmp.Save($path2,[System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $bmp.Dispose()

Get-ChildItem $OutDir\fig3_5_*.png | Select-Object FullName,Length


