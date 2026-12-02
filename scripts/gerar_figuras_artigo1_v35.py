"""Gera as figuras do Artigo 1 a partir dos dados reais (base v3.4).

Saida: Tese/artigos_tese/01-Artigo-Cientifico-Diagnostico/dados/figuras/*.svg
Uso: python scripts/gerar_figuras_artigo1.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(next(p for p in Path(__file__).resolve().parents if (p / "repo_paths.py").is_file())))
from repo_paths import DATA_DIR, ROOT

import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib.text import Text

plt.rcParams.update({
    "font.family": "Arial",
    "font.size": 10,
    "axes.edgecolor": "#333333",
    "axes.linewidth": 0.8,
    "figure.dpi": 150,
    "savefig.bbox": "tight",
})

FIG = ROOT / "Tese" / "artigos_tese" / "01-Artigo-Cientifico-Diagnostico" / "dados" / "figuras"
FIG.mkdir(parents=True, exist_ok=True)

NAVY, TEAL, RED, ORANGE, GREY = "#174b67", "#0f5f58", "#b23a48", "#b7791f", "#648294"

dc = pd.read_csv(DATA_DIR / "pncp_compras_complexas.csv")
dc["valor_global"] = pd.to_numeric(dc["valor_global"], errors="coerce").fillna(0)
df = pd.read_csv(DATA_DIR / "pncp_target_real.csv")
df["valor_global"] = pd.to_numeric(df["valor_global"], errors="coerce").fillna(0)
df["vigencia_dias"] = pd.to_numeric(df["vigencia_dias"], errors="coerce").fillna(0)
df["alvo"] = (((df["aditivo_valor"] == 1) & (df["valor_global"] > 0)) | (df["multiplas_retificacoes"] == 1)).astype(int)
df = df[df["vigencia_dias"] >= 30].copy()
df = df[df["ano"].between(2021, 2025)].copy()
df["valor_log"] = np.log1p(df["valor_global"])
df["vigencia_log"] = np.log1p(df["vigencia_dias"].clip(lower=1))

resultados = json.load(open(ROOT / "Tese" / "artigos_tese" / "01-Artigo-Cientifico-Diagnostico" / "dados" / "resultados_reais.json", encoding="utf-8"))


def salvar(fig, nome):
    for label in fig.findobj(Text):
        label.set_fontfamily("Arial")
        label.set_fontsize(10)
    fig.savefig(FIG / nome, format="svg", transparent=False)
    plt.close(fig)
    print("ok:", nome)


# ---------------------------------------------------------------- fig1
def fig1_diagrama():
    fig, ax = plt.subplots(figsize=(8.2, 5.0))
    ax.set_xlim(0, 10); ax.set_ylim(0, 6.2); ax.axis("off")

    def box(x, y, w, h, txt, fc="#ffffff", ec=NAVY, fs=8.5):
        p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.06,rounding_size=0.12",
                           linewidth=1.0, edgecolor=ec, facecolor=fc)
        ax.add_patch(p)
        ax.text(x + w / 2, y + h / 2, txt, ha="center", va="center", fontsize=fs, color="#111111")

    box(0.3, 4.2, 2.7, 1.0, "Assimetria\ninformacional", fc="#eef4f3", ec=TEAL)
    box(0.3, 2.9, 2.7, 1.0, "Concentração de\nmercado (Gini 0,98)", fc="#eef4f3", ec=TEAL)
    box(0.3, 1.6, 2.7, 1.0, "Baixa capacidade\ninstitucional", fc="#eef4f3", ec=TEAL)
    box(3.9, 2.9, 2.5, 1.4, "Weak buyer\nproblem", fc="#fff7ed", ec=ORANGE, fs=9.5)
    box(7.1, 2.9, 2.5, 1.4, "Alterações contratuais\nregistradas", fc="#fdf2f4", ec=RED, fs=9.5)
    box(3.9, 0.6, 2.5, 0.9, "Racionalidade limitada\n(mediador)", fc="#f3f4f6", ec=GREY, fs=8)

    for y in (4.7, 3.4, 2.1):
        ax.add_patch(FancyArrowPatch((3.05, y), (3.85, 3.6), arrowstyle="-|>", mutation_scale=13,
                                     linewidth=1.0, color="#555555", connectionstyle="arc3,rad=-0.08"))
    ax.add_patch(FancyArrowPatch((6.45, 3.6), (7.05, 3.6), arrowstyle="-|>", mutation_scale=14, linewidth=1.2, color=NAVY))
    ax.add_patch(FancyArrowPatch((5.15, 1.55), (5.15, 2.85), arrowstyle="-|>", mutation_scale=12, linewidth=1.0, color=GREY, linestyle="--"))

    ax.text(5.0, 5.55, "Framework conceitual: determinantes estruturais dos eventos adversos",
            ha="center", fontsize=10.5, fontweight="bold", color=NAVY)
    ax.text(5.0, 0.15, "Fonte: elaboração própria (Williamson, 1985; Akerlof, 1970; Caldwell et al., 2021; Simon, 1947).",
            ha="center", fontsize=7.5, color="#555555")
    salvar(fig, "fig1_diagrama_teorico.svg")


# ---------------------------------------------------------------- fig2
def fig2_mapa():
    uf = dc.groupby("uf").size().sort_values()
    cores = plt.cm.YlGnBu(np.linspace(0.25, 0.9, len(uf)))
    fig, ax = plt.subplots(figsize=(7.6, 6.0))
    ax.barh(uf.index, uf.values, color=cores, edgecolor="#333333", linewidth=0.4)
    for y, v in enumerate(uf.values):
        ax.text(v + max(uf.values) * 0.01, y, f"{v:,}", va="center", fontsize=7, color="#222222")
    ax.set_xlabel("Contratos complexos")
    ax.set_title("Distribuição das compras complexas por UF", fontweight="bold", color=NAVY)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="x", alpha=0.25, linestyle=":")
    salvar(fig, "fig2_mapa_geografico.svg")


# ---------------------------------------------------------------- fig3
def fig3_densidade():
    orc = dc.groupby("orgao")["valor_global"].sum()
    vals = np.log10(orc[orc > 0].values)
    fig, ax = plt.subplots(figsize=(7.4, 4.3))
    ax.hist(vals, bins=35, color=TEAL, alpha=0.75, edgecolor="#ffffff", linewidth=0.4)
    med = np.median(vals)
    ax.axvline(med, color=RED, linestyle="--", linewidth=1.2, label=f"Mediana = 10^{med:.1f} (R$ {10**med/1e6:.1f} mi)")
    ax.set_xlabel("Orçamento proxy do órgão (log10 de R$)")
    ax.set_ylabel("Número de órgãos")
    ax.set_title("Distribuição do orçamento proxy dos órgãos compradores", fontweight="bold", color=NAVY)
    ax.legend(frameon=False, fontsize=8)
    ax.spines[["top", "right"]].set_visible(False)
    salvar(fig, "fig3_densidade_orcamento.svg")


# ---------------------------------------------------------------- fig4
def fig4_lorenz():
    val = dc.groupby("fornecedor_cnpj")["valor_global"].sum().sort_values().values
    cum = np.cumsum(val) / val.sum()
    x = np.arange(1, len(val) + 1) / len(val)
    fig, ax = plt.subplots(figsize=(5.8, 5.0))
    ax.plot([0, 1], [0, 1], "--", color=GREY, linewidth=1, label="Igualdade perfeita")
    ax.plot(np.r_[0, x], np.r_[0, cum], color=TEAL, linewidth=2, label="Curva de Lorenz (real)")
    ax.fill_between(np.r_[0, x], np.r_[0, cum], np.r_[0, x], color=TEAL, alpha=0.10)
    g = resultados["populacao"]["gini_fornecedores"]
    ax.text(0.05, 0.85, f"Gini = {g:.3f}", fontsize=10, color=NAVY, fontweight="bold")
    ax.set_xlabel("Fornecedores acumulados (proporção)")
    ax.set_ylabel("Valor acumulado (proporção)")
    ax.set_title("Concentração de fornecedores de compras complexas", fontweight="bold", color=NAVY)
    ax.legend(frameon=False, loc="upper left", fontsize=8)
    ax.spines[["top", "right"]].set_visible(False)
    salvar(fig, "fig4_curva_lorenz.svg")


# ---------------------------------------------------------------- fig5
def fig5_forest():
    m1 = resultados["modelo1"]["params"]["is_complexa"]
    m2 = resultados["modelo2"]["params"]["is_complexa"]
    m3 = resultados["modelo3"]["params"]["is_complexa"]
    labels = [
        "Modelo 1\n(base)",
        "Modelo 2\n(+ esfera)",
        "Modelo 3\n(+ região e interação)",
    ]
    est = [m1["OR"], m2["OR"], m3["OR"]]
    lo = [m1["IC95"][0], m2["IC95"][0], m3["IC95"][0]]
    hi = [m1["IC95"][1], m2["IC95"][1], m3["IC95"][1]]
    fig, ax = plt.subplots(figsize=(7.4, 4.0))
    fig.subplots_adjust(left=0.30, right=0.74, top=0.84, bottom=0.18)
    y = np.arange(len(est))
    ax.errorbar(est, y, xerr=[np.array(est) - np.array(lo), np.array(hi) - np.array(est)],
                fmt="o", color=RED, ecolor=RED, elinewidth=1.2, capsize=4, markersize=6)
    ax.axvline(1, color=GREY, linestyle="--", linewidth=1)
    ax.set_yticks(y)
    ax.set_yticklabels(labels)
    ax.tick_params(axis="y", pad=8)
    ax.set_xlabel("Razão de odds de is_complexa (IC 95%)")
    ax.set_title("Estabilidade do efeito da marcação temática", fontweight="bold", color=NAVY, pad=14)
    ax.set_xscale("log")
    ax.set_xlim(0.8, 2.35)
    ax.set_ylim(-0.7, 2.6)
    for yi, e, l, h in zip(y, est, lo, hi):
        ax.text(1.02, yi, f"{e:.2f} [{l:.2f}; {h:.2f}]",
                transform=ax.get_yaxis_transform(), ha="left", va="center",
                fontsize=8, color=NAVY)
    ax.text(1.02, 2.55, "OR [IC 95%]", transform=ax.get_yaxis_transform(),
            ha="left", va="center", fontsize=8, color=NAVY, fontweight="bold")
    ax.spines[["top", "right"]].set_visible(False)
    salvar(fig, "fig5_forest_plot.svg")


# ---------------------------------------------------------------- fig6 (efeito por porte)
def fig6_porte():
    d = df.copy()
    orc = dc.groupby("orgao")["valor_global"].sum()
    d["orcamento_proxy"] = d["orgao"].map(orc).fillna(0)
    d["porte"] = np.where(d["orcamento_proxy"] > d["orcamento_proxy"].median(), "Maior orçamento", "Menor orçamento")
    rows = []
    for p in ["Menor orçamento", "Maior orçamento"]:
        s = d[d.porte == p]
        for c, lab in [(1, "Com marcação"), (0, "Sem marcação")]:
            ss = s[s.is_complexa == c]
            n = len(ss); k = int(ss.alvo.sum()); rate = k / n if n else np.nan
            se = np.sqrt(rate * (1 - rate) / n) if n else np.nan
            rows.append((p, lab, rate, se, n))
    fig, ax = plt.subplots(figsize=(6.8, 3.8))
    pos = {("Menor orçamento", "Com marcação"): 0.0, ("Menor orçamento", "Sem marcação"): 0.35,
           ("Maior orçamento", "Com marcação"): 1.2, ("Maior orçamento", "Sem marcação"): 1.55}
    for p, lab, rate, se, n in rows:
        x = pos[(p, lab)]
        cor = RED if lab == "Com marcação" else GREY
        ax.errorbar(x, rate * 100, yerr=1.96 * se * 100, fmt="o", color=cor, capsize=4, markersize=6)
        ax.text(x, rate * 100 + 1.2, f"{rate*100:.1f}%", ha="center", fontsize=8, color=cor)
    ax.set_xticks([0.175, 1.375]); ax.set_xticklabels(["Menor orçamento", "Maior orçamento"])
    ax.set_ylabel("Taxa de alterações contratuais (%)")
    ax.set_title("Efeito da marcação temática por porte do órgão", fontweight="bold", color=NAVY)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_ylim(0, max(r[2] for r in rows) * 100 * 1.35)
    salvar(fig, "fig6_efeito_por_porte.svg")


# ---------------------------------------------------------------- fig7
def fig7_dispersao():
    s = df.sample(min(2000, len(df)), random_state=42)
    norm = s[s.is_complexa == 0]
    comp_sem = s[(s.is_complexa == 1) & (s.alvo == 0)]
    comp_com = s[(s.is_complexa == 1) & (s.alvo == 1)]
    fig, ax = plt.subplots(figsize=(6.8, 4.6))
    ax.scatter(norm.vigencia_log, norm.valor_log, s=10, color=GREY, alpha=0.35, label="Sem marcação")
    ax.scatter(comp_sem.vigencia_log, comp_sem.valor_log, s=18, color=ORANGE, alpha=0.65, marker="^", label="Com marcação, sem alteração")
    ax.scatter(comp_com.vigencia_log, comp_com.valor_log, s=26, color=RED, alpha=0.85, marker="x", label="Com marcação, com alteração")
    ax.set_xlabel("log(vigência em dias)")
    ax.set_ylabel("log(valor global em R$)")
    ax.set_title("Dispersão vigência × valor por marcação temática", fontweight="bold", color=NAVY)
    ax.legend(frameon=False, fontsize=8)
    ax.spines[["top", "right"]].set_visible(False)
    salvar(fig, "fig7_dispersao.svg")


for f in [fig1_diagrama, fig2_mapa, fig3_densidade, fig4_lorenz, fig5_forest, fig6_porte, fig7_dispersao]:
    f()
print("Figuras salvas em", FIG)
