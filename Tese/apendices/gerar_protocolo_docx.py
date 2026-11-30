"""Converte docs/avaliacao_especialistas.md (Protocolo de Avaliacao) em DOCX.

Saida: Tese/apendices/Protocolo_Avaliacao_Especialistas.docx
"""
import os
import re
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(BASE, "..", ".."))
SRC = os.path.join(ROOT, "docs", "avaliacao_especialistas.md")
OUT = os.path.join(BASE, "Protocolo_Avaliacao_Especialistas.docx")

JUST = WD_ALIGN_PARAGRAPH.JUSTIFY
LEFT = WD_ALIGN_PARAGRAPH.LEFT
CENTER = WD_ALIGN_PARAGRAPH.CENTER


def _font(run, size=12, bold=False):
    run.bold = bold
    run.font.size = Pt(size)
    run.font.name = "Times New Roman"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")


def add(doc, txt, *, size=12, bold=False, align=JUST, before=0, after=6,
        indent=1.25, style=None):
    p = doc.add_paragraph(style=style) if style else doc.add_paragraph()
    r = p.add_run(txt)
    _font(r, size, bold)
    pf = p.paragraph_format
    pf.line_spacing = 1.5
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.first_line_indent = Cm(indent)
    pf.alignment = align
    return p


def inline(doc, txt, *, size=12, indent=0.0):
    """Escreve texto com **negrito** interpretado; lida com listas inline."""
    for part in re.split(r"(\*\*.+?\*\*)", txt):
        if not part.strip():
            continue
        bold = part.startswith("**")
        p = doc.add_paragraph()
        r = p.add_run(part.strip().strip("*"))
        _font(r, size, bold)
        pf = p.paragraph_format
        pf.line_spacing = 1.4
        pf.space_before = Pt(0)
        pf.space_after = Pt(4)
        pf.first_line_indent = Cm(indent)
        pf.alignment = JUST


def add_table(doc, rows):
    if not rows:
        return
    ncols = max(len(r) for r in rows)
    t = doc.add_table(rows=0, cols=ncols)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    for ri, row in enumerate(rows):
        cells = t.add_row().cells
        for ci in range(ncols):
            val = row[ci] if ci < len(row) else ""
            cells[ci].text = ""
            p = cells[ci].paragraphs[0]
            # preserva **negrito** dentro da celula
            for part in re.split(r"(\*\*.+?\*\*)", val):
                if not part.strip():
                    continue
                r = p.add_run(part.strip().strip("*"))
                _font(r, 9.5, part.startswith("**"))
            pf = p.paragraph_format
            pf.line_spacing = 1.05
            pf.space_before = Pt(0)
            pf.space_after = Pt(0)
            pf.alignment = LEFT
    # larguras: coluna de texto longa recebe o espaco restante
    if ncols == 7:
        wcm = [1.6, 6.6, 1.5, 1.5, 1.5, 1.5, 1.5]
    elif ncols == 4:
        wcm = [1.2, 6.0, 4.4, 4.4]
    elif ncols == 3:
        wcm = [1.2, 6.5, 8.3]
    elif ncols == 2:
        wcm = [5.5, 10.5]
    else:
        wcm = [16.0 / ncols] * ncols
    for row in t.rows:
        for j, cell in enumerate(row.cells):
            if j < len(wcm):
                cell.width = Cm(wcm[j])
    add(doc, "", indent=0, after=6)


def main():
    src = open(SRC, encoding="utf-8").read()
    lines = src.split("\n")

    doc = Document()
    sec = doc.sections[0]
    sec.top_margin, sec.bottom_margin = Cm(3), Cm(2)
    sec.left_margin, sec.right_margin = Cm(3), Cm(2)
    n = doc.styles["Normal"]
    n.font.name = "Times New Roman"
    n.font.size = Pt(12)
    n._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    n.paragraph_format.line_spacing = 1.5
    n.paragraph_format.space_after = Pt(6)
    n.paragraph_format.alignment = JUST

    i = 0
    while i < len(lines):
        ln = lines[i].rstrip()
        s = ln.strip()

        if not s or s == "---":
            i += 1
            continue

        # tabelas markdown
        if s.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                raw = lines[i].strip().strip("|")
                if not set(raw.replace("|", "").replace(" ", "")) <= set("-:"):
                    rows.append([c.strip() for c in raw.split("|")])
                i += 1
            add_table(doc, rows)
            continue

        # titulos
        if s.startswith("#"):
            lvl = len(s) - len(s.lstrip("#"))
            txt = s.lstrip("#").strip()
            if lvl == 1:
                add(doc, txt, size=14, bold=True, align=CENTER, before=0,
                    after=10, indent=0)
            elif lvl == 2:
                add(doc, txt, size=12, bold=True, align=LEFT, before=12,
                    after=5, indent=0)
            else:
                add(doc, txt, size=11.5, bold=True, align=LEFT, before=8,
                    after=4, indent=0)
            i += 1
            continue

        # listas com marcador
        if re.match(r"^\s*[-*]\s+", ln):
            inline(doc, re.sub(r"^\s*[-*]\s+", "", ln), size=11.5)
            i += 1
            continue

        # listas numeradas
        if re.match(r"^\s*\d+\.\s+", ln):
            inline(doc, re.sub(r"^\s*\d+\.\s+", "", ln), size=11.5)
            i += 1
            continue

        # bloco de codigo (```) -> pre-formatted
        if s.startswith("```"):
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                add(doc, lines[i].replace("`", ""), size=10, align=LEFT,
                    indent=0.5, after=0)
                i += 1
            i += 1
            add(doc, "", indent=0, after=6)
            continue

        # citacao
        if s.startswith(">"):
            inline(doc, s.lstrip("> "), size=11)
            i += 1
            continue

        # paragrafo normal (remove ** de盛 plain, mas preserva inline bold)
        inline(doc, s, size=12, indent=1.25)
        i += 1

    doc.save(OUT)
    print("DOCX gerado:", OUT)


if __name__ == "__main__":
    main()
