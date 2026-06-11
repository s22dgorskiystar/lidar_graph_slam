from pathlib import Path

import fitz
from PIL import Image, ImageDraw
from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_ROW_HEIGHT_RULE, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt


OUT_DIR = Path.home() / "Downloads" / "Графические_материалы_по_одному_листу"
OUT_DIR.mkdir(parents=True, exist_ok=True)

MATERIALS = [
    {
        "n": 1,
        "file": Path("D:/lidar/vkr_graph_assets/ius_structure.png"),
        "short": "структура_ИУС",
        "title": "Обобщенная структура информационно-управляющей системы мобильного робота",
    },
    {
        "n": 2,
        "file": Path("D:/lidar/vkr_graph_assets/robot_model.png"),
        "short": "модель_робота",
        "title": "Модель мобильного робота с оптическим дальномером в виртуальной среде",
    },
    {
        "n": 3,
        "file": Path("D:/lidar/vkr_graph_assets/map_compare.png"),
        "short": "карта_и_траектории",
        "title": "Результаты построения карты и траекторий движения мобильного робота",
    },
    {
        "n": 4,
        "file": Path("D:/lidar/vkr_graph_assets/speed_chart.png"),
        "short": "точность_от_скорости",
        "title": "Зависимость точности построения карты от скорости движения робота",
    },
]

INSTITUTE = "Институт искусственного интеллекта\n22К0740"
DEPT = "Кафедра\nпроблем\nуправления"
FONT_PATH = Path("C:/Windows/Fonts/arial.ttf")
FONT_BOLD_PATH = Path("C:/Windows/Fonts/arialbd.ttf")


def set_cell_text(cell, text, size=8, bold=False, align=WD_ALIGN_PARAGRAPH.CENTER):
    cell.text = ""
    for idx, line in enumerate(text.split("\n")):
        paragraph = cell.paragraphs[0] if idx == 0 else cell.add_paragraph()
        paragraph.alignment = align
        paragraph.paragraph_format.space_before = Pt(0)
        paragraph.paragraph_format.space_after = Pt(0)
        run = paragraph.add_run(line)
        run.font.name = "Arial"
        run._element.rPr.rFonts.set(qn("w:eastAsia"), "Arial")
        run.font.size = Pt(size)
        run.bold = bold
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def set_cell_width(cell, width_mm):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_w = tc_pr.first_child_found_in("w:tcW")
    if tc_w is None:
        tc_w = OxmlElement("w:tcW")
        tc_pr.append(tc_w)
    tc_w.set(qn("w:w"), str(int(width_mm * 56.7)))
    tc_w.set(qn("w:type"), "dxa")


def set_table_borders(table, size="8"):
    tbl_pr = table._tbl.tblPr
    borders = tbl_pr.first_child_found_in("w:tblBorders")
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tbl_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        element = borders.find(qn("w:" + edge))
        if element is None:
            element = OxmlElement("w:" + edge)
            borders.append(element)
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), size)
        element.set(qn("w:space"), "0")
        element.set(qn("w:color"), "000000")


