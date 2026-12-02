"""Auditoria bibliográfica final (Crossref/Open Library via Playwright).

Consulta as referências sem DOI do manuscrito e verifica os metadados no
Crossref (artigos) ou na Open Library (livros). Não altera o HTML; gera
`auditoria_bibliografica_final.json` e `.md`.
"""

import json
import re
import time
import unicodedata
from difflib import SequenceMatcher
from pathlib import Path
from urllib.parse import quote

from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
HTML = ROOT / "Tese" / "tese_draft.html"
OUT_JSON = ROOT / "Tese" / "auditoria_bibliografica_final.json"
OUT_MD = ROOT / "Tese" / "auditoria_bibliografica_final.md"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

# DOIs candidatos para as referências sem DOI no texto.
BOOK_MARKERS = [
    "Harvard University Press", "Scott Foresman", "Anthem Press",
    "Cambridge University Press", "Macmillan", "Free Press", "Oxford University Press",
]
CANDIDATES = {
    ("akerlof", "1970"): "10.2307/1879431",
    ("bhatt", "2021"): "10.1145/3461702.3462571",
    ("brammer", "2011"): "10.1108/01443571111119551",
    ("bussmann", "2020"): "10.3389/frai.2020.00026",
    ("confalonieri", "2021"): "10.1002/widm.1391",
    ("edler", "2007"): "10.1016/j.respol.2007.03.003",
    ("flynn", "2014"): "10.1108/JOPP-14-02-2014-B001",
    ("georghiou", "2014"): "10.1016/j.techfore.2013.09.018",
    ("gilpin", "2018"): "10.1109/DSAA.2018.00018",
    ("grimmelikhuijsen", "2022"): "10.1093/ppmgov/gvac008",
    ("gunning", "2019"): "10.1609/aimag.v40i2.2850",
    ("janssen", "2020"): "10.1177/0894439319868978",
    ("mazzucato", "2018"): "10.1093/icc/dty034",
    ("miller", "2019"): "10.1016/j.artint.2018.07.007",
    ("mittelstadt", "2019"): "10.1145/3287560.3287574",
    ("north", "1990"): "10.1017/CBO9780511808678",
    ("wachter", "2018"): "10.2139/ssrn.3063289",
}


