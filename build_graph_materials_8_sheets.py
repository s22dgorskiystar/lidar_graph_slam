from __future__ import annotations

import math
import shutil
import textwrap
import zipfile
from copy import deepcopy
from pathlib import Path

from lxml import etree
from PIL import Image, ImageDraw, ImageFont


BASE = Path("D:/lidar")
ASSETS = BASE / "vkr_graph_assets"
TEMPLATE = BASE / "frame_7_pages.docx"
OUT = Path.home() / "Downloads" / "Графические_материалы_8_листов.docx"
IMG_DIR = BASE / "graph_materials_8_assets"
IMG_DIR.mkdir(exist_ok=True)

NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "wp": "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "pic": "http://schemas.openxmlformats.org/drawingml/2006/picture",
    "pr": "http://schemas.openxmlformats.org/package/2006/relationships",
    "ct": "http://schemas.openxmlformats.org/package/2006/content-types",
}


def qn(prefix: str, name: str) -> str:
    return f"{{{NS[prefix]}}}{name}"


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    candidates = [
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/timesbd.ttf" if bold else "C:/Windows/Fonts/times.ttf",
    ]
    for candidate in candidates:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()


F_TITLE = font(42, True)
F_HEAD = font(30, True)
F_BODY = font(26)
F_SMALL = font(22)


def wrap(text: str, width: int) -> str:
    lines: list[str] = []
    for part in text.split("\n"):
        lines.extend(textwrap.wrap(part, width=width) or [""])
    return "\n".join(lines)


def draw_center(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], text: str, fnt, fill=(0, 0, 0), width=28) -> None:
    text = wrap(text, width)
    bbox = draw.multiline_textbbox((0, 0), text, font=fnt, spacing=6, align="center")
    x = (box[0] + box[2] - (bbox[2] - bbox[0])) / 2
    y = (box[1] + box[3] - (bbox[3] - bbox[1])) / 2
    draw.multiline_text((x, y), text, font=fnt, fill=fill, spacing=6, align="center")


def load_fit(path: Path, box: tuple[int, int, int, int]) -> Image.Image:
    image = Image.open(path).convert("RGB")
    bw, bh = box[2] - box[0], box[3] - box[1]
    scale = min(bw / image.width, bh / image.height)
    return image.resize((int(image.width * scale), int(image.height * scale)), Image.LANCZOS)


def paste_fit(canvas: Image.Image, path: Path, box: tuple[int, int, int, int]) -> None:
    image = load_fit(path, box)
    x = box[0] + (box[2] - box[0] - image.width) // 2
    y = box[1] + (box[3] - box[1] - image.height) // 2
    canvas.paste(image, (x, y))


def make_canvas() -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGB", (1800, 2250), "white")
    return img, ImageDraw.Draw(img)


def panel(draw, box, title=None):
    draw.rounded_rectangle(box, radius=18, outline=(40, 40, 40), width=4, fill=(250, 250, 250))
    if title:
        draw.rounded_rectangle((box[0], box[1], box[2], box[1] + 78), radius=18, outline=(40, 40, 40), width=4, fill=(226, 239, 218))
        draw.rectangle((box[0] + 4, box[1] + 48, box[2] - 4, box[1] + 78), fill=(226, 239, 218))
        draw.text((box[0] + 24, box[1] + 20), title, font=F_HEAD, fill=(0, 0, 0))


def robot_icon(draw, cx, cy, color, label, details):
    draw.rounded_rectangle((cx - 150, cy - 55, cx + 150, cy + 70), radius=24, fill=color, outline=(30, 30, 30), width=4)
    draw.ellipse((cx - 122, cy + 40, cx - 55, cy + 107), fill=(30, 30, 30))
    draw.ellipse((cx + 55, cy + 40, cx + 122, cy + 107), fill=(30, 30, 30))
    draw.rectangle((cx - 70, cy - 112, cx + 70, cy - 55), fill=(230, 230, 230), outline=(30, 30, 30), width=4)
    draw.ellipse((cx - 42, cy - 142, cx + 42, cy - 58), fill=(40, 40, 40))
    draw.arc((cx - 105, cy - 170, cx + 105, cy + 40), 205, 335, fill=(45, 120, 190), width=8)
    draw_center(draw, (cx - 230, cy + 135, cx + 230, cy + 200), label, F_HEAD, width=23)
    draw_center(draw, (cx - 230, cy + 205, cx + 230, cy + 310), details, F_SMALL, width=33)


