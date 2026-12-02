"""Pré-anotação assistida dos 400 objetos da ficha cega e métricas do dicionário.

A rotina reconstrói a amostra estratificada (200 marcados + 200 não marcados,
sementes 42/43), aplica uma rubrica temática e de complexidade e calcula a
matriz de confusão do dicionário contra a pré-anotação.

A pré-anotação é exploratória: não substitui a anotação humana independente.
"""

import argparse
import csv
import re
import unicodedata
from pathlib import Path

import pandas as pd


TEMA_TERMS = [
    "tecnolog", "software", "nuvem", "inteligencia artificial", "inovacao", "inovacao",
    "p&d", "pesquisa e desenvolvimento", "startup", "sustent", "energia limpa",
    "energia renovavel", "eficiencia energetica", "reciclagem", "logistica reversa",
    "esg", "blockchain", "machine learning", "aprendizado de maquina", "automacao",
    "digital", "sistema", "plataforma", "aplicativo", "app", "rede", "servidor",
    "datacenter", "firewall", "backup", "telecomunicac", "ti", "informatica",
    "dados", "sensoriamento", "drone", "robotica", "geoprocessamento", "biometria",
    "ciberseguranca", "seguranca da informacao", "computador", "notebook", "impressora",
    "equipamento de informatica", "telefonia", "internet", "link de dados",
    "cabeamento", "cftv", "monitoramento", "catraca", "controle de acesso",
    "site", "portal", "e-mail", "correio eletronico", "licenca de software",
    "manutencao de software", "suporte tecnico", "infraestrutura de ti",
]
STRONG_COMPLEX = [
    "sob medida", "personaliz", "customiz", "desenvolvimento", "integracao",
    "interoperabilidade", "multidisciplinar", "consultoria", "engenharia",
    "pesquisa", "inovacao", "inteligencia artificial", "machine learning",
    "algoritmo", "automacao", "arquitetura", "implantacao de sistema",
    "solucao integrada", "sistema integrado", "migracao de dados",
    "banco de dados", "inteligencia de dados", "analise de dados",
]
WEAK_COMPLEX = [
    "software", "sistema", "plataforma", "nuvem", "servidor", "rede", "seguranca",
    "suporte", "manutencao", "licenca", "equipamento", "computador", "notebook",
    "impressora", "telefonia", "internet", "backup", "firewall", "datacenter",
    "sla", "monitoramento", "treinamento", "operacao", "gestao",
]


def norm(text):
    text = unicodedata.normalize("NFKD", str(text).casefold())
    text = "".join(c for c in text if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9&]+", " ", text).strip()


def matches(text, terms):
    return sorted({t for t in terms if re.search(r"\b" + re.escape(norm(t)) + r"\b", text)})


def annotate(objeto):
    text = norm(objeto)
    tema_hits = matches(text, TEMA_TERMS)
    strong = matches(text, STRONG_COMPLEX)
    weak = matches(text, WEAK_COMPLEX)
    tema = "sim" if tema_hits else "não"
    if strong:
        complexidade = "sim"
    elif len(weak) >= 2:
        complexidade = "sim"
    else:
        complexidade = "não"
    if tema_hits:
        just_tema = "termos: " + ", ".join(tema_hits[:6])
    else:
        just_tema = "sem termos de inovação/tecnologia/sustentabilidade"
    if complexidade == "sim":
        just_comp = "indícios: " + ", ".join((strong + weak)[:6])
    else:
        just_comp = "sem indícios de solução sob medida, integração ou incerteza técnica"
    return tema, complexidade, f"Tema: {just_tema}. Complexidade: {just_comp}."