def make_docx(mat):
    doc = Document()
    section = doc.sections[0]
    section.page_width = Mm(210)
    section.page_height = Mm(297)
    section.left_margin = Mm(20)
    section.right_margin = Mm(5)
    section.top_margin = Mm(5)
    section.bottom_margin = Mm(5)

    table = doc.add_table(rows=17, cols=12)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_borders(table)

    for row in table.rows:
        for cell in row.cells:
            set_cell_width(cell, 185 / 12)
            for paragraph in cell.paragraphs:
                paragraph.paragraph_format.space_before = Pt(0)
                paragraph.paragraph_format.space_after = Pt(0)

    for i in range(12):
        table.rows[i].height = Mm(18)
        table.rows[i].height_rule = WD_ROW_HEIGHT_RULE.EXACTLY
    for i in range(12, 17):
        table.rows[i].height = Mm(14.2)
        table.rows[i].height_rule = WD_ROW_HEIGHT_RULE.EXACTLY

    content = table.cell(0, 0).merge(table.cell(11, 11))
    content.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    paragraph = content.paragraphs[0]
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_before = Pt(0)
    paragraph.paragraph_format.space_after = Pt(0)

    image = Image.open(mat["file"])
    max_w_mm, max_h_mm = 165, 185
    image_w_mm = image.width / 96 * 25.4
    image_h_mm = image.height / 96 * 25.4
    ratio = min(max_w_mm / image_w_mm, max_h_mm / image_h_mm, 1.0)
    paragraph.add_run().add_picture(str(mat["file"]), width=Mm(image_w_mm * ratio))

    table.cell(12, 0).merge(table.cell(12, 3))
    table.cell(12, 4).merge(table.cell(12, 11))
    table.cell(13, 4).merge(table.cell(15, 8))
    table.cell(16, 4).merge(table.cell(16, 8))
    table.cell(15, 9).merge(table.cell(15, 10))
    table.cell(16, 9).merge(table.cell(16, 10))

    code = f"22К0740-ГМ-{mat['n']:02d}"
    set_cell_text(table.cell(12, 0), INSTITUTE, 8)
    set_cell_text(table.cell(12, 4), code, 10, bold=True)

    for row_index, role in enumerate(["Разраб.", "Пров.", "Н.контр.", "Утв."], start=13):
        set_cell_text(table.cell(row_index, 0), role, 7, align=WD_ALIGN_PARAGRAPH.LEFT)
        set_cell_text(table.cell(row_index, 1), "", 7)
        set_cell_text(table.cell(row_index, 2), "Подп.", 7)
        set_cell_text(table.cell(row_index, 3), "Дата", 7)

    set_cell_text(table.cell(13, 4), mat["title"], 11, bold=True)
    set_cell_text(table.cell(13, 9), "Лит.", 7)
    set_cell_text(table.cell(13, 10), "Лист", 7)
    set_cell_text(table.cell(13, 11), "Листов", 7)
    set_cell_text(table.cell(14, 9), "У", 9)
    set_cell_text(table.cell(14, 10), "1", 9)
    set_cell_text(table.cell(14, 11), "1", 9)
    set_cell_text(table.cell(15, 9), "Масштаб", 7)
    set_cell_text(table.cell(15, 11), "б/м", 8)
    set_cell_text(table.cell(16, 0), "Материал:", 7, align=WD_ALIGN_PARAGRAPH.LEFT)
    set_cell_text(table.cell(16, 1), "Графический материал ВКР", 7)
    set_cell_text(table.cell(16, 4), DEPT, 8, bold=True)
    set_cell_text(table.cell(16, 9), "Формат", 7)
    set_cell_text(table.cell(16, 11), "А4", 8)

    path = OUT_DIR / f"Графический_материал_{mat['n']:02d}_{mat['short']}.docx"
    doc.save(path)
    return path


def mm(value):
    return value * 72 / 25.4


def fit_rect(width, height, rect):
    scale = min(rect.width / width, rect.height / height)
    new_width, new_height = width * scale, height * scale
    x0 = rect.x0 + (rect.width - new_width) / 2
    y0 = rect.y0 + (rect.height - new_height) / 2
    return fitz.Rect(x0, y0, x0 + new_width, y0 + new_height)


def add_text(page, rect, text, size=8, bold=False, align=1):
    if bold and FONT_BOLD_PATH.exists():
        page.insert_font(fontname="ArialBoldCyr", fontfile=str(FONT_BOLD_PATH))
        fontname = "ArialBoldCyr"
    else:
        page.insert_font(fontname="ArialCyr", fontfile=str(FONT_PATH))
        fontname = "ArialCyr"
    page.insert_textbox(rect, text, fontsize=size, fontname=fontname, color=(0, 0, 0), align=align)


