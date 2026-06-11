from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import math


OUT_DIR = Path(r"D:\lidar")
SCALE = 70
ROOM = 10.0
MARGIN = 135
W = H = int(ROOM * SCALE + 2 * MARGIN)

BG = (248, 249, 251)
GRID = (228, 232, 238)
WALL = (158, 169, 181)
WALL_DARK = (118, 130, 145)
OBJ = (110, 119, 133)
ROBOT = (112, 205, 145)
DIM = (25, 25, 25)
DIM_BLUE = (48, 91, 160)


def font(size, bold=False):
    paths = [
        r"C:\Windows\Fonts\timesbd.ttf" if bold else r"C:\Windows\Fonts\times.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
    ]
    for p in paths:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


F_LABEL = font(24)
F_SMALL = font(20)
F_TITLE = font(30, True)


def xy(x, y):
    return (MARGIN + x * SCALE, MARGIN + y * SCALE)


def draw_wall(draw, p1, p2, width=10):
    draw.line([xy(*p1), xy(*p2)], fill=WALL_DARK, width=width + 3)
    draw.line([xy(*p1), xy(*p2)], fill=WALL, width=width)


def draw_grid(draw):
    for i in range(11):
        x1, y1 = xy(i, 0)
        x2, y2 = xy(i, ROOM)
        draw.line((x1, y1, x2, y2), fill=GRID, width=1)
        x1, y1 = xy(0, i)
        x2, y2 = xy(ROOM, i)
        draw.line((x1, y1, x2, y2), fill=GRID, width=1)


def draw_scene(draw, include_objects=True):
    draw_grid(draw)

    # Внешний контур помещения.
    draw_wall(draw, (0, 0), (ROOM, 0), 11)
    draw_wall(draw, (ROOM, 0), (ROOM, ROOM), 11)
    draw_wall(draw, (ROOM, ROOM), (0, ROOM), 11)
    draw_wall(draw, (0, ROOM), (0, 0), 11)

    # Внутренние перегородки.
    draw_wall(draw, (5.0, 0.0), (5.0, 3.5), 10)
    draw_wall(draw, (5.0, 2.5), (9.0, 2.5), 10)
    draw_wall(draw, (1.5, 5.0), (5.5, 5.0), 10)
    draw_wall(draw, (6.5, 5.0), (9.0, 5.0), 10)
    draw_wall(draw, (5.0, 5.0), (5.0, 9.0), 10)
    draw_wall(draw, (1.0, 7.5), (5.0, 7.5), 10)

    if not include_objects:
        return

    # Объекты сцены.
    draw_rotated_rect(draw, 2.0, 2.0, 0.55, 0.6, -15)
    draw_rotated_rect(draw, 8.0, 8.0, 0.8, 0.45, 28)
    draw.ellipse(bbox_center(7.0, 1.0, 0.45, 0.45), fill=OBJ, outline=(70, 78, 90), width=2)
    draw.ellipse(bbox_center(2.5, 8.5, 0.5, 0.5), fill=OBJ, outline=(70, 78, 90), width=2)

    # Начальная позиция робота.
    x1, y1 = xy(0.7, 9.0)
    x2, y2 = xy(1.1, 9.4)
    draw.rectangle((x1, y1, x2, y2), fill=(205, 244, 217), outline=(68, 166, 94), width=2)


def bbox_center(cx, cy, w, h):
    x1, y1 = xy(cx - w / 2, cy - h / 2)
    x2, y2 = xy(cx + w / 2, cy + h / 2)
    return (x1, y1, x2, y2)


def draw_rotated_rect(draw, cx, cy, w, h, angle_deg):
    angle = math.radians(angle_deg)
    corners = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    pts = []
    for x, y in corners:
        xr = x * math.cos(angle) - y * math.sin(angle)
        yr = x * math.sin(angle) + y * math.cos(angle)
        pts.append(xy(cx + xr, cy + yr))
    draw.polygon(pts, fill=OBJ, outline=(70, 78, 90))


def dim_line(draw, p1, p2, text, offset=(0, 0), vertical=False):
    x1, y1 = xy(*p1)
    x2, y2 = xy(*p2)
    x1 += offset[0]
    x2 += offset[0]
    y1 += offset[1]
    y2 += offset[1]
    draw.line((x1, y1, x2, y2), fill=DIM_BLUE, width=2)

    ah = 8
    if vertical:
        draw.line((x1 - ah, y1 + ah, x1, y1, x1 + ah, y1 + ah), fill=DIM_BLUE, width=2)
        draw.line((x2 - ah, y2 - ah, x2, y2, x2 + ah, y2 - ah), fill=DIM_BLUE, width=2)
    else:
        draw.line((x1 + ah, y1 - ah, x1, y1, x1 + ah, y1 + ah), fill=DIM_BLUE, width=2)
        draw.line((x2 - ah, y2 - ah, x2, y2, x2 - ah, y2 + ah), fill=DIM_BLUE, width=2)

    tx = (x1 + x2) / 2
    ty = (y1 + y2) / 2
    if vertical:
        draw.text((tx + 16, ty), text, fill=DIM_BLUE, font=F_LABEL, anchor="lm")
    else:
        draw.text((tx, ty - 14), text, fill=DIM_BLUE, font=F_LABEL, anchor="mm")


def add_dimensions(draw):
    # Основные габариты.
    dim_line(draw, (0, 0), (10, 0), "10 м", offset=(0, -45))
    dim_line(draw, (10, 0), (10, 10), "10 м", offset=(45, 0), vertical=True)

    # Размеры ключевых перегородок.
    dim_line(draw, (5.0, 0.0), (5.0, 3.5), "3,5 м", offset=(28, 0), vertical=True)
    dim_line(draw, (5.0, 2.5), (9.0, 2.5), "4,0 м", offset=(0, -26))
    dim_line(draw, (1.5, 5.0), (5.5, 5.0), "4,0 м", offset=(0, -28))
    dim_line(draw, (6.5, 5.0), (9.0, 5.0), "2,5 м", offset=(0, -28))
    dim_line(draw, (5.0, 5.0), (5.0, 9.0), "4,0 м", offset=(30, 0), vertical=True)
    dim_line(draw, (1.0, 7.5), (5.0, 7.5), "4,0 м", offset=(0, 32))

    draw.text(xy(0.25, -0.65), "Габариты помещения", fill=DIM, font=F_SMALL)
    draw.text(xy(5.3, 0.55), "внутренняя перегородка", fill=DIM, font=F_SMALL)


def make(path, include_objects, dimensions=False, title=None):
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    draw_scene(draw, include_objects=include_objects)
    if dimensions:
        add_dimensions(draw)
    if title:
        draw.text((W // 2, 35), title, fill=DIM, font=F_TITLE, anchor="mm")
    img.save(path, "PNG")
    print(path)


def main():
    make(OUT_DIR / "map_with_dimensions.png", True, True, "Экспериментальная сцена с основными размерами")
    make(OUT_DIR / "empty_map_same_geometry.png", False, False, "Пустая карта с той же геометрией стен")


if __name__ == "__main__":
    main()
