from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

out = Path("D:/lidar/ius_general_structure_clean.png")
W, H = 2200, 1250
img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)

font_path = "C:/Windows/Fonts/arial.ttf"
bold_path = "C:/Windows/Fonts/arialbd.ttf"
font_title = ImageFont.truetype(bold_path, 42)
font_block = ImageFont.truetype(bold_path, 30)
font_small = ImageFont.truetype(font_path, 24)
font_note = ImageFont.truetype(font_path, 23)

blue = (218, 232, 252)
green = (226, 239, 218)
yellow = (255, 242, 204)
gray = (242, 242, 242)
line = (35, 35, 35)
accent = (58, 112, 191)
feedback = (105, 105, 105)


def text_size(text, font, spacing=6):
    bbox = d.multiline_textbbox((0, 0), text, font=font, spacing=spacing)
    return bbox[2] - bbox[0], bbox[3] - bbox[1]


def draw_box(x, y, w, h, text, fill):
    d.rounded_rectangle([x, y, x + w, y + h], radius=14, fill=fill, outline=line, width=3)
    tw, th = text_size(text, font_block)
    d.multiline_text(
        (x + (w - tw) / 2, y + (h - th) / 2 - 2),
        text,
        font=font_block,
        fill=(0, 0, 0),
        align="center",
        spacing=6,
    )
    return (x, y, x + w, y + h)


def arrow(start, end, color=accent, width=5):
    d.line([start, end], fill=color, width=width)
    dx = end[0] - start[0]
    dy = end[1] - start[1]
    if abs(dx) >= abs(dy):
        if dx >= 0:
            points = [(end[0], end[1]), (end[0] - 18, end[1] - 10), (end[0] - 18, end[1] + 10)]
        else:
            points = [(end[0], end[1]), (end[0] + 18, end[1] - 10), (end[0] + 18, end[1] + 10)]
    else:
        if dy >= 0:
            points = [(end[0], end[1]), (end[0] - 10, end[1] - 18), (end[0] + 10, end[1] - 18)]
        else:
            points = [(end[0], end[1]), (end[0] - 10, end[1] + 18), (end[0] + 10, end[1] + 18)]
    d.polygon(points, fill=color)


def poly_arrow(points, color=accent, width=5):
    d.line(points, fill=color, width=width, joint="curve")
    arrow(points[-2], points[-1], color=color, width=width)


def label(text, x, y):
    tw, th = text_size(text, font_small, spacing=4)
    d.rounded_rectangle([x - 10, y - 6, x + tw + 10, y + th + 6], radius=8, fill="white", outline=(220, 220, 220), width=1)
    d.multiline_text((x, y), text, font=font_small, fill=(0, 0, 0), spacing=4, align="center")


title = "Обобщённая структура информационно-управляющей системы мобильного робота"
tw, _ = text_size(title, font_title)
d.text(((W - tw) / 2, 45), title, font=font_title, fill=(0, 0, 0))

sensor = draw_box(95, 250, 330, 130, "Оптический\nдальномер", blue)
odom = draw_box(95, 570, 330, 130, "Одометрия\nробота", blue)
filter_b = draw_box(545, 400, 370, 160, "Фильтрация и\nсинхронизация\nданных", green)
slam = draw_box(1045, 385, 390, 190, "Алгоритм SLAM\nлокализация и\nкартографирование", yellow)
map_b = draw_box(1595, 250, 400, 135, "Карта\nокружающей среды", gray)
pose_b = draw_box(1595, 575, 400, 135, "Оценка положения\nи траектория", gray)
planner = draw_box(545, 855, 370, 135, "Планировщик\nмаршрута", gray)
control = draw_box(1045, 835, 390, 170, "Модуль\nуправления\nдвижением", green)
robot = draw_box(1595, 860, 400, 135, "Мобильный робот\nи приводы", blue)

# Sensor data flow.
arrow((425, 315), (545, 455))
label("измерения\nдальности", 425, 330)
arrow((425, 635), (545, 505))
label("одометрия", 435, 595)
arrow((915, 480), (1045, 480))
label("подготовленные\nданные", 924, 415)

# SLAM outputs.
arrow((1435, 445), (1595, 318))
label("карта", 1470, 330)
arrow((1435, 515), (1595, 642))
label("положение", 1450, 575)

# Control loop.
arrow((915, 922), (1045, 920))
label("цель движения", 922, 865)
arrow((1435, 920), (1595, 927))
label("команды", 1464, 875)
poly_arrow([(1795, 860), (1795, 780), (1240, 780), (1240, 835)], color=feedback, width=4)
label("обратная связь\nпо положению", 1268, 735)

# Physical feedback from robot to sensors.
poly_arrow([(1995, 927), (2075, 927), (2075, 1110), (245, 1110), (245, 700)], color=feedback, width=4)
label("новое состояние робота и новые измерения", 690, 1060)

# Noise note.
d.rounded_rectangle([95, 890, 425, 1045], radius=12, fill=(250, 250, 250), outline=(170, 170, 170), width=2)
d.multiline_text(
    (120, 912),
    "Учитываются:\n- шум одометрии;\n- шум дальномера;\n- дискретность измерений.",
    font=font_note,
    fill=(0, 0, 0),
    spacing=7,
)

img.save(out, quality=95)
print(out)
