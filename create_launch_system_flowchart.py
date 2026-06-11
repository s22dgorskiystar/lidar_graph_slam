from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import math
import textwrap


OUT = Path(r"D:\lidar\launch_system_algorithm_flowchart.png")
W, H = 2400, 3200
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
MAIN = font(32)
SMALL = font(26)


def wrap_text(text, width=31):
    lines = []
    for part in text.split("\n"):
        lines.extend(textwrap.wrap(part, width=width) or [""])
    return "\n".join(lines)


def put_text(draw, box, text, width=31):
    x1, y1, x2, y2 = box
    text = wrap_text(text, width)
    bb = draw.multiline_textbbox((0, 0), text, font=MAIN, spacing=7, align="center")
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    draw.multiline_text(
        ((x1 + x2 - tw) / 2, (y1 + y2 - th) / 2 - 2),
        text,
        font=MAIN,
        fill=TEXT,
        spacing=7,
        align="center",
    )


def shape(draw, cx, y, kind, text, w=720, h=105):
    x1, y1, x2, y2 = cx - w // 2, y, cx + w // 2, y + h
    if kind == "terminal":
        draw.ellipse((x1, y1, x2, y2), fill=FILL_TERMINAL, outline=LINE, width=4)
    elif kind == "io":
        s = 58
        pts = [(x1 + s, y1), (x2, y1), (x2 - s, y2), (x1, y2)]
        draw.polygon(pts, fill=FILL_IO)
        draw.line(pts + [pts[0]], fill=LINE, width=4)
    elif kind == "decision":
        pts = [(cx, y1), (x2, y1 + h // 2), (cx, y2), (x1, y1 + h // 2)]
        draw.polygon(pts, fill=FILL_DECISION)
        draw.line(pts + [pts[0]], fill=LINE, width=4)
    else:
        draw.rectangle((x1, y1, x2, y2), fill=FILL_PROCESS, outline=LINE, width=4)
    put_text(draw, (x1 + 20, y1 + 8, x2 - 20, y2 - 8), text)
    return (x1, y1, x2, y2)


def center_top(box):
    return ((box[0] + box[2]) // 2, box[1])


def center_bottom(box):
    return ((box[0] + box[2]) // 2, box[3])


def center_left(box):
    return (box[0], (box[1] + box[3]) // 2)


def center_right(box):
    return (box[2], (box[1] + box[3]) // 2)


def arrow_head(draw, prev, end):
    angle = math.atan2(end[1] - prev[1], end[0] - prev[0])
    size = 18
    spread = math.radians(28)
    p1 = (end[0] - size * math.cos(angle - spread), end[1] - size * math.sin(angle - spread))
    p2 = (end[0] - size * math.cos(angle + spread), end[1] - size * math.sin(angle + spread))
    draw.polygon([end, p1, p2], fill=LINE)


def draw_label(draw, text, xy):
    x, y = xy
    draw.rectangle((x - 38, y - 20, x + 38, y + 20), fill=BG)
    draw.text((x, y), text, fill=TEXT, font=SMALL, anchor="mm")


def arrow(draw, start, end, label=None, label_shift=(55, 0)):
    draw.line((*start, *end), fill=LINE, width=4)
    arrow_head(draw, start, end)
    if label:
        draw_label(draw, label, ((start[0] + end[0]) / 2 + label_shift[0], (start[1] + end[1]) / 2 + label_shift[1]))


def polyline(draw, pts, label=None, label_xy=None):
    for a, b in zip(pts, pts[1:]):
        draw.line((*a, *b), fill=LINE, width=4)
    arrow_head(draw, pts[-2], pts[-1])
    if label and label_xy:
        draw_label(draw, label, label_xy)


def main():
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    title = "Блок-схема алгоритмического обеспечения системы"
    bb = draw.textbbox((0, 0), title, font=TITLE)
    draw.text(((W - (bb[2] - bb[0])) / 2, 42), title, font=TITLE, fill=TEXT)

    cx = 1050
    y = 130
    gap = 34
    spec = [
        ("terminal", "Начало", 105),
        ("process", "Запуск симуляционной среды", 105),
        ("process", "Загрузка сцены и модели робота", 105),
        ("process", "Запуск программных модулей управления и картографирования", 125),
        ("io", "Чтение параметров маршрута и датчиков", 115),
        ("io", "Получение данных лидара и одометрии", 115),
        ("decision", "Данные поступают корректно?", 145),
        ("process", "Синхронизация и фильтрация измерений", 115),
        ("process", "Оценка текущего положения робота", 115),
        ("decision", "Локализация корректна?", 145),
        ("process", "Обновление карты по лазерному скану", 115),
        ("process", "Выбор текущей точки маршрута", 115),
        ("process", "Расчёт команды движения", 115),
        ("decision", "Движение безопасно?", 145),
        ("io", "Передача команды роботу", 115),
        ("decision", "Точка маршрута достигнута?", 145),
        ("decision", "Все точки маршрута пройдены?", 145),
        ("io", "Запись карты, траектории и результатов", 125),
        ("process", "Остановка робота и завершение симуляции", 115),
        ("terminal", "Конец", 105),
    ]

    boxes = []
    for kind, text, h in spec:
        w = 760 if kind != "decision" else 820
        boxes.append(shape(draw, cx, y, kind, text, w=w, h=h))
        y += h + gap

    for i in range(len(boxes) - 1):
        label = None
        if i in (6, 9, 13):
            label = "да"
        if i in (15, 16):
            label = "да"
        arrow(draw, center_bottom(boxes[i]), center_top(boxes[i + 1]), label)

    # Нет данных: ожидание и повторный опрос датчиков.
    wait_box = shape(draw, 1950, boxes[6][1] - 10, "process", "Ожидание данных или повторная инициализация", w=560, h=130)
    polyline(draw, [center_right(boxes[6]), center_left(wait_box)], "нет", (1185, boxes[6][1] + 45))
    polyline(draw, [center_bottom(wait_box), (1950, wait_box[3] + 35), (2280, wait_box[3] + 35), (2280, boxes[5][1] + 55), center_right(boxes[5])])

    # Ошибка локализации: повторная коррекция и возврат к данным.
    corr_box = shape(draw, 1950, boxes[9][1] - 5, "process", "Коррекция положения по скану и карте", w=560, h=130)
    polyline(draw, [center_right(boxes[9]), center_left(corr_box)], "нет", (1185, boxes[9][1] + 45))
    polyline(draw, [center_bottom(corr_box), (1950, corr_box[3] + 35), (2280, corr_box[3] + 35), (2280, boxes[5][1] + 55), center_right(boxes[5])])

    # Небезопасное движение: пересчёт команды.
    avoid_box = shape(draw, 1950, boxes[13][1] - 5, "process", "Коррекция скорости или обход препятствия", w=560, h=130)
    polyline(draw, [center_right(boxes[13]), center_left(avoid_box)], "нет", (1185, boxes[13][1] + 45))
    polyline(draw, [center_bottom(avoid_box), (1950, avoid_box[3] + 35), (2280, avoid_box[3] + 35), (2280, boxes[12][1] + 55), center_right(boxes[12])])

    # Если точка не достигнута, цикл возвращается к новым измерениям.
    polyline(
        draw,
        [center_left(boxes[15]), (260, (boxes[15][1] + boxes[15][3]) // 2), (260, boxes[5][1] + 55), center_left(boxes[5])],
        "нет",
        (300, boxes[15][1] + 40),
    )

    # Если есть следующая точка, выбирается новая цель.
    polyline(
        draw,
        [center_left(boxes[16]), (170, (boxes[16][1] + boxes[16][3]) // 2), (170, boxes[11][1] + 55), center_left(boxes[11])],
        "нет",
        (210, boxes[16][1] + 40),
    )

    img.save(OUT, "PNG")
    print(OUT)


if __name__ == "__main__":
    main()
