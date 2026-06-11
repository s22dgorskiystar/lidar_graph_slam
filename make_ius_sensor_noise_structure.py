from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import math


OUT = Path(r"D:\lidar\ius_sensor_noise_structure.png")
W, H = 1920, 1080
S = 2

img = Image.new("RGB", (W * S, H * S), "#f7f9fc")
d = ImageDraw.Draw(img)

FONT = r"C:\Windows\Fonts\arial.ttf"
FONT_B = r"C:\Windows\Fonts\arialbd.ttf"


def font(size, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT, size * S)


TITLE = font(40, True)
SUB = font(21)
H1 = font(24, True)
TXT = font(19)
SM = font(16)

C = {
    "navy": "#08245a",
    "blue": "#2f80d8",
    "blue2": "#dcecff",
    "green": "#178a49",
    "green2": "#e4f7ec",
    "orange": "#d47a1f",
    "orange2": "#fff1df",
    "red": "#b43b3b",
    "red2": "#ffe7e7",
    "gray": "#5a6370",
    "purple": "#6346b7",
    "purple2": "#ece8ff",
}


def sc(v):
    return int(v * S)


def text_size(text, f):
    box = d.textbbox((0, 0), text, font=f)
    return box[2] - box[0], box[3] - box[1]


def wrap(text, f, max_w):
    lines = []
    for para in text.split("\n"):
        words = para.split()
        line = ""
        for word in words:
            candidate = word if not line else line + " " + word
            if text_size(candidate, f)[0] <= max_w * S:
                line = candidate
            else:
                if line:
                    lines.append(line)
                line = word
        if line:
            lines.append(line)
    return lines


