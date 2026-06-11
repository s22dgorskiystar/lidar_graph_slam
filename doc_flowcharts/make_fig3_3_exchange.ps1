Add-Type -AssemblyName System.Drawing

$outPath = "D:\lidar\doc_flowcharts\fig3_3_exchange_scheme.png"
$width = 1900
$height = 1050
$bmp = New-Object System.Drawing.Bitmap($width, $height)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
$g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::ClearTypeGridFit

$white = [System.Drawing.Brushes]::White
$black = [System.Drawing.Brushes]::Black
$gray = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(245,245,245))
$blue = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(225,238,250))
$pen = New-Object System.Drawing.Pen([System.Drawing.Color]::Black, 4)
$arrowPen = New-Object System.Drawing.Pen([System.Drawing.Color]::Black, 4)
$arrowCap = New-Object System.Drawing.Drawing2D.AdjustableArrowCap(8, 10)
$arrowPen.CustomEndCap = $arrowCap

$font = New-Object System.Drawing.Font("Times New Roman", 30, [System.Drawing.FontStyle]::Regular)
$smallFont = New-Object System.Drawing.Font("Times New Roman", 24, [System.Drawing.FontStyle]::Regular)
$titleFont = New-Object System.Drawing.Font("Times New Roman", 30, [System.Drawing.FontStyle]::Regular)
$fmt = New-Object System.Drawing.StringFormat
$fmt.Alignment = [System.Drawing.StringAlignment]::Center
$fmt.LineAlignment = [System.Drawing.StringAlignment]::Center

function Draw-Box($x, $y, $w, $h, $text, $brush) {
    $rect = New-Object System.Drawing.RectangleF($x, $y, $w, $h)
    $g.FillRectangle($brush, $rect)
    $g.DrawRectangle($pen, $x, $y, $w, $h)
    $g.DrawString($text, $font, $black, $rect, $fmt)
}

function Draw-SmallBox($x, $y, $w, $h, $text, $brush) {
    $rect = New-Object System.Drawing.RectangleF($x, $y, $w, $h)
    $g.FillRectangle($brush, $rect)
    $g.DrawRectangle($pen, $x, $y, $w, $h)
    $g.DrawString($text, $smallFont, $black, $rect, $fmt)
}

function Draw-Arrow($x1, $y1, $x2, $y2) {
    $g.DrawLine($arrowPen, $x1, $y1, $x2, $y2)
}

function Draw-Label($x, $y, $w, $h, $text) {
    $rect = New-Object System.Drawing.RectangleF($x, $y, $w, $h)
    $g.FillRectangle($white, $rect)
    $g.DrawString($text, $smallFont, $black, $rect, $fmt)
}

$g.FillRectangle($white, 0, 0, $width, $height)

Draw-Box 90 360 300 170 "Gazebo`nмодель робота" $gray
Draw-Box 500 360 350 170 "Мост обмена`nros_gz_bridge" $blue
Draw-Box 970 360 300 170 "Узлы ROS 2" $gray
Draw-Box 1390 360 360 170 "Алгоритм`nпостроения карты" $gray
Draw-SmallBox 1390 690 360 130 "Карта и`nтраектория" $gray
Draw-SmallBox 760 690 390 130 "Управляющий`nузел движения" $blue

Draw-Arrow 390 425 500 425
Draw-Arrow 850 425 970 425
Draw-Arrow 1270 425 1390 425
Draw-Arrow 1570 530 1570 690
Draw-Arrow 955 690 1085 530
Draw-Arrow 760 755 675 530
Draw-Arrow 500 465 390 465

$legend = "Информационный обмен между симулятором, мостом, узлами обработки и управлением"
$legendRect = New-Object System.Drawing.RectangleF(120, 90, 1660, 90)
$g.DrawString($legend, $titleFont, $black, $legendRect, $fmt)

$bmp.Save($outPath, [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose()
$bmp.Dispose()
