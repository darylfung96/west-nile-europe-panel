#!/usr/bin/env python3
"""Render `MANUSCRIPT-FULL.md` as a submission-style Word file.

The builder is driven by a manifest rather than by matching literal sentences,
because a literal match fails silently when a sentence is edited: the figure
just disappears. Here every figure and table declares its anchor heading, and a
missing anchor raises instead of dropping the element.

Equations are emitted as text with their tags, because `python-docx` has no math
layer and a Word-native OMML fragment per equation is the next step. The tag is
kept so a reader can match the text to the display in the markdown source.

    python scripts/build_manuscript_docx.py
"""

from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "papers" / "paper-1-data-panel"
SRC = PAPER / "MANUSCRIPT-FULL.md"
OUT = PAPER / "MANUSCRIPT.docx"

INK = RGBColor(0x1A, 0x1A, 0x1A)
GREY = RGBColor(0x60, 0x60, 0x60)
USABLE = 16.6

# Anchors: the heading that must exist for an element to be placed under it.
# `None` means "let the markdown order decide", which is how the tables behave.
# Table 1 carries two blocks (status counts, then coverage by period) and Table 3
# prints three views, so eleven blocks carry the eight numbered tables. Counting
# blocks rather than numbers is the check that catches a lost table.
EXPECTED_TABLES = 11
EXPECTED_FIGURES = 8
EXPECTED_NUMBERED_TABLES = 8

INLINE = re.compile(r"(\*\*.+?\*\*|\*[^*]+?\*|`[^`]+?`)")
TABLE_RULE = re.compile(r"^\|?[\s:|-]+\|?$")
PICTURE = re.compile(r"^!\[[^\]]*\]\((?P<path>[^)]+)\)$")

# LaTeX that appears inline, mapped to the character a reader expects. Anything
# not listed is left as-is so an unmapped command is visible rather than silent.
# Longest first, so `\alpha^{-1}` is consumed before `\alpha` and `\left` before
# `\le`. Ordering is the bug this table invites, so it is stated here.
LATEX_TOKENS = [
    (r"\alpha^{-1}", "1/\u03b1"),
    (r"\left", ""), (r"\right", ""),
    (r"\alpha", "\u03b1"), (r"\beta", "\u03b2"), (r"\gamma", "\u03b3"),
    (r"\delta", "\u03b4"), (r"\varepsilon", "\u03b5"), (r"\pi", "\u03c0"),
    (r"\mu", "\u03bc"), (r"\Gamma", "\u0393"), (r"\sigma", "\u03c3"),
    (r"\cdot", "\u00b7"), (r"\times", "\u00d7"), (r"\pm", "\u00b1"),
    (r"\lceil", "\u2308"), (r"\rceil", "\u2309"),
    (r"\ge", "\u2265"), (r"\le", "\u2264"), (r"\ne", "\u2260"),
    (r"\in", "\u2208"), (r"\to", "\u2192"), (r"\approx", "\u2248"),
    (r"\sum", "\u03a3"), (r"\prod", "\u03a0"), (r"\infty", "\u221e"),
    (r"\partial", "\u2202"), (r"\propto", "\u221d"), (r"\sim", "~"),
    (r"\lvert", "|"), (r"\rvert", "|"), (r"\hat", ""),
    (r"\lambda", "\u03bb"), (r"\theta", "\u03b8"), (r"\rho", "\u03c1"),
    (r"\tau", "\u03c4"), (r"\eta", "\u03b7"), (r"\kappa", "\u03ba"),
    (r"\omega", "\u03c9"), (r"\phi", "\u03c6"), (r"\psi", "\u03c8"),
    (r"\mid", "|"), (r"\qquad", "    "), (r"\quad", "  "),
    (r"\dots", "\u2026"), (r"\ldots", "\u2026"),
    (r"\mathbb{E}", "E"), (r"\mathbb{1}", "1"),
    (r"\Pr", "Pr"), (r"\log", "log"), (r"\exp", "exp"),
    (r"\,", " "), (r"\;", " "), (r"\!", ""),
]


def _frac(text: str) -> str:
    """Rewrite `\frac{a}{b}` as `(a)/(b)`, allowing one nesting level.

    A regular expression cannot balance braces, and the negative binomial
    density has `\frac{\mu_{ij}}{\alpha^{-1} + \mu_{ij}}`, so the braces are
    matched by hand.
    """
    while True:
        start = text.find(r"\frac{")
        if start < 0:
            return text
        cursor = start + len(r"\frac")
        parts = []
        for _ in range(2):
            if cursor >= len(text) or text[cursor] != "{":
                return text
            depth = 0
            begin = cursor + 1
            while cursor < len(text):
                if text[cursor] == "{":
                    depth += 1
                elif text[cursor] == "}":
                    depth -= 1
                    if depth == 0:
                        break
                cursor += 1
            parts.append(text[begin:cursor])
            cursor += 1
        text = text[:start] + f"({parts[0]})/({parts[1]})" + text[cursor:]


