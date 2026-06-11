Add-Type -AssemblyName System.Drawing

$outPath = "D:\lidar\doc_flowcharts\fig4_4_compare_slam_map.png"
$width = 1200
$height = 1750
$bmp = New-Object System.Drawing.Bitmap($width, $height)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
$g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::ClearTypeGridFit

$white = [System.Drawing.Brushes]::White
$black = [System.Drawing.Brushes]::Black
$gray = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(246,246,246))
$blue = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(225,238,250))
$pen = New-Object System.Drawing.Pen([System.Drawing.Color]::Black, 4)
$arrowPen = New-Object System.Drawing.Pen([System.Drawing.Color]::Black, 4)
$arrowCap = New-Object System.Drawing.Drawing2D.AdjustableArrowCap(8, 10)
$arrowPen.CustomEndCap = $arrowCap

$font = New-Object System.Drawing.Font("Times New Roman", 34, [System.Drawing.FontStyle]::Regular)
$fmt = New-Object System.Drawing.StringFormat
$fmt.Alignment = [System.Drawing.StringAlignment]::Center
$fmt.LineAlignment = [System.Drawing.StringAlignment]::Center

function Draw-Oval($x, $y, $w, $h, $text) {
    $rect = New-Object System.Drawing.RectangleF($x, $y, $w, $h)
    $g.FillEllipse($gray, $rect)
    $g.DrawEllipse($pen, $rect)
    $g.DrawString($text, $font, $black, $rect, $fmt)
}

function Draw-Step($x, $y, $w, $h, $text) {
    $shift = 45
    $points = @(
        (New-Object System.Drawing.PointF(($x + $shift), $y)),
        (New-Object System.Drawing.PointF(($x + $w), $y)),
        (New-Object System.Drawing.PointF(($x + $w - $shift), ($y + $h))),
        (New-Object System.Drawing.PointF($x, ($y + $h)))
    )
    $g.FillPolygon($gray, $points)
    $g.DrawPolygon($pen, $points)
    $rect = New-Object System.Drawing.RectangleF(($x + 25), $y, ($w - 50), $h)
    $g.DrawString($text, $font, $black, $rect, $fmt)
}

function Draw-Arrow($x1, $y1, $x2, $y2) {
    $g.DrawLine($arrowPen, $x1, $y1, $x2, $y2)
}

$g.FillRectangle($white, 0, 0, $width, $height)

$x = 250
$w = 700
$h = 120
$cx = 600

Draw-Oval $x 70 $w 105 "Начало"
Draw-Arrow $cx 175 $cx 230

Draw-Step $x 230 $w $h "Загрузка`nэталонной карты"
Draw-Arrow $cx 350 $cx 405

Draw-Step $x 405 $w $h "Загрузка`nSLAM-карты"
Draw-Arrow $cx 525 $cx 580

Draw-Step $x 580 $w $h "Приведение карт`nк одному масштабу"
Draw-Arrow $cx 700 $cx 755

Draw-Step $x 755 $w $h "Выделение занятых`nи свободных ячеек"
Draw-Arrow $cx 875 $cx 930

Draw-Step $x 930 $w $h "Сравнение контуров`nи совпадающих ячеек"
Draw-Arrow $cx 1050 $cx 1105

Draw-Step $x 1105 $w $h "Расчёт метрик`nточности карты"
Draw-Arrow $cx 1225 $cx 1280

Draw-Step $x 1280 $w $h "Проверка разрывов,`nискажений и ложных точек"
Draw-Arrow $cx 1400 $cx 1455

Draw-Oval $x 1455 $w 105 "Конец"

$bmp.Save($outPath, [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose()
$bmp.Dispose()
