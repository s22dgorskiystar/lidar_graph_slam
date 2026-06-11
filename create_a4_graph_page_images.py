from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

BASE = Path("D:/lidar")
SRC = BASE / "graph_materials_8_assets"
OUT = BASE / "graph_materials_google_pages"
OUT.mkdir(exist_ok=True)

W, H = 2480, 3508
MM = W / 210
LEFT = round(20 * MM)
TOP = round(5 * MM)
RIGHT = round(5 * MM)
BOTTOM = round(5 * MM)
FRAME_R = W - RIGHT
FRAME_B = H - BOTTOM
TITLE_H = round(55 * MM)
TITLE_Y = FRAME_B - TITLE_H


def font(size: int, bold: bool = False):
    names = [
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/timesbd.ttf" if bold else "C:/Windows/Fonts/times.ttf",
    ]
    for name in names:
        if Path(name).exists():
            return ImageFont.truetype(name, size)
    return ImageFont.load_default()


F_CODE = font(40)
F_CODE_SMALL = font(29)
F_CODE_BOX = font(21)
F_SMALL = font(31)
F_BODY = font(35)
F_TITLE = font(38, True)
F_TINY = font(26)

TITLES = [
    "Примеры роботов для картографирования помещений",
    "Блок-схема алгоритмического обеспечения системы",
    "Внешний вид виртуальной модели мобильного робота",
    "Блок-схема алгоритма движения автономного мобильного робота",
    "Блок-схема алгоритма одновременной локализации и картографирования",
    "Схемы тестовых виртуальных сцен с основными геометрическими размерами",
    "Карты среды и траектории движения мобильного робота",
    "Экспериментальные оценки ошибок локализации и картографирования",
]

SRC_NAMES = [
    "sheet_01_robot_examples.png",
    "sheet_02_algorithmic_support.png",
    "sheet_03_robot_model.png",
    "sheet_04_motion_algorithm.png",
    "sheet_05_slam_algorithm.png",
    "sheet_06_scene_dimensions.png",
    "sheet_07_maps_trajectories.png",
    "sheet_08_error_estimates.png",
]

DOC_CODES = [
    "РТУ МИРЭА.01.ОРБПД – 15.03.06",
    "РТУ МИРЭА.02.ОРБВА6 – 15.03.06",
    "РТУ МИРЭА.03.ОРБВО – 15.03.06",
    "РТУ МИРЭА.04.ОРБВА6 – 15.03.06",
    "РТУ МИРЭА.05.ОРБВА6 – 15.03.06",
    "РТУ МИРЭА.06.ОРБПД – 15.03.06",
    "РТУ МИРЭА.07.ОРБПД – 15.03.06",
    "РТУ МИРЭА.08.ОРБТБ – 15.03.06",
]


def text_center(draw: ImageDraw.ImageDraw, box, text, fnt, fill=(0, 0, 0)):
    bbox = draw.multiline_textbbox((0, 0), text, font=fnt, spacing=4, align="center")
    x = box[0] + (box[2] - box[0] - (bbox[2] - bbox[0])) / 2
    y = box[1] + (box[3] - box[1] - (bbox[3] - bbox[1])) / 2
    draw.multiline_text((x, y), text, font=fnt, fill=fill, spacing=4, align="center")


def paste_fit(canvas: Image.Image, src_path: Path, box):
    src = Image.open(src_path).convert("RGB")
    bw, bh = box[2] - box[0], box[3] - box[1]
    scale = min(bw / src.width, bh / src.height)
    resized = src.resize((round(src.width * scale), round(src.height * scale)), Image.LANCZOS)
    x = box[0] + (bw - resized.width) // 2
    y = box[1] + (bh - resized.height) // 2
    canvas.paste(resized, (x, y))


