from __future__ import annotations

import shutil
import zipfile
from pathlib import Path

from lxml import etree

import fill_provided_graph_template as base


OUT_PATH = Path.home() / "Downloads" / "Граф_материал_модель_робота_с_подписью.docx"
MATERIAL = {
    "n": 1,
    "image": Path("D:/lidar/vkr_graph_assets/robot_model.png"),
    "short": "модель_робота",
    "title": "Модель мобильного робота с оптическим дальномером в виртуальной среде",
}
CAPTION = "Рисунок 1 – Модель мобильного робота с оптическим дальномером"


def qn(prefix: str, name: str) -> str:
    return f"{{{base.NS[prefix]}}}{name}"


def make_caption_anchor(text: str, doc_pr_id: int, y_mm: float) -> etree._Element:
    cx = base.emu_mm(160)
    cy = base.emu_mm(14)
    x = base.emu_mm(25)
    y = base.emu_mm(y_mm)

    anchor = etree.Element(
        qn("wp", "anchor"),
        nsmap={"wp": base.NS["wp"], "a": base.NS["a"], "wps": "http://schemas.microsoft.com/office/word/2010/wordprocessingShape"},
    )
    anchor.attrib.update(
        {
            "distT": "0",
            "distB": "0",
            "distL": "114300",
            "distR": "114300",
            "simplePos": "0",
            "relativeHeight": "251656000",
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
    etree.SubElement(anchor, qn("wp", "docPr"), id=str(doc_pr_id), name="Подпись к рисунку")
    etree.SubElement(anchor, qn("wp", "cNvGraphicFramePr"))

    graphic = etree.SubElement(anchor, qn("a", "graphic"))
    graphic_data = etree.SubElement(
        graphic,
        qn("a", "graphicData"),
        uri="http://schemas.microsoft.com/office/word/2010/wordprocessingShape",
    )
    wsp = etree.SubElement(graphic_data, f"{{http://schemas.microsoft.com/office/word/2010/wordprocessingShape}}wsp")
    etree.SubElement(wsp, f"{{http://schemas.microsoft.com/office/word/2010/wordprocessingShape}}cNvSpPr", txBox="1")
    sp_pr = etree.SubElement(wsp, f"{{http://schemas.microsoft.com/office/word/2010/wordprocessingShape}}spPr")
    xfrm = etree.SubElement(sp_pr, qn("a", "xfrm"))
    etree.SubElement(xfrm, qn("a", "off"), x="0", y="0")
    etree.SubElement(xfrm, qn("a", "ext"), cx=str(cx), cy=str(cy))
    etree.SubElement(sp_pr, qn("a", "prstGeom"), prst="rect").append(etree.Element(qn("a", "avLst")))
    etree.SubElement(sp_pr, qn("a", "noFill"))
    line = etree.SubElement(sp_pr, qn("a", "ln"), w="0")
    etree.SubElement(line, qn("a", "noFill"))

    txbx = etree.SubElement(wsp, f"{{http://schemas.microsoft.com/office/word/2010/wordprocessingShape}}txbx")
    txbx_content = etree.SubElement(txbx, qn("w", "txbxContent"))
    paragraph = etree.SubElement(txbx_content, qn("w", "p"))
    p_pr = etree.SubElement(paragraph, qn("w", "pPr"))
    etree.SubElement(p_pr, qn("w", "jc"), {qn("w", "val"): "center"})
    run = etree.SubElement(paragraph, qn("w", "r"))
    r_pr = etree.SubElement(run, qn("w", "rPr"))
    etree.SubElement(r_pr, qn("w", "rFonts"), {qn("w", "ascii"): "Arial", qn("w", "hAnsi"): "Arial", qn("w", "eastAsia"): "Arial"})
    etree.SubElement(r_pr, qn("w", "sz"), {qn("w", "val"): "20"})
    etree.SubElement(run, qn("w", "t")).text = text
    etree.SubElement(wsp, f"{{http://schemas.microsoft.com/office/word/2010/wordprocessingShape}}bodyPr", wrap="square", anchor="ctr")
    return anchor


def make_file() -> Path:
    shutil.copyfile(base.TEMPLATE, OUT_PATH)
    with zipfile.ZipFile(OUT_PATH, "r") as zin:
        entries = {name: zin.read(name) for name in zin.namelist()}

    document_root = etree.fromstring(entries["word/document.xml"])
    rels_root = etree.fromstring(entries["word/_rels/document.xml.rels"])
    types_root = etree.fromstring(entries["[Content_Types].xml"])

    rid = base.next_relationship_id(rels_root)
    image_name = "graph_material_robot.png"
    media_path = f"word/media/{image_name}"
    rel = etree.Element(base.qn("pr", "Relationship"))
    rel.set("Id", rid)
    rel.set("Type", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image")
    rel.set("Target", f"media/{image_name}")
    rels_root.append(rel)

    base.add_png_content_type(types_root)
    base.update_text_nodes(document_root, MATERIAL)
    base.insert_image_anchor(document_root, rid, MATERIAL)

    first_paragraph = document_root.find(".//w:p", namespaces=base.NS)
    if first_paragraph is None:
        raise RuntimeError("No paragraph found in template")
    caption_run = etree.Element(base.qn("w", "r"))
    caption_run.append(make_caption_anchor(CAPTION, 9010, 152))
    first_paragraph.append(caption_run)

    entries["word/document.xml"] = etree.tostring(document_root, xml_declaration=True, encoding="UTF-8", standalone=True)
    entries["word/_rels/document.xml.rels"] = etree.tostring(rels_root, xml_declaration=True, encoding="UTF-8", standalone=True)
    entries["[Content_Types].xml"] = etree.tostring(types_root, xml_declaration=True, encoding="UTF-8", standalone=True)
    entries[media_path] = MATERIAL["image"].read_bytes()

    with zipfile.ZipFile(OUT_PATH, "w", zipfile.ZIP_DEFLATED) as zout:
        for name, data in entries.items():
            zout.writestr(name, data)
    return OUT_PATH


if __name__ == "__main__":
    print(make_file())
