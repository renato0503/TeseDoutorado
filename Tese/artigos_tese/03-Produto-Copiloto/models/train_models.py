"""
SCRIPT DE TREINAMENTO DO COPILOTO (Entregável 3) — delegação.

HISTÓRICO
---------
Este arquivo implementava uma versão **obsoleta** do treinamento: 7 features e
um alvo heurístico (`risk_score`, construído a partir de z-score do valor,
densidade técnica e complexidade lexical). Esse alvo era um proxy de risco
calculado a partir das próprias features preditoras — o que produz um
desempenho artificialmente elevado e não corresponde ao modelo efetivamente
implantado.

Desde a Sprint de remediação metodológica (18/07/2026), o treinamento oficial
é o de **target observável** (eventos contratuais reais: aditivo > 10% do
valor global ou ≥ 2 retificações), com 11 features e dois modelos
comparativos (Modelo A sem vigência / Modelo B com vigência).

TREINAMENTO OFICIAL
-------------------
    python scripts/train_all_models.py

que gera, em `models/saved/`:
    tfidf_vectorizer.pkl, isolation_forest.pkl, random_forest.pkl,
    random_forest_sem_vigencia.pkl, label_encoder_uf.pkl,
    label_encoder_tipo.pkl, scaler.pkl, scaler_sem_vigencia.pkl,
    feature_columns.pkl, feature_columns_sem_vigencia.pkl,
    shap_explainer.pkl, shap_background.pkl, shap_values_sample.pkl,
    metricas.json

Este wrapper existe apenas para que `python models/train_models.py` continue
funcionando e execute o treinamento correto.

Ambiente recomendado (igual ao runtime da Cloud Function):
    cd PubliCopilot/functions
    uv venv --python 3.11 train_venv
    uv pip install --python train_venv\\Scripts\\python.exe -r requirements.txt
    ..\\..\\PubliCopilot\\functions\\train_venv\\Scripts\\python.exe models\\train_models.py
"""

import runpy
import sys
from pathlib import Path

MODELO_DIR = Path(__file__).resolve().parent
REPO_ROOT = MODELO_DIR.parents[3]
OFICIAL = REPO_ROOT / "scripts" / "train_all_models.py"

if not OFICIAL.exists():
    raise SystemExit(
        f"Script oficial de treinamento não encontrado: {OFICIAL}\n"
        "Verifique a integridade do repositório."
    )

print("=" * 70)
print("DEPRECAÇÃO: models/train_models.py agora delega ao treinamento oficial.")
print(f"Executando: {OFICIAL}")
print("=" * 70)

sys.argv = [str(OFICIAL)] + sys.argv[1:]
runpy.run_path(str(OFICIAL), run_name="__main__")
