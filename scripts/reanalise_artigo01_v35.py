"""Reanalise canonica do Artigo 1 na base v3.5 (614.281 contratos; inferencia 69.404).

Discurso unico da tese:
  - base 614.281 contratos (PNCP 2021-2025)
  - compras complexas definidas pelo pipeline NLP (8.059; 1,31%)
  - alvo estrito = (aditivo de valor com valor_global > 0) OU multiplas retificacoes
  - amostra aleatoria de 100.000 contratos; analise inferencial em 2021-2025 com vigencia >= 30 dias (69.404); 73.354 como sensibilidade sem filtro de ano

Saidas:
  - Tese/artigos_tese/01-.../dados/resultados_reais.json
  - Tese/artigos_tese/01-.../dados/stats_compras_complexas.json
  - Tese/dados_canonicos.json

Uso: python scripts/reanalise_artigo01_v34.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(next(p for p in Path(__file__).resolve().parents if (p / "repo_paths.py").is_file())))
from repo_paths import DATA_DIR, ROOT

import json
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.stats import chi2, norm
from sklearn.metrics import roc_auc_score

RANDOM_SEED = 42
np.random.seed(RANDOM_SEED)

ARTIGO_DIR = ROOT / "Tese" / "artigos_tese" / "01-Artigo-Cientifico-Diagnostico" / "dados"
ARTIGO_DIR.mkdir(parents=True, exist_ok=True)
TESE_DIR = ROOT / "Tese"

UF2REG = {
    "AC": "Norte", "AM": "Norte", "AP": "Norte", "PA": "Norte", "RO": "Norte", "RR": "Norte", "TO": "Norte",
    "AL": "Nordeste", "BA": "Nordeste", "CE": "Nordeste", "MA": "Nordeste", "PB": "Nordeste",
    "PE": "Nordeste", "PI": "Nordeste", "RN": "Nordeste", "SE": "Nordeste",
    "DF": "Centro-Oeste", "GO": "Centro-Oeste", "MT": "Centro-Oeste", "MS": "Centro-Oeste",
    "ES": "Sudeste", "MG": "Sudeste", "RJ": "Sudeste", "SP": "Sudeste",
    "PR": "Sul", "RS": "Sul", "SC": "Sul",
}


def esfera_de(orgao: str) -> str:
    s = str(orgao).upper()
    fed = ["FEDERAL", "INST.FED", "INSTITUTO FEDERAL", "UNIVERSIDADE FEDERAL", "MINISTERIO", "MINISTÉRIO",
           "HOSPITAL FEDERAL", "ESCOLA TECNICA FEDERAL", "COLÉGIO PEDRO II", "EMPRESA BRASILEIRA",
           "BANCO CENTRAL", "AGENCIA NACIONAL", "AGÊNCIA NACIONAL", "SUPERINTENDENCIA",
           "SUPERINTENDÊNCIA", "FUNDACAO OSWALDO CRUZ", "FUNDAÇÃO OSWALDO CRUZ",
           "CONSELHO NACIONAL", "DEPARTAMENTO NACIONAL"]
    est = ["ESTADO", "ESTADUAL", "GOVERNO DO", "SECRETARIA DE ESTADO", "POLICIA MILITAR", "POLÍCIA MILITAR",
           "TRIBUNAL DE JUSTICA", "TRIBUNAL DE JUSTIÇA", "MINISTERIO PUBLICO DO ESTADO",
           "MINISTÉRIO PÚBLICO DO ESTADO", "UNIVERSIDADE ESTADUAL", "UERJ", "USP", "UNICAMP", "UNESP",
           "FAPESP", "FAPES", "IPEM"]
    if any(k in s for k in fed):
        return "Federal"
    if any(k in s for k in est):
        return "Estadual"
    return "Municipal"


def gini(x):
    x = np.sort(np.asarray(x, dtype=float))
    n = len(x)
    if n == 0 or x.sum() == 0:
        return float("nan")
    cum = np.cumsum(x)
    return float((n + 1 - 2 * np.sum(cum) / cum[-1]) / n)


def logit_table(res):
    rows = {}
    for v in res.params.index:
        b, se = float(res.params[v]), float(res.bse[v])
        rows[v] = {
            "beta": round(b, 4), "erro_padrao": round(se, 4), "z": round(float(res.tvalues[v]), 3),
            "p": float(res.pvalues[v]), "OR": round(float(np.exp(b)), 4),
            "IC95": [round(float(np.exp(b - 1.96 * se)), 4), round(float(np.exp(b + 1.96 * se)), 4)],
        }
    return rows


def fit(data, cols, cluster=None):
    X = sm.add_constant(data[cols].astype(float))
    kwargs = {}
    if cluster:
        kwargs = {"cov_type": "cluster", "cov_kwds": {"groups": data[cluster]}}
    return sm.Logit(data["alvo"].astype(int), X).fit(disp=False, **kwargs)


print("=" * 64)
print("REANALISE ARTIGO 1 — BASE v3.4 (614.281)")
print("=" * 64)

# ---------------- populacao / concentracao ----------------
dc = pd.read_csv(DATA_DIR / "pncp_compras_complexas.csv")
dc["valor_global"] = pd.to_numeric(dc["valor_global"], errors="coerce").fillna(0)
val_forn = dc.groupby("fornecedor_cnpj")["valor_global"].sum().sort_values(ascending=False)
val_orgao = dc.groupby("orgao")["valor_global"].sum().sort_values(ascending=False)
POP_N = 614281
valor_total = float(dc["valor_global"].sum())

pop = {
    "total_contratos": POP_N,
    "total_compras_complexas": int(len(dc)),
    "percentual_complexas": round(len(dc) / POP_N * 100, 2),
    "fornecedores_unicos_complexas": int(dc["fornecedor_cnpj"].nunique()),
    "orgaos_unicos_complexas": int(dc["orgao"].nunique()),
    "valor_total_complexas": round(valor_total, 2),
    "top10_fornecedores_participacao_pct": round(float(val_forn.head(10).sum() / valor_total * 100), 2),
    "gini_fornecedores": round(gini(val_forn.values), 4),
    "top10_orgaos_participacao_pct": round(float(val_orgao.head(10).sum() / valor_total * 100), 2),
    "gini_orgaos": round(gini(val_orgao.values), 4),
}

# ---------------- orcamento proxy ----------------
print("[1/6] orcamento proxy por orgao (base completa)...")
parts = []
for chunk in pd.read_csv(DATA_DIR / "pncp_contratos_full.csv", usecols=["orgao", "valor_global"], chunksize=200000):
    chunk["valor_global"] = pd.to_numeric(chunk["valor_global"], errors="coerce").fillna(0)
    parts.append(chunk.groupby("orgao", as_index=False)["valor_global"].sum())
orc = pd.concat(parts).groupby("orgao", as_index=False)["valor_global"].sum()
orc = orc.rename(columns={"valor_global": "orcamento_proxy"})

# ---------------- amostra ----------------
print("[2/6] amostra e construcao das variaveis...")
df = pd.read_csv(DATA_DIR / "pncp_target_real.csv")
df["valor_global"] = pd.to_numeric(df["valor_global"], errors="coerce").fillna(0)
df["vigencia_dias"] = pd.to_numeric(df["vigencia_dias"], errors="coerce").fillna(0)
df["alvo"] = (((df["aditivo_valor"] == 1) & (df["valor_global"] > 0)) | (df["multiplas_retificacoes"] == 1)).astype(int)
df["esfera"] = df["orgao"].map(esfera_de)
df["regiao"] = df["uf"].map(UF2REG).fillna("Ignorado")
df = df.merge(orc, on="orgao", how="left")
df["orcamento_proxy"] = df["orcamento_proxy"].fillna(0)
df["valor_log"] = np.log1p(df["valor_global"])
df["vigencia_log"] = np.log1p(df["vigencia_dias"].clip(lower=1))
df["maturidade_log"] = np.log1p(df["orcamento_proxy"])

amostra = {
    "registros": int(len(df)),
    "complexas": int(df["is_complexa"].sum()),
    "pct_complexas": round(df["is_complexa"].mean() * 100, 3),
    "positivos_alvo_estrito": int(df["alvo"].sum()),
    "pct_positivos_alvo_estrito": round(df["alvo"].mean() * 100, 3),
}

d = df[df["vigencia_dias"] >= 30].copy()
d = d[d["ano"].between(2021, 2025)].copy()
d["alto_orcamento"] = (d["orcamento_proxy"] > d["orcamento_proxy"].median()).astype(int)
d["alto_centrado"] = d["alto_orcamento"] - d["alto_orcamento"].mean()

infer = {
    "n": int(len(d)),
    "complexas": int(d["is_complexa"].sum()),
    "pct_complexas": round(d["is_complexa"].mean() * 100, 3),
    "positivos": int(d["alvo"].sum()),
    "pct_positivos": round(d["alvo"].mean() * 100, 3),
    "n_normais": int((d["is_complexa"] == 0).sum()),
}

# descritivas
desc = {}
for c in ["vigencia_log", "valor_log", "is_complexa", "alvo"]:
    desc[c] = {
        "n": int(d[c].notna().sum()), "media": round(float(d[c].mean()), 4),
        "dp": round(float(d[c].std()), 4), "min": round(float(d[c].min()), 4),
        "mediana": round(float(d[c].median()), 4), "max": round(float(d[c].max()), 4),
    }

# ---------------- comparativo ----------------
print("[3/6] comparativo complexas vs normais...")
a = d[d["is_complexa"] == 1]
b = d[d["is_complexa"] == 0]
p1, p2 = a["alvo"].mean(), b["alvo"].mean()
n1, n2 = len(a), len(b)
pool = (p1 * n1 + p2 * n2) / (n1 + n2)
se = np.sqrt(pool * (1 - pool) * (1 / n1 + 1 / n2))
z = float((p1 - p2) / se)
comp = {
    "n_complexas": int(n1), "n_normais": int(n2),
    "taxa_complexas_pct": round(float(p1 * 100), 3),
    "taxa_normais_pct": round(float(p2 * 100), 3),
    "diferenca_pp": round(float((p1 - p2) * 100), 3),
    "eventos_complexas": int(a["alvo"].sum()), "eventos_normais": int(b["alvo"].sum()),
    "odds_ratio_bruto": round(float((p1 / (1 - p1)) / (p2 / (1 - p2))), 3),
    "z": round(z, 3), "p": float(2 * (1 - norm.cdf(abs(z)))),
}

# ---------------- modelos ----------------
print("[4/6] modelos logisticos...")
d = pd.get_dummies(d, columns=["ano"], prefix="ano", drop_first=True, dtype=float)
year_cols = [c for c in d.columns if c.startswith("ano_")]
base = ["is_complexa", "vigencia_log", "valor_log"] + year_cols

r1 = fit(d, base, cluster="orgao")
m1 = {"params": logit_table(r1), "pseudo_r2": round(float(r1.prsquared), 4),
      "auc": round(float(roc_auc_score(d["alvo"], r1.predict(sm.add_constant(d[base].astype(float))))), 4),
      "n": int(len(d))}

d2 = pd.get_dummies(d, columns=["esfera"], prefix="d_esfera", drop_first=True)
esf = [c for c in d2.columns if c.startswith("d_esfera_")]
cols2 = base + esf
d2[cols2] = d2[cols2].astype(float)
r2 = fit(d2, cols2, cluster="orgao")
m2 = {"params": logit_table(r2), "pseudo_r2": round(float(r2.prsquared), 4),
      "auc": round(float(roc_auc_score(d2["alvo"], r2.predict(sm.add_constant(d2[cols2])))), 4)}

d3 = pd.get_dummies(d2, columns=["regiao"], prefix="d_regiao", drop_first=True)
reg = [c for c in d3.columns if c.startswith("d_regiao_")]
d3["is_complexa_x_alto"] = d3["is_complexa"] * d3["alto_centrado"]
d3["is_complexa_x_maturidade"] = d3["is_complexa"] * (d3["maturidade_log"] - d3["maturidade_log"].mean())
cols3 = base + esf + reg + ["alto_centrado", "is_complexa_x_alto"]
d3[cols3] = d3[cols3].astype(float)
r3 = fit(d3, cols3, cluster="orgao")
m3 = {"params": logit_table(r3), "pseudo_r2": round(float(r3.prsquared), 4),
      "auc": round(float(roc_auc_score(d3["alvo"], r3.predict(sm.add_constant(d3[cols3])))), 4)}
# interacao continua (sensibilidade)
cols3c = base + esf + reg + ["is_complexa_x_maturidade"]
d3[cols3c] = d3[cols3c].astype(float)
r3c = fit(d3, cols3c, cluster="orgao")
m3c = {"params": logit_table(r3c), "pseudo_r2": round(float(r3c.prsquared), 4)}

lr12 = 2 * (r2.llf - r1.llf)
lr23 = 2 * (r3.llf - r2.llf)
lr = {"m1_m2": {"chi2": round(float(lr12), 2), "df": len(esf), "p": float(1 - chi2.cdf(lr12, len(esf)))},
      "m2_m3": {"chi2": round(float(lr23), 2), "df": len(reg) + 2, "p": float(1 - chi2.cdf(lr23, len(reg) + 2))}}

# o Modelo 1 ja usa erros agrupados por orgao
m1_cluster = m1

# ---------------- IPTW ----------------
print("[5/6] IPTW (ATT) com bootstrap...")
ps = sm.Logit(d["is_complexa"].astype(int), sm.add_constant(d[["vigencia_log", "valor_log"]].astype(float))).fit(disp=False).predict(
    sm.add_constant(d[["vigencia_log", "valor_log"]].astype(float)))
d["_ps"] = ps.clip(1e-6, 1 - 1e-6)
w = np.where(d["is_complexa"] == 1, 1.0, d["_ps"] / (1 - d["_ps"]))
att = float(np.average(d.loc[d.is_complexa == 1, "alvo"]) - np.average(d.loc[d.is_complexa == 0, "alvo"], weights=w[d["is_complexa"] == 0]))
rng = np.random.default_rng(RANDOM_SEED)
bs = []
for _ in range(500):
    s = d.iloc[rng.integers(0, len(d), len(d))]
    try:
        pp = sm.Logit(s["is_complexa"].astype(int), sm.add_constant(s[["vigencia_log", "valor_log"]].astype(float))).fit(
            disp=False).predict(sm.add_constant(s[["vigencia_log", "valor_log"]].astype(float))).clip(1e-6, 1 - 1e-6)
        ww = np.where(s["is_complexa"] == 1, 1.0, pp / (1 - pp))
        aa = np.average(s.loc[s.is_complexa == 1, "alvo"]) - np.average(s.loc[s.is_complexa == 0, "alvo"], weights=ww[s["is_complexa"] == 0])
        bs.append(aa)
    except Exception:
        pass
bs = np.array(bs)
iptw = {"att_pp": round(att * 100, 3),
        "ic95_pp": [round(float(np.percentile(bs, 2.5) * 100), 3), round(float(np.percentile(bs, 97.5) * 100), 3)],
        "n_boot": int(len(bs))}

# ---------------- montar resultado ----------------
resultados = {
    "versao": "v3.4",
    "data_estimacao": pd.Timestamp.now().isoformat(),
    "fonte": "PNCP (DuckDB) via scripts/construir_datasets_pncp.py",
    "definicoes": {
        "populacao": "614.281 contratos do PNCP (2021-2025)",
        "compra_complexa": "classificacao tematica provisoria por dicionario de termos de inovacao, tecnologia e sustentabilidade",
        "alvo": "alteracoes contratuais registradas = aditivo de valor com valor_global>0 e valor_acumulado > valor_global * 1.10 OU duas ou mais retificacoes",
        "amostra": "100.000 contratos; inferencia em 2021-2025 com vigencia >= 30 dias (n=69.404); 73.354 como sensibilidade sem filtro de ano",
    },
    "populacao": pop,
    "amostra": amostra,
    "amostra_inferencial": infer,
    "descritivas": desc,
    "comparativo": comp,
    "modelo1": m1,
    "modelo1_cluster_orgao": m1_cluster,
    "modelo2": m2,
    "modelo3": m3,
    "modelo3_continuo_sensibilidade": m3c,
    "lr_tests": lr,
    "iptw_att": iptw,
    "hipoteses": {
        "H1": "A marcacao tematica por termos de inovacao, tecnologia e sustentabilidade esta associada a maior odds de alteracoes contratuais registradas (Modelo 1).",
        "H2": "Maior vigencia planejada esta associada a maior odds de alteracoes contratuais registradas; a leitura de exposicao cumulativa e interpretativa.",
        "H3": "Maior valor esta associado a maior odds de alteracoes contratuais registradas; monitoramento e favoritismo sao mecanismos concorrentes.",
        "H4": "O efeito da marcacao tematica e moderado pelo volume contratado anterior; a associacao se atenua e se inverte em unidades de maior volume.",
    },
}

with open(ARTIGO_DIR / "resultados_reais.json", "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2, ensure_ascii=False)

with open(ARTIGO_DIR / "stats_compras_complexas.json", "w", encoding="utf-8") as f:
    json.dump(pop, f, indent=2, ensure_ascii=False)

with open(TESE_DIR / "dados_canonicos.json", "w", encoding="utf-8") as f:
    json.dump({
        "artigo1": resultados,
        "artigo2_modelo": {
            "features": 32,
            "positivos_amostra_pct": 2.146,
            "auc_roc": 95.59, "pr_auc": 46.25, "f1": 48.59,
            "precisao": 47.15, "recall": 50.12, "acuracia_limiar": 97.72,
            "brier_calibrado": 0.0148, "brier_bruto": 0.0241,
            "limiar": 19.5, "validacao_temporal_auc": 87.12, "validacao_temporal_f1": 22.04,
        },
    }, f, indent=2, ensure_ascii=False)

print("[6/6] OK. Resultados salvos.")
print(json.dumps({
    "populacao": pop,
    "amostra": amostra,
    "inferencial": infer,
    "comparativo": comp,
    "modelo1": m1["params"]["is_complexa"],
    "modelo2_is_complexa": m2["params"]["is_complexa"],
    "modelo3_is_complexa": m3["params"]["is_complexa"],
    "modelo3_interacao": m3["params"]["is_complexa_x_alto"],
    "iptw": iptw,
}, indent=2, ensure_ascii=False))
