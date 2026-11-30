"""Converte a Proposta de colaboracao (HTML) em DOCX.

Fonte unica de conteudo: proposta_sesp_mt.html
Saida: Tese/apendices/Proposta_Colaboracao_SESP-MT.docx
"""
import os
from bs4 import BeautifulSoup, NavigableString, Tag
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE, "proposta_sesp_mt.html")
OUT = os.path.join(BASE, "Proposta_Colaboracao_SESP-MT.docx")

CENTER = WD_ALIGN_PARAGRAPH.CENTER
JUST = WD_ALIGN_PARAGRAPH.JUSTIFY
LEFT = WD_ALIGN_PARAGRAPH.LEFT


def rich(el, par, size=12):
    """Escreve o conteudo de `el` em `par` preservando <strong>/<em>."""
    def walk(node, bold=False, italic=False):
        for child in node.children:
            if isinstance(child, NavigableString):
                txt = str(child)
                if not txt:
                    continue
                r = par.add_run(txt)
                r.bold = bold
                r.italic = italic
                r.font.size = Pt(size)
                r.font.name = "Times New Roman"
                r._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
            elif isinstance(child, Tag):
                if child.name == "br":
                    par.add_run().add_break()
                    continue
                walk(child,
                     bold or child.name in ("strong", "b"),
                     italic or child.name in ("em", "i"))
    walk(el)


def fmt(par, *, size=12, align=JUST, spacing=1.5, before=0, after=6,
        indent=1.25, keep=False):
    pf = par.paragraph_format
    pf.line_spacing = spacing
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.first_line_indent = Cm(indent)
    pf.alignment = align
    if keep:
        pf.keep_with_next = True
    for r in par.runs:
        r.font.name = "Times New Roman"
        r._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        r.font.size = Pt(size)
    return par


def add_par(doc, el, *, size=12, align=JUST, spacing=1.5, before=0, after=6,
            indent=1.25, style=None, keep=False):
    p = doc.add_paragraph(style=style) if style else doc.add_paragraph()
    rich(el, p, size=size)
    return fmt(p, size=size, align=align, spacing=spacing, before=before,
               after=after, indent=indent, keep=keep)


def render(doc, el):
    """Renderiza um elemento HTML do corpo da proposta."""
    if not isinstance(el, Tag):
        return
    name = el.name
    cls = el.get("class") or []

    if name == "h2":
        p = doc.add_paragraph()
        rich(el, p, size=12)
        fmt(p, size=12, align=LEFT, spacing=1.3, before=12, after=4,
            indent=0, keep=True)

    elif name == "p":
        size = 9.5 if "cc" in cls else 12
        align = LEFT if "cc" in cls else JUST
        indent = 0 if "no-indent" in cls else 1.25
        add_par(doc, el, size=size, align=align, indent=indent,
                after=4 if "cc" in cls else 6)

    elif name == "ul":
        for li in el.find_all("li", recursive=False):
            add_par(doc, li, size=11.5, indent=0, spacing=1.3, after=3,
                    style="List Bullet")

    elif name == "ol":
        for li in el.find_all("li", recursive=False):
            add_par(doc, li, size=11.5, indent=0, spacing=1.3, after=3,
                    style="List Number")

    elif name == "table":
        rows = el.find_all("tr")
        t = doc.add_table(rows=0, cols=len(rows[0].find_all(["td", "th"])))
        t.style = "Table Grid"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        for tr in rows:
            cells = t.add_row().cells
            for j, td in enumerate(tr.find_all(["td", "th"])):
                cells[j].text = ""
                p = cells[j].paragraphs[0]
                rich(td, p, size=11)
                if j == 0:
                    for r in p.runs:
                        r.bold = True
                fmt(p, size=11, align=LEFT, spacing=1.25, after=1, indent=0)
        p = doc.add_paragraph()
        fmt(p, size=10, after=8, indent=0)

    elif name == "div":
        if "signature" in cls:
            for sub in el.find_all("p"):
                style = sub.get("style") or ""
                align = CENTER if "text-align:center" in style else JUST
                size = 10.5 if "font-size:10.5pt" in style else 12
                add_par(doc, sub, size=size, align=align, indent=0,
                        spacing=1.15, after=2)
            return
        if "annex-title" in cls:
            doc.add_page_break()
            for child in el.find_all(recursive=False):
                render(doc, child)
            return
        for child in el.find_all(recursive=False):
            render(doc, child)

    elif name in ("section", "article"):
        for child in el.find_all(recursive=False):
            render(doc, child)


def main():
    soup = BeautifulSoup(open(SRC, encoding="utf-8").read(), "lxml")
    page = soup.select_one(".paper-page")

    doc = Document()
    sec = doc.sections[0]
    sec.top_margin = Cm(2.5)
    sec.bottom_margin = Cm(2)
    sec.left_margin = Cm(2.5)
    sec.right_margin = Cm(2)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")

    # ---- cabecalho institucional
    inst = page.select_one(".institution")
    for p_el in inst.find_all("p"):
        cls = p_el.get("class") or []
        size = 14 if "name" in cls else (11 if "prog" in cls else 10)
        p = doc.add_paragraph()
        rich(p_el, p, size=size)
        if "name" in cls:
            for r in p.runs:
                r.bold = True
        fmt(p, size=size, align=CENTER, spacing=1.15,
            after=14 if "city" in cls else 2, indent=0)

    # ---- titulo
    p = doc.add_paragraph()
    rich(page.select_one(".doc-title"), p, size=12)
    fmt(p, size=12, align=CENTER, spacing=1.2, after=2, indent=0, keep=True)

    p = doc.add_paragraph()
    rich(page.select_one(".doc-subtitle"), p, size=11)
    for r in p.runs:
        r.italic = True
    fmt(p, size=11, align=CENTER, spacing=1.2, after=12, indent=0)

    # ---- corpo: tudo apos a tabela de metadados
    started = False
    for el in page.find_all(recursive=False):
        if el.name == "table" and "doc-meta" in (el.get("class") or []):
            rows = el.find_all("tr")
            t = doc.add_table(rows=0, cols=2)
            t.style = "Table Grid"
            t.alignment = WD_TABLE_ALIGNMENT.CENTER
            for tr in rows:
                cells = t.add_row().cells
                for j, td in enumerate(tr.find_all("td")):
                    cells[j].text = ""
                    p = cells[j].paragraphs[0]
                    rich(td, p, size=11)
                    if j == 0:
                        for r in p.runs:
                            r.bold = True
                    fmt(p, size=11, align=LEFT, spacing=1.25, after=1, indent=0)
            p = doc.add_paragraph()
            fmt(p, size=10, after=8, indent=0)
            started = True
            continue
        if started:
            render(doc, el)

    doc.save(OUT)
    print("DOCX gerado:", OUT)


if __name__ == "__main__":
    main()
