from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import math
import textwrap

OUT = Path(r"D:\lidar")


def font(size, bold=False):
    names = [
        r"C:\Windows\Fonts\timesbd.ttf" if bold else r"C:\Windows\Fonts\times.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
    ]
    for name in names:
        p = Path(name)
        if p.exists():
            return ImageFont.truetype(str(p), size=size)
    return ImageFont.load_default()


FONT = font(34)
SMALL = font(28)


def wrap_label(text, max_chars=28):
    lines = []
    for part in text.split("\n"):
        lines.extend(textwrap.wrap(part, width=max_chars) or [""])
    return "\n".join(lines)


def text_size(draw, text, fnt):
    box = draw.multiline_textbbox((0, 0), text, font=fnt, spacing=8, align="center")
    return box[2] - box[0], box[3] - box[1]


def draw_centered(draw, box, text, fnt=FONT):
    x1, y1, x2, y2 = box
    text = wrap_label(text)
    tw, th = text_size(draw, text, fnt)
    draw.multiline_text(
        ((x1 + x2 - tw) / 2, (y1 + y2 - th) / 2 - 2),
        text,
        fill=(20, 20, 20),
        font=fnt,
        spacing=8,
        align="center",
    )


def arrow(draw, start, end, label=None, label_shift=(0, 0)):
    x1, y1 = start
    x2, y2 = end
    draw.line((x1, y1, x2, y2), fill=(20, 20, 20), width=4)
    ang = math.atan2(y2 - y1, x2 - x1)
    length = 18
    spread = math.radians(28)
    p1 = (x2 - length * math.cos(ang - spread), y2 - length * math.sin(ang - spread))
    p2 = (x2 - length * math.cos(ang + spread), y2 - length * math.sin(ang + spread))
    draw.polygon([end, p1, p2], fill=(20, 20, 20))
    if label:
        mx, my = (x1 + x2) / 2 + label_shift[0], (y1 + y2) / 2 + label_shift[1]
        draw.text((mx, my), label, fill=(20, 20, 20), font=SMALL, anchor="mm")


