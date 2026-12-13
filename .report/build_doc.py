# -*- coding: utf-8 -*-
"""生成课程设计报告 docx。"""
import os, sys
from docx import Document
from docx.shared import Pt, Cm, Twips
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_LINE_SPACING
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

import content1, content2, content3

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = r"D:\Users\15278\Desktop\课程设计报告.docx"
TITLE = "学校图书借阅系统的设计与实现"
HEADER_TEXT = TITLE

BLOCKS = content1.BLOCKS + content2.BLOCKS + content3.BLOCKS


# ---------- 基础工具 ----------
def set_style_font(style, ascii_font, ea_font, size_pt, bold=False, color=None):
    style.font.name = ascii_font
    style.font.size = Pt(size_pt)
    style.font.bold = bold
    if color is not None:
        style.font.color.rgb = color
    rPr = style.element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs"):
        rFonts.set(qn(attr), ascii_font)
    rFonts.set(qn("w:eastAsia"), ea_font)
    for attr in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        if rFonts.get(qn(attr)) is not None:
            del rFonts.attrib[qn(attr)]


def add_run_font(run, ascii_font, ea_font, size_pt, bold=False):
    run.font.name = ascii_font
    run.font.size = Pt(size_pt)
    run.bold = bold
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    rFonts.set(qn("w:ascii"), ascii_font)
    rFonts.set(qn("w:hAnsi"), ascii_font)
    rFonts.set(qn("w:eastAsia"), ea_font)


def add_field(paragraph, instr, placeholder="1", ascii_font="Times New Roman",
              ea_font="宋体", size_pt=9):
    run = paragraph.add_run()
    add_run_font(run, ascii_font, ea_font, size_pt)
    r = run._r
    f1 = OxmlElement("w:fldChar"); f1.set(qn("w:fldCharType"), "begin")
    it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = instr
    f2 = OxmlElement("w:fldChar"); f2.set(qn("w:fldCharType"), "separate")
    t = OxmlElement("w:t"); t.text = placeholder
    f3 = OxmlElement("w:fldChar"); f3.set(qn("w:fldCharType"), "end")
    r.append(f1); r.append(it); r.append(f2); r.append(t); r.append(f3)


def shade_paragraph(p, fill):
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    # 必须按 OOXML 规定顺序插入（shd 在 spacing/ind/jc 之前），否则 Word 会忽略底色
    pPr.insert_element_before(shd, "w:tabs", "w:suppressAutoHyphens", "w:kinsoku",
                              "w:wordWrap", "w:overflowPunct", "w:topLinePunct",
                              "w:autoSpaceDE", "w:autoSpaceDN", "w:bidi",
                              "w:adjustRightInd", "w:snapToGrid", "w:spacing",
                              "w:ind", "w:contextualSpacing", "w:mirrorIndents",
                              "w:suppressOverlap", "w:jc", "w:textDirection",
                              "w:textAlignment", "w:textboxTightWrap",
                              "w:outlineLvl", "w:divId", "w:cnfStyle", "w:rPr",
                              "w:sectPr", "w:pPrChange")


def p_border(p, edge="bottom", sz=6, color="808080"):
    pPr = p._p.get_or_add_pPr()
    pBdr = pPr.find(qn("w:pBdr"))
    if pBdr is None:
        pBdr = OxmlElement("w:pBdr")
        pPr.append(pBdr)
    el = OxmlElement("w:" + edge)
    el.set(qn("w:val"), "single")
    el.set(qn("w:sz"), str(sz))
    el.set(qn("w:space"), "1")
    el.set(qn("w:color"), color)
    pBdr.append(el)


def cell_shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def set_table_borders_none(table):
    tbl = table._tbl
    tblPr = tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement("w:" + edge)
        el.set(qn("w:val"), "none")
        borders.append(el)
    tblPr.append(borders)


def set_cell_bottom_border(cell):
    tcPr = cell._tc.get_or_add_tcPr()
    borders = OxmlElement("w:tcBorders")
    el = OxmlElement("w:bottom")
    el.set(qn("w:val"), "single")
    el.set(qn("w:sz"), "6")
    el.set(qn("w:color"), "000000")
    borders.append(el)
    tcPr.append(borders)


def keep_with_next(p):
    p.paragraph_format.keep_with_next = True


# ---------- 文档与样式 ----------
doc = Document()

sec = doc.sections[0]
sec.page_width = Twips(11906)
sec.page_height = Twips(16838)
sec.top_margin = Twips(937)
sec.bottom_margin = Twips(937)
sec.right_margin = Twips(937)
sec.left_margin = Twips(1125)
sec.header_distance = Twips(720)
sec.footer_distance = Twips(680)