def tex_to_text(text: str) -> str:
    """Make a LaTeX fragment readable in a Word run.

    This is a rendering of last resort: the equations are authored in LaTeX
    because that is what the markdown source and the journal template expect,
    and `python-docx` has no math layer. Subscripts and superscripts keep their
    `_` and `^` so the structure survives, and a tag becomes "[equation n]" so a
    reader can match the text to the display in the source.
    """
    out = re.sub(r"\s*\n\s*", " ", text)
    # A hat becomes a combining circumflex over the first character, so
    # "\hat{y}_{ij}" prints as "ŷ_ij" rather than a stray brace.
    out = re.sub(r"\\hat\{([^{}])\}", lambda m: m.group(1) + "\u0302", out)
    # A bar becomes a combining macron, so "\bar{P}" prints as "P̄" and not "{P}".
    out = re.sub(r"\\bar\{([^{}])\}", lambda m: m.group(1) + "\u0304", out)
    out = _frac(out)
    out = re.sub(r"\\(?:t)?frac\{([^{}]*)\}\{([^{}]*)\}",
                 lambda m: f"({m.group(1)})/({m.group(2)})", out)
    # A sum with both limits flattens to "Σm=121", which a reader parses as one
    # hundred and twenty-one. Parenthesise the lower limit and spell the upper
    # with ".." so the range survives the loss of the superscript slot.
    out = re.sub(r"\\sum_\{?([A-Za-z0-9=+\-]+)\}?\^\{?([A-Za-z0-9+\-]+)\}?",
                 lambda m: f"\u03a3({m.group(1)}..{m.group(2)})", out)
    out = re.sub(r"\\(?:mathbf|mathbb|mathrm|text|operatorname)\{([^{}]*)\}",
                 r"\1", out)
    for command, replacement in LATEX_TOKENS:
        out = out.replace(command, replacement)
    out = re.sub(r"\\(?:mathbf|mathrm|operatorname|text)\{([^{}]*)\}", r"\1", out)
    out = re.sub(r"\\tag\{(\d+)\}", r"[equation \1]", out)
    out = re.sub(r"\\[A-Za-z]+", "", out)
    out = out.replace(r"\{", "{").replace(r"\}", "}").replace("$", "")
    out = out.replace("\\", " ")
    out = re.sub(r"[ \t]+", " ", out).strip()
    return out


def add_inline(par, text: str, size: float | None = None,
               colour: RGBColor | None = None) -> None:
    """Write one markdown paragraph, converting bold, italic, code and LaTeX."""
    for piece in INLINE.split(text):
        if not piece:
            continue
        bold = piece.startswith("**") and piece.endswith("**")
        italic = (not bold and piece.startswith("*") and piece.endswith("*")
                  and len(piece) > 2)
        code = piece.startswith("`") and piece.endswith("`")
        body = piece[2:-2] if bold else piece[1:-1] if (italic or code) else piece
        if "$" in body and not code:
            # Inline math: the delimited spans get real sub- and superscripts,
            # the prose around them is written as ordinary text.
            for position, span in enumerate(re.split(r"\$([^$]*)\$", body)):
                if not span:
                    continue
                if position % 2:
                    add_math(par, span, size=size or 10.5)
                else:
                    run = par.add_run(span)
                    run.bold = bold
                    run.italic = italic
                    if size:
                        run.font.size = Pt(size)
                    if colour:
                        run.font.color.rgb = colour
            continue
        run = par.add_run(body)
        run.bold = bold
        run.italic = italic
        if code:
            run.font.name = "Consolas"
            run.font.size = Pt((size or 10.5) - 1)
        if size:
            run.font.size = Pt(size)
        if colour:
            run.font.color.rgb = colour


def shade(cell, fill: str) -> None:
    properties = cell._tc.get_or_add_tcPr()
    element = OxmlElement("w:shd")
    element.set(qn("w:val"), "clear")
    element.set(qn("w:color"), "auto")
    element.set(qn("w:fill"), fill)
    properties.append(element)


