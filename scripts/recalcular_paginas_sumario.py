from pathlib import Path
from bs4 import BeautifulSoup
import re, unicodedata
from pypdf import PdfReader

HTML = Path(r"D:\Dev\Doutorado\Tese\tese_draft.html")
PDF = Path(r"D:\Dev\Doutorado\Tese\tese_draft.pdf")

def norm(text):
    text = unicodedata.normalize("NFKD", text.casefold())
    text = "".join(c for c in text if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", text).strip()

reader = PdfReader(str(PDF))
pages = [(page.extract_text() or "") for page in reader.pages]
body_start = None
for i, text in enumerate(pages):
    if text.strip().startswith("1 INTRODUÇÃO GERAL"):
        body_start = i
        break
if body_start is None:
    raise SystemExit("Corpo não encontrado.")
body = [norm(t) for t in pages[body_start:]]

def find(needle, prefer_start=False):
    n = norm(needle)
    if not n:
        return None
    for i, text in enumerate(body, start=1):
        if (text.startswith(n) if prefer_start else n in text):
            return i
    short = n[: max(20, int(len(n) * 0.7))]
    for i, text in enumerate(body, start=1):
        if short in text:
            return i
    return None

ref_pages = [i for i, text in enumerate(body, start=1) if text.startswith("referencias")]
article_titles = {
    "3": "CLASSIFICAÇÃO TEMÁTICA E ALTERAÇÕES CONTRATUAIS",
    "4": "DESENVOLVIMENTO DE UM COPILOTO ALGORÍTMICO",
    "5": "DOCUMENTAÇÃO TÉCNICA DO PRODUTO",
}
unmapped = []

soup = BeautifulSoup(HTML.read_text(encoding="utf-8"), "html.parser")

def clean(p):
    for span in p.select("span.page-num"):
        span.decompose()
    return p.get_text(" ", strip=True)

def add(p, number):
    span = soup.new_tag("span")
    span["class"] = "page-num"
    span.string = str(number)
    p.append(span)

for p in soup.select(".sumario-box .indice-item"):
    key = clean(p)
    if not key:
        continue
    number = None
    if ";" in key:
        article = key.split()[0].split(".")[0]
        number = find(article_titles.get(article, "")) if article in article_titles else None
    if number is None and key.startswith("Referências do Artigo"):
        idx = int(key.split()[-1]) - 1
        number = ref_pages[idx] if idx < len(ref_pages) else None
    if number is None and key.upper().startswith("REFERÊNCIAS"):
        number = ref_pages[-1] if ref_pages else None
    if number is None and key.upper().startswith("APÊNDICES"):
        number = find("APÊNDICES", prefer_start=True)
    if number is None and key.startswith("Apêndice"):
        number = find(key, prefer_start=True)
    if number is None and key.startswith("3 ARTIGO 1"):
        number = find(article_titles["3"])
    if number is None and key.startswith("4 ARTIGO 2"):
        number = find(article_titles["4"])
    if number is None and key.startswith("5 ARTIGO 3"):
        number = find(article_titles["5"])
    if number is None:
        number = find(key)
    if number is None:
        unmapped.append(("sumario", key))
    else:
        add(p, number)

for p in soup.select(".lista-item"):
    key = clean(p)
    if not key:
        continue
    number = find(key)
    if number is None:
        unmapped.append(("lista", key))
    else:
        add(p, number)

HTML.write_text(str(soup), encoding="utf-8")
print("Corpo começa no PDF página", body_start + 1)
print("Referências (páginas do corpo):", ref_pages)
print("Sem mapeamento:", len(unmapped))
for item in unmapped:
    print("  ", item)