normal = doc.styles["Normal"]
set_style_font(normal, "Times New Roman", "宋体", 12)
normal.paragraph_format.line_spacing = 1.5
normal.paragraph_format.space_before = Pt(0)
normal.paragraph_format.space_after = Pt(0)
normal.paragraph_format.first_line_indent = Pt(24)

# 一级标题：小3 黑体
h1 = doc.styles["Heading 1"]
set_style_font(h1, "Times New Roman", "黑体", 15, bold=False, color=doc.styles["Normal"].font.color.rgb or None)
h1.font.color.rgb = __import__("docx").shared.RGBColor(0, 0, 0)
h1.paragraph_format.space_before = Pt(24)
h1.paragraph_format.space_after = Pt(12)
h1.paragraph_format.line_spacing = 1.5
h1.paragraph_format.first_line_indent = Pt(0)
h1.paragraph_format.page_break_before = False
h1.paragraph_format.keep_with_next = True
h1.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT

h2 = doc.styles["Heading 2"]
set_style_font(h2, "Times New Roman", "黑体", 14, bold=False)
h2.font.color.rgb = __import__("docx").shared.RGBColor(0, 0, 0)
h2.paragraph_format.space_before = Pt(12)
h2.paragraph_format.space_after = Pt(6)
h2.paragraph_format.line_spacing = 1.5
h2.paragraph_format.first_line_indent = Pt(0)
h2.paragraph_format.keep_with_next = True
h2.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT

h3 = doc.styles["Heading 3"]
set_style_font(h3, "Times New Roman", "黑体", 12, bold=False)
h3.font.color.rgb = __import__("docx").shared.RGBColor(0, 0, 0)
h3.paragraph_format.space_before = Pt(9)
h3.paragraph_format.space_after = Pt(6)
h3.paragraph_format.line_spacing = 1.5
h3.paragraph_format.first_line_indent = Pt(0)
h3.paragraph_format.keep_with_next = True
h3.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT

# 图题/表题：五号宋体居中
cap = doc.styles.add_style("FigCaption", 1)
cap.base_style = normal
set_style_font(cap, "Times New Roman", "宋体", 10.5)
cap.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
cap.paragraph_format.first_line_indent = Pt(0)
cap.paragraph_format.line_spacing = 1.0
cap.paragraph_format.space_before = Pt(3)
cap.paragraph_format.space_after = Pt(10)

# 代码：等宽 + 浅底
code = doc.styles.add_style("CodeBlock", 1)
code.base_style = normal
set_style_font(code, "Consolas", "宋体", 9)
code.paragraph_format.first_line_indent = Pt(0)
code.paragraph_format.line_spacing = 1.0
code.paragraph_format.space_before = Pt(0)
code.paragraph_format.space_after = Pt(0)
code.paragraph_format.left_indent = Cm(0.6)

# 目录样式：小4宋体
for i, ind in ((1, 0), (2, 0.6), (3, 1.2)):
    try:
        st = doc.styles["TOC " + str(i)]
    except KeyError:
        st = doc.styles.add_style("TOC " + str(i), 1)
    set_style_font(st, "Times New Roman", "宋体", 12)
    st.paragraph_format.first_line_indent = Pt(0)
    st.paragraph_format.left_indent = Cm(ind)
    st.paragraph_format.line_spacing = 1.5
    st.paragraph_format.space_before = Pt(0)
    st.paragraph_format.space_after = Pt(0)


def body(text):
    p = doc.add_paragraph(text, style="Normal")
    return p


def heading(text, level):
    return doc.add_paragraph(text, style="Heading %d" % level)


def add_caption(text, style="FigCaption"):
    return doc.add_paragraph(text, style=style)


