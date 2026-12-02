"""Reestima o diagnóstico e testa triagem retrospectiva com recorte explícito."""

import argparse
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import sklearn
import statsmodels.api as sm
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
from sklearn.model_selection import GroupShuffleSplit, StratifiedGroupKFold
from sklearn.pipeline import make_pipeline

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "PubliCopilot" / "functions"))
from models import train_models as production

SEED = 42


def measure(y, score, alert):
    positives = int(y.sum())
    hits = int(y[alert].sum())
    alerts = int(alert.sum())
    return {
        "n": len(y), "positivos": positives, "alertas": alerts, "acertos": hits,
        "perdidos": positives - hits,
        "precisao": hits / alerts, "revocacao": hits / positives,
        "f1": 2 * hits / (alerts + positives),
        "alertas_por_mil": 1000 * alerts / len(y),
        "acertos_por_mil": 1000 * hits / len(y),
        "perdidos_por_mil": 1000 * (positives - hits) / len(y),
        "roc_auc": roc_auc_score(y, score),
        "pr_auc_ap": average_precision_score(y, score),
        "brier": brier_score_loss(y, score),
    }


def text_pipeline():
    return make_pipeline(
        TfidfVectorizer(ngram_range=(1, 2), min_df=3, max_features=4000),
        LogisticRegression(max_iter=500, random_state=SEED),
    )


def forest_scores(train, test):
    # O conjunto de calibração é separado por objeto do ajuste de todos os componentes.
    splitter = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=SEED)
    fit_idx, cal_idx = next(splitter.split(train, groups=train["texto"]))
    fit = train.iloc[fit_idx].copy()
    cal = train.iloc[cal_idx]
    frames = pd.concat([fit, cal, test], ignore_index=True)
    groups = fit["texto"]
    y = fit["alvo"].to_numpy()
    n_fit = len(fit)
    n_cal = len(cal)
    matrix = production._features_objeto(production._preparar(frames))
    enc_uf, enc_tipo = production._encoders(matrix.iloc[:n_fit].copy())
    matrix["uf_encoded"] = enc_uf.transform(matrix[["uf"]]).ravel()
    matrix["tipo_encoded"] = enc_tipo.transform(matrix[["tipo_contrato"]]).ravel()
    mask = np.arange(len(matrix)) < n_fit
    scores, flags, _, _ = production._isolation_forest(matrix, treino_mask=mask)
    matrix["if_anomaly_score"] = scores
    matrix["if_is_anomaly"] = flags
    matrix["interacao_if_valor"] = scores * matrix["valor_log"]
    matrix["interacao_if_vigencia"] = scores * matrix["vigencia_log"]
    risk = np.empty(len(matrix))
    folds = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=SEED)
    for inner_fit, inner_eval in folds.split(fit, y, groups):
        model = text_pipeline().fit(groups.iloc[inner_fit], y[inner_fit])
        risk[inner_eval] = model.predict_proba(groups.iloc[inner_eval])[:, 1]
    model = text_pipeline().fit(groups, y)
    risk[n_fit:] = model.predict_proba(frames["texto"].iloc[n_fit:])[:, 1]
    matrix["risco_textual"] = risk
    # O extrato não informa quando os eventos contratuais se tornaram conhecidos.
    # A versão auditada exclui o bloco de histórico e não depende de seus desfechos.
    columns = production.FEATURE_COLS[:28]
    variants = {
        "rf_sem_historico": columns,
        "rf_sem_historico_e_risco_textual": [c for c in columns if c != "risco_textual"],
        "rf_sem_historico_e_anomalia": [
            c for c in columns if not c.startswith(("if_", "interacao_if_"))
        ],
    }
    results = {}
    for name, features in variants.items():
        X = production._matriz(matrix, features)
        forest = RandomForestClassifier(**production.MODELO_RF).fit(X[:n_fit], y)
        raw = forest.predict_proba(X[n_fit:])[:, 1]
        calibrator = IsotonicRegression(out_of_bounds="clip").fit(raw[:n_cal], cal["alvo"])
        results[name] = (calibrator.predict(raw[n_cal:]), raw[n_cal:])
    return results, {"ajuste": n_fit, "calibracao": n_cal, "variaveis": len(columns)}