def create_robot_examples() -> Path:
    img, draw = make_canvas()
    draw_center(draw, (80, 45, 1720, 145), "Примеры роботов для картографирования помещений", F_TITLE, width=60)
    boxes = [(90, 250, 560, 1880), (665, 250, 1135, 1880), (1240, 250, 1710, 1880)]
    titles = ["Учебная платформа", "Исследовательский робот", "Сервисный AMR"]
    desc = [
        "Компактная база с лидаром для отработки SLAM в лабораторных помещениях",
        "Мобильная платформа с дальномером, одометрией и вычислительным модулем",
        "Автономная тележка для построения карты коридоров и складских зон",
    ]
    colors = [(218, 232, 252), (226, 239, 218), (255, 242, 204)]
    for i, b in enumerate(boxes):
        panel(draw, b, titles[i])
        robot_icon(draw, (b[0] + b[2]) // 2, 720, colors[i], titles[i], desc[i])
        draw.line((b[0] + 55, 1350, b[2] - 55, 1350), fill=(120, 120, 120), width=3)
        bullets = ["2D/3D дальномер", "одометрия приводов", "построение карты", "оценка траектории"]
        y = 1420
        for bullet in bullets:
            draw.ellipse((b[0] + 78, y + 9, b[0] + 94, y + 25), fill=(45, 120, 190))
            draw.text((b[0] + 112, y), bullet, font=F_BODY, fill=(0, 0, 0))
            y += 78
    path = IMG_DIR / "sheet_01_robot_examples.png"
    img.save(path)
    return path


def create_scene_dimensions() -> Path:
    img, draw = make_canvas()
    draw_center(draw, (80, 45, 1720, 145), "Схемы тестовых виртуальных сцен с основными геометрическими размерами", F_TITLE, width=62)
    scenes = [
        ("Базовая сцена", (180, 280, 760, 790), "6,0 м", "4,0 м", [(350, 430, 450, 530), (560, 610, 650, 690)]),
        ("Сцена с препятствиями", (1010, 280, 1590, 790), "6,0 м", "4,0 м", [(1120, 410, 1230, 520), (1370, 360, 1480, 470), (1280, 630, 1420, 710)]),
        ("Коридорная сцена", (350, 1120, 1450, 1780), "8,0 м", "5,0 м", [(520, 1280, 1230, 1370), (770, 1510, 1420, 1600), (520, 1600, 690, 1700)]),
    ]
    for title, rect, w_label, h_label, obstacles in scenes:
        panel(draw, (rect[0] - 60, rect[1] - 105, rect[2] + 60, rect[3] + 150), title)
        draw.rectangle(rect, outline=(20, 20, 20), width=7, fill=(245, 250, 255))
        for obs in obstacles:
            draw.rectangle(obs, fill=(120, 120, 120), outline=(20, 20, 20), width=3)
        draw.line((rect[0], rect[3] + 48, rect[2], rect[3] + 48), fill=(20, 20, 20), width=4)
        draw.polygon([(rect[0], rect[3] + 48), (rect[0] + 18, rect[3] + 38), (rect[0] + 18, rect[3] + 58)], fill=(20, 20, 20))
        draw.polygon([(rect[2], rect[3] + 48), (rect[2] - 18, rect[3] + 38), (rect[2] - 18, rect[3] + 58)], fill=(20, 20, 20))
        draw_center(draw, (rect[0], rect[3] + 65, rect[2], rect[3] + 112), w_label, F_BODY)
        draw.line((rect[2] + 45, rect[1], rect[2] + 45, rect[3]), fill=(20, 20, 20), width=4)
        draw.polygon([(rect[2] + 45, rect[1]), (rect[2] + 35, rect[1] + 18), (rect[2] + 55, rect[1] + 18)], fill=(20, 20, 20))
        draw.polygon([(rect[2] + 45, rect[3]), (rect[2] + 35, rect[3] - 18), (rect[2] + 55, rect[3] - 18)], fill=(20, 20, 20))
        draw.text((rect[2] + 68, (rect[1] + rect[3]) // 2), h_label, font=F_BODY, fill=(0, 0, 0), anchor="lm")
    path = IMG_DIR / "sheet_06_scene_dimensions.png"
    img.save(path)
    return path


def compose_sheet(title: str, items: list[tuple[Path, str]], filename: str) -> Path:
    img, draw = make_canvas()
    draw_center(draw, (80, 45, 1720, 145), title, F_TITLE, width=62)
    if len(items) == 1:
        b = (120, 230, 1680, 1930)
        panel(draw, b)
        paste_fit(img, items[0][0], (b[0] + 45, b[1] + 45, b[2] - 45, b[3] - 130))
        draw_center(draw, (b[0] + 40, b[3] - 105, b[2] - 40, b[3] - 20), items[0][1], F_BODY, width=62)
    elif len(items) == 2:
        boxes = [(100, 240, 1700, 1020), (100, 1120, 1700, 1900)]
        for (path, caption), b in zip(items, boxes):
            panel(draw, b)
            paste_fit(img, path, (b[0] + 35, b[1] + 35, b[2] - 35, b[3] - 115))
            draw_center(draw, (b[0] + 35, b[3] - 100, b[2] - 35, b[3] - 15), caption, F_BODY, width=58)
    else:
        boxes = [(95, 240, 865, 1010), (935, 240, 1705, 1010), (95, 1110, 865, 1880), (935, 1110, 1705, 1880)]
        for (path, caption), b in zip(items, boxes):
            panel(draw, b)
            paste_fit(img, path, (b[0] + 30, b[1] + 30, b[2] - 30, b[3] - 115))
            draw_center(draw, (b[0] + 25, b[3] - 100, b[2] - 25, b[3] - 15), caption, F_SMALL, width=35)
    path = IMG_DIR / filename
    img.save(path)
    return path


def make_material_images() -> list[Path]:
    return [
        create_robot_examples(),
        compose_sheet(
            "Блок-схема алгоритмического обеспечения системы",
            [
                (BASE / "flowchart_2_1_system.png", "Общий цикл обработки данных и управления"),
                (BASE / "flowchart_2_5_modules.png", "Взаимодействие программных модулей"),
            ],
            "sheet_02_algorithmic_support.png",
        ),
        compose_sheet(
            "Внешний вид виртуальной модели мобильного робота",
            [(ASSETS / "robot_model.png", "Модель мобильного робота с оптическим дальномером в виртуальной среде")],
            "sheet_03_robot_model.png",
        ),
        compose_sheet(
            "Блок-схема алгоритма движения автономного мобильного робота",
            [(BASE / "flowchart_2_2_motion.png", "Алгоритм автономного движения по заданному маршруту")],
            "sheet_04_motion_algorithm.png",
        ),
        compose_sheet(
            "Блок-схема алгоритма одновременной локализации и картографирования",
            [(BASE / "slam_algorithm_flowchart.png", "Алгоритм SLAM: обработка скана, оценка положения и обновление карты")],
            "sheet_05_slam_algorithm.png",
        ),
        create_scene_dimensions(),
        compose_sheet(
            "Карты среды и траектории движения мобильного робота",
            [
                (ASSETS / "base_map.png", "Базовая карта и траектория движения"),
                (ASSETS / "map_compare.png", "Сравнение построенной карты с эталонной сценой"),
                (ASSETS / "noise_map.png", "Карта при увеличенном шуме измерений"),
            ],
            "sheet_07_maps_trajectories.png",
        ),
        compose_sheet(
            "Экспериментальные оценки ошибок локализации и картографирования",
            [
                (ASSETS / "loc_table.png", "Численные значения ошибки локализации"),
                (ASSETS / "map_eval_table.png", "Оценка качества построенных карт"),
                (ASSETS / "speed_chart.png", "Влияние скорости движения на точность карты"),
                (ASSETS / "objects_chart.png", "Влияние числа ориентиров на точность карты"),
            ],
            "sheet_08_error_estimates.png",
        ),
    ]


def emu_mm(value: float) -> int:
    return int(round(value * 36000))


def fit_image_mm(image_path: Path, max_w_mm: float = 170, max_h_mm: float = 205) -> tuple[int, int]:
    image = Image.open(image_path)
    w_mm = image.width / 96 * 25.4
    h_mm = image.height / 96 * 25.4
    scale = min(max_w_mm / w_mm, max_h_mm / h_mm)
    return emu_mm(w_mm * scale), emu_mm(h_mm * scale)


def next_relationship_id(rels_root: etree._Element) -> str:
    max_id = 0
    for rel in rels_root.findall(qn("pr", "Relationship")):
        rid = rel.get("Id", "")
        if rid.startswith("rId") and rid[3:].isdigit():
            max_id = max(max_id, int(rid[3:]))
    return f"rId{max_id + 1}"


def add_png_content_type(types_root: etree._Element) -> None:
    for default in types_root.findall(qn("ct", "Default")):
        if default.get("Extension") == "png":
            return
    default = etree.Element(qn("ct", "Default"))
    default.set("Extension", "png")
    default.set("ContentType", "image/png")
    types_root.insert(0, default)


def make_picture_anchor(rid: str, doc_pr_id: int, image_name: str, cx: int, cy: int) -> etree._Element:
    x = emu_mm((210 - cx / 36000) / 2)
    y = emu_mm(18)
    anchor = etree.Element(qn("wp", "anchor"), nsmap={"wp": NS["wp"], "a": NS["a"], "pic": NS["pic"], "r": NS["r"]})
    anchor.attrib.update(
        {
            "distT": "0",
            "distB": "0",
            "distL": "114300",
            "distR": "114300",
            "simplePos": "0",
            "relativeHeight": "251657000",
            "behindDoc": "0",
            "locked": "0",
            "layoutInCell": "1",
            "allowOverlap": "1",
        }
    )
    etree.SubElement(anchor, qn("wp", "simplePos"), x="0", y="0")
    pos_h = etree.SubElement(anchor, qn("wp", "positionH"), relativeFrom="page")
    etree.SubElement(pos_h, qn("wp", "posOffset")).text = str(x)
    pos_v = etree.SubElement(anchor, qn("wp", "positionV"), relativeFrom="page")
    etree.SubElement(pos_v, qn("wp", "posOffset")).text = str(y)
    etree.SubElement(anchor, qn("wp", "extent"), cx=str(cx), cy=str(cy))
    etree.SubElement(anchor, qn("wp", "effectExtent"), l="0", t="0", r="0", b="0")
    etree.SubElement(anchor, qn("wp", "wrapNone"))
    etree.SubElement(anchor, qn("wp", "docPr"), id=str(doc_pr_id), name=image_name)
    etree.SubElement(anchor, qn("wp", "cNvGraphicFramePr"))
    graphic = etree.SubElement(anchor, qn("a", "graphic"))
    graphic_data = etree.SubElement(graphic, qn("a", "graphicData"), uri=NS["pic"])
    pic = etree.SubElement(graphic_data, qn("pic", "pic"))
    nv = etree.SubElement(pic, qn("pic", "nvPicPr"))
    etree.SubElement(nv, qn("pic", "cNvPr"), id="0", name=image_name)
    etree.SubElement(nv, qn("pic", "cNvPicPr"))
    blip_fill = etree.SubElement(pic, qn("pic", "blipFill"))
    blip = etree.SubElement(blip_fill, qn("a", "blip"))
    blip.set(qn("r", "embed"), rid)
    stretch = etree.SubElement(blip_fill, qn("a", "stretch"))
    etree.SubElement(stretch, qn("a", "fillRect"))
    sp_pr = etree.SubElement(pic, qn("pic", "spPr"))
    xfrm = etree.SubElement(sp_pr, qn("a", "xfrm"))
    etree.SubElement(xfrm, qn("a", "off"), x="0", y="0")
    etree.SubElement(xfrm, qn("a", "ext"), cx=str(cx), cy=str(cy))
    geom = etree.SubElement(sp_pr, qn("a", "prstGeom"), prst="rect")
    etree.SubElement(geom, qn("a", "avLst"))
    return anchor


def insert_image_anchor(paragraph: etree._Element, rid: str, page: int, image_path: Path) -> None:
    cx, cy = fit_image_mm(image_path)
    drawing = etree.Element(qn("w", "drawing"))
    drawing.append(make_picture_anchor(rid, 9100 + page, image_path.name, cx, cy))
    run = etree.Element(qn("w", "r"))
    run.append(drawing)
    paragraph.append(run)


def set_title_block_text(page_paragraph: etree._Element, page_no: int, title: str) -> None:
    texts = page_paragraph.xpath(".//w:t", namespaces=NS)
    # The supplied frame stores two visible copies of the main title block in
    # one paragraph. These are the stable text-node positions in that template.
    for i, value in {
        0: "Горский В.О.",
        1: "Диане С. А. К.",
        19: str(page_no),
        20: f"22К0740-ГМ-{page_no:02d}",
        28: "Горский В.О.",
        31: "Диане С. А. К.",
        32: "Институт искусственного интеллекта",
        33: "КРБО-02-22",
        43: title,
        46: "8",
        56: str(page_no),
        57: f"22К0740-ГМ-{page_no:02d}",
        65: "Горский В.О.",
        68: "Диане С. А. К.",
        69: "Институт искусственного интеллекта",
        70: "КРБО-02-22",
        80: title,
        83: "8",
    }.items():
        if i < len(texts):
            texts[i].text = value

    for i in (3, 5, 7, 8, 10, 12, 21, 22, 23, 24, 34, 35, 36, 37, 38, 39, 58, 59, 60, 61, 71, 72, 73, 74, 75, 76):
        if i < len(texts):
            texts[i].text = ""

    # Fallback for pages whose text-box order differs.
    for node in texts:
        if node.text in {"Консульт.", "Конс.", "Морозов А.А."}:
            node.text = ""
        elif node.text == "Название 1":
            node.text = title
        elif node.text == "Искусственный интеллект":
            node.text = "Институт искусственного интеллекта"


def set_corner_code_text(page_paragraph: etree._Element, page_no: int) -> None:
    texts = page_paragraph.xpath(".//w:t", namespaces=NS)
    for start in (0, 10):
        if start < len(texts):
            texts[start].text = f"22К0740-ГМ-{page_no:02d}"
        for i in range(start + 1, min(start + 10, len(texts))):
            texts[i].text = ""


def build_docx(image_paths: list[Path], titles: list[str]) -> Path:
    shutil.copyfile(TEMPLATE, OUT)
    with zipfile.ZipFile(OUT, "r") as zin:
        entries = {name: zin.read(name) for name in zin.namelist()}

    document_root = etree.fromstring(entries["word/document.xml"])
    rels_root = etree.fromstring(entries["word/_rels/document.xml.rels"])
    types_root = etree.fromstring(entries["[Content_Types].xml"])
    body = document_root.find(".//w:body", namespaces=NS)
    children = list(body)

    # Duplicate the last page block to get 8 pages.
    page_blocks = [children[i : i + 8] for i in range(0, 48, 8)] + [children[48:55]]
    last_block = [deepcopy(el) for el in page_blocks[-1]]
    page_break_p = etree.Element(qn("w", "p"))
    run = etree.SubElement(page_break_p, qn("w", "r"))
    br = etree.SubElement(run, qn("w", "br"))
    br.set(qn("w", "type"), "page")
    body.insert(len(body) - 1, page_break_p)
    for el in last_block:
        body.insert(len(body) - 1, el)

    children = list(body)
    page_starts = [0, 8, 16, 24, 32, 40, 48, 56]
    add_png_content_type(types_root)
    media_entries: dict[str, bytes] = {}

    for idx, start in enumerate(page_starts, start=1):
        set_corner_code_text(children[start], idx)
        title_p = children[start + 6]
        set_title_block_text(title_p, idx, titles[idx - 1])
        image_p = children[start + 1]
        rid = next_relationship_id(rels_root)
        image_name = f"graph_sheet_{idx:02d}.png"
        rel = etree.Element(qn("pr", "Relationship"))
        rel.set("Id", rid)
        rel.set("Type", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image")
        rel.set("Target", f"media/{image_name}")
        rels_root.append(rel)
        insert_image_anchor(image_p, rid, idx, image_paths[idx - 1])
        media_entries[f"word/media/{image_name}"] = image_paths[idx - 1].read_bytes()

    entries["word/document.xml"] = etree.tostring(document_root, xml_declaration=True, encoding="UTF-8", standalone=True)
    entries["word/_rels/document.xml.rels"] = etree.tostring(rels_root, xml_declaration=True, encoding="UTF-8", standalone=True)
    entries["[Content_Types].xml"] = etree.tostring(types_root, xml_declaration=True, encoding="UTF-8", standalone=True)
    entries.update(media_entries)

    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as zout:
        for name, data in entries.items():
            zout.writestr(name, data)
    return OUT


def main() -> None:
    titles = [
        "Примеры роботов для картографирования помещений",
        "Блок-схема алгоритмического обеспечения системы",
        "Внешний вид виртуальной модели мобильного робота",
        "Блок-схема алгоритма движения автономного мобильного робота",
        "Блок-схема алгоритма одновременной локализации и картографирования",
        "Схемы тестовых виртуальных сцен с основными геометрическими размерами",
        "Карты среды и траектории движения мобильного робота",
        "Экспериментальные оценки ошибок локализации и картографирования",
    ]
    images = make_material_images()
    out = build_docx(images, titles)
    print(out)


if __name__ == "__main__":
    main()