# ---------- 封面 ----------
def cover():
    logo = os.path.join(BASE, "cover_logo.jpg")
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    if os.path.exists(logo):
        p.add_run().add_picture(logo, width=Cm(9.2))

    def line(text, size, font="黑体", before=0, after=0):
        pp = doc.add_paragraph()
        pp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pp.paragraph_format.first_line_indent = Pt(0)
        pp.paragraph_format.space_before = Pt(before)
        pp.paragraph_format.space_after = Pt(after)
        r = pp.add_run(text)
        add_run_font(r, "Times New Roman", font, size)
        return pp

    line("", 12, before=4)
    line("面向对象程序设计课程设计", 26, before=18, after=0)
    line("", 12, before=4)
    line("课程设计报告", 38, before=8, after=0)
    line("", 12, before=6)
    line("题目：" + TITLE, 16, before=20, after=0)
    line("", 12, before=24)

    items = [("学生姓名", "×××"), ("学　　号", "××××××××"), ("专业班级", "××××××"),
             ("指导教师", "×××"), ("学　　院", "××××学院")]
    tb = doc.add_table(rows=0, cols=2)
    tb.alignment = WD_TABLE_ALIGNMENT.CENTER
    tb.autofit = False
    set_table_borders_none(tb)
    for label, value in items:
        cells = tb.add_row().cells
        cells[0].width = Cm(3.2)
        cells[1].width = Cm(5.0)
        p0 = cells[0].paragraphs[0]
        p0.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p0.paragraph_format.first_line_indent = Pt(0)
        p0.paragraph_format.space_before = Pt(9)
        p0.paragraph_format.line_spacing = 1.0
        r1 = p0.add_run(label + "：")
        add_run_font(r1, "Times New Roman", "宋体", 14)
        p1 = cells[1].paragraphs[0]
        p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p1.paragraph_format.first_line_indent = Pt(0)
        p1.paragraph_format.space_before = Pt(9)
        p1.paragraph_format.line_spacing = 1.0
        r2 = p1.add_run("　" + value + "　")
        add_run_font(r2, "Times New Roman", "宋体", 14)
        set_cell_bottom_border(cells[1])

    line("", 12, before=18)
    line("2026 年 12 月", 14, font="宋体", before=10)


cover()

# ---------- 目录 ----------
s2 = doc.add_section(WD_SECTION.NEW_PAGE)
s2.page_width, s2.page_height = Twips(11906), Twips(16838)
s2.top_margin, s2.bottom_margin, s2.right_margin, s2.left_margin = Twips(937), Twips(937), Twips(937), Twips(1125)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.first_line_indent = Pt(0)
p.paragraph_format.space_after = Pt(18)
r = p.add_run("目　　录")
add_run_font(r, "Times New Roman", "黑体", 15)

ptoc = doc.add_paragraph()
ptoc.paragraph_format.first_line_indent = Pt(0)
add_field(ptoc, 'TOC \\o "1-3" \\h \\z \\u', "打开文档后按 F9 更新目录", size_pt=12)

# ---------- 正文 ----------
s3 = doc.add_section(WD_SECTION.NEW_PAGE)
s3.page_width, s3.page_height = Twips(11906), Twips(16838)
s3.top_margin, s3.bottom_margin, s3.right_margin, s3.left_margin = Twips(937), Twips(937), Twips(937), Twips(1125)
s3.header_distance = Twips(720)
s3.footer_distance = Twips(680)

# 页码从 1 开始
sectPr = s3._sectPr
pgNumType = OxmlElement("w:pgNumType")
pgNumType.set(qn("w:start"), "1")
sectPr.append(pgNumType)

# 页眉
s3.header.is_linked_to_previous = False
hp = s3.header.paragraphs[0]
hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
hp.paragraph_format.first_line_indent = Pt(0)
hr = hp.add_run(HEADER_TEXT)
add_run_font(hr, "Times New Roman", "宋体", 9)
p_border(hp, "bottom", sz=4, color="999999")

# 页脚：第 X 页 共 X 页
s3.footer.is_linked_to_previous = False
fp = s3.footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
fp.paragraph_format.first_line_indent = Pt(0)
r = fp.add_run("第 ")
add_run_font(r, "Times New Roman", "宋体", 9)
add_field(fp, " PAGE ", "1")
r = fp.add_run(" 页 共 ")
add_run_font(r, "Times New Roman", "宋体", 9)
add_field(fp, " SECTIONPAGES ", "1")
r = fp.add_run(" 页")
add_run_font(r, "Times New Roman", "宋体", 9)

# 前两节不显示页眉页脚
for s in (doc.sections[0], doc.sections[1]):
    s.header.is_linked_to_previous = False
    s.footer.is_linked_to_previous = False
    for para in list(s.header.paragraphs) + list(s.footer.paragraphs):
        for run in para.runs:
            run.text = ""


