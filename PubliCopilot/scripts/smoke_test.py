"""Testes de fumaca do PubliCopilot em producao (ou em outra URL).

Uso (PowerShell):
    $env:PUBLI_CODIGO_ACESSO = "<codigo>"
    python scripts/smoke_test.py [--url https://publicopiloto.web.app] [--sem-ia]

--sem-ia pula as chamadas que consomem a API do DeepSeek/NVIDIA.
Somente biblioteca padrao: roda em qualquer Python 3.9+.
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request

EDITAL = """EDITAL DE PREGÃO ELETRÔNICO Nº 045/2026
1. DO OBJETO: aquisição de viaturas. 2. DO CRITÉRIO DE JULGAMENTO: menor preço.
3. DA HABILITAÇÃO. 4. DA IMPUGNAÇÃO E DOS RECURSOS. 5. DAS SANÇÕES: multa de 10%.
6. DO PAGAMENTO: 30 dias; reajuste pelo IPCA. 7. DA FISCALIZAÇÃO. 8. DA VIGÊNCIA: 12 meses."""

TR = """TERMO DE REFERÊNCIA – Lei n. 14.133/2021
INEXIGIBILIDADE – Art. 74, inciso III, alínea ‘f’
1. Objeto: capacitação in company. Custo estimado R$ 239.000,00.
5.2. RAZÃO DA ESCOLHA DA CONTRATADA: notória especialização.
9. FISCALIZAÇÃO CONTRATUAL. 13. PAGAMENTO em até 30 dias."""

CONTRATO = """CONTRATO ADMINISTRATIVO Nº 124/2026/SESP
CLÁUSULA PRIMEIRA – DO OBJETO. CLÁUSULA SEGUNDA – DO PAGAMENTO e reajuste pelo IPCA.
CLÁUSULA TERCEIRA – DAS SANÇÕES. CLÁUSULA QUARTA – DA EXTINÇÃO. CLÁUSULA QUINTA – DO FORO."""

ADITIVO = """PRIMEIRO TERMO ADITIVO AO CONTRATO Nº 124/2026/SESP
Prorrogação da vigência por 12 meses (art. 107 da Lei 14.133/2021). Parecer jurídico favorável.
As demais cláusulas permanecem inalteradas e ratificadas."""


class Runner:
    def __init__(self, base, api, codigo):
        self.base = base.rstrip("/")
        self.api = api
        self.codigo = codigo
        self.ok = 0
        self.falhas = []

    def req(self, path, *, metodo="POST", corpo=None, bruto=None, headers=None, codigo=True, timeout=120):
        h = {"Content-Type": "application/json"}
        if codigo and self.codigo:
            h["X-Codigo-Acesso"] = self.codigo
        h.update(headers or {})
        dados = bruto if bruto is not None else (json.dumps(corpo).encode("utf-8") if corpo is not None else None)
        # O site chama a Cloud Function direto (o rewrite /api/** do Hosting corta em 60s).
        url = self.api if path.startswith("/api/") else self.base + path
        r = urllib.request.Request(url, data=dados, method=metodo, headers=h)
        inicio = time.time()
        try:
            with urllib.request.urlopen(r, timeout=timeout) as resp:
                status, texto = resp.status, resp.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            status, texto = e.code, e.read().decode("utf-8", "replace")
        try:
            js = json.loads(texto)
        except ValueError:
            js = None
        return status, js, texto, time.time() - inicio

    def check(self, nome, cond, detalhe=""):
        if cond:
            self.ok += 1
            print(f"  OK    {nome}")
        else:
            self.falhas.append(nome)
            print(f"  FALHA {nome}  {detalhe}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="https://publicopiloto.web.app")
    ap.add_argument("--api", default="https://us-central1-publicopiloto.cloudfunctions.net/analisar_minuta")
    ap.add_argument("--sem-ia", action="store_true")
    args = ap.parse_args()

    codigo = os.environ.get("PUBLI_CODIGO_ACESSO", "")
    if not codigo:
        sys.exit("Defina PUBLI_CODIGO_ACESSO com o codigo de acesso.")
    t = Runner(args.url, args.api, codigo)

    print("Paginas")
    for p in ["/", "/modulo_avaliacao/", "/modulo_geracao/", "/css/modulos.css", "/js/acesso.js"]:
        s, _, _, _ = t.req(p, metodo="GET", codigo=False)
        t.check(f"GET {p} -> 200", s == 200, s)
    _, _, html, _ = t.req("/docs/jornada-diagrama.html", metodo="GET", codigo=False)
    t.check("jornada-diagrama sem coluna de senha", ">Senha<" not in html)

    print("Seguranca e validacao")
    s, _, _, _ = t.req("/api/analisar", metodo="OPTIONS", codigo=False,
                       headers={"Origin": "https://publicopiloto.web.app"})
    t.check("OPTIONS (CORS) -> 204", s == 204, s)
    s, _, _, _ = t.req("/api/analisar", corpo={"texto": EDITAL}, codigo=False)
    t.check("sem codigo -> 401", s == 401, s)
    s, _, _, _ = t.req("/api/analisar", corpo={"texto": EDITAL}, codigo=False, headers={"X-Codigo-Acesso": "000000"})
    t.check("codigo errado -> 401", s == 401, s)
    s, _, _, _ = t.req("/api/analisar", corpo={"texto": ""})
    t.check("texto vazio -> 400", s == 400, s)
    s, _, _, _ = t.req("/api/analisar", corpo={"texto": "a" * 300001})
    t.check("texto acima do limite -> 400", s == 400, s)
    s, _, _, _ = t.req("/api/analisar", bruto=b"{isto nao e json")
    t.check("JSON invalido -> 400", s == 400, s)
    s, _, _, _ = t.req("/api/analisar", corpo={"modo": "resumo"})
    t.check("resumo sem resultado -> 400", s == 400, s)

    print("Avaliacao + fase do ciclo")
    resultado_tr = None
    for nome, texto, fase, doc in [
        ("edital", EDITAL, "selecao", "edital"),
        ("TR inexigibilidade", TR, "planejamento", "tr"),
        ("contrato", CONTRATO, "contratacao", "contrato"),
        ("termo aditivo", ADITIVO, "execucao", "aditivo"),
    ]:
        s, js, _, dt = t.req("/api/analisar", corpo={"texto": texto, "valor": "239.000,00", "vigencia_dias": 180, "uf": "MT"})
        fc = (js or {}).get("fase_ciclo") or {}
        t.check(f"{nome}: 200 em {dt:.1f}s", s == 200, s)
        t.check(f"{nome}: fase={fase}, documento={doc}",
                fc.get("fase", {}).get("codigo") == fase and fc.get("documento", {}).get("codigo") == doc,
                json.dumps({k: fc.get(k) for k in ("fase", "documento")}, ensure_ascii=False))
        t.check(f"{nome}: modelo ML carregado", (js or {}).get("modelo_treinado") is True)
        if doc == "tr":
            resultado_tr = js
    s, js, _, _ = t.req("/api/analisar", corpo={"texto": EDITAL, "valor": 1500000.5})
    t.check("valor numerico aceito -> 200", s == 200, s)
    s, js, _, _ = t.req("/api/analisar", corpo={"texto": EDITAL, "valor": "abc", "vigencia_dias": "x"})
    t.check("metadados invalidos ignorados -> 200", s == 200, s)

    if not args.sem_ia:
        print("IA (DeepSeek)")
        s, js, _, dt = t.req("/api/analisar", corpo={"modo": "resumo", "resultado": resultado_tr or {}, "texto": TR})
        resumo = (js or {}).get("resumo") or ""
        t.check(f"resumo leigo: 200 em {dt:.1f}s", s == 200 and (js or {}).get("fonte") == "deepseek", s)
        t.check("resumo comeca pela fase do ciclo", resumo.lower().startswith("fase do ciclo"), resumo[:80])
        for escopo, minimo in [("clausulas", 6), ("completo", 8)]:
            s, js, _, dt = t.req("/api/analisar", corpo={
                "modo": "geracao", "escopo": escopo, "tipo_contrato": "tecnologia", "orgao": "SESP-MT",
                "descricao": "Software de gestao de ocorrencias policiais", "valor": "1.500.000,00",
                "modalidade": "pregao", "vigencia": "12 meses"})
            cl = (js or {}).get("clausulas") or []
            t.check(f"geracao {escopo}: 200 via deepseek em {dt:.1f}s", s == 200 and (js or {}).get("fonte") == "deepseek",
                    f"{s} fonte={(js or {}).get('fonte')}")
            t.check(f"geracao {escopo}: >= {minimo} clausulas com XAI e base legal",
                    len(cl) >= minimo and all(c.get("explicacao") and c.get("fundamento_legal") for c in cl), len(cl))
            t.check(f"geracao {escopo}: abaixo de 150s", dt < 150, f"{dt:.1f}s")

    print(f"\n{t.ok} OK, {len(t.falhas)} falha(s)")
    if t.falhas:
        print("Falhas:", *t.falhas, sep="\n  - ")
        sys.exit(1)


if __name__ == "__main__":
    main()