def weighted_metrics(df, pred_col, ref_col, n_pos, n_neg):
    d = df.copy()
    d["_pred"] = (
        d[pred_col].map({"sim": 1, "não": 0})
        if d[pred_col].dtype == object
        else d[pred_col]
    )
    d["_ref"] = (
        d[ref_col].map({"sim": 1, "não": 0})
        if d[ref_col].dtype == object
        else d[ref_col]
    )
    d = d.dropna(subset=["_pred", "_ref"])
    weights = d["is_complexa"].map({1: n_pos / max(1, (d["is_complexa"] == 1).sum()),
                                    0: n_neg / max(1, (d["is_complexa"] == 0).sum())})
    tp = float(((d["_pred"] == 1) & (d["_ref"] == 1)).mul(weights).sum())
    fp = float(((d["_pred"] == 1) & (d["_ref"] == 0)).mul(weights).sum())
    fn = float(((d["_pred"] == 0) & (d["_ref"] == 1)).mul(weights).sum())
    tn = float(((d["_pred"] == 0) & (d["_ref"] == 0)).mul(weights).sum())
    total = tp + fp + fn + tn
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {
        "n_excluindo_indeterminados": int(len(d)),
        "tp": round(tp, 2), "fp": round(fp, 2), "fn": round(fn, 2), "tn": round(tn, 2),
        "precisao": round(precision, 4), "revocacao": round(recall, 4),
        "f1": round(f1, 4), "acuracia": round((tp + tn) / total, 4) if total else 0.0,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dados", type=Path, required=True)
    parser.add_argument("--ficha", type=Path, required=True)
    parser.add_argument("--saida", type=Path, required=True)
    parser.add_argument("--relatorio", type=Path, required=True)
    args = parser.parse_args()

    full = pd.read_csv(
        args.dados / "pncp_contratos_full.csv", usecols=["ano", "objeto", "is_complexa"]
    )
    eligible = full.loc[full["ano"].between(2021, 2025)]
    selected = eligible.groupby("is_complexa").sample(n=200, random_state=42)
    blinded = selected.sample(frac=1, random_state=43).reset_index(drop=True)
    ficha = pd.read_csv(args.ficha, sep=";", encoding="utf-8-sig")

    if len(blinded) != len(ficha):
        raise SystemExit("Tamanho da ficha diferente da amostra reconstruída.")
    if not (blinded["objeto"].astype(str).str.strip().values == ficha["objeto"].astype(str).str.strip().values).all():
        # fallback por texto
        lookup = dict(zip(full["objeto"].astype(str).str.strip(), full["is_complexa"]))
        ficha["is_complexa"] = ficha["objeto"].astype(str).str.strip().map(lookup)
        if ficha["is_complexa"].isna().any():
            raise SystemExit("Não foi possível casar a ficha com a base.")
    else:
        ficha["is_complexa"] = blinded["is_complexa"].values

    labels = [annotate(obj) for obj in ficha["objeto"]]
    ficha["tema"] = [x[0] for x in labels]
    ficha["complexidade"] = [x[1] for x in labels]
    ficha["justificativa"] = [x[2] for x in labels]

    # Ficha de pré-anotação (sem a coluna de rótulo do dicionário)
    pre = ficha[["caso", "objeto", "tema", "complexidade", "justificativa"]]
    pre.to_csv(args.saida, sep=";", index=False, encoding="utf-8-sig", quoting=csv.QUOTE_MINIMAL)

    n_pos = int(eligible["is_complexa"].sum())
    n_neg = int(len(eligible) - n_pos)
    tema_metrics = weighted_metrics(ficha, "is_complexa", "tema", n_pos, n_neg)
    comp_metrics = weighted_metrics(ficha, "is_complexa", "complexidade", n_pos, n_neg)
    indeterminados = int(((ficha["tema"] == "indeterminado") | (ficha["complexidade"] == "indeterminado")).sum())

    # exemplos de discordância entre dicionário e tema
    disc = ficha[(ficha["is_complexa"] == 1) & (ficha["tema"] == "não")].head(5)
    disc2 = ficha[(ficha["is_complexa"] == 0) & (ficha["tema"] == "sim")].head(5)

    lines = [
        "# Validação da classificação temática — pré-anotação assistida",
        "",
        f"**Amostra:** 400 objetos ({int((ficha['is_complexa']==1).sum())} marcados e {int((ficha['is_complexa']==0).sum())} não marcados).",
        "**Anotação:** pré-anotação assistida por IA, com rubrica temática e de complexidade. Não substitui a anotação humana independente.",
        "",
        "## Métricas do dicionário contra a pré-anotação de tema (ponderadas pela população)",
        "",
        "O dicionário é o teste; a pré-anotação é a referência. A ponderação reconstrói a população estratificada (200 casos marcados e 200 não marcados).",
        "",
        f"- População: {n_pos:,} marcados e {n_neg:,} não marcados.",
        f"- Contagens amostrais: TP={int(((ficha['is_complexa'] == 1) & (ficha['tema'] == 'sim')).sum())}, FP={int(((ficha['is_complexa'] == 1) & (ficha['tema'] == 'não')).sum())}, FN={int(((ficha['is_complexa'] == 0) & (ficha['tema'] == 'sim')).sum())}, TN={int(((ficha['is_complexa'] == 0) & (ficha['tema'] == 'não')).sum())}.",
        f"- Matriz ponderada: TP={tema_metrics['tp']}, FP={tema_metrics['fp']}, FN={tema_metrics['fn']}, TN={tema_metrics['tn']}.",
        f"- Precisão: **{tema_metrics['precisao']:.2%}**; revocação: **{tema_metrics['revocacao']:.2%}**; F1: **{tema_metrics['f1']:.2%}**; acurácia: {tema_metrics['acuracia']:.2%}.",
        f"- Casos usados: {tema_metrics['n_excluindo_indeterminados']}; indeterminados: {indeterminados}.",
        "",
        "## Complexidade versus marcação temática (ponderada)",
        "",
        f"- Contagens amostrais: TP={int(((ficha['is_complexa'] == 1) & (ficha['complexidade'] == 'sim')).sum())}, FP={int(((ficha['is_complexa'] == 1) & (ficha['complexidade'] == 'não')).sum())}, FN={int(((ficha['is_complexa'] == 0) & (ficha['complexidade'] == 'sim')).sum())}, TN={int(((ficha['is_complexa'] == 0) & (ficha['complexidade'] == 'não')).sum())}.",
        f"- Precisão: {comp_metrics['precisao']:.2%}; revocação: {comp_metrics['revocacao']:.2%}; F1: {comp_metrics['f1']:.2%}.",
        "",
        "## Exemplos de discordância",
        "",
        "### Marcados pelo dicionário, sem tema na pré-anotação",
    ]
    for _, row in disc.iterrows():
        lines.append(f"- Caso {row['caso']}: {str(row['objeto'])[:180]} — {row['justificativa']}")
    lines += ["", "### Não marcados pelo dicionário, com tema na pré-anotação"]
    for _, row in disc2.iterrows():
        lines.append(f"- Caso {row['caso']}: {str(row['objeto'])[:180]} — {row['justificativa']}")
    lines += [
        "",
        "## Limitação",
        "",
        "A pré-anotação usa a mesma família de termos que orienta o dicionário e, por isso, tende a favorecer a concordância. Os números servem para triagem e revisão, não como validação humana definitiva. A ficha cega original permanece disponível para anotação independente.",
    ]
    args.relatorio.write_text("\n".join(lines), encoding="utf-8")
    print("Ficha pré-anotada:", args.saida)
    print("Relatório:", args.relatorio)
    print("Tema:", tema_metrics)
    print("Complexidade:", comp_metrics)
    print("Indeterminados:", indeterminados)
    print("Discordâncias: marcados sem tema", len(disc), "; não marcados com tema", len(disc2))


if __name__ == "__main__":
    main()