def make_pdf(mat):
    doc = fitz.open()
    page = doc.new_page(width=mm(210), height=mm(297))

    x0, y0 = mm(20), mm(5)
    width, height = mm(185), mm(287)
    content_height = mm(216)
    x1, y1 = x0 + width, y0 + height
    stamp_y = y0 + content_height

    page.draw_rect(fitz.Rect(x0, y0, x1, y1), color=(0, 0, 0), width=1)
    page.draw_line((x0, stamp_y), (x1, stamp_y), color=(0, 0, 0), width=1)

    pixmap = fitz.Pixmap(str(mat["file"]))
    image_rect = fit_rect(
        pixmap.width,
        pixmap.height,
        fitz.Rect(x0 + mm(8), y0 + mm(8), x1 - mm(8), stamp_y - mm(8)),
    )
    page.insert_image(image_rect, filename=str(mat["file"]))

    stamp_height = height - content_height
    cols = [x0 + i * width / 12 for i in range(13)]
    rows = [stamp_y + i * stamp_height / 5 for i in range(6)]
    for xx in cols:
        page.draw_line((xx, stamp_y), (xx, y1), color=(0, 0, 0), width=0.7)
    for yy in rows:
        page.draw_line((x0, yy), (x1, yy), color=(0, 0, 0), width=0.7)

    def merge(c0, r0, c1, r1):
        rect = fitz.Rect(cols[c0], rows[r0], cols[c1], rows[r1])
        page.draw_rect(rect, color=(1, 1, 1), fill=(1, 1, 1), width=0)
        page.draw_rect(rect, color=(0, 0, 0), width=0.7)
        return rect

    r_inst = merge(0, 0, 4, 1)
    r_code = merge(4, 0, 12, 1)
    r_title = merge(4, 1, 9, 4)
    r_dept = merge(4, 4, 9, 5)
    r_scale = merge(9, 3, 11, 4)
    r_format = merge(9, 4, 11, 5)
    r_mat = merge(0, 4, 4, 5)

    code = f"22К0740-ГМ-{mat['n']:02d}"
    add_text(page, r_inst + (2, 4, -2, -2), INSTITUTE, 7.2)
    add_text(page, r_code + (2, 5, -2, -2), code, 10, bold=True)
    add_text(page, r_title + (3, 12, -3, -3), mat["title"], 10.5, bold=True)
    add_text(page, r_dept + (2, 4, -2, -2), DEPT, 8, bold=True)
    add_text(page, r_scale + (2, 2, -2, -2), "Масштаб", 7)
    add_text(page, fitz.Rect(cols[11], rows[3], cols[12], rows[4]) + (1, 3, -1, -1), "б/м", 8)
    add_text(page, r_format + (2, 2, -2, -2), "Формат", 7)
    add_text(page, fitz.Rect(cols[11], rows[4], cols[12], rows[5]) + (1, 3, -1, -1), "А4", 8)
    add_text(page, r_mat + (3, 2, -3, -2), "Материал: графический материал ВКР", 7.2, align=0)

    for i, role in enumerate(["Разраб.", "Пров.", "Н.контр.", "Утв."]):
        row = i + 1
        add_text(page, fitz.Rect(cols[0], rows[row], cols[1], rows[row + 1]) + (2, 3, -1, -1), role, 6.8, align=0)
        add_text(page, fitz.Rect(cols[2], rows[row], cols[3], rows[row + 1]) + (1, 3, -1, -1), "Подп.", 6.8)
        add_text(page, fitz.Rect(cols[3], rows[row], cols[4], rows[row + 1]) + (1, 3, -1, -1), "Дата", 6.8)

    add_text(page, fitz.Rect(cols[9], rows[1], cols[10], rows[2]) + (1, 3, -1, -1), "Лит.", 6.8)
    add_text(page, fitz.Rect(cols[10], rows[1], cols[11], rows[2]) + (1, 3, -1, -1), "Лист", 6.8)
    add_text(page, fitz.Rect(cols[11], rows[1], cols[12], rows[2]) + (1, 3, -1, -1), "Листов", 6.8)
    add_text(page, fitz.Rect(cols[9], rows[2], cols[10], rows[3]) + (1, 3, -1, -1), "У", 9)
    add_text(page, fitz.Rect(cols[10], rows[2], cols[11], rows[3]) + (1, 3, -1, -1), "1", 9)
    add_text(page, fitz.Rect(cols[11], rows[2], cols[12], rows[3]) + (1, 3, -1, -1), "1", 9)

    path = OUT_DIR / f"Графический_материал_{mat['n']:02d}_{mat['short']}.pdf"
    doc.save(path)
    doc.close()
    return path


def make_preview(pdf_paths):
    previews = []
    for path in pdf_paths:
        doc = fitz.open(path)
        pix = doc[0].get_pixmap(matrix=fitz.Matrix(0.35, 0.35), alpha=False)
        image = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        doc.close()
        previews.append((path, image))

    thumb_w, thumb_h = 330, 470
    sheet = Image.new("RGB", (thumb_w * 2 + 60, thumb_h * 2 + 90), "white")
    draw = ImageDraw.Draw(sheet)
    for index, (path, image) in enumerate(previews):
        image.thumbnail((thumb_w, thumb_h - 35), Image.LANCZOS)
        x = 20 + (index % 2) * (thumb_w + 20)
        y = 20 + (index // 2) * (thumb_h + 35)
        sheet.paste(image, (x + (thumb_w - image.width) // 2, y))
        draw.text((x, y + thumb_h - 25), path.stem, fill=(0, 0, 0))

    preview_path = OUT_DIR / "превью_листов.jpg"
    sheet.save(preview_path, quality=95)
    return preview_path


if __name__ == "__main__":
    created_docx = []
    created_pdf = []
    for material in MATERIALS:
        created_docx.append(make_docx(material))
        created_pdf.append(make_pdf(material))

    preview = make_preview(created_pdf)
    for path in created_docx + created_pdf + [preview]:
        print(path)