def draw_title_block(draw: ImageDraw.ImageDraw, page_no: int, title: str, doc_code: str):
    x0, y0, x1, y1 = LEFT, TITLE_Y, FRAME_R, FRAME_B
    draw.rectangle((x0, y0, x1, y1), outline="black", width=4)

    # Main vertical regions.
    sig_w = round(66 * MM)
    title_w = round(94 * MM)
    meta_w = x1 - x0 - sig_w - title_w
    x_sig = x0 + sig_w
    x_title = x_sig + title_w
    draw.line((x_sig, y0, x_sig, y1), fill="black", width=3)
    draw.line((x_title, y0, x_title, y1), fill="black", width=3)

    # Signature table.
    row_h = round(TITLE_H / 7)
    for i in range(1, 7):
        draw.line((x0, y0 + i * row_h, x_sig, y0 + i * row_h), fill="black", width=2)
    sig_bounds = [
        x0,
        x0 + round(15 * MM),
        x0 + round(27 * MM),
        x0 + round(47 * MM),
        x0 + round(56 * MM),
        x_sig,
    ]
    for xx in sig_bounds[1:-1]:
        draw.line((xx, y0, xx, y0 + row_h * 6), fill="black", width=2)
    headers = ["Изм.", "Лист", "№ докум.", "Подп.", "Дата"]
    for i, head in enumerate(headers):
        text_center(draw, (sig_bounds[i], y0, sig_bounds[i + 1], y0 + row_h), head, F_TINY)
    text_center(draw, (x0, y0 + row_h * 6, sig_bounds[1], y1), "Разраб.", F_TINY)
    text_center(draw, (sig_bounds[1], y0 + row_h * 6, x_sig, y1), "Горский В.О.", F_TINY)
    text_center(draw, (x0, y0 + row_h * 5, sig_bounds[1], y0 + row_h * 6), "Руков.", F_TINY)
    text_center(draw, (sig_bounds[1], y0 + row_h * 5, x_sig, y0 + row_h * 6), "Диане С. А. К.", F_TINY)

    # Title area.
    draw.line((x_sig, y0 + row_h * 2, x_title, y0 + row_h * 2), fill="black", width=3)
    draw.line((x_sig, y0 + row_h * 5, x_title, y0 + row_h * 5), fill="black", width=3)
    text_center(draw, (x_sig, y0, x_title, y0 + row_h * 2), "Институт искусственного интеллекта\n22К0740", F_TINY)
    text_center(draw, (x_sig + 10, y0 + row_h * 2, x_title - 10, y0 + row_h * 5), title, F_TITLE)
    text_center(draw, (x_sig, y0 + row_h * 5, x_title, y1), "КРБО-02-22", F_BODY)

    # Meta area.
    meta_cols = [round(32 * MM), round(24 * MM), meta_w - round(56 * MM)]
    mx = x_title
    for cw in meta_cols[:-1]:
        mx += cw
        draw.line((mx, y0, mx, y1), fill="black", width=2)
    for i in range(1, 4):
        draw.line((x_title, y0 + i * round(TITLE_H / 4), x1, y0 + i * round(TITLE_H / 4)), fill="black", width=2)
    text_center(draw, (x_title, y0, x_title + meta_cols[0], y0 + round(TITLE_H / 4)), "Лит.", F_TINY)
    text_center(draw, (x_title + meta_cols[0], y0, x_title + meta_cols[0] + meta_cols[1], y0 + round(TITLE_H / 4)), "Лист", F_TINY)
    text_center(draw, (x_title + meta_cols[0] + meta_cols[1], y0, x1, y0 + round(TITLE_H / 4)), "Листов", F_TINY)
    text_center(draw, (x_title, y0 + round(TITLE_H / 4), x_title + meta_cols[0], y0 + round(TITLE_H / 2)), "", F_BODY)
    text_center(draw, (x_title + meta_cols[0], y0 + round(TITLE_H / 4), x_title + meta_cols[0] + meta_cols[1], y0 + round(TITLE_H / 2)), str(page_no), F_BODY)
    text_center(draw, (x_title + meta_cols[0] + meta_cols[1], y0 + round(TITLE_H / 4), x1, y0 + round(TITLE_H / 2)), "8", F_BODY)
    text_center(draw, (x_title, y0 + round(TITLE_H / 2), x1, y1), doc_code.replace(" – ", "\n"), F_CODE_BOX)


def make_page(page_no: int, title: str, src_name: str, doc_code: str) -> Path:
    img = Image.new("RGB", (W, H), "white")
    draw = ImageDraw.Draw(img)
    draw.rectangle((LEFT, TOP, FRAME_R, FRAME_B), outline="black", width=6)
    text_center(draw, (LEFT, TOP + 20, FRAME_R, TOP + 95), doc_code, F_CODE)
    paste_fit(img, SRC / src_name, (LEFT + 55, TOP + 115, FRAME_R - 55, TITLE_Y - 70))
    draw_title_block(draw, page_no, title, doc_code)
    out = OUT / f"graph_material_page_{page_no:02d}.png"
    img.save(out)
    return out


def main() -> None:
    for i, (title, src, doc_code) in enumerate(zip(TITLES, SRC_NAMES, DOC_CODES), start=1):
        print(make_page(i, title, src, doc_code))


if __name__ == "__main__":
    main()
