from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import math


OUT = Path(r"D:\lidar\robot_top_geometry.png")
W, H = 1600, 1000
S = 2

FONT = r"C:\Windows\Fonts\arial.ttf"
FONT_B = r"C:\Windows\Fonts\arialbd.ttf"


def font(size, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT, size * S)


TITLE = font(42, True)
H1 = font(25, True)
TXT = font(22)
SM = font(18)

COL = {
    "navy": "#08245a",
    "blue": "#2f80d8",
    "green": "#178a49",
    "orange": "#d47a1f",
    "red": "#b43b3b",
    "gray": "#627083",
    "line": "#7d8fa8",
    "body": "#edf3f9",
    "wheel": "#252f3c",
    "white": "#ffffff",
    "dark": "#1d2733",
}


def sc(v):
    return int(v * S)


img = Image.new("RGB", (W * S, H * S), "#f7f9fc")
d = ImageDraw.Draw(img)


def text_size(text, f):
    box = d.textbbox((0, 0), text, font=f)
    return box[2] - box[0], box[3] - box[1]


def label(text, xy, f=SM, fill=COL["navy"], anchor="mm"):
    d.text((sc(xy[0]), sc(xy[1])), text, font=f, fill=fill, anchor=anchor)


def arrow(p1, p2, color=COL["navy"], width=3, head=14, dash=False):
    x1, y1, x2, y2 = map(sc, [p1[0], p1[1], p2[0], p2[1]])
    if dash:
        steps = max(1, int(math.hypot(x2 - x1, y2 - y1) / (18 * S)))
        for i in range(steps):
            if i % 2 == 0:
                a = i / steps
                b = min((i + 0.65) / steps, 1)
                d.line((x1 + (x2 - x1) * a, y1 + (y2 - y1) * a,
                        x1 + (x2 - x1) * b, y1 + (y2 - y1) * b),
                       fill=color, width=sc(width))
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


def dim_line(p1, p2, text, offset=(0, 0), color=COL["gray"]):
    arrow(p1, p2, color, width=2, head=9)
    arrow(p2, p1, color, width=2, head=9)
    mx = (p1[0] + p2[0]) / 2 + offset[0]
    my = (p1[1] + p2[1]) / 2 + offset[1]
    label(text, (mx, my), TXT, color)


d.rounded_rectangle((sc(28), sc(24), sc(1572), sc(92)), radius=sc(12), fill=COL["white"], outline="#c6d2e0", width=sc(2))
d.text((sc(55), sc(40)), "Вид сверху мобильного робота и геометрические параметры", font=TITLE, fill=COL["navy"])

# Drawing scale: 1 m = 620 px. Model dimensions from SDF:
# body collision 0.56 x 0.36 m, wheel separation 0.47 m, wheel radius 0.105 m.
cx, cy = 760, 520
meter = 620
body_l = 0.56 * meter
body_w = 0.36 * meter
wheel_sep = 0.47 * meter
wheel_r = 0.105 * meter
wheel_thick = 0.07 * meter
lidar_x = 0.075 * meter

body = (cx - body_l / 2, cy - body_w / 2, cx + body_l / 2, cy + body_w / 2)
d.rounded_rectangle(tuple(sc(v) for v in body), radius=sc(24), fill=COL["body"], outline=COL["navy"], width=sc(3))

# Front sensor/lidar cover
d.rounded_rectangle((sc(cx + body_l / 2 - 58), sc(cy - 58), sc(cx + body_l / 2 + 70), sc(cy + 58)),
                    radius=sc(12), fill="#dcecff", outline=COL["blue"], width=sc(2))

# Wheels
left_cy = cy - wheel_sep / 2
right_cy = cy + wheel_sep / 2
wheel_x = cx - body_l / 2 - wheel_thick / 2
for wy, name in [(left_cy, "левое колесо"), (right_cy, "правое колесо")]:
    d.rounded_rectangle((sc(wheel_x - wheel_thick / 2), sc(wy - wheel_r),
                         sc(wheel_x + wheel_thick / 2), sc(wy + wheel_r)),
                        radius=sc(14), fill=COL["wheel"], outline="#111820", width=sc(2))
    label(name, (wheel_x - 100, wy), SM, COL["gray"], anchor="rm")
    d.line((sc(wheel_x - 60), sc(wy), sc(wheel_x - wheel_thick / 2), sc(wy)),
           fill=COL["gray"], width=sc(2))

