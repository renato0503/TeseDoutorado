"""Converte o TCLE (HTML) em DOCX — fonte unica de conteudo: tcle_sesp_mt.html.

Padrao: Times New Roman 12, corpo 1,5, margens ABNT (3cm esq/sup, 2cm dir/inf).
Saida: Tese/apendices/TCLE_SESP-MT.docx

O texto NAO e reescrito aqui: tudo e extraido do HTML, de modo que as duas
versoes nao possam divergir. A unica logica local e a formatacao (DOCX).
"""
import os
from bs4 import BeautifulSoup, NavigableString, Tag
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE, "tcle_sesp_mt.html")
OUT = os.path.join(BASE, "TCLE_SESP-MT.docx")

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


def shade(cell, hexfill):
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), hexfill)
    cell._tc.get_or_add_tcPr().append(shd)

def _set_gridspan(cell, span):
    """Aplica gridSpan no tc (equivale a colspan do HTML)."""
    tcPr = cell._tc.get_or_add_tcPr()
    for old in tcPr.findall(qn("w:gridSpan")):
        tcPr.remove(old)
    gs = OxmlElement("w:gridSpan")
    gs.set(qn("w:val"), str(span))
    tcPr.append(gs)


def _collapse_row(row, keep_index, span):
    """Mantem apenas a celula `keep_index` da linha, com gridSpan = span."""
    tr = row._tr
    tcs = tr.findall(qn("w:tc"))
    for idx, tc in enumerate(tcs):
        if idx == keep_index:
            continue
        tr.remove(tc)
    _set_gridspan(row.cells[0], span)


def build_table(doc, el, *, font=9.5, header_rows=1):
    """Renderiza uma tabela HTML, honrando colspan sem corromper a grade."""
    cap = el.find("caption")
    if cap:
        p = doc.add_paragraph()
        rich(cap, p, size=10.5)
        fmt(p, size=10.5, align=LEFT, spacing=1.2, after=4, indent=0,
            keep=True)
    rows = el.find_all("tr")
    if not rows:
        return
    # grade = maximo de colunas considerando colspan
    ncols = 0
    for tr in rows:
        n = sum(int(td.get("colspan", 1)) for td in tr.find_all(["td", "th"]))
        ncols = max(ncols, n)
    t = doc.add_table(rows=0, cols=ncols)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    spec = el.get("data-widths")
    wcm = [float(x) for x in spec.split(",")] if spec else None

    for i, tr in enumerate(rows):
        cells = t.add_row().cells
        col = 0
        tds = tr.find_all(["td", "th"])
        for td in tds:
            span = int(td.get("colspan", 1))
            if col >= ncols:
                break
            cell = cells[col]
            cell.text = ""
            p = cell.paragraphs[0]
            rich(td, p, size=font)
            if i < header_rows:
                for r in p.runs:
                    r.bold = True
                shade(cell, "F2F2F2")
            fmt(p, size=font, align=LEFT, spacing=1.05, after=0, indent=0)
            col += span
        # aplica colspan: mantem apenas a primeira celula da linha e define o span
        if len(tds) == 1 and int(tds[0].get("colspan", 1)) > 1:
            span = int(tds[0].get("colspan", 1))
            _collapse_row(t.rows[-1], 0, span)
    if wcm:
        for row in t.rows:
            for j, cell in enumerate(row.cells):
                if j < len(wcm):
                    cell.width = Cm(wcm[j])
    p = doc.add_paragraph()
    fmt(p, size=6, after=8, indent=0)


def build_sig_table(doc, el):
    """Tabela de assinaturas: sem bordas, duas colunas lado a lado."""
    rows = el.find_all("tr")
    ncols = max(len(tr.find_all(["td", "th"])) for tr in rows)
    t = doc.add_table(rows=0, cols=ncols)
    t.autofit = False
    spec = el.get("data-widths")
    wcm = [float(x) for x in spec.split(",")] if spec else None
    for tr in rows:
        cells = t.add_row().cells
        for j, td in enumerate(tr.find_all(["td", "th"])):
            if j >= ncols:
                continue
            cells[j].text = ""
            first = True
            for sub in td.find_all(["div", "p"], recursive=False):
                if sub.name == "div":
                    txt = sub.get_text(" ", strip=True)
                    if txt:
                        p = cells[j].paragraphs[0] if first else cells[j].add_paragraph()
                        first = False
                        r = p.add_run(txt)
                        r.font.size = Pt(10)
                        r.font.name = "Times New Roman"
                        r._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
                        fmt(p, size=10, align=CENTER, spacing=1.1, after=6,
                            indent=0)
                else:
                    style = sub.get("style") or ""
                    size = 10 if "font-size:10pt" in style else 12
                    p = cells[j].paragraphs[0] if first else cells[j].add_paragraph()
                    first = False
                    rich(sub, p, size=size)
                    fmt(p, size=size, align=CENTER, spacing=1.1, after=3,
                        indent=0)
    if wcm:
        for row in t.rows:
            for j, cell in enumerate(row.cells):
                if j < len(wcm):
                    cell.width = Cm(wcm[j])
    p = doc.add_paragraph()
    fmt(p, size=8, after=6, indent=0)


