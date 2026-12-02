"""Calcula a curva de capacidade de triagem para o Artigo 2.

Reutiliza o desenho da avaliação independente de `auditar_tese_pncp.py`
(separação por objeto, teste temporal 2024-2025) e mede o desempenho em
diferentes capacidades de revisão: 10, 25, 50, 100 e 200 alertas por mil.

Uso:
    python scripts/curva_capacidade_triagem.py --dados D:/Dev/PNCP/data/derivados/doutorado
"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
import auditar_tese_pncp as audit  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT_JSON = ROOT / "Tese" / "auditoria_capacidade.json"
OUT_FIG = (
    ROOT
    / "Tese"
    / "artigos_tese"
    / "02-Artigo-Tecnologico-Copiloto"
    / "figuras"
    / "fig17_capacidade_triagem.png"
)
CAPACITIES = [0.01, 0.025, 0.05, 0.10, 0.20]


def prepare(dados):
    sample = pd.read_csv(dados / "pncp_target_real.csv")
    bounded = sample.loc[sample["ano"].between(2021, 2025)].copy()
    bounded["aditivo"] = (
        bounded["aditivo_valor"].eq(1) & bounded["valor_global"].gt(0)
    ).astype(int)
    bounded["retificacoes"] = bounded["multiplas_retificacoes"].eq(1).astype(int)
    bounded["alvo"] = bounded[["aditivo", "retificacoes"]].max(axis=1)
    bounded["texto"] = (
        bounded["objeto"]
        .fillna("")
        .str.normalize("NFKC")
        .str.casefold()
        .str.replace(r"[\W_]+", " ", regex=True)
        .str.strip()
    )
    bounded["orgao"] = bounded["orgao"].fillna("Ausente")
    bounded["vigencia_log"] = np.log1p(bounded["vigencia_dias"].fillna(0).clip(lower=1))
    bounded["valor_log"] = np.log1p(bounded["valor_global"].fillna(0).clip(lower=0))
    analysis = bounded.loc[bounded["vigencia_dias"].ge(30)]
    train = bounded.loc[bounded["ano"].le(2023)]
    post = bounded.loc[bounded["ano"].ge(2024)]
    novel = post.loc[~post["texto"].isin(train["texto"])]
    return bounded, analysis, train, novel


def measure_capacities(y, models, capacities, raw_models=None):
    rng = np.random.default_rng(audit.SEED)
    raw_models = raw_models or {}
    out = {}
    for name, score in models.items():
        raw = raw_models.get(name, score)
        out[name] = {}
        for cap in capacities:
            quota = int(np.ceil(len(y) * cap))
            order = np.lexsort((rng.random(len(y)), -raw, -score))
            alerts = np.zeros(len(y), dtype=bool)
            alerts[order[:quota]] = True
            out[name][f"{int(round(cap * 1000))}"] = audit.measure(y, score, alerts)
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dados", type=Path, required=True)
    args = parser.parse_args()

    bounded, analysis, train, novel = prepare(args.dados)
    result = {"capacidades_per_mil": [int(c * 1000) for c in CAPACITIES]}

    # Teste aleatório agrupado por objeto
    splitter = audit.GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=audit.SEED)
    tr_idx, te_idx = next(splitter.split(bounded, groups=bounded["texto"]))
    tr_rand = bounded.iloc[tr_idx]
    te_rand = bounded.iloc[te_idx]
    text_model = audit.text_pipeline().fit(tr_rand["texto"], tr_rand["alvo"])
    rand_models = {
        "dicionario": te_rand["is_complexa"].to_numpy(),
        "logistica_textual": text_model.predict_proba(te_rand["texto"])[:, 1],
    }
    forests, config = audit.forest_scores(tr_rand, te_rand)
    rand_models["rf_sem_historico"] = forests["rf_sem_historico"][0]
    rand_raw = {"rf_sem_historico": forests["rf_sem_historico"][1]}
    result["aleatorio_por_objeto"] = {
        "n_teste": len(te_rand),
        "positivos": int(te_rand["alvo"].sum()),
        "configuracao_rf": config,
        "metricas": measure_capacities(
            te_rand["alvo"].to_numpy(), rand_models, CAPACITIES, rand_raw
        ),
    }

    # Teste temporal: treino até 2023; teste 2024-2025 sem textos repetidos
    text_model = audit.text_pipeline().fit(train["texto"], train["alvo"])
    temp_models = {
        "dicionario": novel["is_complexa"].to_numpy(),
        "logistica_textual": text_model.predict_proba(novel["texto"])[:, 1],
    }
    forests, config = audit.forest_scores(train, novel)
    temp_models["rf_sem_historico"] = forests["rf_sem_historico"][0]
    temp_raw = {"rf_sem_historico": forests["rf_sem_historico"][1]}
    result["temporal_objetos_ineditos"] = {
        "n_teste": len(novel),
        "positivos": int(novel["alvo"].sum()),
        "configuracao_rf": config,
        "metricas": measure_capacities(
            novel["alvo"].to_numpy(), temp_models, CAPACITIES, temp_raw
        ),
    }

    OUT_JSON.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    print("JSON:", OUT_JSON)

    # Figura: eventos identificados por mil no teste temporal
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({"font.family": "Arial", "font.size": 10})
    temporal = result["temporal_objetos_ineditos"]["metricas"]
    caps = result["capacidades_per_mil"]
    labels = {
        "dicionario": "Dicionário",
        "logistica_textual": "Regressão textual",
        "rf_sem_historico": "Random Forest sem histórico",
    }
    colors = {
        "dicionario": "#648294",
        "logistica_textual": "#b7791f",
        "rf_sem_historico": "#174b67",
    }
    fig, ax = plt.subplots(figsize=(7.0, 4.0))
    for name, label in labels.items():
        values = [temporal[name][str(c)]["acertos_por_mil"] for c in caps]
        ax.plot(caps, values, marker="o", linewidth=1.8, color=colors[name], label=label)
    prevalence = result["temporal_objetos_ineditos"]["positivos"] / result["temporal_objetos_ineditos"]["n_teste"] * 1000
    ax.axhline(prevalence, color="#999999", linestyle="--", linewidth=1,
               label=f"Prevalência ({prevalence:.1f} por mil)")
    ax.set_xlabel("Capacidade de revisão (alertas por mil registros)")
    ax.set_ylabel("Eventos identificados por mil registros")
    ax.set_title("Curva de capacidade de triagem no teste temporal", fontweight="bold", color="#174b67")
    ax.set_xticks(caps)
    ax.set_xlim(0, max(caps) + 10)
    ax.set_ylim(0, prevalence * 1.12)
    ax.legend(frameon=False, fontsize=8, loc="lower right")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    OUT_FIG.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT_FIG, dpi=220, bbox_inches="tight")
    plt.close(fig)
    print("Figura:", OUT_FIG)
    print(json.dumps(result["temporal_objetos_ineditos"]["metricas"], ensure_ascii=False, indent=2)[:2000])


if __name__ == "__main__":
    main()
