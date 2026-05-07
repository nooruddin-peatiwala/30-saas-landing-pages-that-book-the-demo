#!/usr/bin/env python3
"""Build a brand-styled reference.docx for Pandoc.

Customizes Pandoc's default reference doc with 10demo brand styles:
  - Heading 1 / Heading 2 in Unbounded (with system-ui fallback) at brand sizes/colors
  - Body in system sans
  - Blockquote treatment for the "CTA copy" callout
  - Brand orange / lavender accents
"""

from pathlib import Path
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

ROOT = Path(__file__).parent.parent
SRC = ROOT / "templates" / "reference-default.docx"
OUT = ROOT / "templates" / "reference.docx"


def set_style(doc, style_name, font=None, size=None, color=None, bold=None, italic=None,
              space_before=None, space_after=None, alignment=None):
    """Apply font / size / color / spacing to a named paragraph style."""
    style = doc.styles[style_name]
    f = style.font
    if font is not None:
        f.name = font
    if size is not None:
        f.size = Pt(size)
    if color is not None:
        f.color.rgb = RGBColor.from_string(color)
    if bold is not None:
        f.bold = bold
    if italic is not None:
        f.italic = italic
    pf = style.paragraph_format
    if space_before is not None:
        pf.space_before = Pt(space_before)
    if space_after is not None:
        pf.space_after = Pt(space_after)
    if alignment is not None:
        pf.alignment = alignment


def main():
    if not SRC.exists():
        raise SystemExit(f"Missing {SRC} - extract via `pandoc -o {SRC} --print-default-data-file reference.docx`")
    doc = Document(SRC)

    # Title (used for the YAML metadata title — we override via cover image,
    # but keep this clean in case Word uses it for the doc property).
    set_style(doc, "Title", font="Unbounded", size=44, color="0A0A0A", bold=True,
              alignment=WD_ALIGN_PARAGRAPH.LEFT, space_before=12, space_after=18)

    # Subtitle
    try:
        set_style(doc, "Subtitle", font="Unbounded", size=14, color="525252",
                  alignment=WD_ALIGN_PARAGRAPH.LEFT, space_after=18)
    except KeyError:
        pass

    # Heading 1 — example company names + section headers
    set_style(doc, "Heading 1", font="Unbounded", size=26, color="0A0A0A", bold=True,
              space_before=18, space_after=10)

    # Heading 2 — sub-headers
    set_style(doc, "Heading 2", font="Unbounded", size=18, color="7B68EE", bold=True,
              space_before=14, space_after=8)

    # Heading 3 — minor
    set_style(doc, "Heading 3", font="Unbounded", size=14, color="EA6E1B", bold=True,
              space_before=10, space_after=6)

    # Normal — body
    normal = doc.styles["Normal"]
    normal.font.name = "Helvetica Neue"
    normal.font.size = Pt(11)
    normal.font.color.rgb = RGBColor.from_string("0A0A0A")
    normal.paragraph_format.space_after = Pt(8)
    normal.paragraph_format.line_spacing = 1.45

    # Blockquote — used for the "CTA copy" callout
    try:
        bq = doc.styles["Block Text"]
        bq.font.name = "Menlo"
        bq.font.size = Pt(10.5)
        bq.font.color.rgb = RGBColor.from_string("EA6E1B")
        bq.font.bold = True
        bq.paragraph_format.left_indent = Inches(0.25)
        bq.paragraph_format.space_before = Pt(8)
        bq.paragraph_format.space_after = Pt(12)
    except KeyError:
        pass

    # Italics in body
    try:
        em = doc.styles["Emphasis"]
        em.font.italic = True
    except KeyError:
        pass

    # Caption — for the source line
    try:
        cap = doc.styles["Caption"]
        cap.font.name = "Menlo"
        cap.font.size = Pt(8.5)
        cap.font.color.rgb = RGBColor.from_string("737373")
        cap.font.italic = True
    except KeyError:
        pass

    # Page margins on default section
    sec = doc.sections[0]
    sec.top_margin = Inches(0.7)
    sec.bottom_margin = Inches(0.7)
    sec.left_margin = Inches(0.85)
    sec.right_margin = Inches(0.85)

    doc.save(OUT)
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
