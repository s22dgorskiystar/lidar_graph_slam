import copy
import glob
import os
import shutil
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path


W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
NS = {"w": W_NS}

ET.register_namespace("w", W_NS)
ET.register_namespace("r", "http://schemas.openxmlformats.org/officeDocument/2006/relationships")
ET.register_namespace("wp", "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing")
ET.register_namespace("a", "http://schemas.openxmlformats.org/drawingml/2006/main")
ET.register_namespace("pic", "http://schemas.openxmlformats.org/drawingml/2006/picture")
ET.register_namespace("wps", "http://schemas.microsoft.com/office/word/2010/wordprocessingShape")
ET.register_namespace("v", "urn:schemas-microsoft-com:vml")
ET.register_namespace("o", "urn:schemas-microsoft-com:office:office")
ET.register_namespace("w10", "urn:schemas-microsoft-com:office:word")
ET.register_namespace("mc", "http://schemas.openxmlformats.org/markup-compatibility/2006")
ET.register_namespace("w14", "http://schemas.microsoft.com/office/word/2010/wordml")
ET.register_namespace("w15", "http://schemas.microsoft.com/office/word/2012/wordml")


def q(tag):
    return f"{{{W_NS}}}{tag}"


def page_break_para():
    p = ET.Element(q("p"))
    r = ET.SubElement(p, q("r"))
    br = ET.SubElement(r, q("br"))
    br.set(q("type"), "page")
    return p


def find_source_docx():
    for file_path in glob.glob(r"C:\Users\gorsk\Downloads\*.docx"):
        if "(3)" in os.path.basename(file_path):
            return file_path
    raise FileNotFoundError("Source DOCX with '(3)' was not found in Downloads")


def set_leaf_number(elements, number):
    leaf = "\u041b\u0438\u0441\u0442"
    for element in elements:
        for text in element.findall(".//w:t", NS):
            if text.text:
                text.text = text.text.replace(leaf + "1", leaf + str(number))
                text.text = text.text.replace(leaf + " 1", leaf + " " + str(number))


def build_docx(page_count):
    src = find_source_docx()
    out = rf"D:\lidar\frame_{page_count}_pages.docx"

    with zipfile.ZipFile(src, "r") as zin:
        root = ET.fromstring(zin.read("word/document.xml"))
        body = root.find("w:body", NS)
        children = list(body)
        sect = children[-1]
        page_content = children[:-1]

        for child in list(body):
            body.remove(child)

        for i in range(1, page_count + 1):
            copied = [copy.deepcopy(element) for element in page_content]
            set_leaf_number(copied, i)
            for element in copied:
                body.append(element)
            if i < page_count:
                body.append(page_break_para())

        body.append(copy.deepcopy(sect))
        new_xml = ET.tostring(root, encoding="utf-8", xml_declaration=True)

        tmp = out + ".tmp"
        with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                data = zin.read(item.filename)
                if item.filename == "word/document.xml":
                    data = new_xml
                zout.writestr(item, data)

    shutil.move(tmp, out)
    return out


if __name__ == "__main__":
    pages = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    result = build_docx(pages)
    print(result)
    print(Path(result).stat().st_size)
