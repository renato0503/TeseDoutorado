"""Extrai os três capítulos do HTML integrado para os respectivos HTMLs avulsos."""

from copy import deepcopy
import os
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1] / "Tese"
ARTICLES = (
    ("artigo-1", "artigo_01_diagnostico.html"),
    ("artigo-2", "artigo_02_tecnologico.html"),
    ("produto", "produto_tecnologico.html"),
)


def rebase(html, destination):
    ids = {node["id"] for node in html.select("[id]")}
    for node in html.select("[src], [href]"):
        for attribute in ("src", "href"):
            if attribute not in node.attrs:
                continue
            url = urlsplit(node[attribute])
            if url.scheme or url.netloc:
                continue
            target = ROOT / url.path if url.path else ROOT / "tese_draft.html"
            if not url.path and (not url.fragment or url.fragment in ids):
                continue
            path = Path(os.path.relpath(target, destination.parent)).as_posix()
            node[attribute] = urlunsplit(("", "", path, url.query, url.fragment))


def main():
    source = BeautifulSoup((ROOT / "tese_draft.html").read_text(encoding="utf-8"), "html.parser")
    sections = source.body.find_all("section", recursive=False)
    for number, (anchor, name) in enumerate(ARTICLES, 1):
        start = source.find(id=anchor).find_parent("section")
        end = source.find(id=f"referencias-artigo-{number}").find_parent("section")
        i, j = sections.index(start), sections.index(end)
        chapter = sections[i:j + 1]
        if len(chapter) < 2:
            raise ValueError(f"Capítulo incompleto: {anchor}")
        doc = BeautifulSoup('<!DOCTYPE html><html lang="pt-BR"><body class="tese-fucape"></body></html>', "html.parser")
        head = deepcopy(source.head)
        head.title.string = source.find(id=anchor).get_text(" ", strip=True)
        doc.body.insert_before(head)
        for section in chapter:
            doc.body.append(deepcopy(section))
        back = doc.new_tag("a", href="tese_draft.html#" + anchor)
        back.string = "Voltar à tese integrada"
        doc.body.append(back)
        for script in source.body.find_all("script", recursive=False):
            doc.body.append(deepcopy(script))
        dest = next((ROOT / "artigos_tese").glob("*/" + name))
        rebase(doc, dest)
        dest.write_bytes(str(doc).encode("utf-8"))
        print(f"{name}: {len(chapter)} seções")


if __name__ == "__main__":
    main()
