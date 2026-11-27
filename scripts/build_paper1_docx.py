"""Render PAPER-1.md as a submission-style DOCX."""
from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "papers/paper-1-data-panel/PAPER-1.md"
FIG = ROOT / "data/interim/europe/results/paper-1-figures"
OUT = ROOT / "papers/paper-1-data-panel/PAPER-1.docx"

INK = RGBColor(0x1A, 0x1A, 0x1A)
GREY = RGBColor(0x60, 0x60, 0x60)

doc = Document()
sec = doc.sections[0]
sec.top_margin = Cm(2.2); sec.bottom_margin = Cm(2.0)
sec.left_margin = Cm(2.2); sec.right_margin = Cm(2.2)
USABLE = 16.6

normal = doc.styles["Normal"]
normal.font.name = "Calibri"
normal.font.size = Pt(10.5)
normal.font.color.rgb = INK
normal.paragraph_format.space_after = Pt(6)
normal.paragraph_format.line_spacing = 1.15

def footer_page_numbers(section):
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    for instr in ("PAGE",):
        fld = OxmlElement("w:fldSimple")
        fld.set(qn("w:instr"), instr)
        run._r.addnext(fld)
    head = section.header.paragraphs[0]
    head.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    hr = head.add_run("West Nile virus panel · Data Descriptor")
    hr.font.size = Pt(8); hr.font.color.rgb = GREY

footer_page_numbers(sec)

INLINE = re.compile(r"(\*\*.+?\*\*|\*.+?\*|`.+?`)")

def add_inline(par, text, size=None, colour=None):
    for piece in INLINE.split(text):
        if not piece:
            continue
        if piece.startswith("**") and piece.endswith("**"):
            r = par.add_run(piece[2:-2]); r.bold = True
        elif piece.startswith("`") and piece.endswith("`"):
            r = par.add_run(piece[1:-1]); r.font.name = "Consolas"
            r.font.size = Pt((size or 10.5) - 1)
        elif piece.startswith("*") and piece.endswith("*") and len(piece) > 2:
            r = par.add_run(piece[1:-1]); r.italic = True
        else:
            r = par.add_run(piece)
        if size:
            r.font.size = Pt(size)
        if colour:
            r.font.color.rgb = colour
    return par

def shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), fill)
    tcPr.append(shd)

def make_table(rows, widths, size=8):
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False
    tblPr = t._tbl.tblPr
    layout = OxmlElement("w:tblLayout"); layout.set(qn("w:type"), "fixed"); tblPr.append(layout)
    tblW = tblPr.find(qn("w:tblW"))
    if tblW is None:
        tblW = OxmlElement("w:tblW"); tblPr.append(tblW)
    tblW.set(qn("w:type"), "dxa"); tblW.set(qn("w:w"), str(int(sum(widths) * 567)))
    for j, w in enumerate(widths):
        for cell in t.columns[j].cells:
            cell.width = Cm(w)
    header = t.rows[0]._tr
    trPr = header.get_or_add_trPr()
    repeat = OxmlElement("w:tblHeader"); repeat.set(qn("w:val"), "true")
    trPr.append(repeat)
    for i, row in enumerate(rows):
        trPr = t.rows[i]._tr.get_or_add_trPr()
        cant = OxmlElement("w:cantSplit"); cant.set(qn("w:val"), "true")
        trPr.append(cant)
        for j, val in enumerate(row):
            cell = t.cell(i, j)
            cell.width = Cm(widths[j])
            cell.text = ""
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.line_spacing = 1.0
            add_inline(p, val, size=size)
            if i == 0:
                for r in p.runs:
                    r.bold = True
                shade(cell, "EEF1F4")
            if j > 0 and re.fullmatch(r"[−\-]?[\d.,]+%?|—", val.strip()):
                p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    return t

def caption(text, size=8.5):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(10)
    add_inline(p, text, size=size, colour=GREY)
    return p