def add_table(caption, headers, rows, widths):
    cap_p = add_caption(caption)
    cap_p.paragraph_format.keep_with_next = True
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    for i, w in enumerate(widths):
        t.columns[i].width = Cm(w)
    hdr = t.rows[0]
    for i, h in enumerate(headers):
        c = hdr.cells[i]
        c.width = Cm(widths[i])
        c.text = ""
        pp = c.paragraphs[0]
        pp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pp.paragraph_format.first_line_indent = Pt(0)
        pp.paragraph_format.line_spacing = 1.0
        pp.paragraph_format.space_before = Pt(2)
        pp.paragraph_format.space_after = Pt(2)
        r = pp.add_run(h)
        add_run_font(r, "Times New Roman", "黑体", 10.5)
        cell_shade(c, "EDF1F7")
    # 表头重复
    trPr = hdr._tr.get_or_add_trPr()
    tblHeader = OxmlElement("w:tblHeader")
    trPr.append(tblHeader)
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].width = Cm(widths[i])
            cells[i].text = ""
            pp = cells[i].paragraphs[0]
            pp.alignment = WD_ALIGN_PARAGRAPH.LEFT if i > 0 or len(str(v)) > 6 else WD_ALIGN_PARAGRAPH.CENTER
            pp.paragraph_format.first_line_indent = Pt(0)
            pp.paragraph_format.line_spacing = 1.0
            pp.paragraph_format.space_before = Pt(2)
            pp.paragraph_format.space_after = Pt(2)
            r = pp.add_run(str(v))
            add_run_font(r, "Times New Roman", "宋体", 10.5)
    # 除最后一行外都与下一行同页，避免表格只在页脚留一行表头
    for row in t.rows[:-1]:
        for c in row.cells:
            for pp in c.paragraphs:
                pp.paragraph_format.keep_with_next = True
    # 表后留白
    gap = doc.add_paragraph()
    gap.paragraph_format.first_line_indent = Pt(0)
    gap.paragraph_format.space_before = Pt(0)
    gap.paragraph_format.space_after = Pt(0)
    gap.paragraph_format.line_spacing = 1.0
    for run in gap.runs:
        run.text = ""
    gap.add_run("").font.size = Pt(6)


def add_figure(fname, caption, width):
    path = os.path.join(BASE, fname)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(path, width=Cm(width))
    add_caption(caption)


def add_code(caption, text):
    # 代码题注置于代码之上，并与其后代码保持同页，避免题注与代码被分页拆散
    c = add_caption(caption)
    c.alignment = WD_ALIGN_PARAGRAPH.LEFT
    c.paragraph_format.left_indent = Cm(0.5)
    c.paragraph_format.space_before = Pt(8)
    c.paragraph_format.space_after = Pt(2)
    c.paragraph_format.keep_with_next = True
    lines = text.split("\n")
    for i, ln in enumerate(lines):
        p = doc.add_paragraph(style="CodeBlock")
        shade_paragraph(p, "F4F5F7")
        if i == 0:
            p.paragraph_format.space_before = Pt(0)
        if i == len(lines) - 1:
            p.paragraph_format.space_after = Pt(12)
        # 除最后一行外都与下一行同页，避免代码块被分页拆散（含孤立的右括号行）
        if i < len(lines) - 1:
            p.paragraph_format.keep_with_next = True
        if not ln:
            ln = " "
        r = p.add_run(ln)
        add_run_font(r, "Consolas", "宋体", 9)
        for t in r._r.findall(qn("w:t")):
            t.set(qn("xml:space"), "preserve")


for blk in BLOCKS:
    kind = blk[0]
    if kind == "h1":
        hp1 = heading(blk[1], 1)
        if blk[1].startswith("8"):
            hp1.paragraph_format.page_break_before = False
    elif kind == "h2":
        heading(blk[1], 2)
    elif kind == "h3":
        heading(blk[1], 3)
    elif kind == "p":
        body(blk[1])
    elif kind == "fig":
        add_figure(blk[1], blk[2], blk[3])
    elif kind == "tbl":
        add_table(blk[1], blk[2], blk[3], blk[4])
    elif kind == "code":
        add_code(blk[1], blk[2])
    elif kind == "ref":
        p = doc.add_paragraph()
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.first_line_indent = Pt(0)
        p.paragraph_format.left_indent = Cm(0.74)
        p.paragraph_format.first_line_indent = Cm(-0.74)
        r = p.add_run(blk[1])
        add_run_font(r, "Times New Roman", "宋体", 12)
        if blk[1].startswith("[10]"):
            p.paragraph_format.keep_with_next = False
    else:
        raise ValueError(kind)

# 打开时更新域（目录、页码）
settings = doc.settings.element
uf = OxmlElement("w:updateFields")
uf.set(qn("w:val"), "true")
settings.append(uf)

doc.save(OUT)
print("saved", OUT)