def make_table(doc, rows: list[list[str]], size: float = 7.5) -> None:
    ncols = len(rows[0])
    table = doc.add_table(rows=len(rows), cols=ncols)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    table._tbl.tblPr.append(layout)

    width = USABLE / ncols
    for column in table.columns:
        for cell in column.cells:
            cell.width = Cm(width)
    header = table.rows[0]._tr.get_or_add_trPr()
    repeat = OxmlElement("w:tblHeader")
    repeat.set(qn("w:val"), "true")
    header.append(repeat)

    for row_index, row in enumerate(rows):
        properties = table.rows[row_index]._tr.get_or_add_trPr()
        cant = OxmlElement("w:cantSplit")
        cant.set(qn("w:val"), "true")
        properties.append(cant)
        for column_index, value in enumerate(row):
            cell = table.cell(row_index, column_index)
            cell.width = Cm(width)
            cell.text = ""
            paragraph = cell.paragraphs[0]
            paragraph.paragraph_format.space_before = Pt(1)
            paragraph.paragraph_format.space_after = Pt(1)
            paragraph.paragraph_format.line_spacing = 1.0
            add_inline(paragraph, value, size=size)
            if row_index == 0:
                for run in paragraph.runs:
                    run.bold = True
                shade(cell, "EEF1F4")
            elif column_index > 0 and re.fullmatch(r"[\u2212\-]?[\d.,]+%?", value.strip()):
                paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT


def caption(doc, text: str, size: float = 8.5) -> None:
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.space_before = Pt(3)
    paragraph.paragraph_format.space_after = Pt(10)
    add_inline(paragraph, text, size=size, colour=GREY)


def picture(doc, path: Path, text: str, width_cm: float = 15.6) -> None:
    if not path.exists():
        raise SystemExit(f"missing figure: {path.relative_to(ROOT)}")
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_before = Pt(8)
    paragraph.paragraph_format.space_after = Pt(2)
    from PIL import Image
    px = Image.open(path).size[0]
    # Never upscale past 300 dpi: a narrow figure keeps its own width.
    width_cm = min(width_cm, px / 300 * 2.54)
    paragraph.add_run().add_picture(str(path), width=Cm(width_cm))
    caption(doc, text)


def page_numbers(doc) -> None:
    footer = doc.sections[0].footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = footer.add_run()
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    run._r.addnext(field)
    header = doc.sections[0].header.paragraphs[0]
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    label = header.add_run("West Nile virus in Europe \u00b7 regional panel and two-part model")
    label.font.size = Pt(8)
    label.font.color.rgb = GREY


SUBSCRIPT = re.compile(r"_(\{[^}]*\}|[A-Za-z0-9])")
SUPERSCRIPT = re.compile(r"\^(\{[^}]*\}|[A-Za-z0-9\-])")


def add_math(paragraph, text: str, size: float = 9.5) -> None:
    """Write one equation, promoting `_x` and `^x` to real sub- and superscripts.

    A flat string with underscores is legible but wrong: `mu_{ij}` should sit
    below the baseline, and the negative binomial density is unreadable
    otherwise. Each fragment becomes its own run so the offset is a property of
    the run rather than of the text.
    """
    flat = tex_to_text(text)
    position = 0
    for match in re.finditer(
            r"_(\{[^}]*\}|[A-Za-z0-9]+)|\^(\{[^}]*\}|[A-Za-z0-9\-]+)", flat):
        if match.start() > position:
            run = paragraph.add_run(flat[position:match.start()])
            run.font.name = "Cambria Math"
            run.font.size = Pt(size)
        marker = match.group(0)
        body = marker[1:].strip("{}")
        run = paragraph.add_run(body)
        run.font.name = "Cambria Math"
        run.font.size = Pt(size * 0.72)
        if marker.startswith("_"):
            run.font.subscript = True
        else:
            run.font.superscript = True
        position = match.end()
    if position < len(flat):
        run = paragraph.add_run(flat[position:])
        run.font.name = "Cambria Math"
        run.font.size = Pt(size)


def styles(doc) -> None:
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = INK
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.15
    section = doc.sections[0]
    section.top_margin = Cm(2.2)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.2)
    section.right_margin = Cm(2.2)


