Add-Type -AssemblyName System.Drawing

$OutDir = 'D:\lidar\doc_flowcharts'
$Path = Join-Path $OutDir 'fig3_0_setup_flow.png'
$fontFamily = 'Times New Roman'

$steps = @(
  @{Type='term'; Text='Начало'},
  @{Type='io'; Text='Установка Ubuntu 22.04 и подготовка рабочей папки проекта'},
  @{Type='io'; Text='Установка ROS 2 и пакетов для обмена данными с Gazebo'},
  @{Type='io'; Text='Создание рабочего пространства и размещение пакета робота'},
  @{Type='io'; Text='Добавление модели робота, сцен, параметров лидара и одометрии'},
  @{Type='io'; Text='Настройка запуска симуляции, движения и построения карты'},
  @{Type='io'; Text='Проверка обмена сообщениями и сохранения результатов'},
  @{Type='term'; Text='Конец'}
)

function Wrap-Text($g, $text, $font, $maxWidth) {
  $words = $text -split ' '
  $lines = New-Object System.Collections.Generic.List[string]
  $line = ''
  foreach ($word in $words) {
    $candidate = if ($line.Length -eq 0) { $word } else { "$line $word" }
    if ($g.MeasureString($candidate, $font).Width -le $maxWidth) {
      $line = $candidate
    } else {
      if ($line.Length -gt 0) { $lines.Add($line) }
      $line = $word
    }
  }
  if ($line.Length -gt 0) { $lines.Add($line) }
  return [string]::Join("`n", $lines.ToArray())
}

function Draw-Arrow($g, $x, $y1, $y2, $pen) {
  $g.DrawLine($pen, $x, $y1, $x, $y2 - 12)
  $pts = @(
    [System.Drawing.PointF]::new($x, $y2),
    [System.Drawing.PointF]::new($x - 8, $y2 - 14),
    [System.Drawing.PointF]::new($x + 8, $y2 - 14)
  )
  $g.FillPolygon([System.Drawing.Brushes]::Black, $pts)
}

$w = 1200
$blockH = 88
$gap = 38
$top = 40
$bottom = 40
$h = $top + $bottom + ($steps.Count * $blockH) + (($steps.Count - 1) * $gap)

$bmp = New-Object System.Drawing.Bitmap($w, $h)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
$g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAliasGridFit
$g.Clear([System.Drawing.Color]::White)

$font = New-Object System.Drawing.Font($fontFamily, 26, [System.Drawing.FontStyle]::Regular, [System.Drawing.GraphicsUnit]::Pixel)
$pen = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(30,30,30), 3)
$arrowPen = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(30,30,30), 3)
$fill = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(245,248,252))
$termFill = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(248,248,248))
$textBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(20,20,20))
$sf = New-Object System.Drawing.StringFormat
$sf.Alignment = [System.Drawing.StringAlignment]::Center
$sf.LineAlignment = [System.Drawing.StringAlignment]::Center

$blockW = 820
$x0 = [int](($w - $blockW) / 2)
$cx = [int]($w / 2)
$y = $top

foreach ($step in $steps) {
  if ($step.Type -eq 'term') {
    $rect = [System.Drawing.RectangleF]::new([single]($x0 + 90), [single]$y, [single]($blockW - 180), [single]$blockH)
    $g.FillEllipse($termFill, $rect)
    $g.DrawEllipse($pen, $rect)
    $textRect = $rect
  } else {
    $skew = 55
    $pts = @(
      [System.Drawing.PointF]::new([single]($x0 + $skew), [single]$y),
      [System.Drawing.PointF]::new([single]($x0 + $blockW), [single]$y),
      [System.Drawing.PointF]::new([single]($x0 + $blockW - $skew), [single]($y + $blockH)),
      [System.Drawing.PointF]::new([single]$x0, [single]($y + $blockH))
    )
    $g.FillPolygon($fill, $pts)
    $g.DrawPolygon($pen, $pts)
    $textRect = [System.Drawing.RectangleF]::new([single]($x0 + 75), [single]($y + 6), [single]($blockW - 150), [single]($blockH - 12))
  }

  $wrapped = Wrap-Text $g $step.Text $font ($textRect.Width - 15)
  $g.DrawString($wrapped, $font, $textBrush, $textRect, $sf)

  $nextY = $y + $blockH + $gap
  if ($step -ne $steps[-1]) {
    Draw-Arrow $g $cx ($y + $blockH + 5) ($nextY - 8) $arrowPen
  }
  $y = $nextY
}

$bmp.Save($Path, [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose()
$bmp.Dispose()
Write-Output $Path
