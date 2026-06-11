from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import math
import textwrap


OUT = Path(r"D:\lidar\general_system_structure_flowchart.png")
W, H = 1800, 2300
BG = (255, 255, 255)
LINE = (35, 35, 35)
TEXT = (20, 20, 20)
FILL_TERMINAL = (232, 244, 255)
FILL_IO = (239, 247, 239)
FILL_PROCESS = (248, 248, 248)
FILL_DECISION = (255, 248, 226)


def font(size, bold=False):
    paths = [
        r"C:\Windows\Fonts\timesbd.ttf" if bold else r"C:\Windows\Fonts\times.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
    ]
    for p in paths:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


TITLE = font(50, True)
MAIN = font(34)
SMALL = font(27)


def wrap_text(text, width=31):
    lines = []
    for part in text.split("\n"):
        lines.extend(textwrap.wrap(part, width=width) or [""])
    return "\n".join(lines)


def put_text(draw, box, text):
    x1, y1, x2, y2 = box
    text = wrap_text(text)
    bb = draw.multiline_textbbox((0, 0), text, font=MAIN, spacing=8, align="center")
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    draw.multiline_text(
        ((x1 + x2 - tw) / 2, (y1 + y2 - th) / 2 - 2),
        text,
        font=MAIN,
        fill=TEXT,
        spacing=8,
        align="center",
    )


def shape(draw, cx, y, kind, text, w=760, h=120):
    x1, y1, x2, y2 = cx - w // 2, y, cx + w // 2, y + h
    if kind == "terminal":
        draw.ellipse((x1, y1, x2, y2), fill=FILL_TERMINAL, outline=LINE, width=4)
    elif kind == "io":
        s = 60
        pts = [(x1 + s, y1), (x2, y1), (x2 - s, y2), (x1, y2)]
        draw.polygon(pts, fill=FILL_IO)
        draw.line(pts + [pts[0]], fill=LINE, width=4)
    elif kind == "decision":
        pts = [(cx, y1), (x2, y1 + h // 2), (cx, y2), (x1, y1 + h // 2)]
        draw.polygon(pts, fill=FILL_DECISION)
        draw.line(pts + [pts[0]], fill=LINE, width=4)
    else:
        draw.rectangle((x1, y1, x2, y2), fill=FILL_PROCESS, outline=LINE, width=4)
    put_text(draw, (x1 + 18, y1 + 8, x2 - 18, y2 - 8), text)
    return (x1, y1, x2, y2)


def top(box):
    return ((box[0] + box[2]) // 2, box[1])


def bottom(box):
    return ((box[0] + box[2]) // 2, box[3])


def left(box):
    return (box[0], (box[1] + box[3]) // 2)


def right(box):
    return (box[2], (box[1] + box[3]) // 2)


def arrow_head(draw, prev, end):
    angle = math.atan2(end[1] - prev[1], end[0] - prev[0])
    size = 18
    spread = math.radians(28)
    p1 = (end[0] - size * math.cos(angle - spread), end[1] - size * math.sin(angle - spread))
    p2 = (end[0] - size * math.cos(angle + spread), end[1] - size * math.sin(angle + spread))
    draw.polygon([end, p1, p2], fill=LINE)


def label(draw, text, xy):
    x, y = xy
    draw.rectangle((x - 38, y - 20, x + 38, y + 20), fill=BG)
    draw.text((x, y), text, fill=TEXT, font=SMALL, anchor="mm")


def arrow(draw, start, end, text=None):
    draw.line((*start, *end), fill=LINE, width=4)
    arrow_head(draw, start, end)
    if text:
        label(draw, text, ((start[0] + end[0]) / 2 + 55, (start[1] + end[1]) / 2))


def polyline(draw, points, text=None, text_xy=None):
    for a, b in zip(points, points[1:]):
        draw.line((*a, *b), fill=LINE, width=4)
    arrow_head(draw, points[-2], points[-1])
    if text and text_xy:
        label(draw, text, text_xy)


def main():
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    title = "Блок-схема общей структуры работы системы"
    bb = draw.textbbox((0, 0), title, font=TITLE)
    draw.text(((W - (bb[2] - bb[0])) / 2, 45), title, font=TITLE, fill=TEXT)

    cx = W // 2
    y = 150
    gap = 44
    nodes = [
        ("terminal", "Начало", 110),
        ("process", "Запуск программной среды", 120),
        ("process", "Загрузка сцены и модели робота", 120),
        ("process", "Инициализация датчиков и исполнительных механизмов", 135),
        ("io", "Чтение параметров эксперимента", 120),
        ("io", "Получение данных от модели робота и датчиков", 130),
        ("process", "Передача данных между модулями системы", 120),
        ("process", "Обработка данных и оценка состояния робота", 130),
        ("process", "Формирование управляющего воздействия", 120),
        ("io", "Передача команды на модель робота", 120),
        ("process", "Обновление состояния сцены и визуализации", 130),
        ("decision", "Задача выполнена?", 155),
        ("io", "Сохранение результатов моделирования", 120),
        ("process", "Остановка модулей системы", 120),
        ("terminal", "Конец", 110),
    ]

    boxes = []
    for kind, text, h in nodes:
        w = 820 if kind == "decision" else 780
        boxes.append(shape(draw, cx, y, kind, text, w=w, h=h))
        y += h + gap

    for i in range(len(boxes) - 1):
        text = "да" if i == 11 else None
        arrow(draw, bottom(boxes[i]), top(boxes[i + 1]), text)

    # Если задача не выполнена, система продолжает цикл получения данных и управления.
    polyline(
        draw,
        [left(boxes[11]), (310, (boxes[11][1] + boxes[11][3]) // 2), (310, (boxes[5][1] + boxes[5][3]) // 2), left(boxes[5])],
        "нет",
        (330, boxes[11][1] + 45),
    )

    img.save(OUT, "PNG")
    print(OUT)


if __name__ == "__main__":
    main()