def benchmark(train, test, with_forest=False):
    # A capacidade de revisão é fixada antes da avaliação, em 5% dos casos.
    quota = int(np.ceil(len(test) * 0.05))
    y = test["alvo"].to_numpy()
    text_model = text_pipeline()
    text_model.fit(train["texto"], train["alvo"])
    text_score = text_model.predict_proba(test["texto"])[:, 1]
    rule_score = test["is_complexa"].to_numpy()
    result = {"n_treino": len(train), "n_teste": len(test)}
    models = {"dicionario": (rule_score, rule_score), "logistica_textual": (text_score, text_score)}
    if with_forest:
        forests, result["configuracao_rf"] = forest_scores(train, test)
        models.update(forests)
    for name, (score, raw_score) in models.items():
        # Desempate da regra binária independente dos desfechos.
        order = np.lexsort((np.random.default_rng(SEED).random(len(test)), -raw_score, -score))
        alerts = np.zeros(len(test), dtype=bool)
        alerts[order[:quota]] = True
        result[name] = measure(y, score, alerts)
        if name.startswith("rf_"):
            result[name]["brier_bruto"] = brier_score_loss(y, raw_score)
    result["brier_prevalencia_treino"] = brier_score_loss(
        y, np.full(len(test), train["alvo"].mean())
    )
    return result


def estimate(frame, outcome, cohort_controls=True):
    columns = ["is_complexa", "vigencia_log", "valor_log"]
    design = frame[columns]
    if cohort_controls:
        years = pd.get_dummies(frame["ano"], drop_first=True, dtype=float, prefix="ano")
        design = pd.concat([design, years], axis=1)
    design = sm.add_constant(design)
    fit = sm.GLM(frame[outcome], design, family=sm.families.Binomial()).fit(
        cov_type="cluster", cov_kwds={"groups": frame["orgao"]}
    )
    lower, upper = np.exp(fit.conf_int().loc["is_complexa"])
    p0 = float(fit.predict(design.assign(is_complexa=0)).mean())
    p1 = float(fit.predict(design.assign(is_complexa=1)).mean())
    return {
        "n": len(frame), "eventos": int(frame[outcome].sum()),
        "or": float(np.exp(fit.params["is_complexa"])),
        "ic95_agrupado": [float(lower), float(upper)],
        "p": float(fit.pvalues["is_complexa"]),
        "probabilidades_padronizadas": [p0, p1],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dados", type=Path, required=True)
    parser.add_argument("--saida", type=Path, required=True)
    parser.add_argument("--random-forest", action="store_true")
    args = parser.parse_args()
    source = args.dados / "pncp_target_real.csv"
    sample = pd.read_csv(source)
    population = pd.read_csv(args.dados / "pncp_contratos_full.csv", usecols=["ano"])
    bounded = sample.loc[sample["ano"].between(2021, 2025)].copy()
    bounded["aditivo"] = (
        bounded["aditivo_valor"].eq(1) & bounded["valor_global"].gt(0)
    ).astype(int)
    bounded["retificacoes"] = bounded["multiplas_retificacoes"].eq(1).astype(int)
    bounded["alvo"] = bounded[["aditivo", "retificacoes"]].max(axis=1)
    bounded["texto"] = (
        bounded["objeto"].fillna("").str.normalize("NFKC").str.casefold()
        .str.replace(r"[\W_]+", " ", regex=True).str.strip()
    )
    bounded["orgao"] = bounded["orgao"].fillna("Ausente")
    bounded["vigencia_log"] = np.log1p(bounded["vigencia_dias"].fillna(0).clip(lower=1))
    bounded["valor_log"] = np.log1p(bounded["valor_global"].fillna(0).clip(lower=0))
    analysis = bounded.loc[bounded["vigencia_dias"].ge(30)]
    top_organs = analysis["orgao"].value_counts().head(5).index
    by_year = analysis.groupby("ano")["alvo"].agg(["size", "sum"])
    # Evita compartilhar objetos exatamente iguais entre treino e teste.
    splitter = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=SEED)
    train_idx, test_idx = next(splitter.split(bounded, groups=bounded["texto"]))
    train = bounded.loc[bounded["ano"].le(2023)]
    post = bounded.loc[bounded["ano"].ge(2024)]
    novel = post.loc[~post["texto"].isin(train["texto"])]
    report = {
        "semente": SEED, "sklearn": sklearn.__version__,
        "sha256_amostra": hashlib.sha256(source.read_bytes()).hexdigest(),
        "ano_populacao": population["ano"].value_counts().to_dict(),
        "ano_amostra": sample["ano"].value_counts().to_dict(),
        "n_recorte": len(bounded),
        "amostra_inferencial_por_ano": by_year.to_dict(orient="index"),
        "diagnostico": {
            "composto": estimate(analysis, "alvo"),
            "aditivo": estimate(analysis, "aditivo"),
            "retificacoes": estimate(analysis, "retificacoes"),
            "sem_filtro_vigencia": estimate(bounded, "alvo"),
            "sem_cinco_orgaos_mais_frequentes": estimate(
                analysis.loc[~analysis["orgao"].isin(top_organs)], "alvo"
            ),
        },
        "aleatorio_por_objeto": benchmark(
            bounded.iloc[train_idx], bounded.iloc[test_idx], args.random_forest
        ),
        "temporal_objetos_ineditos": benchmark(train, novel, args.random_forest),
        "objetos_repetidos_excluidos_teste_temporal": len(post) - len(novel),
    }
    args.saida.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