def shape_box(center_x, top, kind, text, draw, w=620, h=120):
    x1 = center_x - w // 2
    y1 = top
    x2 = center_x + w // 2
    y2 = top + h
    fill = (250, 250, 250)
    outline = (25, 25, 25)

    if kind == "start_end":
        draw.ellipse((x1, y1, x2, y2), fill=fill, outline=outline, width=4)
    elif kind == "io":
        slant = 55
        pts = [(x1 + slant, y1), (x2, y1), (x2 - slant, y2), (x1, y2)]
        draw.polygon(pts, fill=fill, outline=outline)
        draw.line([pts[-1], pts[0]], fill=outline, width=4)
        for i in range(len(pts) - 1):
            draw.line([pts[i], pts[i + 1]], fill=outline, width=4)
    elif kind == "decision":
        pts = [(center_x, y1), (x2, y1 + h // 2), (center_x, y2), (x1, y1 + h // 2)]
        draw.polygon(pts, fill=fill, outline=outline)
        for i in range(len(pts)):
            draw.line([pts[i], pts[(i + 1) % len(pts)]], fill=outline, width=4)
    else:
        draw.rectangle((x1, y1, x2, y2), fill=fill, outline=outline, width=4)

    draw_centered(draw, (x1 + 16, y1 + 8, x2 - 16, y2 - 8), text)
    return (x1, y1, x2, y2)


def route_branch(draw, boxes, a, b, side, label=None, start_side=None, end_side=None):
    ba, bb = boxes[a], boxes[b]
    if side == "right":
        x = max(ba[2], bb[2]) + 130
        start = (ba[2], (ba[1] + ba[3]) // 2) if start_side != "bottom" else ((ba[0] + ba[2]) // 2, ba[3])
        end = (bb[2], (bb[1] + bb[3]) // 2) if end_side != "top" else ((bb[0] + bb[2]) // 2, bb[1])
    else:
        x = min(ba[0], bb[0]) - 130
        start = (ba[0], (ba[1] + ba[3]) // 2) if start_side != "bottom" else ((ba[0] + ba[2]) // 2, ba[3])
        end = (bb[0], (bb[1] + bb[3]) // 2) if end_side != "top" else ((bb[0] + bb[2]) // 2, bb[1])
    pts = [start, (x, start[1]), (x, end[1]), end]
    for p, q in zip(pts, pts[1:]):
        draw.line((*p, *q), fill=(20, 20, 20), width=4)
    prev = pts[-2]
    ang = math.atan2(end[1] - prev[1], end[0] - prev[0])
    length = 18
    spread = math.radians(28)
    p1 = (end[0] - length * math.cos(ang - spread), end[1] - length * math.sin(ang - spread))
    p2 = (end[0] - length * math.cos(ang + spread), end[1] - length * math.sin(ang + spread))
    draw.polygon([end, p1, p2], fill=(20, 20, 20))
    if label:
        draw.text((pts[1][0], pts[1][1] - 24), label, fill=(20, 20, 20), font=SMALL, anchor="mm")


def flowchart(filename, nodes, edges=None, branches=None):
    W = 1500
    margin = 90
    gap = 56
    tops = []
    y = margin
    for _, _, h in nodes:
        tops.append(y)
        y += h + gap
    H = y + margin - gap
    im = Image.new("RGB", (W, H), "white")
    draw = ImageDraw.Draw(im)
    cx = W // 2
    boxes = []
    for (kind, text, h), top in zip(nodes, tops):
        w = 720 if len(text) > 48 else 620
        if kind == "decision":
            w = 760
            h = max(h, 150)
        boxes.append(shape_box(cx, top, kind, text, draw, w=w, h=h))

    if edges is None:
        edges = [(i, i + 1, None) for i in range(len(nodes) - 1)]
    for a, b, label in edges:
        ba, bb = boxes[a], boxes[b]
        start = ((ba[0] + ba[2]) // 2, ba[3])
        end = ((bb[0] + bb[2]) // 2, bb[1])
        arrow(draw, start, end, label=label, label_shift=(55, 0) if label else (0, 0))

    if branches:
        for br in branches:
            route_branch(draw, boxes, *br)

    path = OUT / filename
    im.save(path, "PNG")
    print(path)


def main():
    flowchart(
        "flowchart_2_1_system.png",
        [
            ("start_end", "Начало", 110),
            ("io", "Чтение данных лидара, одометрии и параметров маршрута", 130),
            ("process", "Предварительная обработка входных данных", 120),
            ("process", "Выполнение алгоритма движения робота", 120),
            ("process", "Оценка положения робота", 120),
            ("process", "Обновление карты помещения", 120),
            ("io", "Запись карты, траектории и метрик", 120),
            ("decision", "Работа завершена?", 160),
            ("start_end", "Конец", 110),
        ],
        edges=[(0,1,None),(1,2,None),(2,3,None),(3,4,None),(4,5,None),(5,6,None),(6,7,None),(7,8,"да")],
        branches=[(7, 1, "right", "нет", None, None)],
    )

    flowchart(
        "flowchart_2_2_motion.png",
        [
            ("start_end", "Начало", 110),
            ("io", "Чтение списка контрольных точек маршрута", 130),
            ("io", "Чтение данных одометрии и лазерного скана", 130),
            ("process", "Оценка текущего положения робота", 120),
            ("decision", "Обнаружена ошибка локализации?", 170),
            ("process", "Коррекция положения по скану и карте", 130),
            ("process", "Выбор активной контрольной точки", 120),
            ("process", "Расчёт ошибки положения относительно цели", 130),
            ("decision", "Контрольная точка достигнута?", 170),
            ("process", "Расчёт линейной и угловой скорости", 130),
            ("io", "Передача команды движения роботу", 120),
            ("process", "Отметка контрольной точки как пройденной", 130),
            ("decision", "Все контрольные точки пройдены?", 170),
            ("start_end", "Конец", 110),
        ],
        edges=[
            (0,1,None),(1,2,None),(2,3,None),(3,4,None),
            (4,5,"да"),(6,7,None),(7,8,None),(8,9,"нет"),
            (9,10,None),(11,12,None),(12,13,"да")
        ],
        branches=[
            (4,6,"right","нет",None,None),
            (5,2,"right",None,None,None),
            (8,11,"right","да",None,None),
            (10,2,"left",None,None,None),
            (12,6,"right","нет",None,None),
        ],
    )

    flowchart(
        "flowchart_2_3_scan.png",
        [
            ("start_end", "Начало", 110),
            ("io", "Чтение положения лидара и параметров сканирования", 130),
            ("process", "Формирование направлений лазерных лучей", 120),
            ("process", "Выпуск лучей в виртуальную сцену", 120),
            ("decision", "Луч встретил препятствие?", 170),
            ("process", "Расчёт расстояния до точки отражения", 120),
            ("process", "Присвоение максимальной дальности", 120),
            ("io", "Запись массива дальностей лазерного скана", 130),
            ("start_end", "Конец", 110),
        ],
        edges=[(0,1,None),(1,2,None),(2,3,None),(3,4,None),(4,5,"да"),(6,7,None),(7,8,None)],
        branches=[(4,6,"right","нет",None,None),(5,7,"left",None,None,None)],
    )

    flowchart(
        "flowchart_2_4_map_update.png",
        [
            ("start_end", "Начало", 110),
            ("io", "Чтение позы робота и лазерного скана", 130),
            ("process", "Преобразование лучей в координаты карты", 120),
            ("process", "Определение ячеек, через которые проходит луч", 130),
            ("process", "Пометка свободных ячеек", 120),
            ("decision", "В конце луча есть препятствие?", 170),
            ("process", "Пометка занятой ячейки", 120),
            ("process", "Сохранение свободной области без препятствия", 130),
            ("process", "Обновление вероятностей занятости", 120),
            ("io", "Сохранение обновлённой карты", 120),
            ("start_end", "Конец", 110),
        ],
        edges=[(0,1,None),(1,2,None),(2,3,None),(3,4,None),(4,5,None),(5,6,"да"),(7,8,None),(8,9,None),(9,10,None)],
        branches=[(5,7,"right","нет",None,None),(6,8,"left",None,None,None)],
    )

    flowchart(
        "flowchart_2_5_modules.png",
        [
            ("start_end", "Начало", 110),
            ("io", "Данные Gazebo: скан, одометрия, время", 130),
            ("process", "Мост передачи данных в ROS 2", 120),
            ("process", "Узел движения формирует команды скорости", 130),
            ("process", "Узел обработки скана передаёт измерения в SLAM", 130),
            ("process", "SLAM уточняет положение и карту", 120),
            ("io", "Запись карты, траектории и результатов оценки", 130),
            ("start_end", "Конец", 110),
        ],
    )

    flowchart(
        "flowchart_3_1_setup.png",
        [
            ("start_end", "Начало", 110),
            ("io", "Чтение требований к среде моделирования", 130),
            ("process", "Установка ROS 2 и Gazebo", 120),
            ("process", "Создание рабочей области проекта", 120),
            ("process", "Добавление модели робота и сцен", 120),
            ("process", "Настройка обмена данными", 120),
            ("process", "Сборка и запуск проекта", 120),
            ("decision", "Среда запускается без ошибок?", 170),
            ("process", "Исправление настроек и зависимостей", 130),
            ("io", "Сохранение рабочей конфигурации", 120),
            ("start_end", "Конец", 110),
        ],
        edges=[(0,1,None),(1,2,None),(2,3,None),(3,4,None),(4,5,None),(5,6,None),(6,7,None),(7,9,"да"),(9,10,None)],
        branches=[(7,8,"right","нет",None,None),(8,6,"right",None,None,None)],
    )

    flowchart(
        "flowchart_4_4_compare.png",
        [
            ("start_end", "Начало", 110),
            ("io", "Чтение SLAM-карты и эталонной карты", 130),
            ("process", "Приведение карт к одному масштабу и сетке", 120),
            ("process", "Выделение занятых и свободных ячеек", 120),
            ("process", "Сопоставление ячеек двух карт", 120),
            ("process", "Подсчёт TP, FP и FN", 120),
            ("process", "Расчёт Precision, Recall, F1-score и IoU", 130),
            ("decision", "Есть грубые геометрические искажения?", 170),
            ("process", "Фиксация проблемных участков карты", 120),
            ("io", "Запись численных метрик и вывода", 120),
            ("start_end", "Конец", 110),
        ],
        edges=[(0,1,None),(1,2,None),(2,3,None),(3,4,None),(4,5,None),(5,6,None),(6,7,None),(7,8,"да"),(8,9,None),(9,10,None)],
        branches=[(7,9,"right","нет",None,None)],
    )


if __name__ == "__main__":
    main()
