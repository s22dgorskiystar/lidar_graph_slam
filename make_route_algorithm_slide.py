from pathlib import Path
import math

from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.util import Inches


ROOT = Path(r"D:\lidar")
OUT_PNG = ROOT / "route_algorithm_selection_slide.png"
OUT_PPTX = ROOT / "route_algorithm_selection_slide.pptx"

W, H = 1920, 1080
S = 2

FONT_REGULAR = r"C:\Windows\Fonts\arial.ttf"
FONT_BOLD = r"C:\Windows\Fonts\arialbd.ttf"


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    path = FONT_BOLD if bold else FONT_REGULAR
    return ImageFont.truetype(path, size * S)


TITLE = font(40, True)
SUBTITLE = font(21)
H1 = font(27, True)
H2 = font(22, True)
TEXT = font(21)
SMALL = font(18)
XS = font(15)
FORMULA = font(22, True)

COL = {
    "bg": "#f6f8fb",
    "ink": "#172033",
    "muted": "#667085",
    "navy": "#12366e",
    "blue": "#2f80d8",
    "blue2": "#e8f3ff",
    "green": "#15803d",
    "green2": "#e9f8ef",
    "orange": "#c96d1b",
    "orange2": "#fff0df",
    "line": "#c9d3df",
    "panel": "#ffffff",
    "soft": "#f0f4f8",
    "red": "#b42318",
}


def sc(value: float) -> int:
    return int(round(value * S))


def text_size(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.FreeTypeFont) -> tuple[int, int]:
    box = draw.textbbox((0, 0), text, font=fnt)
    return box[2] - box[0], box[3] - box[1]


def wrap(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.FreeTypeFont, max_w: float) -> list[str]:
    lines: list[str] = []
    for paragraph in text.split("\n"):
        words = paragraph.split()
        if not words:
            lines.append("")
            continue
        line = words[0]
        for word in words[1:]:
            candidate = f"{line} {word}"
            if text_size(draw, candidate, fnt)[0] <= sc(max_w):
                line = candidate
            else:
                lines.append(line)
                line = word
        lines.append(line)
    return lines


def draw_wrapped(
    draw: ImageDraw.ImageDraw,
    text: str,
    xy: tuple[float, float],
    fnt: ImageFont.FreeTypeFont,
    fill: str,
    max_w: float,
    line_h: float = 1.22,
) -> float:
    x, y = xy
    for line in wrap(draw, text, fnt, max_w):
        draw.text((sc(x), sc(y)), line, font=fnt, fill=fill)
        y += (fnt.size / S) * line_h
    return y


def rounded(draw: ImageDraw.ImageDraw, box: tuple[float, float, float, float], fill: str, outline: str = COL["line"], radius: int = 14, width: int = 2) -> None:
    draw.rounded_rectangle(tuple(sc(v) for v in box), radius=sc(radius), fill=fill, outline=outline, width=sc(width))


def arrow(draw: ImageDraw.ImageDraw, start: tuple[float, float], end: tuple[float, float], color: str = COL["navy"], width: int = 4) -> None:
    x1, y1 = start
    x2, y2 = end
    draw.line((sc(x1), sc(y1), sc(x2), sc(y2)), fill=color, width=sc(width))
    ang = math.atan2(y2 - y1, x2 - x1)
    head = 15
    pts = [
        (x2, y2),
        (x2 - head * math.cos(ang - math.pi / 6), y2 - head * math.sin(ang - math.pi / 6)),
        (x2 - head * math.cos(ang + math.pi / 6), y2 - head * math.sin(ang + math.pi / 6)),
    ]
    draw.polygon([(sc(x), sc(y)) for x, y in pts], fill=color)