def figure(path, width_cm, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(str(path), width=Cm(width_cm))
    caption(text)

# ------------------------------------------------------------------ parse md
lines = SRC.read_text().split("\n")
i = 0
skip_section = False
pending_table = []

T1_W = [5.9, 1.5, 9.2]
T2_W = [3.0, 9.2, 4.4]
T3_W = [1.9, 3.2, 3.2, 3.2, 5.1]
T4_W = [4.4, 1.6, 10.6]
T5_W = [4.0, 2.0, 4.0, 6.6]

def flush_table():
    global pending_table
    if not pending_table:
        return
    rows = [r for r in pending_table if not re.fullmatch(r"\|?[\s:|-]+\|?", r)]
    parsed = []
    for r in rows:
        cells = [c.strip() for c in r.strip().strip("|").split("|")]
        parsed.append(cells)
    ncol = len(parsed[0])
    widths = {3: [5.4, 3.4, 7.8], 4: T5_W, 5: T3_W}.get(ncol, [USABLE / ncol] * ncol)
    if ncol == 3 and parsed[0][0] == "File":
        widths = T1_W
    if ncol == 3 and parsed[0][0] == "Group":
        widths = T2_W
    if ncol == 3 and parsed[0][0] == "State":
        widths = T4_W
    make_table(parsed, widths, size=7 if ncol == 4 else 8)
    pending_table = []

first_heading = True
while i < len(lines):
    line = lines[i].rstrip()
    if line.startswith("|"):
        pending_table.append(line); i += 1; continue
    flush_table()

    if line.startswith("<!--"):
        i += 1; continue
    if not line or line == "---":
        i += 1; continue
    if line.startswith("### "):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run(line[4:]); r.bold = True; r.font.size = Pt(11)
        i += 1; continue
    if line.startswith("## "):
        title = line[3:]
        if title == "Figure captions":
            skip_section = True; i += 1; continue
        if title == "Provenance of numbers":
            skip_section = False
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(14)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(title); r.bold = True; r.font.size = Pt(13)
        i += 1; continue
    if line.startswith("# "):
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(6)
        r = p.add_run(line[2:]); r.bold = True; r.font.size = Pt(18)
        i += 1; continue
    if skip_section:
        i += 1; continue

    if re.match(r"^\*\*Table \d", line):
        cp = doc.add_paragraph()
        cp.paragraph_format.space_before = Pt(8)
        cp.paragraph_format.space_after = Pt(3)
        cp.paragraph_format.keep_with_next = True
        add_inline(cp, line, size=9)
        i += 1; continue
    if re.match(r"^\*\*Figure \d", line):
        caption(line)
        i += 1; continue

    block = [line]
    is_numbered = bool(re.match(r"^\d+\. ", line))
    j = i + 1
    while j < len(lines) and not is_numbered:
        nxt = lines[j].rstrip()
        if (not nxt) or nxt.startswith(("#", "|", "**Table", "**Figure")) or nxt == "---" \
                or re.match(r"^\d+\. ", nxt):
            break
        block.append(nxt.strip())
        j += 1
    text = re.sub(r"<!--.*?-->", "", " ".join(block)).strip()
    numbered = bool(re.match(r"^\d+\. ", text))
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(6)
    if numbered:
        p.paragraph_format.left_indent = Cm(0.7)
        p.paragraph_format.first_line_indent = Cm(-0.7)
        p.paragraph_format.space_after = Pt(3)
    add_inline(p, text)
    line = text

    if "Figure 1 maps the result" in line:
        figure(FIG / "fig1_coverage_map.png", 14.6,
               "**Figure 1.** Seasons with a published case count, 2016–2026. "
               "Shading gives the number of seasons in which a region carries a numeric count; "
               "1,111 of 1,514 regions carry at least one.")
    if "counts behind the grid in Figure 2" in line:
        figure(FIG / "fig2_completeness.png", 9.2,
               "**Figure 2.** Share of regions with a numeric case count, by country and season. "
               "Rows are the 20 countries with coverage; 17 further countries never publish a count.")
    if "Figure 3 shows the twelve strongest features" in line:
        figure(FIG / "fig3_screen.png", 10.8,
               "**Figure 3.** The first feature screen. Bars are Spearman correlations with any case "
               "(blue) and season cases (orange); the twelve strongest binary features are shown.")
    i = j

flush_table()
doc.save(OUT)
print("saved", OUT)
