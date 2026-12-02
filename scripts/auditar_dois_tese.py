"""Compara títulos e anos associados aos DOIs da tese com o registro Crossref."""

from difflib import SequenceMatcher
import json
from pathlib import Path
import re
import unicodedata
from urllib.parse import quote
from urllib.request import Request, urlopen
import time

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1] / "Tese"
DOI = re.compile(r"10\.\d{4,9}/[^\s<]+", re.I)
YEAR = re.compile(r"\(((?:19|20)\d{2})[a-z]?\)")


def normalize(value):
    text = unicodedata.normalize("NFKD", value.casefold())
    return " ".join(re.findall(r"\w+", "".join(c for c in text if not unicodedata.combining(c))))


def metadata(doi):
    try:
        request = Request(
            "https://api.crossref.org/works/" + quote(doi, safe=""),
            headers={"User-Agent": "FucapeThesisReferenceAudit/1.0"},
        )
        with urlopen(request, timeout=12) as response:
            item = json.load(response)["message"]
    except Exception as error:
        return {"erro": str(error)}
    return {
        "titulo": (item.get("title") or [""])[0],
        "autoria": [a.get("family", a.get("name", "")) for a in item.get("author", [])],
        "anos": sorted({
            item[field]["date-parts"][0][0]
            for field in ("published", "published-print", "published-online") if field in item
        }),
    }


def main():
    html = BeautifulSoup((ROOT / "tese_draft.html").read_text(encoding="utf-8"), "html.parser")
    entries = set()
    for ref in html.select(".ref-entry"):
        text = ref.get_text(" ", strip=True)
        match = DOI.search(text)
        if match:
            entries.add((match[0].rstrip(".,").casefold(), text))
    output = ROOT / "auditoria_dois.json"
    prior = json.loads(output.read_text(encoding="utf-8")) if output.exists() else []
    cached = {
        row["doi"]: {key: row[key] for key in ("titulo", "autoria", "anos")}
        for row in prior if "erro" not in row
    }
    registry = {}
    for doi in sorted({doi for doi, _ in entries}):
        registry[doi] = cached.get(doi) or metadata(doi)
        if doi not in cached:
            time.sleep(0.35)
    report = []
    for doi, citation in sorted(entries):
        meta = registry[doi]
        year = YEAR.search(citation)
        item = {"doi": doi, "referencia": citation, **meta}
        if year and meta.get("titulo"):
            expected = normalize(citation[year.end():])
            recorded = normalize(meta["titulo"])
            item["similaridade_titulo"] = round(max(
                SequenceMatcher(None, expected[:len(recorded)], recorded).ratio(),
                SequenceMatcher(None, expected, recorded).ratio(),
            ), 3)
            first = normalize(citation.split(",", 1)[0])
            item["primeiro_autor_confere"] = bool(meta["autoria"] and first == normalize(meta["autoria"][0]))
            item["ano_confere"] = int(year[1]) in meta["anos"]
        report.append(item)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{len(registry)} DOIs, {sum('erro' in entry for entry in registry.values())} sem resultado")


if __name__ == "__main__":
    main()