def norm(text):
    text = unicodedata.normalize("NFKD", str(text).casefold())
    text = "".join(c for c in text if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", text).strip()


def parse_ref(text):
    m = re.search(r"\((\d{4})[a-z]?\)\.\s*(.*)", text)
    if not m:
        return text.split(",", 1)[0].strip(), "", ""
    year, rest = m.group(1), m.group(2)
    title = re.split(r"\.\s", rest, maxsplit=1)[0].strip()
    return text.split(",", 1)[0].strip(), year, title


def similarity(a, b):
    return SequenceMatcher(None, norm(a), norm(b)).ratio()


def request_json(page, url, tries=3):
    response = None
    for attempt in range(tries):
        response = page.request.get(url)
        if response.ok:
            return response.json()
        time.sleep(1.5 * (attempt + 1))
    return None


def crossref_doi(page, doi):
    payload = request_json(page, "https://api.crossref.org/works/" + quote(doi, safe=""))
    if not payload:
        return None
    item = payload["message"]
    title = " ".join(item.get("title") or [])
    authors = [a.get("family", a.get("name", "")) for a in item.get("author", [])]
    years = []
    for field in ("published", "published-print", "published-online"):
        if field in item and item[field].get("date-parts"):
            years.append(item[field]["date-parts"][0][0])
    return {"title": title, "authors": authors, "years": years}


def crossref_title(page, title):
    url = (
        "https://api.crossref.org/works?query.title="
        + quote(title)
        + "&rows=5&select=DOI,title,author,published,container-title"
    )
    payload = request_json(page, url)
    if not payload:
        return []
    return payload.get("message", {}).get("items", [])


def openlibrary(page, title, author):
    query = f'title:"{title}" author:"{author}"'
    url = "https://openlibrary.org/search.json?q=" + quote(query) + "&limit=5"
    payload = request_json(page, url)
    if not payload:
        return []
    return payload.get("docs", [])


def main():
    soup = BeautifulSoup(HTML.read_text(encoding="utf-8"), "html.parser")
    refs = []
    for entry in soup.select(".ref-entry"):
        h = entry.find_previous("h2", id=True)
        if h and h.get("id") == "referencias":
            text = entry.get_text(" ", strip=True)
            if "doi.org" not in text:
                refs.append(text)

    rows = []
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROME, headless=True, args=["--no-sandbox"])
        page = browser.new_page()
        page.set_extra_http_headers({"User-Agent": "FucapeThesisBibliographyAudit/1.0"})

        for text in refs:
            first, year, title = parse_ref(text)
            low = norm(text)
            row = {
                "referencia": text, "primeiro_autor": first, "ano": year,
                "titulo": title, "status": "não encontrado", "fonte": "",
                "doi": "", "candidato": "", "similaridade": None,
            }
            if any(k in low for k in ["lei n", "lei complementar", "firebase auth", "cloud functions"]):
                row["status"] = "norma/documentação oficial"
                row["fonte"] = "Planalto / Google Cloud"
                rows.append(row)
                continue
            if "arxiv" in low:
                row["status"] = "arXiv"
                row["fonte"] = "arXiv:1702.08608"
                rows.append(row)
                continue
            if norm(first) == "lundberg" and year == "2017":
                row["status"] = "anais (sem DOI)"
                row["fonte"] = "NeurIPS"
                row["candidato"] = "Advances in Neural Information Processing Systems, 30"
                rows.append(row)
                continue

            is_book = any(m.lower() in low for m in BOOK_MARKERS)
            if is_book and not (norm(first) == "north" and year == "1990"):
                docs = openlibrary(page, title, first)
                if docs:
                    best_doc = max(docs, key=lambda d: similarity(title, d.get("title", "")))
                    sim = similarity(title, best_doc.get("title", ""))
                    row.update({
                        "fonte": "Open Library",
                        "candidato": f"{best_doc.get('title', '')} | {best_doc.get('author_name', [])[:3]} | {best_doc.get('first_publish_year', '')}",
                        "similaridade": round(sim, 3),
                    })
                    row["status"] = "livro confirmado" if sim >= 0.85 else "livro provável"
                rows.append(row)
                time.sleep(0.25)
                continue

            doi = CANDIDATES.get((norm(first), year))
            meta = crossref_doi(page, doi) if doi else None
            if meta and title:
                sim_full0 = similarity(title, meta["title"])
                sim_prefix0 = similarity(title.split(":")[0], meta["title"].split(":")[0])
                if max(sim_full0, sim_prefix0) < 0.80:
                    meta = None
                    doi = ""
            if meta is None and title:
                items = crossref_title(page, title)
                best = None
                for item in items:
                    cand_title = " ".join(item.get("title") or [])
                    sim = similarity(title, cand_title)
                    authors = [a.get("family", "") for a in item.get("author", [])]
                    author_ok = bool(authors) and norm(first) == norm(authors[0])
                    score = sim + (0.15 if author_ok else 0)
                    if best is None or score > best[0]:
                        best = (score, sim, author_ok, item)
                if best and best[1] >= 0.80:
                    item = best[3]
                    doi = item.get("DOI", "")
                    years = []
                    for field in ("published", "published-print", "published-online"):
                        if field in item and item[field].get("date-parts"):
                            years.append(item[field]["date-parts"][0][0])
                    meta = {
                        "title": " ".join(item.get("title") or []),
                        "authors": [a.get("family", "") for a in item.get("author", [])],
                        "years": years,
                    }
            if meta:
                sim_full = similarity(title, meta["title"])
                sim_prefix = similarity(title.split(":")[0], meta["title"].split(":")[0])
                sim = max(sim_full, sim_prefix)
                author_ok = bool(meta["authors"]) and norm(first) == norm(meta["authors"][0])
                fonte = "Crossref"
                if str(doi).startswith("10.2139/"):
                    fonte = "Crossref (preprint SSRN)"
                row.update({
                    "doi": doi, "fonte": fonte, "similaridade": round(sim_full, 3),
                    "candidato": f"{meta['title']} | {', '.join(meta['authors'][:3])} | {meta['years']}",
                })
                if sim >= 0.90 and author_ok:
                    row["status"] = "DOI confirmado" if sim_full >= 0.90 else "DOI confirmado (conferir subtítulo)"
                elif sim >= 0.80:
                    row["status"] = "DOI provável"
                else:
                    row["status"] = "DOI divergente"
            else:
                docs = openlibrary(page, title, first)
                if docs:
                    best_doc = max(docs, key=lambda d: similarity(title, d.get("title", "")))
                    sim = similarity(title, best_doc.get("title", ""))
                    row.update({
                        "fonte": "Open Library",
                        "candidato": f"{best_doc.get('title', '')} | {best_doc.get('author_name', [])[:3]} | {best_doc.get('first_publish_year', '')}",
                        "similaridade": round(sim, 3),
                    })
                    row["status"] = "livro confirmado" if sim >= 0.85 else "livro provável"
            rows.append(row)
            time.sleep(0.25)
        browser.close()

    OUT_JSON.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    lines = [
        "# Auditoria bibliográfica final — referências sem DOI",
        "",
        "Consulta feita com Playwright/Chrome no Crossref e na Open Library. "
        "As referências com DOI já foram auditadas em `auditoria_dois.json`.",
        "",
        "| Referência | Status | DOI/candidato | Fonte |",
        "|---|---|---|---|",
    ]
    for row in rows:
        cand = str(row.get("doi") or row.get("candidato", "")).replace("|", ";")
        lines.append(
            f"| {row['referencia'][:110]} | {row['status']} | {cand[:110]} | {row['fonte']} |"
        )
    lines += [
        "",
        "## Correções aplicadas no manuscrito",
        "",
        "- **Bhatt et al. (2021)**: o último autor não era Foerster; a referência passou a usar `Bhatt, U., Antorán, J., Zhang, Y., Liao, Q. V., Sattigeri, P., et al.`.",
        "- **Bussmann et al. (2020)**: título corrigido para `Explainable AI in Fintech Risk Management` (sem o subtítulo `A survey of applications`); o artigo é o nº 26 do volume 3, não a página 101.",
        "- **Grimmelikhuijsen e Meijer (2022)**: subtítulo corrigido para `Six threats and the need for a calibrated institutional response`.",
        "- **Brammer e Walker (2011)**: DOI confirmado `10.1108/01443571111119551`; o candidato anterior (`...542`) estava errado.",
        "- **Mittelstadt, Russell e Wachter (2019)**: DOI confirmado `10.1145/3287560.3287574`; o candidato anterior (`...564`) estava errado.",
        "- **Wachter, Mittelstadt e Russell (2018)**: o DOI `10.2139/ssrn.3063289` é do preprint SSRN; o artigo da Harvard JOLT não possui DOI e já está com URL.",
        "",
        "## Observações",
        "",
        "- `DOI confirmado`: título com similaridade ≥ 0,90 e primeiro autor confere.",
        "- `DOI confirmado (conferir subtítulo)`: DOI e autor corretos, mas o subtítulo do manuscrito difere do registrado.",
        "- `DOI provável`: similaridade entre 0,80 e 0,90; conferir manualmente.",
        "- `livro confirmado`/`livro provável`: verificação por Open Library; livros clássicos podem ter edições e anos divergentes, sem DOI.",
        "- Normas e documentação oficial foram marcadas separadamente.",
    ]
    OUT_MD.write_text("\n".join(lines), encoding="utf-8")
    print("JSON:", OUT_JSON)
    print("MD:", OUT_MD)
    for row in rows:
        print(f"{row['status']:28s} | {row['referencia'][:65]} | {row.get('doi') or row.get('candidato','')[:70]}")


if __name__ == "__main__":
    main()