def label_center(draw: ImageDraw.ImageDraw, text: str, box: tuple[float, float, float, float], fnt: ImageFont.FreeTypeFont, fill: str) -> None:
    x1, y1, x2, y2 = box
    lines = wrap(draw, text, fnt, x2 - x1 - 18)
    line_h = fnt.size / S * 1.12
    y = y1 + ((y2 - y1) - line_h * len(lines)) / 2
    for line in lines:
        tw, _ = text_size(draw, line, fnt)
        draw.text((sc((x1 + x2) / 2) - tw // 2, sc(y)), line, font=fnt, fill=fill)
        y += line_h


def draw_bullet_group(draw: ImageDraw.ImageDraw, title: str, items: list[str], box: tuple[float, float, float, float], accent: str) -> None:
    x1, y1, x2, y2 = box
    rounded(draw, box, COL["panel"])
    draw.rounded_rectangle((sc(x1), sc(y1), sc(x1 + 8), sc(y2)), radius=sc(4), fill=accent)
    draw.text((sc(x1 + 26), sc(y1 + 20)), title, font=H1, fill=COL["navy"])
    y = y1 + 68
    for item in items:
        draw.ellipse((sc(x1 + 28), sc(y + 8), sc(x1 + 40), sc(y + 20)), fill=accent)
        y = draw_wrapped(draw, item, (x1 + 55, y), TEXT, COL["ink"], x2 - x1 - 82, 1.18) + 12


def draw_flow(draw: ImageDraw.ImageDraw) -> None:
    nodes = [
        ("Маршрут\nконтрольных точек", 675, 248, COL["blue2"], COL["blue"]),
        ("Текущая поза\nиз /odom", 675, 370, COL["green2"], COL["green"]),
        ("Расчет dx, dy,\nошибки курса", 675, 492, COL["orange2"], COL["orange"]),
        ("Ограничение\nv и omega", 675, 614, "#f4f0ff", "#6941c6"),
        ("Команда\n/cmd_vel", 675, 736, "#eef2f6", COL["navy"]),
    ]
    for text, cx, cy, fill, stroke in nodes:
        rounded(draw, (cx - 170, cy - 42, cx + 170, cy + 42), fill, stroke, 12, 2)
        label_center(draw, text, (cx - 165, cy - 38, cx + 165, cy + 38), H2, COL["ink"])
    for idx in range(len(nodes) - 1):
        _, cx1, cy1, _, stroke = nodes[idx]
        _, cx2, cy2, _, _ = nodes[idx + 1]
        arrow(draw, (cx1, cy1 + 42), (cx2, cy2 - 48), stroke, 3)
    draw_wrapped(
        draw,
        "Узел ROS 2: coverage_commander.py",
        (516, 792),
        XS,
        COL["muted"],
        315,
        1.12,
    )


def draw_route_map(draw: ImageDraw.ImageDraw, box: tuple[float, float, float, float]) -> None:
    x1, y1, x2, y2 = box
    rounded(draw, box, COL["panel"])
    draw.text((sc(x1 + 26), sc(y1 + 20)), "Траектория через контрольные точки", font=H1, fill=COL["navy"])

    map_box = (x1 + 34, y1 + 78, x2 - 34, y2 - 115)
    mx1, my1, mx2, my2 = map_box
    rounded(draw, map_box, "#fbfcfe", "#d7e0eb", 10, 2)

    def project(pt: tuple[float, float]) -> tuple[float, float]:
        x, y = pt
        px = mx1 + (x + 10.0) / 20.0 * (mx2 - mx1)
        py = my2 - (y + 10.0) / 20.0 * (my2 - my1)
        return px, py

    for x in [-5, 0, 5]:
        px, _ = project((x, -10))
        draw.line((sc(px), sc(my1), sc(px), sc(my2)), fill="#e7edf5", width=sc(1))
    for y in [-5, 0, 5]:
        _, py = project((-10, y))
        draw.line((sc(mx1), sc(py), sc(mx2), sc(py)), fill="#e7edf5", width=sc(1))

    # Simplified room/corridor hints.
    walls = [
        [(-9.3, -9.2), (-9.3, 9.2), (9.2, 9.2), (9.2, -9.2), (-9.3, -9.2)],
        [(-1.8, 2.4), (-1.8, 8.6), (2.4, 8.6), (2.4, 2.4)],
        [(2.4, -7.8), (2.4, 1.6), (8.4, 1.6)],
    ]
    for wall in walls:
        pts = [project(p) for p in wall]
        draw.line([(sc(px), sc(py)) for px, py in pts], fill="#9aa8b8", width=sc(3))

    route = [
        (-8.8, -8.2), (-8.8, -5.6), (-8.8, -2.0), (-8.7, 1.6), (-8.6, 8.5),
        (-5.8, 8.5), (-2.0, 7.8), (-2.0, 3.0), (-1.0, 1.8), (2.0, 1.8),
        (2.0, -2.2), (2.0, -7.8), (5.0, -7.8), (8.4, -7.4), (8.5, -2.2),
        (8.7, 1.8), (8.8, 4.6), (8.8, 8.6), (6.0, 8.6), (4.0, 9.25),
        (2.2, 8.9), (2.2, 5.8), (8.8, 5.8), (8.8, 2.0), (2.0, 2.0),
        (-1.5, 2.0), (-5.5, 2.0), (-8.7, 2.0),
    ]
    pts = [project(p) for p in route]
    draw.line([(sc(px), sc(py)) for px, py in pts], fill=COL["blue"], width=sc(5), joint="curve")
    for i, (px, py) in enumerate(pts):
        r = 6 if i not in (0, len(pts) - 1) else 9
        fill = COL["green"] if i == 0 else (COL["red"] if i == len(pts) - 1 else "#ffffff")
        draw.ellipse((sc(px - r), sc(py - r), sc(px + r), sc(py + r)), fill=fill, outline=COL["blue"], width=sc(3))

    draw.text((sc(x1 + 34), sc(y2 - 82)), "Вариант маршрута: coverage, 28 точек", font=SMALL, fill=COL["ink"])
    draw.text((sc(x1 + 34), sc(y2 - 52)), "Переход к следующей цели при расстоянии < 0,35 м", font=SMALL, fill=COL["muted"])


def draw_formula_panel(draw: ImageDraw.ImageDraw) -> None:
    box = (82, 855, 1838, 1010)
    rounded(draw, box, COL["panel"])
    draw.text((sc(110), sc(882)), "Ключевые вычисления регулятора", font=H1, fill=COL["navy"])

    formulas = [
        ("rho = sqrt(dx² + dy²)", "расстояние до активной точки"),
        ("alpha = atan2(dy, dx) - theta", "угловая ошибка"),
        ("omega = sat(1.8 · alpha)", "команда поворота"),
        ("v = sat(v0 + k · rho) · scale(alpha)", "скорость с учетом курса"),
    ]
    x = 110
    y = 940
    for formula, note in formulas:
        draw.text((sc(x), sc(y)), formula, font=FORMULA, fill=COL["ink"])
        draw.text((sc(x), sc(y + 34)), note, font=XS, fill=COL["muted"])
        x += 430


def make_slide_image() -> None:
    img = Image.new("RGB", (W * S, H * S), COL["bg"])
    draw = ImageDraw.Draw(img)

    draw.text((sc(82), sc(46)), "Выбор и реализация алгоритма движения автономного мобильного робота", font=TITLE, fill=COL["navy"])
    draw.text((sc(82), sc(100)), "по заданному маршруту", font=TITLE, fill=COL["navy"])
    draw_wrapped(
        draw,
        "Подход: последовательное движение по контрольным точкам с обратной связью по одометрии и публикацией команд скорости в /cmd_vel.",
        (82, 158),
        SUBTITLE,
        COL["muted"],
        1480,
        1.15,
    )

    draw_bullet_group(
        draw,
        "Выбранный алгоритм",
        [
            "Waypoint-following: маршрут задается списком контрольных точек в мировой системе координат.",
            "Поворот к цели выполняется по угловой ошибке, поступательное движение включается после выравнивания курса.",
            "Подход устойчив для стендовой проверки в Gazebo: легко менять маршрут, скорость и допуск достижения.",
        ],
        (82, 226, 458, 824),
        COL["blue"],
    )

    rounded(draw, (488, 226, 862, 824), COL["panel"])
    draw.text((sc(516), sc(250)), "Контур реализации", font=H1, fill=COL["navy"])
    draw_flow(draw)

    draw_route_map(draw, (892, 226, 1838, 824))

    draw_formula_panel(draw)

    img = img.resize((W, H), Image.Resampling.LANCZOS)
    img.save(OUT_PNG, quality=95)


def make_pptx() -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333333)
    prs.slide_height = Inches(7.5)
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.shapes.add_picture(str(OUT_PNG), 0, 0, width=prs.slide_width, height=prs.slide_height)
    prs.save(OUT_PPTX)


if __name__ == "__main__":
    make_slide_image()
    make_pptx()
    print(OUT_PNG)
    print(OUT_PPTX)
