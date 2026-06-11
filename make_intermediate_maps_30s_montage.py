from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


RUN_DIR = Path(r"D:\lidar\results\intermediate_maps\demo180_20260524_201212")
STEM = "map_demo180_20260524_201212"
OUT = RUN_DIR / "intermediate_maps_30s_montage.png"

ITEMS = [
    ("30 с", RUN_DIR / f"{STEM}_t030.png"),
    ("60 с", RUN_DIR / f"{STEM}_t060.png"),
    ("90 с", RUN_DIR / f"{STEM}_t090.png"),
    ("120 с", RUN_DIR / f"{STEM}_t120.png"),
    ("150 с", RUN_DIR / f"{STEM}_t150.png"),
    ("180 с", RUN_DIR / f"{STEM}_t180.png"),
    ("Финальная карта", RUN_DIR / f"{STEM}_final.png"),
    ("Финальная карта + траектория", RUN_DIR / "final_map_trajectory_demo180_20260524_201212.png"),
]

FONT_B = r"C:\Windows\Fonts\arialbd.ttf"
TITLE_FONT = ImageFont.truetype(FONT_B, 34)
LABEL_FONT = ImageFont.truetype(FONT_B, 22)

THUMB_W, THUMB_H = 300, 390
PAD = 24
LABEL_H = 42
COLS = 4
ROWS = 2

canvas = Image.new(
    "RGB",
    (COLS * THUMB_W + (COLS + 1) * PAD, ROWS * (THUMB_H + LABEL_H) + (ROWS + 1) * PAD + 54),
    "#f7f9fc",
)
d = ImageDraw.Draw(canvas)
d.text((PAD, 18), "Промежуточные результаты SLAM-прогона каждые 30 секунд", font=TITLE_FONT, fill="#08245a")

for idx, (label, path) in enumerate(ITEMS):
    image = Image.open(path).convert("RGB")
    image.thumbnail((THUMB_W, THUMB_H), Image.Resampling.LANCZOS)
    col = idx % COLS
    row = idx // COLS
    x = PAD + col * (THUMB_W + PAD)
    y = 74 + PAD + row * (THUMB_H + LABEL_H + PAD)
    d.rounded_rectangle((x, y, x + THUMB_W, y + THUMB_H + LABEL_H), radius=10, fill="white", outline="#c6d2e0", width=2)
    ix = x + (THUMB_W - image.width) // 2
    iy = y + 10 + (THUMB_H - image.height) // 2
    canvas.paste(image, (ix, iy))
    text_width = d.textbbox((0, 0), label, font=LABEL_FONT)[2]
    d.text((x + (THUMB_W - text_width) // 2, y + THUMB_H + 10), label, font=LABEL_FONT, fill="#08245a")

canvas.save(OUT, quality=95)
print(OUT)
