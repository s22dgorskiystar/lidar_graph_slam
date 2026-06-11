Add-Type -AssemblyName System.Drawing
Add-Type -AssemblyName System.Windows.Forms

$OutDir = 'D:\lidar\doc_flowcharts'
$fontFamily = 'Times New Roman'

$charts = @(
  @{ File='fig2_1.png'; Title='Рисунок 2.1'; Steps=@(
    @{Type='term'; Text='Начало'},
    @{Type='io'; Text='Загрузка параметров сцены, робота и датчиков'},
    @{Type='io'; Text='Инициализация модулей движения, одометрии, лидара и карты'},
    @{Type='io'; Text='Получение текущего положения робота'},
    @{Type='io'; Text='Расчет команды движения по заданному маршруту'},
    @{Type='io'; Text='Формирование лазерного скана'},
    @{Type='io'; Text='Обновление карты по данным скана'},
    @{Type='io'; Text='Запись траектории и промежуточных результатов'},
    @{Type='io'; Text='Проверка завершения маршрута'},
    @{Type='term'; Text='Конец'}
  )},
  @{ File='fig2_2.png'; Title='Рисунок 2.2'; Steps=@(
    @{Type='term'; Text='Начало'},
    @{Type='io'; Text='Загрузка списка контрольных точек маршрута'},
    @{Type='io'; Text='Получение текущего положения робота'},
    @{Type='io'; Text='Выбор следующей контрольной точки'},
    @{Type='io'; Text='Расчет расстояния до цели и угловой ошибки'},
    @{Type='io'; Text='Расчет линейной и угловой скорости'},
    @{Type='io'; Text='Ограничение скорости допустимыми значениями'},
    @{Type='io'; Text='Передача команды движения модели робота'},
    @{Type='io'; Text='Проверка достижения контрольной точки'},
    @{Type='term'; Text='Конец'}
  )},
  @{ File='fig2_3.png'; Title='Рисунок 2.3'; Steps=@(
    @{Type='term'; Text='Начало'},
    @{Type='io'; Text='Получение координат и ориентации робота'},
    @{Type='io'; Text='Определение положения лидара на корпусе робота'},
    @{Type='io'; Text='Задание углового диапазона сканирования'},
    @{Type='io'; Text='Выпуск лучей в заданных направлениях'},
    @{Type='io'; Text='Поиск ближайшего пересечения каждого луча со стенами и объектами'},
    @{Type='io'; Text='Ограничение дальности рабочим диапазоном датчика'},
    @{Type='io'; Text='Добавление погрешности измерения'},
    @{Type='io'; Text='Формирование массива дальностей лазерного скана'},
    @{Type='term'; Text='Конец'}
  )},
  @{ File='fig2_4.png'; Title='Рисунок 2.4'; Steps=@(
    @{Type='term'; Text='Начало'},
    @{Type='io'; Text='Получение текущего положения робота'},
    @{Type='io'; Text='Получение массива дальностей лазерного скана'},
    @{Type='io'; Text='Преобразование лучей из системы координат робота в координаты карты'},
    @{Type='io'; Text='Определение свободных ячеек вдоль каждого луча'},
    @{Type='io'; Text='Определение занятых ячеек в точках препятствий'},
    @{Type='io'; Text='Обновление вероятностей занятости ячеек карты'},
    @{Type='io'; Text='Применение порога для формирования итоговой карты'},
    @{Type='term'; Text='Конец'}
  )},
  @{ File='fig2_5.png'; Title='Рисунок 2.5'; Steps=@(
    @{Type='term'; Text='Начало'},
    @{Type='io'; Text='Получение данных от модуля движения'},
    @{Type='io'; Text='Передача команды скорости модели робота'},
    @{Type='io'; Text='Обновление положения робота и данных одометрии'},
    @{Type='io'; Text='Формирование лазерного скана по текущему положению робота'},
    @{Type='io'; Text='Передача скана и одометрии в алгоритм построения карты'},
    @{Type='io'; Text='Обновление карты занятости и сохранение траектории'},
    @{Type='io'; Text='Сохранение результатов эксперимента'},
    @{Type='term'; Text='Конец'}
  )}
)

function Wrap-Text($g, $text, $font, $maxWidth) {
  $words = $text -split ' '
  $lines = New-Object System.Collections.Generic.List[string]
  $line = ''
  foreach ($word in $words) {
    $candidate = if ($line.Length -eq 0) { $word } else { "$line $word" }
    if ($g.MeasureString($candidate, $font).Width -le $maxWidth) { $line = $candidate }
    else {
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

function Draw-Chart($chart) {
  $w = 1200
  $count = $chart.Steps.Count
  $blockH = 88
  $gap = 38
  $top = 40
  $bottom = 40
  $h = $top + $bottom + ($count * $blockH) + (($count - 1) * $gap)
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
  foreach ($step in $chart.Steps) {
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
    if ($step -ne $chart.Steps[-1]) { Draw-Arrow $g $cx ($y + $blockH + 5) ($nextY - 8) $arrowPen }
    $y = $nextY
  }
  $path = Join-Path $OutDir $chart.File
  $bmp.Save($path, [System.Drawing.Imaging.ImageFormat]::Png)
  $g.Dispose(); $bmp.Dispose()
  return $path
}

$paths = @()
foreach ($chart in $charts) { $paths += Draw-Chart $chart }
$paths | ForEach-Object { Write-Output $_ }
