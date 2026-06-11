from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import math


ROOT = Path(r"D:\lidar")
OUT1 = ROOT / "diff_drive_position_our_robot.png"
OUT2 = ROOT / "diff_drive_calculations_our_robot.png"
W, H = 1920, 1080
S = 2

FONT = r"C:\Windows\Fonts\arial.ttf"
FONT_B = r"C:\Windows\Fonts\arialbd.ttf"


def font(size, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT, size * S)


TITLE = font(54, True)
H1 = font(32, True)
H2 = font(26, True)
TXT = font(24)
SM = font(20)
XS = font(17)
FORM = font(28)
FORM_B = font(30, True)

COL = {
    "navy": "#08245a",
    "blue": "#2f80d8",
    "blue2": "#e3f1ff",
    "green": "#14854a",
    "green2": "#e4f7ec",
    "orange": "#d47a1f",
    "orange2": "#fff1df",
    "red": "#b43b3b",
    "red2": "#ffe7e7",
    "gray": "#5d6774",
    "line": "#9eb0c5",
    "dark": "#1d2733",
    "purple": "#6346b7",
    "purple2": "#ece8ff",
}


def sc(v):
    return int(v * S)


def new_canvas():
    return Image.new("RGB", (W * S, H * S), "#f7f9fc")


def text_size(draw, text, f):
    box = draw.textbbox((0, 0), text, font=f)
    return box[2] - box[0], box[3] - box[1]


def wrap(draw, text, f, max_w):
    lines = []
    for para in text.split("\n"):
        words = para.split()
        line = ""
        for word in words:
            candidate = word if not line else line + " " + word
            if text_size(draw, candidate, f)[0] <= max_w * S:
                line = candidate
            else:
                if line:
                    lines.append(line)
                line = word
        if line:
            lines.append(line)
    return lines


