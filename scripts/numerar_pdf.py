"""Numera o PDF da tese: romanos na pré-textual e arábicos no corpo.

Uso:
    python scripts/numerar_pdf.py

Pré-requisito: gerar `Tese/tese_draft.pdf` a partir do HTML sem numeração
(o CSS já desativa a numeração automática). O script localiza a página que
começa com "1 INTRODUÇÃO GERAL" e carimba:
    - capa: sem número;
    - pré-textual: i, ii, ..., xiv;
    - corpo: 1, 2, ..., N.
"""

from pathlib import Path
import tempfile

from pypdf import PdfReader, PdfWriter
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "Tese" / "tese_draft.pdf"
TMP = ROOT / "Tese" / "tese_draft_com_paginas.pdf"
OVERLAY = Path(tempfile.gettempdir()) / "tese_page_numbers_overlay.pdf"


def roman(n):
    values = [
        (1000, "m"), (900, "cm"), (500, "d"), (400, "cd"), (100, "c"),
        (90, "xc"), (50, "l"), (40, "xl"), (10, "x"), (9, "ix"),
        (5, "v"), (4, "iv"), (1, "i"),
    ]
    out = ""
    for value, symbol in values:
        while n >= value:
            out += symbol
            n -= value
    return out


def main():
    reader = PdfReader(str(SRC))
    body_start = None
    for index, page in enumerate(reader.pages):
        text = (page.extract_text() or "").strip()
        if text.startswith("1 INTRODUÇÃO GERAL"):
            body_start = index
            break
    if body_start is None:
        raise SystemExit("Página inicial do corpo não encontrada.")

    canvas_obj = canvas.Canvas(str(OVERLAY), pagesize=A4)
    for index, page in enumerate(reader.pages):
        width = float(page.mediabox.width)
        height = float(page.mediabox.height)
        canvas_obj.setPageSize((width, height))
        if index == 0:
            label = ""
        elif index < body_start:
            label = roman(index)
        else:
            label = str(index - body_start + 1)
        if label:
            size = 11
            canvas_obj.setFont("Helvetica", size)
            x = width - 56.7 - stringWidth(label, "Helvetica", size)
            y = height - 56.7
            canvas_obj.drawString(x, y, label)
        canvas_obj.showPage()
    canvas_obj.save()

    overlay = PdfReader(str(OVERLAY))
    writer = PdfWriter()
    for index, page in enumerate(reader.pages):
        page.merge_page(overlay.pages[index])
        writer.add_page(page)
    with TMP.open("wb") as handle:
        writer.write(handle)
    TMP.replace(SRC)
    print(f"OK: {len(reader.pages)} páginas numeradas; corpo começa na página {body_start + 1}.")


if __name__ == "__main__":
    main()
