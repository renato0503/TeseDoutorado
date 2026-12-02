"""Testa a moderação por volume contratado em anos anteriores ao contrato."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm


def estimate(frame, modifier):
    frame = frame.copy()
    frame["interacao"] = frame["is_complexa"] * frame[modifier]
    predictors = frame[["is_complexa", "vigencia_log", "valor_log", modifier, "interacao"]]
    year = pd.get_dummies(frame["ano"], prefix="ano", drop_first=True, dtype=float)
    design = sm.add_constant(pd.concat([predictors, year], axis=1))
    model = sm.GLM(frame["alvo"], design, family=sm.families.Binomial()).fit(
        cov_type="cluster", cov_kwds={"groups": frame["unidade"]}
    )
    return {
        "or_interacao": np.exp(model.params["interacao"]),
        "ic95": np.exp(model.conf_int().loc["interacao"]).tolist(),
        "p": model.pvalues["interacao"],
        "probabilidades_padronizadas": {
            str(v): [
                model.predict(design.assign(is_complexa=c, **{modifier: v}, interacao=c * v)).mean()
                for c in (0, 1)
            ]
            for v in ((0, 1) if modifier == "porte_alto" else (-1, 0, 1))
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dados", type=Path, required=True)
    parser.add_argument("--saida", type=Path, required=True)
    args = parser.parse_args()
    cohort_fields = ["uf", "orgao", "ano", "valor_global"]
    full = pd.read_csv(args.dados / "pncp_contratos_full.csv", usecols=cohort_fields)
    sample = pd.read_csv(args.dados / "pncp_target_real.csv")
    for frame in (full, sample):
        frame["unidade"] = frame["uf"].fillna("").str.strip() + "|" + frame["orgao"].fillna("").str.strip()
        frame["valor_global"] = frame["valor_global"].fillna(0).clip(lower=0)
    full = full.loc[full["ano"].between(2021, 2024) & full["orgao"].fillna("").str.strip().ne("")]
    annual = full.groupby(["unidade", "ano"])["valor_global"].sum().unstack(fill_value=0.0)
    cumulative = annual.reindex(columns=range(2021, 2025), fill_value=0).cumsum(axis=1)
    cumulative.columns = pd.Index(range(2022, 2026), name="ano")
    history = cumulative.stack().rename("volume_previo").reset_index()
    cohort = sample.loc[sample["ano"].between(2022, 2025) & sample["vigencia_dias"].ge(30)]
    cohort = cohort.merge(history, on=["unidade", "ano"], how="left", validate="many_to_one")
    usable = cohort.loc[cohort["volume_previo"].gt(0)].copy()
    usable["alvo"] = (
        (usable["aditivo_valor"].eq(1) & usable["valor_global"].gt(0))
        | usable["multiplas_retificacoes"].eq(1)
    ).astype(int)
    usable["valor_log"] = np.log1p(usable["valor_global"])
    usable["vigencia_log"] = np.log1p(usable["vigencia_dias"])
    medians = usable.groupby("ano")["volume_previo"].transform("median")
    usable["porte_alto"] = usable["volume_previo"].gt(medians).astype(int)
    log_volume = np.log1p(usable["volume_previo"])
    usable["porte_continuo"] = (log_volume - log_volume.mean()) / log_volume.std()
    result = {
        "coorte": "2022–2025, vigência ≥ 30 dias, volume positivo em anos anteriores",
        "n_elegiveis_antes_do_historico": len(cohort),
        "n_com_historico_positivo": len(usable),
        "vinculo": "UF e nome da unidade, conforme os campos disponíveis",
        "eventos": int(usable["alvo"].sum()),
        "binario": estimate(usable, "porte_alto"),
        "continuo": estimate(usable, "porte_continuo"),
    }
    args.saida.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
