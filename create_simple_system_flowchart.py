from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import math
import textwrap


OUT = Path(r"D:\lidar\simple_system_algorithm_flowchart.png")
W, H = 1600, 1900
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


TITLE = font(48, True)
MAIN = font(34)
SMALL = font(27)


def wrap_text(text, width=28):
    lines = []
    for part in text.split("\n"):
        lines.extend(textwrap.wrap(part, width=width) or [""])
    return "\n".join(lines)


def put_text(draw, box, text, width=28):
    x1, y1, x2, y2 = box
    text = wrap_text(text, width)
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


def shape(draw, cx, y, kind, text, w=650, h=120):
    x1, y1, x2, y2 = cx - w // 2, y, cx + w // 2, y + h
    if kind == "terminal":
        draw.ellipse((x1, y1, x2, y2), fill=FILL_TERMINAL, outline=LINE, width=4)
    elif kind == "io":
        s = 55
        pts = [(x1 + s, y1), (x2, y1), (x2 - s, y2), (x1, y2)]
        draw.polygon(pts, fill=FILL_IO)
        draw.line(pts + [pts[0]], fill=LINE, width=4)
    elif kind == "decision":
        pts = [(cx, y1), (x2, y1 + h // 2), (cx, y2), (x1, y1 + h // 2)]
        draw.polygon(pts, fill=FILL_DECISION)
        draw.line(pts + [pts[0]], fill=LINE, width=4)
    else:
        draw.rectangle((x1, y1, x2, y2), fill=FILL_PROCESS, outline=LINE, width=4)
    put_text(draw, (x1 + 18, y1 + 10, x2 - 18, y2 - 10), text)
    return (x1, y1, x2, y2)


def arrow(draw, start, end, label=None, label_offset=(55, 0)):
    x1, y1 = start
    x2, y2 = end
    draw.line((x1, y1, x2, y2), fill=LINE, width=4)
    angle = math.atan2(y2 - y1, x2 - x1)
    size = 18
    spread = math.radians(28)
    p1 = (x2 - size * math.cos(angle - spread), y2 - size * math.sin(angle - spread))
    p2 = (x2 - size * math.cos(angle + spread), y2 - size * math.sin(angle + spread))
    draw.polygon([end, p1, p2], fill=LINE)
    if label:
        lx = (x1 + x2) / 2 + label_offset[0]
        ly = (y1 + y2) / 2 + label_offset[1]
        draw.rectangle((lx - 36, ly - 20, lx + 36, ly + 20), fill=BG)
        draw.text((lx, ly), label, fill=TEXT, font=SMALL, anchor="mm")


def side_arrow(draw, from_box, to_box, side="right", label=None):
    if side == "right":
        x = max(from_box[2], to_box[2]) + 120
        pts = [
            (from_box[2], (from_box[1] + from_box[3]) // 2),
            (x, (from_box[1] + from_box[3]) // 2),
            (x, (to_box[1] + to_box[3]) // 2),
            (to_box[2], (to_box[1] + to_box[3]) // 2),
        ]
    else:
        x = min(from_box[0], to_box[0]) - 120
        pts = [
            (from_box[0], (from_box[1] + from_box[3]) // 2),
            (x, (from_box[1] + from_box[3]) // 2),
            (x, (to_box[1] + to_box[3]) // 2),
            (to_box[0], (to_box[1] + to_box[3]) // 2),
        ]
    for a, b in zip(pts, pts[1:]):
        draw.line((*a, *b), fill=LINE, width=4)
    prev, end = pts[-2], pts[-1]
    angle = math.atan2(end[1] - prev[1], end[0] - prev[0])
    size = 18
    spread = math.radians(28)
    p1 = (end[0] - size * math.cos(angle - spread), end[1] - size * math.sin(angle - spread))
    p2 = (end[0] - size * math.cos(angle + spread), end[1] - size * math.sin(angle + spread))
    draw.polygon([end, p1, p2], fill=LINE)
    if label:
        lx, ly = pts[1][0], pts[1][1] - 25
        draw.rectangle((lx - 36, ly - 20, lx + 36, ly + 20), fill=BG)
        draw.text((lx, ly), label, fill=TEXT, font=SMALL, anchor="mm")


def main():
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    title = "Блок-схема алгоритмического обеспечения системы"
    bb = draw.textbbox((0, 0), title, font=TITLE)
    draw.text(((W - (bb[2] - bb[0])) / 2, 45), title, font=TITLE, fill=TEXT)

    cx = W // 2
    items = [
        ("terminal", "Начало", 105),
        ("io", "Получение данных лидара и одометрии", 125),
        ("process", "Обработка входных данных", 115),
        ("process", "Оценка положения робота", 115),
        ("decision", "Положение определено корректно?", 150),
        ("process", "Выбор точки маршрута", 115),
        ("process", "Расчёт команды движения", 115),
        ("io", "Передача команды роботу", 120),
        ("process", "Обновление карты", 115),
        ("decision", "Маршрут завершён?", 150),
        ("terminal", "Конец", 105),
    ]

    y = 150
    gap = 42
    boxes = []
    for kind, text, h in items:
        boxes.append(shape(draw, cx, y, kind, text, w=700 if kind != "decision" else 760, h=h))
        y += h + gap

    for i in range(len(boxes) - 1):
        label = None
        if i == 4:
            label = "да"
        if i == 9:
            label = "да"
        arrow(
            draw,
            ((boxes[i][0] + boxes[i][2]) // 2, boxes[i][3]),
            ((boxes[i + 1][0] + boxes[i + 1][2]) // 2, boxes[i + 1][1]),
            label,
        )

    side_arrow(draw, boxes[4], boxes[1], side="right", label="нет")
    side_arrow(draw, boxes[9], boxes[1], side="left", label="нет")

    img.save(OUT, "PNG")
    print(OUT)


if __name__ == "__main__":
    main()