def centered(draw, text, box, f, fill=COL["navy"], spacing=1.17):
    x1, y1, x2, y2 = [sc(v) for v in box]
    lines = wrap(draw, text, f, (x2 - x1) / S - 24)
    line_h = int(f.size * spacing)
    y = y1 + ((y2 - y1) - len(lines) * line_h) // 2
    for line in lines:
        tw, _ = text_size(draw, line, f)
        draw.text((x1 + ((x2 - x1) - tw) // 2, y), line, font=f, fill=fill)
        y += line_h


def rounded(draw, box, fill, outline, radius=18, width=2, title=None, body=None):
    draw.rounded_rectangle(tuple(sc(v) for v in box), radius=sc(radius), fill=fill, outline=outline, width=sc(width))
    if title:
        centered(draw, title, (box[0] + 12, box[1] + 8, box[2] - 12, box[1] + 58), H2, COL["navy"])
    if body:
        centered(draw, body, (box[0] + 14, box[1] + 62, box[2] - 14, box[3] - 10), TXT, COL["dark"])


def arrow(draw, p1, p2, color=COL["navy"], width=4, dash=False, head=18):
    x1, y1, x2, y2 = map(sc, [p1[0], p1[1], p2[0], p2[1]])
    if dash:
        steps = max(1, int(math.hypot(x2 - x1, y2 - y1) / (20 * S)))
        for i in range(steps):
            if i % 2 == 0:
                a = i / steps
                b = min((i + 0.65) / steps, 1)
                draw.line((x1 + (x2 - x1) * a, y1 + (y2 - y1) * a,
                           x1 + (x2 - x1) * b, y1 + (y2 - y1) * b), fill=color, width=sc(width))
    else:
        draw.line((x1, y1, x2, y2), fill=color, width=sc(width))
    ang = math.atan2(y2 - y1, x2 - x1)
    h = sc(head)
    pts = [
        (x2, y2),
        (x2 - h * math.cos(ang - math.pi / 6), y2 - h * math.sin(ang - math.pi / 6)),
        (x2 - h * math.cos(ang + math.pi / 6), y2 - h * math.sin(ang + math.pi / 6)),
    ]
    draw.polygon(pts, fill=color)


def label(draw, text, xy, f=SM, fill=COL["gray"], anchor="mm"):
    draw.text((sc(xy[0]), sc(xy[1])), text, font=f, fill=fill, anchor=anchor)


def formula(draw, text, xy, color=COL["dark"], f=FORM, anchor="la"):
    draw.text((sc(xy[0]), sc(xy[1])), text, font=f, fill=color, anchor=anchor)


def draw_robot_top(draw, cx, cy, scale=1.0, yaw=-18):
    cx, cy = sc(cx), sc(cy)
    scale *= S
    body_w, body_h = 260 * scale, 155 * scale
    wheel_w, wheel_h = 46 * scale, 92 * scale
    angle = math.radians(yaw)
    ca, sa = math.cos(angle), math.sin(angle)

    def rot(pt):
        x, y = pt
        return cx + x * ca - y * sa, cy + x * sa + y * ca

    def poly(rect):
        x1, y1, x2, y2 = rect
        return [rot((x1, y1)), rot((x2, y1)), rot((x2, y2)), rot((x1, y2))]

    draw.polygon(poly((-body_w / 2, -body_h / 2, body_w / 2, body_h / 2)), fill="#f3f7fb", outline=COL["navy"])
    draw.polygon(poly((-body_w / 2 - wheel_w, -body_h / 2 - 8 * scale,
                       -body_w / 2 + wheel_w, -body_h / 2 + wheel_h)), fill="#2c3440")
    draw.polygon(poly((-body_w / 2 - wheel_w, body_h / 2 - wheel_h,
                       -body_w / 2 + wheel_w, body_h / 2 + 8 * scale)), fill="#2c3440")
    draw.polygon(poly((body_w / 2 - 35 * scale, -45 * scale, body_w / 2 + 55 * scale, 45 * scale)),
                 fill="#d8e6f5", outline=COL["blue"])
    lx, ly = rot((28 * scale, 0))
    draw.ellipse((lx - 14 * scale, ly - 14 * scale, lx + 14 * scale, ly + 14 * scale), fill=COL["green"])
    # Heading vector
    p1 = rot((0, 0))
    p2 = rot((210 * scale, 0))
    draw.line((p1[0], p1[1], p2[0], p2[1]), fill=COL["orange"], width=sc(5))
    label(draw, "направление θ", ((p2[0] / S) + 60, (p2[1] / S) - 10), XS, COL["orange"])


def slide1():
    img = new_canvas()
    draw = ImageDraw.Draw(img)

    draw.text((sc(60), sc(42)), "Вычисление позиции робота в нашей модели", font=TITLE, fill=COL["navy"])
    draw.text((sc(64), sc(112)),
              "Дифференциальная платформа Gazebo формирует одометрию /odom из движения колес и команд /cmd_vel",
              font=SUB if False else SM, fill=COL["gray"])

    rounded(draw, (60, 165, 840, 920), "#ffffff", "#cbd7e3", radius=22, width=2)
    label(draw, "Параметры нашего робота", (450, 205), H1, COL["navy"])
    draw_robot_top(draw, 455, 410, 1.35, yaw=-18)

    rounded(draw, (105, 615, 385, 745), COL["blue2"], COL["blue"], radius=18, width=3,
            title="Радиус колеса", body="r = 0.105 м")
    rounded(draw, (515, 615, 795, 745), COL["orange2"], COL["orange"], radius=18, width=3,
            title="База колес", body="D = 0.47 м")
    arrow(draw, (250, 610), (365, 475), COL["blue"], width=4, dash=True)
    arrow(draw, (652, 610), (545, 475), COL["orange"], width=4, dash=True)

    rounded(draw, (105, 775, 795, 900), COL["green2"], COL["green"], radius=18, width=3,
            body="Одометрию /odom публикует Gazebo DiffDrive.\nОтдельный расчёт энкодеров в коде не выполняется.")

    rounded(draw, (910, 165, 1860, 920), "#ffffff", "#cbd7e3", radius=22, width=2)
    label(draw, "Обновление позы между двумя моментами времени", (1385, 205), H1, COL["navy"])

    # Trajectory diagram
    p0 = (1090, 720)
    p1 = (1510, 360)
    p2 = (1715, 355)
    draw.ellipse((sc(p0[0]-28), sc(p0[1]-28), sc(p0[0]+28), sc(p0[1]+28)), fill=COL["blue2"], outline=COL["blue"], width=sc(4))
    draw.ellipse((sc(p1[0]-28), sc(p1[1]-28), sc(p1[0]+28), sc(p1[1]+28)), fill=COL["green2"], outline=COL["green"], width=sc(4))
    arrow(draw, p0, p1, COL["blue"], width=5)
    draw.arc((sc(1120), sc(325), sc(1670), sc(880)), start=210, end=310, fill=COL["orange"], width=sc(4))
    arrow(draw, (1510, 360), (1650, 365), COL["orange"], width=4)
    draw.line((sc(p0[0]), sc(p0[1]), sc(1700), sc(p0[1])), fill="#9aa8b8", width=sc(2))
    draw.line((sc(p0[0]), sc(p0[1]), sc(p2[0]), sc(p2[1])), fill="#9aa8b8", width=sc(2), joint="curve")
    draw.line((sc(p1[0]), sc(p1[1]), sc(p2[0]), sc(p2[1])), fill="#9aa8b8", width=sc(2))
    label(draw, "(x_k, y_k, θ_k)", (1105, 770), TXT, COL["blue"])
    label(draw, "(x_k+1, y_k+1, θ_k+1)", (1520, 315), TXT, COL["green"])
    label(draw, "Δs = v · Δt", (1295, 535), FORM_B, COL["blue"])
    label(draw, "Δθ = ω · Δt", (1635, 455), FORM_B, COL["orange"])

    rounded(draw, (995, 790, 1775, 900), "#f5f8fc", "#c4d1df", radius=16, width=2,
            body="Модель задаёт одометрический прогноз.\nSLAM затем уточняет позу по лазерному скану.")

    img = img.resize((W, H), Image.Resampling.LANCZOS)
    img.save(OUT1, quality=95)


def slide2():
    img = new_canvas()
    draw = ImageDraw.Draw(img)

    draw.text((sc(60), sc(42)), "Расчёт одометрического прогноза для нашего робота", font=TITLE, fill=COL["navy"])
    draw.text((sc(64), sc(112)),
              "Вход управления: /cmd_vel = (v, ω). В Gazebo эти команды преобразуются в движение колес и сообщение /odom.",
              font=SM, fill=COL["gray"])

    rounded(draw, (60, 170, 900, 865), "#ffffff", "#cbd7e3", radius=22, width=2)
    label(draw, "Связь скоростей колес и корпуса", (480, 215), H1, COL["navy"])

    formula(draw, "V_l = ω_l · r", (130, 285), COL["blue"], FORM_B)
    formula(draw, "V_r = ω_r · r", (130, 355), COL["blue"], FORM_B)
    formula(draw, "v = (V_r + V_l) / 2", (130, 455), COL["navy"], FORM_B)
    formula(draw, "ω = (V_r - V_l) / D", (130, 525), COL["navy"], FORM_B)

    rounded(draw, (540, 275, 835, 405), COL["blue2"], COL["blue"], radius=18, width=3,
            title="Параметры SDF", body="r = 0.105 м\nD = 0.47 м")
    rounded(draw, (540, 475, 835, 625), COL["orange2"], COL["orange"], radius=18, width=3,
            title="Важно", body="энкодеры в коде\nне обрабатываются\nотдельно")

    rounded(draw, (115, 690, 835, 815), COL["green2"], COL["green"], radius=18, width=3,
            body="В симуляции /odom приходит готовой\nот плагина дифференциального привода.")

    rounded(draw, (965, 170, 1860, 865), "#ffffff", "#cbd7e3", radius=22, width=2)
    label(draw, "Дискретное обновление позы", (1412, 215), H1, COL["navy"])

    formula(draw, "Δs = v · Δt", (1040, 300), COL["blue"], FORM_B)
    formula(draw, "Δθ = ω · Δt", (1040, 370), COL["orange"], FORM_B)
    formula(draw, "x_k+1 = x_k + Δs · cos(θ_k + Δθ / 2)", (1040, 505), COL["dark"], FORM_B)
    formula(draw, "y_k+1 = y_k + Δs · sin(θ_k + Δθ / 2)", (1040, 585), COL["dark"], FORM_B)
    formula(draw, "θ_k+1 = θ_k + Δθ", (1040, 665), COL["dark"], FORM_B)

    rounded(draw, (1035, 715, 1790, 840), "#fff8e8", "#d2a34a", radius=18, width=2,
            body="Поза является предварительным прогнозом;\nкоррекция выполняется по /scan.")

    # Flow strip
    rounded(draw, (60, 905, 1860, 1018), "#ffffff", "#cbd7e3", radius=20, width=2)
    boxes = [
        (115, 945, 325, 995, "/cmd_vel", COL["orange2"], COL["orange"]),
        (405, 945, 655, 995, "Gazebo DiffDrive", COL["blue2"], COL["blue"]),
        (735, 945, 965, 995, "/odom", COL["green2"], COL["green"]),
        (735, 890, 965, 930, "/scan", COL["green2"], COL["green"]),
        (1080, 925, 1370, 1005, "SLAM Toolbox", COL["purple2"], COL["purple"]),
        (1485, 945, 1775, 995, "/map + траектория", COL["green2"], COL["green"]),
    ]
    for b in boxes:
        draw.rounded_rectangle(tuple(sc(v) for v in b[:4]), radius=sc(14), fill=b[5], outline=b[6], width=sc(2))
        centered(draw, b[4], b[:4], TXT, COL["dark"])
    arrow(draw, (325, 970), (405, 970), COL["navy"], width=3, head=14)
    arrow(draw, (655, 970), (735, 970), COL["navy"], width=3, head=14)
    arrow(draw, (655, 950), (735, 910), COL["green"], width=3, head=14)
    arrow(draw, (965, 970), (1080, 960), COL["navy"], width=3, head=14)
    arrow(draw, (965, 910), (1080, 945), COL["green"], width=3, head=14)
    arrow(draw, (1370, 960), (1485, 970), COL["navy"], width=3, head=14)

    img = img.resize((W, H), Image.Resampling.LANCZOS)
    img.save(OUT2, quality=95)


if __name__ == "__main__":
    slide1()
    slide2()
    print(OUT1)
    print(OUT2)