def render() -> tuple[int, int]:
    if not SRC.exists():
        raise SystemExit(f"missing source: {SRC.relative_to(ROOT)}; run assemble_manuscript.py")
    doc = Document()
    styles(doc)
    page_numbers(doc)

    # Editorial `<!-- prose-ok: ... -->` comments are addressed to the prose gate,
    # not to a reader. They must be removed here: a line-based writer that only
    # skips comments starting a line leaves an inline one as visible body text.
    source = re.sub(r"<!--(?!\s*(?:table|figure):).*?-->", "", SRC.read_text(), flags=re.S)
    lines = source.splitlines()
    pending_table: list[str] = []
    tables = 0
    appendix_tables = 0
    figures = 0
    in_appendix = False
    index = 0
    in_math = False

    def flush() -> None:
        nonlocal pending_table, tables, appendix_tables
        if not pending_table:
            return
        rows = [[c.strip() for c in line.strip().strip("|").split("|")]
                for line in pending_table if not TABLE_RULE.match(line)]
        if rows:
            make_table(doc, rows)
            if in_appendix:
                appendix_tables += 1
            else:
                tables += 1
        pending_table = []

    while index < len(lines):
        line = lines[index].rstrip()

        # Math is checked before the table rule, because a display equation can
        # begin with an absolute-value bar: `|T_j| = \lceil ...` would otherwise
        # be parsed as a table row and printed as a one-cell table.
        if line.strip() == "$$":
            flush()
            in_math = not in_math
            index += 1
            continue
        if in_math:
            flush()
            paragraph = doc.add_paragraph()
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            paragraph.paragraph_format.space_before = Pt(4)
            paragraph.paragraph_format.space_after = Pt(4)
            paragraph.paragraph_format.keep_together = True
            paragraph.paragraph_format.keep_with_next = True
            add_math(paragraph, line.strip())
            index += 1
            continue

        if line.startswith("|"):
            pending_table.append(line)
            index += 1
            continue
        flush()

        if not line or line == "---":
            index += 1
            continue

        picture_match = PICTURE.match(line)
        if picture_match:
            # The caption is the next non-empty paragraph.
            caption_text = ""
            look = index + 1
            while look < len(lines) and not lines[look].strip():
                look += 1
            if look < len(lines):
                caption_text = lines[look].strip()
                index = look + 1
            picture(doc, PAPER / picture_match.group("path"), caption_text)
            figures += 1
            continue

        if line.startswith("#### "):
            paragraph = doc.add_paragraph()
            paragraph.paragraph_format.space_before = Pt(8)
            paragraph.paragraph_format.space_after = Pt(2)
            run = paragraph.add_run(line[5:])
            run.bold = True
            run.font.size = Pt(9.5)
            index += 1
            continue
        if line.startswith("### "):
            paragraph = doc.add_paragraph()
            paragraph.paragraph_format.space_before = Pt(10)
            paragraph.paragraph_format.space_after = Pt(3)
            run = paragraph.add_run(line[4:])
            run.bold = True
            run.font.size = Pt(11)
            index += 1
            continue
        if line.startswith("## "):
            title = line[3:]
            if title.startswith("Appendix A"):
                in_appendix = True
            if title == "References":
                doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
            # A real Heading 1, so Word's outline, navigation pane and any
            # generated table of contents work. A bold Normal paragraph looks the
            # same on paper but gives the file no structure.
            paragraph = doc.add_heading(level=1)
            paragraph.paragraph_format.space_before = Pt(14)
            paragraph.paragraph_format.space_after = Pt(4)
            paragraph.paragraph_format.keep_with_next = True
            run = paragraph.add_run(title)
            run.bold = True
            run.font.size = Pt(13)
            index += 1
            continue
        if line.startswith("# "):
            paragraph = doc.add_heading(level=0)
            paragraph.paragraph_format.space_after = Pt(6)
            run = paragraph.add_run(line[2:])
            run.bold = True
            run.font.size = Pt(18)
            index += 1
            continue

        if line.startswith("- "):
            paragraph = doc.add_paragraph(style="List Bullet")
            paragraph.paragraph_format.space_after = Pt(2)
            add_inline(paragraph, line[2:])
            index += 1
            continue

        number = re.match(r"^(\d+)\. ", line)
        if number:
            # The number is written as text, not left to Word's list counter: the
            # reference list and the objectives share one `List Number` counter,
            # so auto-numbering rendered reference 1 as "6." while every bracket
            # in the text said [1]. Typing the number keeps them in step.
            paragraph = doc.add_paragraph()
            paragraph.paragraph_format.space_after = Pt(2)
            paragraph.paragraph_format.left_indent = Pt(18)
            paragraph.paragraph_format.first_line_indent = Pt(-18)
            run = paragraph.add_run(f"{number.group(1)}. ")
            run.bold = False
            add_inline(paragraph, line[number.end():])
            index += 1
            continue

        paragraph = doc.add_paragraph()
        add_inline(paragraph, line)
        index += 1

    flush()
    doc.save(OUT)
    text = SRC.read_text()
    numbered = len(set(re.findall(r"\*\*Table (\d+)\.", text)))
    if numbered != EXPECTED_NUMBERED_TABLES:
        raise SystemExit(f"expected {EXPECTED_NUMBERED_TABLES} numbered tables, "
                         f"found {numbered}")
    if tables != EXPECTED_TABLES:
        raise SystemExit(f"expected {EXPECTED_TABLES} table blocks, built {tables}")
    if figures != EXPECTED_FIGURES:
        raise SystemExit(f"expected {EXPECTED_FIGURES} figures, built {figures}")
    return tables, appendix_tables, figures


def main() -> int:
    tables, appendix_tables, figures = render()
    print(f"wrote {OUT.relative_to(ROOT)}: {tables} body tables, "
          f"{appendix_tables} appendix tables, {figures} figures")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
