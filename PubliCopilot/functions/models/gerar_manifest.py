"""Gera o manifesto dos artefatos de ML com checksum SHA-256.

Os .pkl sao grandes e ficam fora do git, mas a Cloud Function depende deles.
Este manifesto permite verificar, em qualquer ambiente, se os artefatos em
disco sao exatamente os que foram treinados.

Uso:
    python PubliCopilot/functions/models/gerar_manifest.py
"""

import hashlib
import json
from datetime import datetime
from pathlib import Path

SAVED_DIR = Path(__file__).resolve().parent / "saved"
MANIFEST = SAVED_DIR / "manifest.json"

ARQUIVOS = [
    "tfidf_vectorizer.pkl",
    "isolation_forest.pkl",
    "random_forest.pkl",
    "scaler.pkl",
    "encoder_uf.pkl",
    "encoder_tipo.pkl",
    "feature_columns.pkl",
    "feature_labels.json",
    "orgao_profile.json",
    "text_risk_model.pkl",
    "calibracao.pkl",
    "shap_background.pkl",
    "shap_values_sample.pkl",
    "shap_feature_values.pkl",
    "metricas.json",
    "counterfactual_templates.json",
]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for bloco in iter(lambda: f.read(1024 * 1024), b""):
            h.update(bloco)
    return h.hexdigest()


def main():
    artefatos = {}
    faltando = []
    for nome in ARQUIVOS:
        p = SAVED_DIR / nome
        if not p.exists():
            faltando.append(nome)
            continue
        artefatos[nome] = {
            "sha256": sha256(p),
            "bytes": p.stat().st_size,
        }

    manifest = {
        "gerado_em": datetime.now().isoformat(),
        "origem_datasets": "D:\\Dev\\PNCP\\data\\derivados\\doutorado",
        "pipeline_treino": "PubliCopilot/functions/models/train_models.py",
        "ambiente_treino": "Python 3.11.14 | numpy 2.4.6 | pandas 2.3.3 | scikit-learn 1.9.1 | shap 0.49.1",
        "artefatos": artefatos,
    }
    if faltando:
        manifest["faltando"] = faltando

    MANIFEST.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Manifesto gravado em {MANIFEST}")
    for nome, info in artefatos.items():
        print(f"  {nome:32s} {info['sha256'][:16]}...  {info['bytes'] / 1024 / 1024:.2f} MB")
    if faltando:
        print(f"\n⚠️  Ausentes: {', '.join(faltando)}")


if __name__ == "__main__":
    main()
