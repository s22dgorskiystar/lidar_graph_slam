from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import math
import textwrap


OUT = Path(r"D:\lidar\slam_algorithm_flowchart.png")
FONT = r"C:\Windows\Fonts\times.ttf"

W, H = 1700, 2800
img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)

font = ImageFont.truetype(FONT, 38)
small = ImageFont.truetype(FONT, 32)

line = (20, 20, 20)
rect_fill = (246, 246, 246)
io_fill = (232, 240, 255)
cond_fill = (255, 250, 224)

cx = W // 2
positions = {}


def wrap(text, width):
    return textwrap.wrap(text, width=width)


def centered(text, center, width, fnt):
    lines = wrap(text, width)
    total = 0
    heights = []
    for s in lines:
        box = d.textbbox((0, 0), s, font=fnt)
        h = box[3] - box[1]
        heights.append(h)
        total += h
    total += max(0, len(lines) - 1) * 8
    y = center[1] - total / 2
    for s, h in zip(lines, heights):
        box = d.textbbox((0, 0), s, font=fnt)
        w = box[2] - box[0]
        d.text((center[0] - w / 2, y), s, fill=line, font=fnt)
        y += h + 8


def node(nid, text, y, kind, x=None):
    x = cx if x is None else x
    if kind == "oval":
        w, h = 520, 110
        box = [x - w // 2, y - h // 2, x + w // 2, y + h // 2]
        d.ellipse(box, outline=line, width=4, fill="white")
        centered(text, (x, y), 20, font)
    elif kind == "io":
        w, h, skew = 960, 118, 80
        x1, y1, x2, y2 = x - w // 2, y - h // 2, x + w // 2, y + h // 2
        pts = [(x1 + skew, y1), (x2, y1), (x2 - skew, y2), (x1, y2)]
        d.polygon(pts, fill=io_fill)
        d.line(pts + [pts[0]], fill=line, width=4)
        box = [x1, y1, x2, y2]
        centered(text, (x, y), 42, font)
    elif kind == "rect":
        w, h = 920, 118
        box = [x - w // 2, y - h // 2, x + w // 2, y + h // 2]
        d.rectangle(box, outline=line, width=4, fill=rect_fill)
        centered(text, (x, y), 42, font)
    elif kind == "small_rect":
        w, h = 600, 118
        box = [x - w // 2, y - h // 2, x + w // 2, y + h // 2]
        d.rectangle(box, outline=line, width=4, fill=rect_fill)
        centered(text, (x, y), 29, font)
    elif kind == "diamond":
        w, h = 560, 190
        x1, y1, x2, y2 = x - w // 2, y - h // 2, x + w // 2, y + h // 2
        pts = [(x, y1), (x2, y), (x, y2), (x1, y)]
        d.polygon(pts, fill=cond_fill)
        d.line(pts + [pts[0]], fill=line, width=4)
        box = [x1, y1, x2, y2]
        centered(text, (x, y), 27, small)
    positions[nid] = (x, y, box[0], box[1], box[2], box[3])


def top(nid):
    x, _, _, y1, _, _ = positions[nid]
    return x, y1


def bottom(nid):
    x, _, _, _, _, y2 = positions[nid]
    return x, y2


def left(nid):
    _, y, x1, _, _, _ = positions[nid]
    return x1, y


def right(nid):
    _, y, _, _, x2, _ = positions[nid]
    return x2, y


def arrow(p1, p2, label=None, offset=(0, 0)):
    d.line([p1, p2], fill=line, width=4)
    ang = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
    ah, aw = 22, 12
    pts = [
        p2,
        (p2[0] - ah * math.cos(ang) + aw * math.sin(ang),
         p2[1] - ah * math.sin(ang) - aw * math.cos(ang)),
        (p2[0] - ah * math.cos(ang) - aw * math.sin(ang),
         p2[1] - ah * math.sin(ang) + aw * math.cos(ang)),
    ]
    d.polygon(pts, fill=line)
    if label:
        x = (p1[0] + p2[0]) / 2 + offset[0]
        y = (p1[1] + p2[1]) / 2 + offset[1]
        box = d.textbbox((0, 0), label, font=small)
        w, h = box[2] - box[0], box[3] - box[1]
        d.rectangle([x - 8, y - 4, x + w + 8, y + h + 4], fill="white")
        d.text((x, y), label, fill=line, font=small)


node("start", "Начало", 150, "oval")
node("read", "Чтение одометрии и лазерного скана", 330, "io")
node("pred", "Предварительная оценка положения робота по одометрии", 520, "rect")
node("tf", "Преобразование точек скана в систему координат карты", 720, "rect")
node("match", "Сопоставление текущего скана с локальной картой", 930, "rect")
node("quality", "Скан согласован с картой?", 1160, "diamond")
node("corr", "Коррекция положения робота", 1425, "small_rect", x=520)
node("keep", "Сохранение предварительной оценки", 1425, "small_rect", x=1180)
node("map", "Обновление карты занятости: свободные и занятые ячейки", 1660, "rect")
node("save", "Запись текущей позы, траектории и карты", 1870, "io")
node("done", "Маршрут завершён?", 2110, "diamond")
node("end", "Конец", 2480, "oval")

for a, b in [("start", "read"), ("read", "pred"), ("pred", "tf"),
             ("tf", "match"), ("match", "quality")]:
    arrow(bottom(a), top(b))

arrow((cx, positions["quality"][5]), top("corr"), "да", (-120, -35))
arrow(right("quality"), left("keep"), "нет", (5, -45))

arrow(bottom("corr"), top("map"))
x_keep = positions["keep"][0]
y_keep = positions["keep"][5]
y_join = top("map")[1] - 35
d.line([(x_keep, y_keep), (x_keep, y_join), (cx, y_join)], fill=line, width=4)
arrow((cx, y_join), top("map"))

arrow(bottom("map"), top("save"))
arrow(bottom("save"), top("done"))
arrow((cx, positions["done"][5]), top("end"), "да", (25, -30))

loop_x = 180
p = left("done")
target = left("read")
d.line([p, (loop_x, p[1]), (loop_x, target[1])], fill=line, width=4)
arrow((loop_x, target[1]), target, "нет, следующий цикл", (-40, -48))

img.save(OUT)
print(OUT)
