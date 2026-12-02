"""Gera a ficha cega de avaliação da classificação temática e da complexidade."""

import argparse
from pathlib import Path

import pandas as pd


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dados", type=Path, required=True)
    parser.add_argument("--saida", type=Path, required=True)
    args = parser.parse_args()
    frame = pd.read_csv(
        args.dados / "pncp_contratos_full.csv", usecols=["ano", "objeto", "is_complexa"]
    )
    eligible = frame.loc[frame["ano"].between(2021, 2025)]
    selected = eligible.groupby("is_complexa").sample(n=200, random_state=42)
    blinded = selected.sample(frac=1, random_state=43)[["objeto"]].reset_index(drop=True)
    blinded.insert(0, "caso", range(1, len(blinded) + 1))
    for field in ("tema", "complexidade", "justificativa"):
        blinded[field] = ""
    blinded.to_csv(args.saida, sep=";", index=False, encoding="utf-8-sig")
    print(eligible["is_complexa"].value_counts().to_dict())


if __name__ == "__main__":
    main()
