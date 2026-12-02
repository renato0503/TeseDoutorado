"""Diagnósticos complementares para as amostras dos Artigos 1 e 2."""

import argparse
from collections import defaultdict
from difflib import SequenceMatcher
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from sklearn.metrics import average_precision_score, roc_auc_score

from auditar_tese_pncp import estimate, text_pipeline


def balance(frame):
    names = ["vigencia_log", "valor_log"]
    x = frame[names]
    exposed = frame["is_complexa"].eq(1).to_numpy()
    design = sm.add_constant(x)
    score = sm.Logit(exposed.astype(int), design).fit(disp=False).predict(design).to_numpy()
    weights = score[~exposed] / (1 - score[~exposed])
    result = {}
    for name in names:
        a, b = x.loc[exposed, name], x.loc[~exposed, name]
        scale = np.sqrt((a.var(ddof=0) + b.var(ddof=0)) / 2)
        result[name] = {
            "antes": (a.mean() - b.mean()) / scale,
            "depois": (a.mean() - np.average(b, weights=weights)) / scale,
        }
    lo, hi = np.quantile(score[~exposed], [0.01, 0.99])
    return {
        "n": len(frame),
        "marcados": int(exposed.sum()),
        "diferencas_padronizadas": result,
        "marcados_fora_p01_p99_comparacao": int(((score[exposed] < lo) | (score[exposed] > hi)).sum()),
        "n_efetivo_comparacao": float(weights.sum() ** 2 / (weights @ weights)),
    }


def possible_duplicates(train, test):
    def key(text):
        words = text.split()
        return tuple(words[:3] + words[-3:])

    candidates = defaultdict(list)
    for text in train["texto"].unique():
        if len(text) >= 60:
            candidates[key(text)].append(text)
    matches = set()
    for text in test["texto"].unique():
        if len(text) < 60:
            continue
        for candidate in candidates.get(key(text), ()):
            if 2 * min(len(text), len(candidate)) / (len(text) + len(candidate)) < 0.95:
                continue
            matcher = SequenceMatcher(None, text, candidate)
            if matcher.quick_ratio() >= 0.95 and matcher.ratio() >= 0.95:
                matches.add(text)
                break
    return test["texto"].isin(matches)


def measures(frame, score):
    y = frame["alvo"]
    result = {"n": len(y), "eventos": int(y.sum())}
    if y.nunique() == 2:
        result.update(auc=roc_auc_score(y, score), ap=average_precision_score(y, score))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dados", type=Path, required=True)
    parser.add_argument("--saida", type=Path, required=True)
    args = parser.parse_args()
    source = args.dados / "pncp_target_real.csv"
    frame = pd.read_csv(source)
    frame["alvo"] = (
        (frame["aditivo_valor"].eq(1) & frame["valor_global"].gt(0))
        | frame["multiplas_retificacoes"].eq(1)
    ).astype(int)
    frame["valor_log"] = np.log1p(frame["valor_global"].fillna(0).clip(lower=0))
    frame["vigencia_log"] = np.log1p(frame["vigencia_dias"].fillna(0).clip(lower=1))
    frame["orgao"] = frame["orgao"].fillna("Ausente")
    # A auditoria de ponderação usa a amostra e as duas covariáveis da Tabela 6.
    original = frame.loc[frame["vigencia_dias"].ge(30)]
    bounded = frame.loc[frame["ano"].between(2021, 2025)].copy()
    analysis = bounded.loc[bounded["vigencia_dias"].ge(30)]
    limit = analysis["valor_global"].quantile(0.99)
    bounded["texto"] = (
        bounded["objeto"].fillna("").str.normalize("NFKC").str.casefold()
        .str.replace(r"[\W_]+", " ", regex=True).str.strip()
    )
    bounded["unidade"] = bounded["uf"].fillna("").str.strip() + "|" + bounded["orgao"].str.strip()
    train = bounded.loc[bounded["ano"].le(2023)]
    test = bounded.loc[bounded["ano"].ge(2024) & ~bounded["texto"].isin(train["texto"])]
    model = text_pipeline().fit(train["texto"], train["alvo"])
    score = model.predict_proba(test["texto"])[:, 1]
    repeated = possible_duplicates(train, test)
    known = test["unidade"].isin(train["unidade"])
    report = {
        "sha256_amostra": hashlib.sha256(source.read_bytes()).hexdigest(),
        "sem_topo_valor": {"p99_valor": float(limit), **estimate(
            analysis.loc[analysis["valor_global"].le(limit)], "alvo"
        )},
        "ponderacao": balance(original),
        "regressao_textual_teste_temporal": {
            "textos_com_semelhanca": int(repeated.sum()),
            "sem_textos_semelhantes": measures(test.loc[~repeated], score[~repeated]),
            "unidades_presentes_no_treino": measures(test.loc[known], score[known]),
            "unidades_ausentes_do_treino": measures(test.loc[~known], score[~known]),
        },
    }
    args.saida.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
