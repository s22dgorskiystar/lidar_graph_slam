from __future__ import annotations

import shutil
import zipfile
from copy import deepcopy
from pathlib import Path

from lxml import etree
from PIL import Image


TEMPLATE = Path.home() / "Downloads" / "Граф материалы (3).docx"
OUT_DIR = Path.home() / "Downloads" / "Графические_материалы_в_шаблоне"
OUT_DIR.mkdir(parents=True, exist_ok=True)

MATERIALS = [
    {
        "n": 1,
        "image": Path("D:/lidar/vkr_graph_assets/ius_structure.png"),
        "short": "структура_ИУС",
        "title": "Обобщенная структура информационно-управляющей системы мобильного робота",
    },
    {
        "n": 2,
        "image": Path("D:/lidar/vkr_graph_assets/robot_model.png"),
        "short": "модель_робота",
        "title": "Модель мобильного робота с оптическим дальномером в виртуальной среде",
    },
    {
        "n": 3,
        "image": Path("D:/lidar/vkr_graph_assets/map_compare.png"),
        "short": "карта_и_траектории",
        "title": "Результаты построения карты и траекторий движения мобильного робота",
    },
    {
        "n": 4,
        "image": Path("D:/lidar/vkr_graph_assets/speed_chart.png"),
        "short": "точность_от_скорости",
        "title": "Зависимость точности построения карты от скорости движения робота",
    },
]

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


def emu_mm(value: float) -> int:
    return int(round(value * 36000))


def fit_image_mm(image_path: Path, max_w_mm: float = 155, max_h_mm: float = 165) -> tuple[int, int]:
    image = Image.open(image_path)
    # 96 dpi is the conventional OOXML screen-pixel mapping.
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


def split_title(title: str) -> str:
    return title


def update_text_nodes(root: etree._Element, material: dict) -> None:
    title = split_title(material["title"])
    code = f"22К0740-ГМ-{material['n']:02d}"
    code_heads = {"РТУ МИРЭА.01.", "РТУ МИРЭА.01.О"}
    code_parts = {"О", "РБ", "ПД", "1–15", ".", "0", "3", "06", ".06", "ПД1–15.0"}

    for text in root.xpath(".//w:t", namespaces=NS):
        value = text.text or ""
        if value in code_heads:
            text.text = code
        elif value in code_parts:
            text.text = ""
        elif value == "Название 1":
            text.text = title
        elif value == "6":
            text.text = "1"
        elif value == "Искусственный интеллект":
            text.text = "Институт искусственного интеллекта"
        elif value == "Кафедра проблем управления":
            text.text = "Кафедра проблем управления"
        elif value == "КР":
            text.text = "22К0740"

    for box in root.xpath(".//w:txbxContent", namespaces=NS):
        values = [node.text or "" for node in box.xpath(".//w:t", namespaces=NS)]
        if "Институт искусственного интеллекта" in values and "22К0740" in values:
            after_group_code = False
            for node in box.xpath(".//w:t", namespaces=NS):
                if node.text == "22К0740":
                    after_group_code = True
                    continue
                if after_group_code and node.text in {"Б", "О-0", "1", "-", "2"}:
                    node.text = ""


def make_picture_anchor(rid: str, doc_pr_id: int, image_name: str, cx: int, cy: int) -> etree._Element:
    # Working area of the supplied A4 frame: centered above the title block.
    x = emu_mm((210 - cx / 36000) / 2)
    y = emu_mm(45)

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
    etree.SubElement(blip_fill, qn("a", "stretch")).append(etree.Element(qn("a", "fillRect")))
    sp_pr = etree.SubElement(pic, qn("pic", "spPr"))
    xfrm = etree.SubElement(sp_pr, qn("a", "xfrm"))
    etree.SubElement(xfrm, qn("a", "off"), x="0", y="0")
    etree.SubElement(xfrm, qn("a", "ext"), cx=str(cx), cy=str(cy))
    etree.SubElement(sp_pr, qn("a", "prstGeom"), prst="rect").append(etree.Element(qn("a", "avLst")))
    return anchor


def insert_image_anchor(root: etree._Element, rid: str, material: dict) -> None:
    first_paragraph = root.find(".//w:p", namespaces=NS)
    if first_paragraph is None:
        raise RuntimeError("No paragraph found in template")

    cx, cy = fit_image_mm(material["image"])
    drawing = etree.Element(qn("w", "drawing"))
    drawing.append(make_picture_anchor(rid, 9000 + material["n"], material["image"].name, cx, cy))
    run = etree.Element(qn("w", "r"))
    run.append(drawing)
    first_paragraph.append(run)


def write_docx_from_template(material: dict) -> Path:
    out_path = OUT_DIR / f"Граф_материал_{material['n']:02d}_{material['short']}.docx"
    shutil.copyfile(TEMPLATE, out_path)

    with zipfile.ZipFile(out_path, "r") as zin:
        entries = {name: zin.read(name) for name in zin.namelist()}

    document_root = etree.fromstring(entries["word/document.xml"])
    rels_root = etree.fromstring(entries["word/_rels/document.xml.rels"])
    types_root = etree.fromstring(entries["[Content_Types].xml"])

    rid = next_relationship_id(rels_root)
    image_name = f"graph_material_{material['n']:02d}.png"
    media_path = f"word/media/{image_name}"

    rel = etree.Element(qn("pr", "Relationship"))
    rel.set("Id", rid)
    rel.set("Type", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image")
    rel.set("Target", f"media/{image_name}")
    rels_root.append(rel)

    add_png_content_type(types_root)
    update_text_nodes(document_root, material)
    insert_image_anchor(document_root, rid, material)

    entries["word/document.xml"] = etree.tostring(document_root, xml_declaration=True, encoding="UTF-8", standalone=True)
    entries["word/_rels/document.xml.rels"] = etree.tostring(rels_root, xml_declaration=True, encoding="UTF-8", standalone=True)
    entries["[Content_Types].xml"] = etree.tostring(types_root, xml_declaration=True, encoding="UTF-8", standalone=True)
    entries[media_path] = material["image"].read_bytes()

    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zout:
        for name, data in entries.items():
            zout.writestr(name, data)

    return out_path


def make_zip(paths: list[Path]) -> Path:
    zip_path = OUT_DIR.parent / "graph_materials_filled_template.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in paths:
            archive.write(path, path.name)
    return zip_path


if __name__ == "__main__":
    if not TEMPLATE.exists():
        raise FileNotFoundError(TEMPLATE)
    result_paths = [write_docx_from_template(material) for material in MATERIALS]
    result_paths.append(make_zip(result_paths))
    for result in result_paths:
        print(result)