def render(doc, el):
    """Renderiza um elemento HTML do corpo do TCLE."""
    if not isinstance(el, Tag):
        return
    name = el.name
    cls = el.get("class") or []

    if name == "h2":
        p = doc.add_paragraph()
        rich(el, p, size=12)
        fmt(p, size=12, align=LEFT, spacing=1.3, before=12, after=4,
            indent=0, keep=True)

    elif name == "h3":
        p = doc.add_paragraph()
        rich(el, p, size=11)
        fmt(p, size=11, align=LEFT, spacing=1.3, before=8, after=3,
            indent=0, keep=True)

    elif name == "p":
        if "subtitle" in cls or "paper-title" in cls:
            return
        indent = 0 if "no-indent" in cls else 1.25
        add_par(doc, el, size=12, align=JUST, indent=indent)

    elif name == "ul":
        for li in el.find_all("li", recursive=False):
            add_par(doc, li, size=11.5, indent=0, spacing=1.3, after=3,
                    style="List Bullet")

    elif name == "ol":
        for li in el.find_all("li", recursive=False):
            add_par(doc, li, size=11.5, indent=0, spacing=1.3, after=3,
                    style="List Number")

    elif name == "table":
        # tabela de metadados (doc-meta) e tabelas de conteudo
        if "doc-meta" in cls:
            build_table(doc, el, font=10, header_rows=0)
        elif "sig-table" in cls:
            build_sig_table(doc, el)
        else:
            build_table(doc, el, font=9.5, header_rows=1)

    elif name == "div":
        if "highlight" in cls:
            for sub in el.find_all("p", recursive=False):
                p = doc.add_paragraph()
                rich(sub, p, size=11)
                fmt(p, size=11, align=JUST, spacing=1.3, after=4, indent=0)
            return

        if "consent-item" in cls:
            p = doc.add_paragraph()
            p.add_run("[  ]  ")
            span = el.find("span")
            if span:
                rich(span, p, size=11.5)
            fmt(p, size=11.5, align=JUST, spacing=1.3, after=6, indent=0)
            return

        if "sig-block" in cls:
            # bloco de assinaturas em pagina propria, sem quebrar no meio
            doc.add_page_break()

            def sig_line(text, size=12, bold=False, after=3):
                p = doc.add_paragraph()
                r = p.add_run(text)
                r.bold = bold
                fmt(p, size=size, align=CENTER, spacing=1.15, after=after,
                    indent=0)

            def render_sig_div(sub):
                """div do bloco: pode conter <p> ou texto direto (sig-line)."""
                ps = sub.find_all("p", recursive=False)
                if ps:
                    for line in ps:
                        style = line.get("style") or ""
                        align = CENTER if "text-align:center" in style else JUST
                        size = 10 if "font-size:10pt" in style else 12
                        p = doc.add_paragraph()
                        rich(line, p, size=size)
                        fmt(p, size=size, align=align, spacing=1.1, after=2,
                            indent=0)
                else:
                    txt = sub.get_text(" ", strip=True)
                    if txt:
                        sig_line(txt, size=12, after=3)

            for sub in el.find_all(["p", "div", "table"], recursive=False):
                if sub.name == "p":
                    style = sub.get("style") or ""
                    align = CENTER if "text-align:center" in style else JUST
                    size = 10 if "font-size:10pt" in style else 12
                    p = doc.add_paragraph()
                    rich(sub, p, size=size)
                    fmt(p, size=size, align=align, spacing=1.15, after=3,
                        indent=0)
                elif sub.name == "table":
                    build_sig_table(doc, sub)
                else:
                    render_sig_div(sub)
            return

        if "footer-note" in cls:
            for sub in el.find_all("p", recursive=False):
                add_par(doc, sub, size=10, indent=0, spacing=1.25, after=4)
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
    sec.top_margin = Cm(3)
    sec.bottom_margin = Cm(2)
    sec.left_margin = Cm(3)
    sec.right_margin = Cm(2)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")

    # ---- titulo + subtitulo
    p = doc.add_paragraph()
    rich(page.find("h1"), p, size=14)
    fmt(p, size=14, align=CENTER, spacing=1.3, after=4, indent=0, keep=True)

    p = doc.add_paragraph()
    rich(page.select_one(".subtitle"), p, size=11)
    for r in p.runs:
        r.italic = True
    fmt(p, size=11, align=CENTER, spacing=1.2, after=12, indent=0)

    # ---- corpo
    for el in page.find_all(recursive=False):
        render(doc, el)

    doc.save(OUT)
    print("DOCX gerado:", OUT)


if __name__ == "__main__":
    main()