# Center and lidar
d.ellipse((sc(cx - 11), sc(cy - 11), sc(cx + 11), sc(cy + 11)), fill=COL["orange"])
label("центр робота\n(x, y)", (cx + 15, cy + 44), SM, COL["orange"], anchor="la")

lx, ly = cx + lidar_x, cy
d.ellipse((sc(lx - 18), sc(ly - 18), sc(lx + 18), sc(ly + 18)), fill=COL["green"], outline="#0f5e35", width=sc(3))
label("LiDAR", (lx, ly - 44), TXT, COL["green"])

# Heading and axes
arrow((cx, cy), (cx + 275, cy), COL["orange"], width=5, head=20)
label("θ", (cx + 205, cy - 24), TXT, COL["orange"], anchor="lm")
arrow((120, 840), (250, 840), COL["navy"], width=3)
arrow((120, 840), (120, 710), COL["navy"], width=3)
label("x", (266, 840), TXT, COL["navy"], anchor="lm")
label("y", (120, 690), TXT, COL["navy"])

# Dimensions
dim_line((wheel_x, left_cy), (wheel_x, right_cy), "D = 0.47 м", offset=(-62, -48), color=COL["orange"])
d.line((sc(wheel_x - 68), sc(left_cy), sc(wheel_x + 72), sc(left_cy)), fill=COL["orange"], width=sc(2))
d.line((sc(wheel_x - 68), sc(right_cy), sc(wheel_x + 72), sc(right_cy)), fill=COL["orange"], width=sc(2))

dim_line((wheel_x + 85, left_cy - wheel_r), (wheel_x + 85, left_cy + wheel_r), "2r = 0.21 м", offset=(-78, 0), color=COL["blue"])
d.line((sc(wheel_x + 40), sc(left_cy - wheel_r), sc(wheel_x + 110), sc(left_cy - wheel_r)), fill=COL["blue"], width=sc(2))
d.line((sc(wheel_x + 40), sc(left_cy + wheel_r), sc(wheel_x + 110), sc(left_cy + wheel_r)), fill=COL["blue"], width=sc(2))

dim_line((body[0], cy + body_w / 2 + 85), (body[2], cy + body_w / 2 + 85), "длина корпуса ≈ 0.56 м", offset=(0, 35), color=COL["gray"])
d.line((sc(body[0]), sc(cy + body_w / 2 + 40), sc(body[0]), sc(cy + body_w / 2 + 105)), fill=COL["gray"], width=sc(2))
d.line((sc(body[2]), sc(cy + body_w / 2 + 40), sc(body[2]), sc(cy + body_w / 2 + 105)), fill=COL["gray"], width=sc(2))

dim_line((cx, cy - 128), (lx, cy - 128), "смещение LiDAR ≈ 0.075 м", offset=(110, -58), color=COL["green"])
d.line((sc(cx), sc(cy - 55), sc(cx), sc(cy - 140)), fill=COL["green"], width=sc(2))
d.line((sc(lx), sc(cy - 55), sc(lx), sc(cy - 140)), fill=COL["green"], width=sc(2))

# Info panel
d.rounded_rectangle((sc(1080), sc(220), sc(1510), sc(650)), radius=sc(20), fill=COL["white"], outline="#c6d2e0", width=sc(2))
d.text((sc(1110), sc(250)), "Параметры модели", font=H1, fill=COL["navy"])
info = [
    "тип: дифференциальная платформа",
    "радиус колеса r = 0.105 м",
    "база колес D = 0.47 м",
    "управление: /cmd_vel = (v, ω)",
    "одометрия: /odom = (x, y, θ)",
    "LiDAR расположен на корпусе робота",
]
y = 305
for line in info:
    d.text((sc(1110), sc(y)), "• " + line, font=SM, fill=COL["dark"])
    y += 48

d.rounded_rectangle((sc(1080), sc(705), sc(1510), sc(835)), radius=sc(18), fill="#fff7e8", outline=COL["orange"], width=sc(2))
d.text((sc(1110), sc(728)), "На слайде можно сказать:", font=SM, fill=COL["orange"])
d.text((sc(1110), sc(770)), "D влияет на угловую скорость,\nr - на связь скорости колеса\nс линейным перемещением.", font=SM, fill=COL["dark"])

img = img.resize((W, H), Image.Resampling.LANCZOS)
img.save(OUT, quality=95)
print(OUT)
