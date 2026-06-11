from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


RUN_DIR = Path(r"D:\lidar\results\intermediate_maps\demo_20260524_200411")
OUT = RUN_DIR / "intermediate_maps_montage.png"

ITEMS = [
    ("15 с", RUN_DIR / "map_demo_20260524_200411_t015.png"),
    ("30 с", RUN_DIR / "map_demo_20260524_200411_t030.png"),
    ("45 с", RUN_DIR / "map_demo_20260524_200411_t045.png"),
    ("60 с", RUN_DIR / "map_demo_20260524_200411_t060.png"),
    ("Финальная карта", RUN_DIR / "map_demo_20260524_200411_final.png"),
    ("Финальная карта + траектория", RUN_DIR / "final_map_trajectory_demo_20260524_200411.png"),
]

FONT = r"C:\Windows\Fonts\arial.ttf"
FONT_B = r"C:\Windows\Fonts\arialbd.ttf"
TITLE_FONT = ImageFont.truetype(FONT_B, 34)
LABEL_FONT = ImageFont.truetype(FONT_B, 24)

THUMB_W, THUMB_H = 360, 520
PAD = 28
LABEL_H = 46
COLS = 3
ROWS = 2

canvas = Image.new(
    "RGB",
    (COLS * THUMB_W + (COLS + 1) * PAD, ROWS * (THUMB_H + LABEL_H) + (ROWS + 1) * PAD + 50),
    "#f7f9fc",
)
d = ImageDraw.Draw(canvas)
d.text((PAD, 18), "Промежуточные результаты SLAM-прогона", font=TITLE_FONT, fill="#08245a")

for idx, (label, path) in enumerate(ITEMS):
    image = Image.open(path).convert("RGB")
    image.thumbnail((THUMB_W, THUMB_H), Image.Resampling.LANCZOS)
    col = idx % COLS
    row = idx // COLS
    x = PAD + col * (THUMB_W + PAD)
    y = 70 + PAD + row * (THUMB_H + LABEL_H + PAD)
    d.rounded_rectangle((x, y, x + THUMB_W, y + THUMB_H + LABEL_H), radius=10, fill="white", outline="#c6d2e0", width=2)
    ix = x + (THUMB_W - image.width) // 2
    iy = y + 12 + (THUMB_H - image.height) // 2
    canvas.paste(image, (ix, iy))
    text_width = d.textbbox((0, 0), label, font=LABEL_FONT)[2]
    d.text((x + (THUMB_W - text_width) // 2, y + THUMB_H + 12), label, font=LABEL_FONT, fill="#08245a")

canvas.save(OUT, quality=95)
print(OUT)
