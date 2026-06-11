import os
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = r"D:\lidar\generated_diagrams"
os.makedirs(OUT_DIR, exist_ok=True)

FONT_CANDIDATES = [
    r"C:\Windows\Fonts\arial.ttf",
    r"C:\Windows\Fonts\times.ttf",
    r"C:\Windows\Fonts\calibri.ttf",
]
FONT_PATH = next((p for p in FONT_CANDIDATES if os.path.exists(p)), None)
FONT = ImageFont.truetype(FONT_PATH, 28) if FONT_PATH else ImageFont.load_default()
SMALL = ImageFont.truetype(FONT_PATH, 24) if FONT_PATH else ImageFont.load_default()

BLUE = (232, 242, 252)
GREEN = (229, 247, 224)
YELLOW = (255, 244, 214)
BORDER = (70, 85, 95)
ARROW = (35, 35, 35)
BG = (255, 255, 255)

ITEMS = [
    ("block_2_1.png", ["Windows 11", "WSL2", "Ubuntu 22.04", "ROS 2 Humble", "Gazebo", "Пакет lidar_slam_robot", "Алгоритм Lidar SLAM", "Карта и траектория робота"]),
    ("block_2_2.png", ["Открытие терминала Ubuntu", "Подключение окружения ROS 2", "Проверка команды ros2", "Проверка доступности пакетов", "Переход к сборке проекта"]),
    ("block_2_3.png", ["Gazebo", "ros_gz_bridge", "ROS 2", "Алгоритм Lidar SLAM", "Карта занятости"], ["данные симуляции", "сообщения ROS 2", "сканы лидара и одометрия", ""]),
    ("block_2_4.png", ["ros2_ws", "src", "lidar_slam_robot", "models / worlds / urdf", "launch / config / scripts", "lidar_slam_robot"]),
    ("block_2_5.png", ["Подключение ROS 2", "Подключение рабочего пространства", "Запуск launch-файла", "Запуск Gazebo", "Загрузка робота и сцены", "Запуск SLAM", "Сохранение карты"]),
    ("block_2_6.png", ["Лазерный скан", "Преобразование координат", "Определение свободных ячеек", "Определение занятых ячеек", "Обновление карты", "Итоговая occupancy grid карта"]),
    ("block_2_7.png", ["Старт", "Получение текущего положения", "Выбор следующей точки", "Расчёт расстояния и угла", "Поворот к цели", "Движение вперёд", "Точка достигнута?", "Да - переход к следующей точке", "Все точки пройдены?", "Да - остановка робота"]),
    ("block_2_8.png", ["Положение робота", "Положение лидара", "Выпуск лучей на 360 градусов", "Поиск ближайшего препятствия", "Добавление шума измерения", "Формирование массива расстояний", "Передача скана в SLAM"]),
    ("block_2_9.png", ["Завершение движения робота", "Запрос текущей карты", "Сохранение карты в PGM/YAML", "Запись траектории в CSV", "Построение PNG-изображения", "Расчёт метрик качества", "Подготовка материалов для отчёта"]),
    ("block_3_1.png", ["Выбор типа сцены", "Создание SDF-описания мира", "Добавление стен и объектов", "Проверка свободных проходов", "Подготовка маршрута движения", "Запуск симуляции", "Построение карты"]),
    ("block_3_2.png", ["Старт эксперимента", "Загрузка сцены", "Запуск модели робота", "Запуск алгоритма Lidar SLAM", "Запуск движения по контрольным точкам", "Запись одометрии и сканов", "Сохранение карты", "Построение изображения карты с траекторией"]),
    ("block_3_3.png", ["Запуск симуляции", "Включение ручного управления", "Подача команд с клавиатуры", "Наблюдение движения робота", "Проверка обновления карты", "Коррекция маршрутов или параметров"]),
    ("block_3_4.png", ["SDF-сцена", "Построение эталонной карты", "Получение SLAM-карты", "Приведение к единому разрешению", "Сравнение занятых ячеек", "Расчёт TP, FP, FN", "Расчёт Precision, Recall, F1, IoU"]),
]

BRANCHES = [
    ["Шум дальности", "Смещение точек препятствий", "Утолщение стен"],
    ["Малая дальность лидара", "Недостаток ориентиров", "Ошибочное совмещение сканов"],
    ["Недостаточное покрытие маршрутом", "Неполное наблюдение сцены", "Снижение Recall и полноты карты"],
]