def draw_centered(text, box, f, fill=C["navy"], line_spacing=1.17):
    x1, y1, x2, y2 = [sc(v) for v in box]
    lines = wrap(text, f, (x2 - x1) / S - 26)
    line_h = int(f.size * line_spacing)
    total = line_h * len(lines)
    y = y1 + ((y2 - y1) - total) // 2
    for line in lines:
        tw, _ = text_size(line, f)
        d.text((x1 + ((x2 - x1) - tw) // 2, y), line, font=f, fill=fill)
        y += line_h


def label(text, xy, f=SM, fill=C["gray"], anchor="mm"):
    d.text((sc(xy[0]), sc(xy[1])), text, font=f, fill=fill, anchor=anchor)


def rounded(box, fill, outline, radius=18, width=2, title=None, body=None, title_fill=None, body_fill=None):
    b = tuple(sc(v) for v in box)
    d.rounded_rectangle(b, radius=sc(radius), fill=fill, outline=outline, width=sc(width))
    if title:
        draw_centered(title, (box[0] + 10, box[1] + 8, box[2] - 10, box[1] + 54), H1, title_fill or C["navy"])
    if body:
        draw_centered(body, (box[0] + 12, box[1] + 58, box[2] - 12, box[3] - 10), TXT, body_fill or "#202833")


def arrow(p1, p2, color=C["navy"], width=4, dash=False, head=16):
    x1, y1, x2, y2 = map(sc, [p1[0], p1[1], p2[0], p2[1]])
    if dash:
        steps = max(1, int(math.hypot(x2 - x1, y2 - y1) / (18 * S)))
        for i in range(steps):
            if i % 2 == 0:
                a = i / steps
                b = min((i + 0.65) / steps, 1)
                d.line((x1 + (x2 - x1) * a, y1 + (y2 - y1) * a,
                        x1 + (x2 - x1) * b, y1 + (y2 - y1) * b), fill=color, width=sc(width))
    else:
        d.line((x1, y1, x2, y2), fill=color, width=sc(width))
    ang = math.atan2(y2 - y1, x2 - x1)
    h = sc(head)
    pts = [
        (x2, y2),
        (x2 - h * math.cos(ang - math.pi / 6), y2 - h * math.sin(ang - math.pi / 6)),
        (x2 - h * math.cos(ang + math.pi / 6), y2 - h * math.sin(ang + math.pi / 6)),
    ]
    d.polygon(pts, fill=color)


def icon_robot(cx, cy, color=C["blue"]):
    cx, cy = sc(cx), sc(cy)
    d.ellipse((cx - sc(38), cy - sc(38), cx + sc(38), cy + sc(38)),
              fill="#eef6ff", outline=color, width=sc(5))
    d.ellipse((cx - sc(13), cy - sc(13), cx + sc(13), cy + sc(13)), fill=color)
    for a in range(0, 360, 45):
        x2 = cx + sc(70) * math.cos(math.radians(a))
        y2 = cy + sc(70) * math.sin(math.radians(a))
        d.line((cx, cy, x2, y2), fill="#75a9ff", width=sc(2))


def icon_grid(x, y, color=C["green"]):
    x, y = sc(x), sc(y)
    d.rectangle((x - sc(38), y - sc(38), x + sc(38), y + sc(38)),
                fill="#f7fff9", outline=color, width=sc(4))
    for i in [-13, 13]:
        d.line((x + sc(i), y - sc(38), x + sc(i), y + sc(38)), fill="#8bc99f", width=sc(2))
        d.line((x - sc(38), y + sc(i), x + sc(38), y + sc(i)), fill="#8bc99f", width=sc(2))
    d.rectangle((x - sc(34), y - sc(34), x - sc(12), y - sc(12)), fill=color)
    d.rectangle((x + sc(12), y + sc(12), x + sc(34), y + sc(34)), fill="#badfca")


# Заголовок
rounded((35, 24, 1885, 112), "#ffffff", "#c9d3df", radius=12, width=2)
d.text((sc(70), sc(39)), "Структура информационно-управляющей системы с учётом шумов датчиков",
       font=TITLE, fill=C["navy"])
d.text((sc(72), sc(88)),
       "Gazebo формирует движение и измерения, ROS 2 передаёт сообщения, SLAM уточняет позу и обновляет карту",
       font=SUB, fill=C["gray"])

# Основные области
rounded((35, 150, 520, 905), "#ffffff", "#cdd9e8", radius=22, width=2)
rounded((560, 150, 1030, 905), "#ffffff", "#cdd9e8", radius=22, width=2)
rounded((1070, 150, 1885, 905), "#ffffff", "#cdd9e8", radius=22, width=2)
label("Симуляционная часть", (277, 177), H1, C["navy"])
label("Передача и синхронизация", (795, 177), H1, C["navy"])
label("Оценивание состояния и построение карты", (1477, 177), H1, C["navy"])

# Левая часть
rounded((75, 215, 480, 350), C["blue2"], C["blue"], radius=18, width=3,
        title="Gazebo: сцена и модель робота",
        body="стены, препятствия\nдифференциальная платформа")
icon_robot(150, 282)
rounded((75, 410, 240, 540), C["orange2"], C["orange"], radius=18, width=3,
        title="Одометрия", body="/odom")
rounded((315, 410, 480, 540), C["green2"], C["green"], radius=18, width=3,
        title="LiDAR", body="/scan")
rounded((75, 615, 240, 760), C["red2"], C["red"], radius=18, width=3,
        title="Шум одометрии", body="ошибка x, y, θ\nнакопление дрейфа")
rounded((315, 615, 480, 760), C["red2"], C["red"], radius=18, width=3,
        title="Шум дальномера", body="разброс rᵢ\nпропуски лучей")

# Средняя часть
rounded((600, 230, 990, 345), C["purple2"], C["purple"], radius=18, width=3,
        title="ros_gz_bridge", body="преобразование сообщений\nGazebo <-> ROS 2")
rounded((600, 420, 990, 540), "#e9f3ff", C["blue"], radius=18, width=3,
        title="ROS 2 topics", body="/clock  /odom  /scan  /cmd_vel")
rounded((600, 615, 990, 760), "#f2f7fb", "#607d9b", radius=18, width=3,
        title="TF и время", body="odom -> base_link -> laser_frame\nuse_sim_time, синхронизация")

# Правая часть
rounded((1115, 220, 1335, 345), C["blue2"], C["blue"], radius=18, width=3,
        title="Прогноз позы", body="по одометрии\np_k^-")
rounded((1415, 220, 1635, 345), C["green2"], C["green"], radius=18, width=3,
        title="Сопоставление", body="текущий скан\nс локальной картой")
rounded((1115, 450, 1335, 575), C["purple2"], C["purple"], radius=18, width=3,
        title="Граф поз", body="ограничения от\nодометрии и сканов")
rounded((1415, 450, 1635, 575), C["orange2"], C["orange"], radius=18, width=3,
        title="Коррекция", body="уточнение позы\nуменьшение ошибки")
rounded((1685, 335, 1848, 500), C["green2"], C["green"], radius=18, width=3,
        title="Карта", body="occupancy grid\n/map")
icon_grid(1767, 420)
rounded((1115, 660, 1848, 795), "#eef8f1", C["green"], radius=18, width=3,
        title="Результат",
        body="согласованная траектория + карта занятости для оценки качества SLAM")

rounded((1085, 830, 1848, 880), "#fff8e8", "#d2a34a", radius=14, width=2)
label("Шум одометрии и дальномера учитывается до SLAM; сопоставление сканов корректирует накопленную ошибку.",
      (1466, 856), SM, "#5b4a1c")

# Стрелки
arrow((275, 350), (155, 410), C["blue"])
arrow((275, 350), (397, 410), C["blue"])
arrow((158, 540), (158, 615), C["red"], width=3, dash=True)
arrow((397, 540), (397, 615), C["red"], width=3, dash=True)
arrow((240, 475), (600, 285), C["navy"])
arrow((480, 475), (600, 285), C["navy"])
arrow((240, 690), (600, 285), C["red"], width=3, dash=True)
arrow((480, 690), (600, 285), C["red"], width=3, dash=True)
arrow((795, 345), (795, 420), C["purple"])
arrow((795, 540), (795, 615), C["blue"])
arrow((990, 480), (1115, 282), C["blue"])
arrow((990, 480), (1415, 282), C["green"])
arrow((990, 690), (1115, 512), C["purple"])
arrow((1335, 282), (1415, 282), C["navy"])
arrow((1525, 345), (1525, 450), C["green"])
arrow((1335, 512), (1415, 512), C["purple"])
arrow((1635, 512), (1685, 420), C["green"])
arrow((1767, 500), (1767, 660), C["green"])
arrow((1225, 345), (1225, 450), C["purple"])
arrow((1335, 282), (1115, 512), C["purple"], width=3, dash=True)
arrow((1115, 735), (520, 835), C["orange"], width=4, dash=True)
arrow((520, 835), (275, 350), C["orange"], width=4, dash=True)
label("команды управления /cmd_vel", (560, 815), SM, C["orange"])

# Нижняя полоса
rounded((35, 930, 1885, 1038), "#ffffff", "#cbd7e3", radius=18, width=2)
d.text((sc(70), sc(955)), "Модель обработки:", font=H1, fill=C["navy"])
d.text((sc(310), sc(957)), "p_odom = p_true + n_odom", font=TXT, fill=C["red"])
d.text((sc(690), sc(957)), "r_i = r_i^true + n_r", font=TXT, fill=C["red"])
d.text((sc(1035), sc(957)), "p* = arg min E(S_k, M, p)", font=TXT, fill=C["purple"])
d.text((sc(1440), sc(957)), "M <- обновление свободных и занятых ячеек", font=TXT, fill=C["green"])
d.text((sc(70), sc(1000)),
       "Идея: одометрия даёт предварительную позу, зашумлённый LiDAR уточняет её по геометрии сцены, после чего обновляется карта занятости.",
       font=SM, fill=C["gray"])

img = img.resize((W, H), Image.Resampling.LANCZOS)
img.save(OUT, quality=95)
print(OUT)
