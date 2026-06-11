from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import math
import textwrap


OUT = Path(r"D:\lidar\system_algorithm_flowchart.png")
W, H = 2200, 3000
BG = (255, 255, 255)
LINE = (35, 35, 35)
TEXT = (20, 20, 20)
FILL_START = (232, 244, 255)
FILL_IO = (239, 247, 239)
FILL_PROCESS = (248, 248, 248)
FILL_DECISION = (255, 248, 226)


def load_font(size, bold=False):
    candidates = [
        r"C:\Windows\Fonts\timesbd.ttf" if bold else r"C:\Windows\Fonts\times.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


FONT_TITLE = load_font(52, True)
FONT = load_font(36)
FONT_SMALL = load_font(28)


def wrap(text, width=28):
    lines = []
    for part in text.split("\n"):
        lines.extend(textwrap.wrap(part, width=width) or [""])
    return "\n".join(lines)


def centered_text(draw, box, text, font=FONT, width=28):
    x1, y1, x2, y2 = box
    text = wrap(text, width)
    bbox = draw.multiline_textbbox((0, 0), text, font=font, spacing=8, align="center")
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.multiline_text(
        ((x1 + x2 - tw) / 2, (y1 + y2 - th) / 2 - 2),
        text,
        fill=TEXT,
        font=font,
        spacing=8,
        align="center",
    )


def arrow(draw, start, end, label=None, shift=(0, 0)):
    x1, y1 = start
    x2, y2 = end
    draw.line((x1, y1, x2, y2), fill=LINE, width=5)
    angle = math.atan2(y2 - y1, x2 - x1)
    size = 22
    spread = math.radians(28)
    p1 = (x2 - size * math.cos(angle - spread), y2 - size * math.sin(angle - spread))
    p2 = (x2 - size * math.cos(angle + spread), y2 - size * math.sin(angle + spread))
    draw.polygon([end, p1, p2], fill=LINE)
    if label:
        lx, ly = (x1 + x2) / 2 + shift[0], (y1 + y2) / 2 + shift[1]
        draw.rectangle((lx - 38, ly - 22, lx + 38, ly + 22), fill=BG)
        draw.text((lx, ly), label, fill=TEXT, font=FONT_SMALL, anchor="mm")


def draw_shape(draw, cx, y, kind, text, w=680, h=130):
    x1, y1, x2, y2 = cx - w // 2, y, cx + w // 2, y + h
    if kind == "terminal":
        draw.ellipse((x1, y1, x2, y2), fill=FILL_START, outline=LINE, width=5)
    elif kind == "io":
        s = 60
        pts = [(x1 + s, y1), (x2, y1), (x2 - s, y2), (x1, y2)]
        draw.polygon(pts, fill=FILL_IO)
        draw.line(pts + [pts[0]], fill=LINE, width=5)
    elif kind == "decision":
        pts = [(cx, y1), (x2, y1 + h // 2), (cx, y2), (x1, y1 + h // 2)]
        draw.polygon(pts, fill=FILL_DECISION)
        draw.line(pts + [pts[0]], fill=LINE, width=5)
    else:
        draw.rectangle((x1, y1, x2, y2), fill=FILL_PROCESS, outline=LINE, width=5)
    centered_text(draw, (x1 + 22, y1 + 12, x2 - 22, y2 - 12), text, width=31)
    return (x1, y1, x2, y2)


def route(draw, boxes, a, b, side="right", label=None):
    ba, bb = boxes[a], boxes[b]
    if side == "right":
        x = max(ba[2], bb[2]) + 135
        start = (ba[2], (ba[1] + ba[3]) // 2)
        end = (bb[2], (bb[1] + bb[3]) // 2)
    else:
        x = min(ba[0], bb[0]) - 135
        start = (ba[0], (ba[1] + ba[3]) // 2)
        end = (bb[0], (bb[1] + bb[3]) // 2)
    pts = [start, (x, start[1]), (x, end[1]), end]
    for p, q in zip(pts, pts[1:]):
        draw.line((*p, *q), fill=LINE, width=5)
    prev = pts[-2]
    angle = math.atan2(end[1] - prev[1], end[0] - prev[0])
    size = 22
    spread = math.radians(28)
    p1 = (end[0] - size * math.cos(angle - spread), end[1] - size * math.sin(angle - spread))
    p2 = (end[0] - size * math.cos(angle + spread), end[1] - size * math.sin(angle + spread))
    draw.polygon([end, p1, p2], fill=LINE)
    if label:
        lx, ly = pts[1][0], pts[1][1] - 32
        draw.rectangle((lx - 38, ly - 22, lx + 38, ly + 22), fill=BG)
        draw.text((lx, ly), label, fill=TEXT, font=FONT_SMALL, anchor="mm")


def bottom(box):
    return ((box[0] + box[2]) // 2, box[3])


def top(box):
    return ((box[0] + box[2]) // 2, box[1])


def left(box):
    return (box[0], (box[1] + box[3]) // 2)


def right(box):
    return (box[2], (box[1] + box[3]) // 2)


def polyline_arrow(draw, pts, label=None, label_pos=None):
    for p, q in zip(pts, pts[1:]):
        draw.line((*p, *q), fill=LINE, width=5)
    prev, end = pts[-2], pts[-1]
    angle = math.atan2(end[1] - prev[1], end[0] - prev[0])
    size = 22
    spread = math.radians(28)
    p1 = (end[0] - size * math.cos(angle - spread), end[1] - size * math.sin(angle - spread))
    p2 = (end[0] - size * math.cos(angle + spread), end[1] - size * math.sin(angle + spread))
    draw.polygon([end, p1, p2], fill=LINE)
    if label and label_pos:
        lx, ly = label_pos
        draw.rectangle((lx - 42, ly - 23, lx + 42, ly + 23), fill=BG)
        draw.text((lx, ly), label, fill=TEXT, font=FONT_SMALL, anchor="mm")


def main():
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    cx = 1050

    title = "Блок-схема алгоритмического обеспечения системы"
    tb = draw.textbbox((0, 0), title, font=FONT_TITLE)
    draw.text(((W - (tb[2] - tb[0])) / 2, 58), title, fill=TEXT, font=FONT_TITLE)

    boxes = {}
    boxes["start"] = draw_shape(draw, cx, 170, "terminal", "Начало", w=720, h=120)
    boxes["params"] = draw_shape(draw, cx, 340, "io", "Чтение параметров модели, карты и маршрута", w=760, h=140)
    boxes["data"] = draw_shape(draw, cx, 530, "io", "Получение данных одометрии и лидара", w=760, h=140)
    boxes["pre"] = draw_shape(draw, cx, 720, "process", "Предварительная обработка измерений", w=760, h=130)
    boxes["pose"] = draw_shape(draw, cx, 900, "process", "Оценка текущего положения робота", w=760, h=130)
    boxes["loc"] = draw_shape(draw, cx, 1080, "decision", "Локализация корректна?", w=800, h=170)
    boxes["corr"] = draw_shape(draw, 1845, 1085, "process", "Коррекция положения по скану и карте", w=600, h=160)
    boxes["target"] = draw_shape(draw, cx, 1320, "process", "Выбор контрольной точки маршрута", w=760, h=130)
    boxes["err"] = draw_shape(draw, cx, 1500, "process", "Расчёт ошибки до цели", w=760, h=130)
    boxes["reach"] = draw_shape(draw, cx, 1680, "decision", "Контрольная точка достигнута?", w=800, h=170)
    boxes["cmd"] = draw_shape(draw, cx, 1920, "process", "Расчёт команды движения", w=760, h=130)
    boxes["send"] = draw_shape(draw, cx, 2100, "io", "Передача команды скорости роботу", w=760, h=140)
    boxes["map"] = draw_shape(draw, cx, 2310, "process", "Обновление карты по лазерному скану", w=760, h=130)
    boxes["write"] = draw_shape(draw, cx, 2490, "io", "Запись карты, траектории и параметров эксперимента", w=820, h=150)
    boxes["done"] = draw_shape(draw, cx, 2700, "decision", "Маршрут завершён?", w=800, h=170)
    boxes["end"] = draw_shape(draw, cx, 2880, "terminal", "Конец", w=720, h=120)

    direct = [
        ("start", "params", None),
        ("params", "data", None),
        ("data", "pre", None),
        ("pre", "pose", None),
        ("pose", "loc", None),
        ("loc", "target", "да"),
        ("target", "err", None),
        ("err", "reach", None),
        ("reach", "cmd", "нет"),
        ("cmd", "send", None),
        ("map", "write", None),
        ("write", "done", None),
        ("done", "end", "да"),
    ]
    for a, b, label in direct:
        arrow(draw, bottom(boxes[a]), top(boxes[b]), label, (58, 0))

    # Ошибка локализации уходит в боковой блок и возвращается к повторному чтению данных.
    polyline_arrow(
        draw,
        [right(boxes["loc"]), (1510, 1165), left(boxes["corr"])],
        "нет",
        (1500, 1135),
    )
    polyline_arrow(
        draw,
        [bottom(boxes["corr"]), (1845, 1290), (1510, 1290), (1510, 600), right(boxes["data"])],
    )

    # Если точка достигнута, карта обновляется и оценивается завершение маршрута.
    polyline_arrow(
        draw,
        [right(boxes["reach"]), (1510, 1765), (1510, 2375), right(boxes["map"])],
        "да",
        (1510, 1730),
    )

    # После выполнения команды движения цикл возвращается к новым измерениям.
    polyline_arrow(
        draw,
        [left(boxes["send"]), (520, 2170), (520, 600), left(boxes["data"])],
    )

    # Если маршрут не завершён, выбирается следующая контрольная точка.
    polyline_arrow(
        draw,
        [right(boxes["done"]), (1570, 2785), (1570, 1385), right(boxes["target"])],
        "нет",
        (1570, 2750),
    )

    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT, "PNG")
    print(OUT)


if __name__ == "__main__":
    main()