def wrap_text(text, font, max_width, draw):
    words = text.split()
    lines = []
    current = ""
    for word in words:
        candidate = word if not current else current + " " + word
        if draw.textbbox((0, 0), candidate, font=font)[2] <= max_width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_centered_text(draw, box, text, font, max_width):
    lines = wrap_text(text, font, max_width, draw)
    line_h = 32
    total_h = len(lines) * line_h
    y = box[1] + (box[3] - box[1] - total_h) / 2
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        x = box[0] + (box[2] - box[0] - (bbox[2] - bbox[0])) / 2
        draw.text((x, y), line, fill=(20, 20, 20), font=font)
        y += line_h


def arrow_down(draw, x, y1, y2, label=None):
    draw.line((x, y1, x, y2 - 10), fill=ARROW, width=3)
    draw.polygon([(x - 7, y2 - 10), (x + 7, y2 - 10), (x, y2 + 2)], fill=ARROW)
    if label:
        draw.text((x + 12, (y1 + y2) / 2 - 15), label, fill=(40, 40, 40), font=SMALL)


def draw_vertical(path, steps, labels=None):
    labels = labels or [None] * (len(steps) - 1)
    box_w = 560
    box_h = 70
    gap = 44
    margin = 50
    width = 720
    height = margin * 2 + len(steps) * box_h + (len(steps) - 1) * gap
    img = Image.new("RGB", (width, height), BG)
    draw = ImageDraw.Draw(img)
    x1 = (width - box_w) // 2
    y = margin
    centers = []
    for idx, step in enumerate(steps):
        x2 = x1 + box_w
        y2 = y + box_h
        if idx == 0 and step.lower() in ["старт", "начало"]:
            draw.rounded_rectangle((x1, y, x2, y2), radius=28, fill=GREEN, outline=BORDER, width=2)
        elif "?" in step:
            cx = width // 2
            diamond = [(cx, y), (x2, y + box_h // 2), (cx, y2), (x1, y + box_h // 2)]
            draw.polygon(diamond, fill=YELLOW, outline=BORDER)
        elif idx == len(steps) - 1 and ("остановка" in step.lower() or "карта" in step.lower() or "отчёт" in step.lower()):
            draw.rounded_rectangle((x1, y, x2, y2), radius=18, fill=GREEN, outline=BORDER, width=2)
        else:
            draw.rectangle((x1, y, x2, y2), fill=BLUE, outline=BORDER, width=2)
        draw_centered_text(draw, (x1, y, x2, y2), step, FONT, box_w - 36)
        centers.append((width // 2, y, y2))
        y = y2 + gap
    for i in range(len(steps) - 1):
        arrow_down(draw, width // 2, centers[i][2] + 4, centers[i + 1][1] - 6, labels[i] if i < len(labels) else None)
    img.save(path, quality=95)


def draw_branches(path):
    col_w = 360
    box_h = 82
    gap = 52
    margin = 50
    width = margin * 2 + len(BRANCHES) * col_w + (len(BRANCHES) - 1) * 38
    height = margin * 2 + 3 * box_h + 2 * gap
    img = Image.new("RGB", (width, height), BG)
    draw = ImageDraw.Draw(img)
    for col, branch in enumerate(BRANCHES):
        x1 = margin + col * (col_w + 38)
        y = margin
        for row, step in enumerate(branch):
            x2 = x1 + col_w
            y2 = y + box_h
            draw.rectangle((x1, y, x2, y2), fill=BLUE if row < 2 else YELLOW, outline=BORDER, width=2)
            draw_centered_text(draw, (x1, y, x2, y2), step, FONT, col_w - 30)
            if row < len(branch) - 1:
                arrow_down(draw, x1 + col_w // 2, y2 + 4, y2 + gap - 8)
            y = y2 + gap
    img.save(path, quality=95)


created = []
for item in ITEMS:
    name, steps = item[0], item[1]
    labels = item[2] if len(item) > 2 else None
    path = os.path.join(OUT_DIR, name)
    draw_vertical(path, steps, labels)
    created.append(path)

branch_path = os.path.join(OUT_DIR, "block_3_5.png")
draw_branches(branch_path)
created.append(branch_path)

print("\n".join(created))
