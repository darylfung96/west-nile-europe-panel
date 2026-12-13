#!/usr/bin/env python3
"""Render the response note as a Word file for the submission folder.

A small markdown subset: `#`/`##` headings, `>` block quotes, `-` bullets,
`**bold**` and `*italic*` inline. The output is plain Calibri, landscape-free,
so it can be uploaded or pasted into the journal's response box.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from docx import Document
from docx.shared import Cm, Pt, RGBColor

HERE = Path(__file__).resolve().parent
SRC = HERE / "RESPONSE-comment-1-originality.md"
OUT = HERE / "Scientific Reports submission" / "Response to reviewer comment 1.docx"
if len(sys.argv) == 3:
    SRC = Path(sys.argv[1]).resolve()
    OUT = Path(sys.argv[2]).resolve()

INK = RGBColor(0x1A, 0x1A, 0x1A)
GREY = RGBColor(0x50, 0x50, 0x50)
INLINE = re.compile(r"(\*\*.+?\*\*|\*.+?\*|`.+?`)")


def add_inline(par, text: str, italic: bool = False, colour=INK) -> None:
    for piece in INLINE.split(text):
        if not piece:
            continue
        if piece.startswith("**") and piece.endswith("**"):
            run = par.add_run(piece[2:-2])
            run.bold = True
        elif piece.startswith("*") and piece.endswith("*"):
            run = par.add_run(piece[1:-1])
            run.italic = True
        elif piece.startswith("`") and piece.endswith("`"):
            run = par.add_run(piece[1:-1])
            run.font.name = "Consolas"
        else:
            run = par.add_run(piece)
        run.italic = italic or run.italic
        run.font.color.rgb = colour



def smart_join(parts):
    """Join wrapped lines, keeping a hyphenated word whole across the break."""
    out = ""
    for part in parts:
        part = part.strip()
        if not part:
            continue
        if out and not (out.endswith("-") and part[:1].islower()):
            out += " "
        out += part
    return out

def main() -> int:
    document = Document()
    section = document.sections[0]
    section.top_margin = Cm(2.2)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.2)
    section.right_margin = Cm(2.2)

    style = document.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(11)
    style.font.color.rgb = INK
    style.paragraph_format.space_after = Pt(6)
    style.paragraph_format.line_spacing = 1.15

    lines = SRC.read_text().splitlines()
    index = 0
    while index < len(lines):
        line = lines[index].rstrip()
        if not line:
            index += 1
            continue
        if line.startswith("## "):
            par = document.add_paragraph()
            par.paragraph_format.space_before = Pt(14)
            add_inline(par, line[3:])
            for run in par.runs:
                run.bold = True
                run.font.size = Pt(12)
        elif line.startswith("# "):
            par = document.add_paragraph()
            add_inline(par, line[2:])
            for run in par.runs:
                run.bold = True
                run.font.size = Pt(15)
        elif line.startswith("> "):
            quote = []
            while index < len(lines) and lines[index].startswith("> "):
                quote.append(lines[index][2:].strip())
                index += 1
            par = document.add_paragraph()
            par.paragraph_format.left_indent = Cm(0.8)
            par.paragraph_format.right_indent = Cm(0.8)
            add_inline(par, smart_join(quote), colour=GREY)
            index -= 1
        elif line.startswith("- "):
            item = [line[2:].strip()]
            while (index + 1 < len(lines) and lines[index + 1].startswith("  ")
                   and lines[index + 1].strip()):
                index += 1
                item.append(lines[index].strip())
            par = document.add_paragraph(style="List Bullet")
            add_inline(par, smart_join(item))
        else:
            chunk = [line]
            while (index + 1 < len(lines) and lines[index + 1].strip()
                   and not lines[index + 1].startswith(("#", "> ", "- "))):
                index += 1
                chunk.append(lines[index].strip())
            par = document.add_paragraph()
            add_inline(par, smart_join(chunk))
        index += 1

    document.save(OUT)
    print(f"wrote {OUT.relative_to(HERE)}")
    return 0


if __name__ == "__main__":
    sys.exit(main() or 0)
