"""
Script oficial de treinamento completo dos modelos do Copiloto Algorítmico.

Realiza o retreinamento sob o novo target ex-post (sem vigência curta)
e treina dois modelos finais de forma comparativa:
- Modelo A: Sem vigência (foco 100% ex-ante/estrutural)
- Modelo B: Com vigência (com vigência + termo de interação)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(next(p for p in Path(__file__).resolve().parents if (p / "repo_paths.py").is_file())))
from repo_paths import DATA_DIR

PRODUTO_DIR = Path(__file__).resolve().parent.parent / "Tese" / "artigos_tese" / "03-Produto-Copiloto"
sys.path.insert(0, str(PRODUTO_DIR))

import pandas as pd
import numpy as np
import pickle
import json
import warnings
from datetime import datetime
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.dummy import DummyClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, average_precision_score,
)
from sklearn.preprocessing import OrdinalEncoder, StandardScaler
import shap

warnings.filterwarnings("ignore")

RANDOM_SEED = 42
SAVED_DIR = PRODUTO_DIR / "models" / "saved"
SAVED_DIR.mkdir(exist_ok=True)

DADOS_DIR = DATA_DIR
TARGET_CSV = DADOS_DIR / "pncp_target_real.csv"

print("=" * 60)
print("RETREINAMENTO FINAL — MODELOS COMPATIVEL COM DSR")
print("=" * 60)

# 1. Carregar dados
print("\n[1/9] Carregando dados do PNCP...")
if TARGET_CSV.exists():
    df = pd.read_csv(TARGET_CSV)
    print(f"  Fonte: {TARGET_CSV.name}")
else:
    print("  ERRO: pncp_target_real.csv nao encontrado.")
    sys.exit(1)

df["objeto"] = df["objeto"].fillna("").astype(str)
df["valor_global"] = pd.to_numeric(df["valor_global"], errors="coerce").fillna(0)
df["uf"] = df["uf"].fillna("ND")

# Novo target ex-post sem a vigência curta (tautologia)
df["target_real"] = ((df["aditivo_valor"] == 1) | (df["multiplas_retificacoes"] == 1)).astype(int)

print(f"  Registros carregados: {len(df):,}")
print(f"  Target ex-post positivo: {df['target_real'].sum():,} ({df['target_real'].mean()*100:.2f}%)")

# 2. Engenharia de features básicas
print("\n[2/9] Engenharia de features estruturais...")
df["objeto_palavras"] = df["objeto"].str.split().str.len()
df["objeto_palavras_unicas"] = df["objeto"].apply(lambda x: len(set(x.lower().split())))
df["complexidade_lexica"] = df["objeto_palavras_unicas"] / df["objeto_palavras"].clip(lower=1)

KW_TECNICAS = [
    "tecnologia", "software", "sistema", "inovacao", "inovação",
    "inteligencia artificial", "inteligência artificial",
    "startup", "sustentavel", "sustentável", "esg",
    "p&d", "pesquisa e desenvolvimento", "govtech",
]
df["score_tecnico"] = df["objeto"].str.lower().apply(lambda x: sum(1 for kw in KW_TECNICAS if kw in x))
df["valor_log"] = np.log1p(df["valor_global"])

# OrdinalEncoder com unknown_value=-1: mesmo encoder do modelo de producao
# (PubliCopilot/functions/models/train_models.py). O LabelEncoder anterior
# quebrava em valores desconhecidos e produzia um modelo diferente do
# implantado — as metricas divergiam entre tese e producao.
oe_uf = OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1, dtype=np.int32)
df["uf_encoded"] = oe_uf.fit_transform(df[["uf"]].fillna("ND").astype(str)).flatten()
oe_tipo = OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1, dtype=np.int32)
df["tipo_encoded"] = oe_tipo.fit_transform(df[["tipo_contrato"]].fillna("ND").astype(str)).flatten()

df["vigencia_dias"] = pd.to_numeric(df["vigencia_dias"], errors="coerce").fillna(365).clip(lower=1)
df["vigencia_log"] = np.log1p(df["vigencia_dias"])

# 3. TF-IDF + Isolation Forest (NLP)
# A camada semantica e treinada no CORPUS COMPLETO de contratos (nao apenas
# na amostra de treino), para que o vetorizador e o Isolation Forest
# generalizem para qualquer objeto de contrato. E o mesmo corpus usado pelo
# modelo de producao (PubliCopilot/functions/models/train_models.py), o que
# torna as duas versoes do modelo identicas.
print("\n[3/9] TF-IDF + Isolation Forest (Processamento Semântico)...")
CONTRATOS_FULL = DADOS_DIR / "pncp_contratos_full.csv"
if CONTRATOS_FULL.exists():
    df_corpus = pd.read_csv(CONTRATOS_FULL, nrows=100000)
else:
    df_corpus = df
df_corpus["objeto"] = df_corpus["objeto"].fillna("").astype(str)

vectorizer = TfidfVectorizer(max_features=500, stop_words=None, ngram_range=(1, 2), min_df=2)
df_sample_nlp = df_corpus.sample(min(15000, len(df_corpus)), random_state=RANDOM_SEED)
vectorizer.fit(df_sample_nlp["objeto"])

tfidf_full = vectorizer.transform(df["objeto"])
isolation = IsolationForest(n_estimators=100, contamination=0.1, random_state=RANDOM_SEED, n_jobs=-1)
isolation.fit(vectorizer.transform(df_sample_nlp["objeto"]).toarray())

# score BRUTO do Isolation Forest — identico ao usado em tempo de inferencia
# (models/anomaly_detector.py, campo "score_raw")
df["if_anomaly_score"] = isolation.score_samples(tfidf_full.toarray())
df["if_is_anomaly"] = (isolation.predict(tfidf_full.toarray()) == -1).astype(int)

# 4. Termos de interação NLP (Solução 3)
print("\n[4/9] Criando termos de interação NLP...")
df["interacao_if_valor"] = df["if_anomaly_score"] * df["valor_log"]
df["interacao_if_vigencia"] = df["if_anomaly_score"] * df["vigencia_log"]

# Definição das colunas de features para os dois modelos
FEATURE_COLS_A = [
    "objeto_palavras", "complexidade_lexica", "score_tecnico", "valor_log",
    "uf_encoded", "tipo_encoded", "if_anomaly_score", "if_is_anomaly", "interacao_if_valor"
]

FEATURE_COLS_B = [
    "objeto_palavras", "complexidade_lexica", "score_tecnico", "valor_log",
    "uf_encoded", "tipo_encoded", "vigencia_log", "if_anomaly_score", "if_is_anomaly",
    "interacao_if_valor", "interacao_if_vigencia"
]

# Split e scaling — UM MESMO split para todos os modelos, para que as
# metricas sejam diretamente comparaveis. (A versao anterior usava splits
# distintos para o Modelo A e o Modelo B, o que invalidava a comparacao.)
scaler_B = StandardScaler()
X_B = pd.DataFrame(scaler_B.fit_transform(df[FEATURE_COLS_B]), columns=FEATURE_COLS_B)
y = df["target_real"]
XB_train, XB_test, yB_train, yB_test = train_test_split(
    X_B, y, test_size=0.2, random_state=RANDOM_SEED, stratify=y
)

# O Modelo A e o subconjunto de 9 features do MESMO split
scaler_A = StandardScaler()
X_A = pd.DataFrame(scaler_A.fit_transform(df[FEATURE_COLS_A]), columns=FEATURE_COLS_A)
XA_train = pd.DataFrame(
    scaler_A.fit_transform(df.loc[XB_train.index, FEATURE_COLS_A]), columns=FEATURE_COLS_A
)
XA_test = pd.DataFrame(
    scaler_A.transform(df.loc[XB_test.index, FEATURE_COLS_A]), columns=FEATURE_COLS_A
)
yA_train, yA_test = yB_train, yB_test

# 5. Treinamento do Modelo A (Sem Vigência)
print("\n[5/9] Treinando Modelo A: Sem Vigência...")
rf_A = RandomForestClassifier(
    n_estimators=100, max_depth=20, min_samples_leaf=10,
    random_state=RANDOM_SEED, n_jobs=-1, class_weight="balanced"
)
rf_A.fit(XA_train, yA_train)
yA_pred = rf_A.predict(XA_test)
yA_proba = rf_A.predict_proba(XA_test)[:, 1]

metrics_A = {
    "acuracia": round(accuracy_score(yA_test, yA_pred), 4),
    "precisao": round(precision_score(yA_test, yA_pred, zero_division=0), 4),
    "recall": round(recall_score(yA_test, yA_pred, zero_division=0), 4),
    "f1_score": round(f1_score(yA_test, yA_pred, zero_division=0), 4),
    "auc_roc": round(roc_auc_score(yA_test, yA_proba), 4)
}
print(f"  Modelo A - Acc: {metrics_A['acuracia']*100:.2f}% | F1: {metrics_A['f1_score']*100:.2f}% | AUC: {metrics_A['auc_roc']*100:.2f}%")

# 6. Treinamento do Modelo B (Com Vigência)
print("\n[6/9] Treinando Modelo B: Com Vigência...")
rf_B = RandomForestClassifier(
    n_estimators=100, max_depth=20, min_samples_leaf=10,
    random_state=RANDOM_SEED, n_jobs=-1, class_weight="balanced"
)
rf_B.fit(XB_train, yB_train)
yB_pred = rf_B.predict(XB_test)
yB_proba = rf_B.predict_proba(XB_test)[:, 1]

metrics_B = {
    "acuracia": round(accuracy_score(yB_test, yB_pred), 4),
    "precisao": round(precision_score(yB_test, yB_pred, zero_division=0), 4),
    "recall": round(recall_score(yB_test, yB_pred, zero_division=0), 4),
    "f1_score": round(f1_score(yB_test, yB_pred, zero_division=0), 4),
    "auc_roc": round(roc_auc_score(yB_test, yB_proba), 4)
}
print(f"  Modelo B - Acc: {metrics_B['acuracia']*100:.2f}% | F1: {metrics_B['f1_score']*100:.2f}% | AUC: {metrics_B['auc_roc']*100:.2f}%")

# 7. Baselines comparativos — ROC real de todos os modelos no MESMO split
print("\n[7/9] Treinando baselines comparativos (mesmo split)...")
from sklearn.metrics import roc_curve

BASELINES = []


def _registrar(nome, proba, cor, descricao="", modelo=None):
    fpr, tpr, _ = roc_curve(yB_test, proba)
    auc = float(roc_auc_score(yB_test, proba))
    pred = (proba >= 0.5).astype(int)
    # Average Precision (area sob a curva Precision-Recall)
    ap = float(average_precision_score(yB_test, proba))
    # ponto de operacao otimo (maximo de Youden's J)
    j = tpr - fpr
    idx = int(np.argmax(j))
    # threshold correspondente
    thresholds = roc_curve(yB_test, proba)[2]
    thr = float(thresholds[idx]) if idx < len(thresholds) else 0.5
    BASELINES.append({
        "modelo": nome,
        "descricao": descricao,
        "auc": round(auc, 4),
        "acuracia": round(accuracy_score(yB_test, pred), 4),
        "precisao": round(precision_score(yB_test, pred, zero_division=0), 4),
        "recall": round(recall_score(yB_test, pred, zero_division=0), 4),
        "f1_score": round(f1_score(yB_test, pred, zero_division=0), 4),
        "average_precision": round(ap, 4),
        "ponto_operacao_otimo": {
            "fpr": round(float(fpr[idx]), 4),
            "tpr": round(float(tpr[idx]), 4),
            "threshold": round(thr, 4),
        },
        "fpr": [round(float(v), 6) for v in fpr],
        "tpr": [round(float(v), 6) for v in tpr],
        "cor": cor,
    })
    print(f"  {nome}: AUC = {auc*100:.2f}% | Acc = {accuracy_score(yB_test, pred)*100:.2f}%"
          f" | F1 = {f1_score(yB_test, pred, zero_division=0)*100:.2f}%")


_registrar("RF Integrado (11 vars)", yB_proba, "#1f3a5f",
           "Random Forest com vigencia e interacoes do Isolation Forest")
_registrar("RF sem IF (9 vars)", yA_proba, "#4a90d9",
           "Random Forest sem as features de anomalia textual")

dt = DecisionTreeClassifier(max_depth=20, min_samples_leaf=10,
                             random_state=RANDOM_SEED, class_weight="balanced")
dt.fit(XB_train, yB_train)
_registrar("Arvore Decisao", dt.predict_proba(XB_test)[:, 1], "#2d6a4f",
           "Arvore de decisao com profundidade maxima 20")

lr = LogisticRegression(max_iter=2000, class_weight="balanced")
lr.fit(XB_train, yB_train)
_registrar("Regressao Logistica", lr.predict_proba(XB_test)[:, 1], "#d97706",
           "Regressao logistica com pesos de classe balanceados")

dummy = DummyClassifier(strategy="most_frequent").fit(XB_train, yB_train)
_registrar("Dummy (majoritario)", dummy.predict_proba(XB_test)[:, 1], "#9ca3af",
           "Classificador que sempre prediz a classe majoritaria")

with open(SAVED_DIR / "roc_comparacao.json", "w", encoding="utf-8") as f:
    json.dump({
        "data": datetime.now().isoformat(),
        "n_test": int(len(yB_test)),
        "pct_positivos_test": round(float(yB_test.mean() * 100), 2),
        "modelos": BASELINES,
    }, f, indent=2, ensure_ascii=False)

# 8. Computar SHAP para o Modelo B (para visualização de referência)
print("\n[8/9] Computando SHAP para o Modelo B...")
X_background = XB_train.sample(min(500, len(XB_train)), random_state=RANDOM_SEED)
X_explain = XB_test.sample(min(300, len(XB_test)), random_state=RANDOM_SEED)
explainer = shap.TreeExplainer(rf_B, X_background)
shap_values_sample = explainer.shap_values(X_explain)

# shap >= 0.45 devolve (n, n_features, n_classes) para classificacao binaria.
if isinstance(shap_values_sample, list):
    shap_matrix = shap_values_sample[1]
else:
    shap_matrix = shap_values_sample
if shap_matrix.ndim == 3:
    shap_matrix = shap_matrix[:, :, 1]

shap_importance = {}
for i, col in enumerate(FEATURE_COLS_B):
    shap_importance[col] = round(float(np.abs(shap_matrix[:, i]).mean()), 6)
shap_total = sum(shap_importance.values())
shap_pct = {k: round(v / shap_total * 100, 2) if shap_total > 0 else 0 for k, v in shap_importance.items()}

# 8. Salvando os modelos oficiais
print("\n[9/9] Salvando modelos e pickles oficiais...")
with open(SAVED_DIR / "tfidf_vectorizer.pkl", "wb") as f:
    pickle.dump(vectorizer, f)

with open(SAVED_DIR / "isolation_forest.pkl", "wb") as f:
    pickle.dump(isolation, f)

with open(SAVED_DIR / "random_forest.pkl", "wb") as f:
    pickle.dump(rf_B, f)

with open(SAVED_DIR / "random_forest_sem_vigencia.pkl", "wb") as f:
    pickle.dump(rf_A, f)

with open(SAVED_DIR / "label_encoder_uf.pkl", "wb") as f:
    pickle.dump(oe_uf, f)

with open(SAVED_DIR / "label_encoder_tipo.pkl", "wb") as f:
    pickle.dump(oe_tipo, f)

# Aliases com o nome usado pelo modelo de producao
with open(SAVED_DIR / "encoder_uf.pkl", "wb") as f:
    pickle.dump(oe_uf, f)

with open(SAVED_DIR / "encoder_tipo.pkl", "wb") as f:
    pickle.dump(oe_tipo, f)

with open(SAVED_DIR / "scaler.pkl", "wb") as f:
    pickle.dump(scaler_B, f)

with open(SAVED_DIR / "scaler_sem_vigencia.pkl", "wb") as f:
    pickle.dump(scaler_A, f)

with open(SAVED_DIR / "feature_columns.pkl", "wb") as f:
    pickle.dump(FEATURE_COLS_B, f)

with open(SAVED_DIR / "feature_columns_sem_vigencia.pkl", "wb") as f:
    pickle.dump(FEATURE_COLS_A, f)

with open(SAVED_DIR / "shap_explainer.pkl", "wb") as f:
    pickle.dump(explainer, f)

with open(SAVED_DIR / "shap_background.pkl", "wb") as f:
    pickle.dump(X_background, f)

with open(SAVED_DIR / "shap_values_sample.pkl", "wb") as f:
    pickle.dump(shap_matrix, f)

# Metadados e métricas salvas em JSON
metricas = {
    "data_treinamento": datetime.now().isoformat(),
    "target_tipo": "observavel_ex_post",
    "registros_total": int(len(df)),
    "target_distribuicao": {
        "positivos": int(y.sum()),
        "negativos": int((~y.astype(bool)).sum()),
        "pct_positivos": round(y.mean() * 100, 2),
    },
    "modelo_A_sem_vigencia": {
        "features": FEATURE_COLS_A,
        "acuracia": metrics_A["acuracia"],
        "auc_roc": metrics_A["auc_roc"],
        "f1_score": metrics_A["f1_score"],
        "feature_importance_gini": {k: round(float(v), 4) for k, v in zip(FEATURE_COLS_A, rf_A.feature_importances_)}
    },
    "baselines_comparativos": {
        "nota": "Todos os modelos avaliados no MESMO split (20% de teste, seed 42).",
        "modelos": [
            {
                "modelo": b["modelo"],
                "descricao": b["descricao"],
                "auc_roc": b["auc"],
                "acuracia": b["acuracia"],
                "precisao": b["precisao"],
                "recall": b["recall"],
                "f1_score": b["f1_score"],
            }
            for b in BASELINES
        ],
    },
    "modelo_B_com_vigencia": {
        "features": FEATURE_COLS_B,
        "acuracia": metrics_B["acuracia"],
        "auc_roc": metrics_B["auc_roc"],
        "f1_score": metrics_B["f1_score"],
        "feature_importance_gini": {k: round(float(v), 4) for k, v in zip(FEATURE_COLS_B, rf_B.feature_importances_)},
        "feature_importance_shap": shap_pct
    }
}

with open(SAVED_DIR / "metricas.json", "w", encoding="utf-8") as f:
    json.dump(metricas, f, indent=2, ensure_ascii=False)

print("\nRetreinamento concluído e salvo com sucesso em:", SAVED_DIR)
