"""
Treinamento dos modelos do PubliCopilot (v3.4).

O que mudou em relacao a versao anterior (v3.1):

1. Features novas e causais
   - perfil historico do orgao calculado somente com contratos anteriores
     (merge_asof por data de assinatura, sem usar o desfecho do proprio
     contrato nem contratos futuros);
   - risco textual do objeto (TF-IDF + regressao logistica, probabilidade
     out-of-fold no treino para nao vazar o alvo);
   - estatisticas do objeto (tamanho, frases, densidade de numeros),
     lexico juridico/tecnico/inovacao/sustentabilidade/urgencia/risco;
   - compra complexa, valor por dia, valor por palavra e valor frente a
     media do orgao.

2. Avaliacao honesta
   - holdout 80/20, validacao temporal (treina ate 2023, testa 2024) e
     probabilidades out-of-fold;
   - AUC-ROC, PR-AUC (average precision), Brier, F1/precisao/recall no
     limiar operacional escolhido por F1 out-of-fold;
   - calibracao isotonica das probabilidades (Brier menor e leitura
     direta do risco).

3. Artefatos para a interface
   - limiares operacionais em metricas.json;
   - calibracao.pkl;
   - orgao_profile.json (perfil historico por orgao + lista para autocomplete);
   - feature_labels.json (rotulos legiveis para o SHAP).

O alvo e o evento adverso observavel do PNCP:
    (aditivo_valor = 1 E valor_global > 0)  OU  multiplas_retificacoes = 1

A condicao `valor_global > 0` corrige um defeito do construtor do dataset:
2.129 contratos com valorGlobal = 0 e valorAcumulado > 0 eram marcados como
aditivo e representavam 93,9% de todos os aditivos. `vigencia_curta`,
`adesao_ata` e `remanejamento` entram no target amplo do dataset, mas nao
neste modelo: sao fenômenos diferentes e inflariam a classe positiva com
contratos de rotina.

Uso:
    cd PubliCopilot/functions
    .\\train_venv\\Scripts\\python.exe models\\train_models.py
"""

import io
import json
import os
import pickle
import sys
import time
import warnings
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

# Garante que `models` seja importavel quando o script roda diretamente.
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from models.feature_utils import (  # noqa: E402
    chave_orgao, features_texto, ROTULOS_FEATURES,
)

from sklearn.calibration import calibration_curve  # noqa: E402
from sklearn.dummy import DummyClassifier  # noqa: E402
from sklearn.ensemble import IsolationForest, RandomForestClassifier  # noqa: E402
from sklearn.feature_extraction.text import TfidfVectorizer  # noqa: E402
from sklearn.isotonic import IsotonicRegression  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
from sklearn.metrics import (  # noqa: E402
    average_precision_score, brier_score_loss, confusion_matrix, f1_score,
    precision_score, recall_score, roc_auc_score,
)
from sklearn.model_selection import StratifiedKFold, train_test_split  # noqa: E402
from sklearn.preprocessing import OrdinalEncoder, StandardScaler  # noqa: E402

warnings.filterwarnings("ignore")

SAVED_DIR = Path(__file__).resolve().parent / "saved"
SAVED_DIR.mkdir(exist_ok=True)

DADOS_DIR = Path(os.environ.get(
    "PNCP_DERIVADOS", r"D:\Dev\PNCP\data\derivados\doutorado"
))
TARGET_REAL = DADOS_DIR / "pncp_target_real.csv"
CONTRATOS_FULL = DADOS_DIR / "pncp_contratos_full.csv"

PUBLIC_DATA_DIR = Path(__file__).resolve().parents[2] / "public" / "data"
PUBLIC_DATA_DIR.mkdir(parents=True, exist_ok=True)

RANDOM_SEED = 42
ALPHA_ORGAO = 0.0          # sem suavizacao: o histórico anterior fala por si
N_FOLDS = 5
TEST_SIZE = 0.20

FEATURE_COLS = [
    # bloco original (11)
    "objeto_palavras", "complexidade_lexica", "score_tecnico", "valor_log",
    "uf_encoded", "tipo_encoded", "vigencia_log", "if_anomaly_score",
    "if_is_anomaly", "interacao_if_valor", "interacao_if_vigencia",
    # texto e estrutura do objeto
    "objeto_palavras_unicas", "n_sentencas", "palavras_por_sentenca",
    "pct_palavras_longas", "pct_numeros", "valor_por_dia_log",
    "valor_por_palavra_log", "is_complexa", "ano",
    "kw_juridico", "kw_tecnico", "kw_inovacao", "kw_sustentavel",
    "kw_urgencia", "kw_dispensa", "kw_risco",
    # risco textual e perfil do orgao
    "risco_textual", "orgao_n_log", "orgao_eventos_prior",
    "orgao_valor_medio_prior", "valor_vs_orgao_log",
]

FEATURE_COLS_BASELINE = FEATURE_COLS[:11]

MODELO_RF = dict(
    n_estimators=120,
    max_depth=20,
    min_samples_leaf=10,
    max_features="sqrt",
    random_state=RANDOM_SEED,
    n_jobs=-1,
    class_weight="balanced_subsample",
)


# ---------------------------------------------------------------------------
# Dados
# ---------------------------------------------------------------------------

def _preparar(df):
    df = df.copy()
    df["objeto"] = df["objeto"].fillna("").astype(str)
    for col in [
        "valor_global", "vigencia_dias", "aditivo_valor",
        "multiplas_retificacoes", "is_complexa", "ano",
    ]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df["valor_global"] = df["valor_global"].fillna(0).clip(lower=0)
    df["vigencia_dias"] = df["vigencia_dias"].fillna(365).clip(lower=1)
    # Ha anos corrompidos na base bruta (20024, 20224). O PNCP cobre 2021-2026.
    df["ano"] = df["ano"].fillna(2024).clip(2021, 2026).astype(int)
    df["uf"] = df["uf"].fillna("ND").astype(str)
    df["tipo_contrato"] = df["tipo_contrato"].fillna("ND").astype(str)
    df["orgao"] = df["orgao"].fillna("").astype(str)
    df["data"] = pd.to_datetime(df.get("dataAssinatura"), errors="coerce")
    # Correcao de qualidade: o construtor do dataset marcava como "aditivo"
    # contratos com valorGlobal = 0 e valorAcumulado > 0. Esses 2.129 casos
    # eram 93,9% de todos os aditivos e contaminavam o alvo (e o perfil do
    # orgao, que chegava a 100% de eventos em alguns orgaos).
    df["aditivo_valor"] = (
        (df["aditivo_valor"] == 1) & (df["valor_global"] > 0)
    ).astype(int)
    df["target"] = (
        (df["aditivo_valor"] == 1) | (df["multiplas_retificacoes"] == 1)
    ).astype(int)
    return df


def _features_objeto(df):
    registros = [features_texto(obj) for obj in df["objeto"]]
    features = pd.DataFrame(registros, index=df.index)
    features["valor_log"] = np.log1p(df["valor_global"])
    features["vigencia_log"] = np.log1p(df["vigencia_dias"])
    features["valor_por_dia_log"] = np.log1p(
        df["valor_global"] / df["vigencia_dias"]
    )
    features["valor_por_palavra_log"] = np.log1p(
        df["valor_global"] / features["objeto_palavras"].clip(lower=1)
    )
    features["ano"] = df["ano"].astype(float)
    for col in features.columns:
        df[col] = features[col]
    return df


def _encoders(df):
    enc_uf = OrdinalEncoder(
        handle_unknown="use_encoded_value", unknown_value=-1, dtype=np.int32
    )
    df["uf_encoded"] = enc_uf.fit_transform(df[["uf"]]).flatten()
    enc_tipo = OrdinalEncoder(
        handle_unknown="use_encoded_value", unknown_value=-1, dtype=np.int32
    )
    df["tipo_encoded"] = enc_tipo.fit_transform(df[["tipo_contrato"]]).flatten()
    return enc_uf, enc_tipo


# ---------------------------------------------------------------------------
# Risco textual e Isolation Forest
# ---------------------------------------------------------------------------

def _texto_risco(df, treino_mask=None):
    """TF-IDF + regressao logistica; devolve OOF e o modelo final.

    Quando `treino_mask` e informado (avaliacao temporal), o modelo e o OOF
    sao calculados apenas com os contratos do periodo de treino.
    """
    textos = df["objeto"].values
    y = df["target"].values
    tf = TfidfVectorizer(
        max_features=4000, ngram_range=(1, 2), min_df=3, sublinear_tf=True
    )
    matriz = tf.fit_transform(textos)
    modelo = LogisticRegression(
        max_iter=2000, class_weight="balanced", C=1.0, solver="liblinear"
    )
    if treino_mask is None:
        treino_mask = np.ones(len(df), dtype=bool)
    treino_mask = np.asarray(treino_mask)
    oof = np.zeros(len(df))
    oof[:] = np.nan
    skf = StratifiedKFold(N_FOLDS, shuffle=True, random_state=RANDOM_SEED)
    for a, b in skf.split(matriz[treino_mask], y[treino_mask]):
        idx_a = np.where(treino_mask)[0][a]
        idx_b = np.where(treino_mask)[0][b]
        modelo.fit(matriz[idx_a], y[idx_a])
        oof[idx_b] = modelo.predict_proba(matriz[idx_b])[:, 1]
    modelo.fit(matriz[treino_mask], y[treino_mask])
    if treino_mask.all():
        oof_completo = oof
    else:
        # Para os demais periodos usamos o modelo treinado no periodo de treino.
        oof_completo = modelo.predict_proba(matriz)[:, 1]
        oof_completo[treino_mask] = oof[treino_mask]
    return oof_completo, {"vectorizer": tf, "model": modelo}


def _isolation_forest(df, treino_mask=None):
    if treino_mask is None:
        treino_mask = np.ones(len(df), dtype=bool)
    treino_mask = np.asarray(treino_mask)
    tf = TfidfVectorizer(max_features=500, ngram_range=(1, 2), min_df=2)
    textos_treino = df.loc[treino_mask, "objeto"]
    if len(textos_treino) > 15000:
        textos_treino = textos_treino.sample(15000, random_state=RANDOM_SEED)
    matriz_treino = tf.fit_transform(textos_treino)
    iso = IsolationForest(
        n_estimators=100, contamination=0.1,
        random_state=RANDOM_SEED, n_jobs=-1,
    )
    iso.fit(matriz_treino.toarray())
    matriz = tf.transform(df["objeto"]).toarray()
    scores = iso.score_samples(matriz)
    preds = iso.predict(matriz)
    return scores, (preds == -1).astype(int), tf, iso


# ---------------------------------------------------------------------------
# Perfil historico do orgao (somente contratos anteriores)
# ---------------------------------------------------------------------------

def _tabela_orgaos(full):
    base = full.dropna(subset=["data"]).copy()
    base["dia"] = base["data"].dt.normalize()
    diario = (
        base.groupby(["orgao", "dia"], as_index=False)
        .agg(n=("target", "size"), eventos=("target", "sum"),
             valor=("valor_global", "sum"))
        .sort_values(["orgao", "dia"])
    )
    diario["n_prev"] = diario.groupby("orgao")["n"].cumsum() - diario["n"]
    diario["eventos_prev"] = (
        diario.groupby("orgao")["eventos"].cumsum() - diario["eventos"]
    )
    diario["valor_prev"] = (
        diario.groupby("orgao")["valor"].cumsum() - diario["valor"]
    )
    return diario.sort_values("dia")


def _orgao_prior(df, diario, alpha=ALPHA_ORGAO, global_event=None,
                 global_valor=None):
    if global_event is None:
        global_event = float(df["target"].mean())
    if global_valor is None:
        global_valor = float(df["valor_global"].median())
    com_data = df["data"].notna()
    resultado = df.copy()
    resultado["orgao_n"] = 0.0
    resultado["orgao_eventos_prior"] = global_event
    resultado["orgao_valor_medio_prior"] = global_valor

    if com_data.any():
        d = df.loc[com_data, ["data", "orgao"]].copy()
        d["dia"] = d["data"].dt.normalize()
        d = d.sort_values("dia")
        m = pd.merge_asof(
            d[["dia", "orgao"]],
            diario[["dia", "orgao", "n_prev", "eventos_prev", "valor_prev"]],
            on="dia", by="orgao", direction="backward",
            allow_exact_matches=False,
        )
        m.index = d.index
        m = m.sort_index()
        n = m["n_prev"].fillna(0).values
        eventos = m["eventos_prev"].fillna(0).values
        valor = m["valor_prev"].fillna(0).values
        resultado.loc[com_data, "orgao_n"] = n
        resultado.loc[com_data, "orgao_eventos_prior"] = np.where(
            n > 0, (eventos + alpha * global_event) / (n + alpha), global_event
        )
        resultado.loc[com_data, "orgao_valor_medio_prior"] = np.where(
            n > 0, (valor + alpha * global_valor) / (n + alpha), global_valor
        )

    resultado["orgao_n_log"] = np.log1p(resultado["orgao_n"])
    resultado["valor_vs_orgao_log"] = np.log1p(
        resultado["valor_global"]
        / resultado["orgao_valor_medio_prior"].clip(lower=1)
    )
    return resultado


def _perfil_orgaos(full, df):
    global_event = float(full["target"].mean())
    global_valor = float(full["valor_global"].median())
    total = full.groupby("orgao").agg(
        n=("target", "size"), eventos=("target", "sum"),
        valor_total=("valor_global", "sum"),
        ultima_data=("data", "max"),
    )
    total["taxa_evento"] = total["eventos"] / total["n"].clip(lower=1)
    total["valor_medio"] = total["valor_total"] / total["n"].clip(lower=1)
    total = total.sort_values("n", ascending=False)

    orgaos = {}
    for nome, linha in total.iterrows():
        chave = chave_orgao(nome)
        if not chave:
            continue
        orgaos[chave] = {
            "nome": str(nome),
            "n": int(linha["n"]),
            "taxa_evento": round(float(linha["taxa_evento"]), 6),
            "valor_medio": round(float(linha["valor_medio"]), 2),
        }
    perfil = {
        "global": {
            "n": int(len(full)),
            "taxa_evento": round(global_event, 6),
            "valor_medio": round(global_valor, 2),
        },
        "orgaos": orgaos,
    }
    top = [
        {"nome": str(nome), "n": int(linha["n"])}
        for nome, linha in total.head(300).iterrows()
    ]
    return perfil, top


# ---------------------------------------------------------------------------
# Avaliacao
# ---------------------------------------------------------------------------

def _matriz(df, cols):
    return df[cols].fillna(0).astype(float).values


def _probabilidades(modelo, X):
    return modelo.predict_proba(X)[:, 1]


def _metricas_binarias(y, proba, limiar):
    pred = (proba >= limiar).astype(int)
    matriz = confusion_matrix(y, pred, labels=[0, 1])
    tn, fp, fn, tp = matriz.ravel()
    return {
        "limiar": round(float(limiar), 4),
        "acuracia": round(float((pred == y).mean()), 4),
        "f1": round(float(f1_score(y, pred)), 4),
        "precisao": round(float(precision_score(y, pred, zero_division=0)), 4),
        "recall": round(float(recall_score(y, pred, zero_division=0)), 4),
        "vn": int(tn), "fp": int(fp), "fn": int(fn), "vp": int(tp),
    }


def _melhor_limiar(y, proba):
    limiares = np.linspace(0.02, 0.95, 187)
    f1s = [f1_score(y, (proba >= t).astype(int)) for t in limiares]
    indice = int(np.argmax(f1s))
    return float(limiares[indice]), float(f1s[indice])


def _limiar_alta_precisao(y, proba, meta=0.60):
    limiares = np.linspace(0.05, 0.95, 181)
    candidatos = []
    for t in limiares:
        pred = (proba >= t).astype(int)
        if pred.sum() == 0:
            continue
        precisao = precision_score(y, pred, zero_division=0)
        if precisao >= meta:
            candidatos.append((t, precisao))
    if not candidatos:
        return 0.75
    return float(min(t for t, _ in candidatos))


def _oof(modelo, X, y):
    oof = np.zeros(len(y))
    skf = StratifiedKFold(N_FOLDS, shuffle=True, random_state=RANDOM_SEED)
    for a, b in skf.split(X, y):
        clone = modelo.__class__(**modelo.get_params())
        clone.fit(X[a], y[a])
        oof[b] = clone.predict_proba(X[b])[:, 1]
    return oof


# ---------------------------------------------------------------------------
# Pipeline principal
# ---------------------------------------------------------------------------

def treinar():
    inicio = time.time()
    print("=" * 72)
    print("PUBLICOPILOT — TREINAMENTO v3.4 (features causais + calibracao)")
    print("=" * 72)

    print("\n[1/9] Carregando dados...")
    df = _preparar(pd.read_csv(TARGET_REAL))
    full = _preparar(pd.read_csv(
        CONTRATOS_FULL,
        usecols=[
            "orgao", "uf", "valor_global", "objeto", "tipo_contrato", "ano",
            "dataAssinatura", "vigencia_dias", "aditivo_valor",
            "multiplas_retificacoes", "is_complexa",
        ],
    ))
    print(f"  amostra de treino : {len(df):,} ({df['target'].mean()*100:.2f}% positivos)")
    print(f"  base completa     : {len(full):,} ({full['target'].mean()*100:.2f}% positivos)")

    print("\n[2/9] Features do objeto...")
    df = _features_objeto(df)
    enc_uf, enc_tipo = _encoders(df)
    print(f"  features do objeto: {len([c for c in FEATURE_COLS if c.startswith('kw_') or c in ('objeto_palavras','complexidade_lexica','score_tecnico','objeto_palavras_unicas','n_sentencas','palavras_por_sentenca','pct_palavras_longas','pct_numeros','is_complexa')])}")

    print("\n[3/9] Risco textual (TF-IDF + regressao logistica, OOF)...")
    df["risco_textual"], modelo_texto = _texto_risco(df)
    auc_texto = roc_auc_score(df["target"], df["risco_textual"])
    ap_texto = average_precision_score(df["target"], df["risco_textual"])
    print(f"  AUC textual OOF: {auc_texto:.4f} | PR-AUC: {ap_texto:.4f}")

    print("\n[4/9] Isolation Forest (TF-IDF 500)...")
    scores, preds, tfidf_if, iso = _isolation_forest(df)
    df["if_anomaly_score"] = scores
    df["if_is_anomaly"] = preds
    df["interacao_if_valor"] = df["if_anomaly_score"] * df["valor_log"]
    df["interacao_if_vigencia"] = df["if_anomaly_score"] * df["vigencia_log"]
    print(f"  anomalias: {df['if_is_anomaly'].mean()*100:.1f}%")

    print("\n[5/9] Perfil historico do orgao (somente contratos anteriores)...")
    diario = _tabela_orgaos(full)
    df = _orgao_prior(df, diario)
    perfil_orgaos, top_orgaos = _perfil_orgaos(full, df)
    print(f"  orgaos no perfil: {len(perfil_orgaos['orgaos']):,} | "
          f"com historico: {(df['orgao_n'] > 0).mean()*100:.1f}%")

    X = _matriz(df, FEATURE_COLS)
    y = df["target"].values
    indices = np.arange(len(df))
    tr, te = train_test_split(
        indices, test_size=TEST_SIZE, random_state=RANDOM_SEED, stratify=y,
    )
    scaler = StandardScaler()
    Xtr = scaler.fit_transform(X[tr])
    Xte = scaler.transform(X[te])
    ytr, yte = y[tr], y[te]

    print("\n[6/9] Modelo principal e baselines...")
    oof_rf = _oof(RandomForestClassifier(**MODELO_RF), Xtr, ytr)
    limiar, f1_oof = _melhor_limiar(ytr, oof_rf)
    rf = RandomForestClassifier(**MODELO_RF).fit(Xtr, ytr)
    proba_te = _probabilidades(rf, Xte)
    metricas_rf = _metricas_binarias(yte, proba_te, limiar)
    print(f"  RF v3.4: AUC {roc_auc_score(yte, proba_te):.4f} | "
          f"PR-AUC {average_precision_score(yte, proba_te):.4f} | "
          f"F1 {metricas_rf['f1']:.4f} @ {limiar:.2f} | "
          f"P {metricas_rf['precisao']:.4f} | R {metricas_rf['recall']:.4f}")

    # Baseline: as 11 features antigas, mesmo split.
    Xb = _matriz(df, FEATURE_COLS_BASELINE)
    scaler_b = StandardScaler().fit(Xb[tr])
    Xbtr, Xbte = scaler_b.transform(Xb[tr]), scaler_b.transform(Xb[te])
    oof_b = _oof(RandomForestClassifier(**MODELO_RF), Xbtr, ytr)
    limiar_b, _ = _melhor_limiar(ytr, oof_b)
    rf_b = RandomForestClassifier(**MODELO_RF).fit(Xbtr, ytr)
    proba_b = _probabilidades(rf_b, Xbte)
    baseline_rf = _metricas_binarias(yte, proba_b, limiar_b)
    baseline_rf.update({
        "auc_roc": round(float(roc_auc_score(yte, proba_b)), 4),
        "pr_auc": round(float(average_precision_score(yte, proba_b)), 4),
        "features": len(FEATURE_COLS_BASELINE),
    })

    # Baseline: regressao logistica com todas as features.
    lr = LogisticRegression(max_iter=3000, class_weight="balanced")
    oof_lr = _oof(lr, Xtr, ytr)
    limiar_lr, _ = _melhor_limiar(ytr, oof_lr)
    lr.fit(Xtr, ytr)
    proba_lr = _probabilidades(lr, Xte)
    baseline_lr = _metricas_binarias(yte, proba_lr, limiar_lr)
    baseline_lr.update({
        "auc_roc": round(float(roc_auc_score(yte, proba_lr)), 4),
        "pr_auc": round(float(average_precision_score(yte, proba_lr)), 4),
        "features": len(FEATURE_COLS),
    })

    # Baseline trivial.
    dummy = DummyClassifier(strategy="prior").fit(Xtr, ytr)
    proba_dummy = _probabilidades(dummy, Xte)
    baseline_dummy = {
        "auc_roc": round(float(roc_auc_score(yte, proba_dummy)), 4),
        "pr_auc": round(float(average_precision_score(yte, proba_dummy)), 4),
        "acuracia": round(float(((proba_dummy >= 0.5).astype(int) == yte).mean()), 4),
        "features": 0,
    }

    print(f"  RF 11 features: AUC {baseline_rf['auc_roc']:.4f} | "
          f"F1 {baseline_rf['f1']:.4f}")
    print(f"  LogReg        : AUC {baseline_lr['auc_roc']:.4f} | "
          f"F1 {baseline_lr['f1']:.4f}")

    print("\n[7/9] Calibracao isotonica e limiares...")
    calibrador = IsotonicRegression(out_of_bounds="clip")
    oof_cal = calibrador.fit_transform(oof_rf, ytr)
    limiar_op, f1_cal = _melhor_limiar(ytr, oof_cal)
    limiar_alto = _limiar_alta_precisao(ytr, oof_cal, meta=0.60)
    limiar_baixo = float(min(0.95, max(limiar_op * 0.50, 0.05)))
    proba_te_cal = calibrador.predict(proba_te)
    metricas_cal = _metricas_binarias(yte, proba_te_cal, limiar_op)
    brier_bruto = brier_score_loss(yte, proba_te)
    brier_cal = brier_score_loss(yte, np.clip(proba_te_cal, 1e-6, 1 - 1e-6))
    print(f"  limiar operacional: {limiar_op:.3f} | F1 OOF: {f1_cal:.4f} | "
          f"limiar alto: {limiar_alto:.3f}")
    print(f"  Brier: {brier_bruto:.4f} -> {brier_cal:.4f} (calibrado)")
    print(f"  RF calibrado: AUC {roc_auc_score(yte, proba_te_cal):.4f} | "
          f"PR-AUC {average_precision_score(yte, proba_te_cal):.4f} | "
          f"F1 {metricas_cal['f1']:.4f} | P {metricas_cal['precisao']:.4f} | "
          f"R {metricas_cal['recall']:.4f}")

    print("\n[8/9] Validacao temporal (treino ate 2023, teste 2024)...")
    mask_tr = (df["ano"] <= 2023).values
    mask_te = ~mask_tr
    if mask_tr.sum() > 5000 and mask_te.sum() > 500:
        texto_temporal, modelo_texto_temporal = _texto_risco(df, treino_mask=mask_tr)
        scores_t, preds_t, tfidf_if_t, iso_t = _isolation_forest(
            df, treino_mask=mask_tr
        )
        full_t = full[full["ano"] <= 2023]
        diario_t = _tabela_orgaos(full_t)
        df_t = _orgao_prior(
            df, diario_t,
            global_event=float(full_t["target"].mean()),
            global_valor=float(full_t["valor_global"].median()),
        )
        df_t["risco_textual"] = texto_temporal
        df_t["if_anomaly_score"] = scores_t
        df_t["if_is_anomaly"] = preds_t
        df_t["interacao_if_valor"] = scores_t * df_t["valor_log"]
        df_t["interacao_if_vigencia"] = scores_t * df_t["vigencia_log"]
        Xt = _matriz(df_t, FEATURE_COLS)
        scaler_t = StandardScaler().fit(Xt[mask_tr])
        rf_t = RandomForestClassifier(**MODELO_RF).fit(
            scaler_t.transform(Xt[mask_tr]), y[mask_tr]
        )
        proba_t = _probabilidades(rf_t, scaler_t.transform(Xt[mask_te]))
        limiar_t, _ = _melhor_limiar(y[mask_tr], _oof(rf_t, scaler_t.transform(Xt[mask_tr]), y[mask_tr]))
        temporal = _metricas_binarias(y[mask_te], proba_t, limiar_t)
        temporal.update({
            "ano_treino_ate": 2023,
            "ano_teste": 2024,
            "n_treino": int(mask_tr.sum()),
            "n_teste": int(mask_te.sum()),
            "pct_positivos_teste": round(float(y[mask_te].mean() * 100), 2),
            "auc_roc": round(float(roc_auc_score(y[mask_te], proba_t)), 4),
            "pr_auc": round(float(average_precision_score(y[mask_te], proba_t)), 4),
            "brier": round(float(brier_score_loss(y[mask_te], proba_t)), 4),
        })
        print(f"  temporal: AUC {temporal['auc_roc']:.4f} | "
              f"PR-AUC {temporal['pr_auc']:.4f} | F1 {temporal['f1']:.4f} | "
              f"P {temporal['precisao']:.4f} | R {temporal['recall']:.4f}")
    else:
        temporal = None
        print("  amostra insuficiente para validacao temporal")

    print("\n[9/9] SHAP, modelo final e artefatos...")
    # Modelo final treinado em toda a amostra.
    scaler_final = StandardScaler().fit(X)
    Xfinal = scaler_final.transform(X)
    rf_final = RandomForestClassifier(**MODELO_RF).fit(Xfinal, y)

    import shap
    explainer = shap.TreeExplainer(rf_final)
    background = Xfinal[:500]
    amostra_shap = Xfinal[:300]
    shap_values = explainer.shap_values(amostra_shap)
    if isinstance(shap_values, list):
        shap_values = shap_values[1]
    if getattr(shap_values, "ndim", 2) == 3:
        shap_values = shap_values[:, :, 1]
    importancia_abs = np.abs(shap_values).mean(axis=0)
    total = float(importancia_abs.sum()) or 1.0
    shap_pct = {
        nome: round(float(valor) / total * 100, 2)
        for nome, valor in zip(FEATURE_COLS, importancia_abs)
    }

    metricas = {
        "versao_modelo": "3.4",
        "data_treinamento": datetime.now().isoformat(),
        "target_definicao": (
            "evento adverso observavel: aditivo de valor com valorGlobal > 0 "
            "(valorAcumulado > valorGlobal * 1.10) OU multiplas retificacoes "
            "(numeroRetificacao >= 2)"
        ),
        "target_tipo": "observavel_ex_post",
        "registros_total": int(len(df)),
        "target_distribuicao": {
            "positivos": int(y.sum()),
            "negativos": int(len(y) - y.sum()),
            "pct_positivos": round(float(y.mean() * 100), 2),
        },
        "features": FEATURE_COLS,
        "n_features": len(FEATURE_COLS),
        "modelo_em_producao": True,
        "modelo": "RandomForestClassifier",
        "hiperparametros": {k: v for k, v in MODELO_RF.items() if k != "n_jobs"},
        "acuracia": metricas_cal["acuracia"],
        "auc_roc": round(float(roc_auc_score(yte, proba_te_cal)), 4),
        "pr_auc": round(float(average_precision_score(yte, proba_te_cal)), 4),
        "f1_score": metricas_cal["f1"],
        "precisao": metricas_cal["precisao"],
        "recall": metricas_cal["recall"],
        "brier_bruto": round(float(brier_bruto), 4),
        "brier_calibrado": round(float(brier_cal), 4),
        "limiar_operacional": round(float(limiar_op), 4),
        "limiar_alto": round(float(limiar_alto), 4),
        "limiar_baixo": round(float(limiar_baixo), 4),
        "matriz_confusao": metricas_cal,
        "holdout": {
            "n_treino": int(len(tr)),
            "n_teste": int(len(te)),
            "pct_positivos_teste": round(float(yte.mean() * 100), 2),
        },
        "baselines": {
            "rf_11_features": baseline_rf,
            "regressao_logistica": baseline_lr,
            "dummy": baseline_dummy,
        },
        "validacao_temporal": temporal,
        "texto_risco": {
            "auc_roc_oof": round(float(auc_texto), 4),
            "pr_auc_oof": round(float(ap_texto), 4),
            "features_tfidf": 4000,
        },
        "isolation_forest": {
            "n_estimadores": 100,
            "contaminacao": 0.1,
            "pct_anomalias": round(float(df["if_is_anomaly"].mean() * 100), 2),
        },
        "orgao": {
            "n_orgaos": len(perfil_orgaos["orgaos"]),
            "cobertura_historico_pct": round(float((df["orgao_n"] > 0).mean() * 100), 2),
        },
        "feature_importance_gini": {
            k: round(float(v), 4)
            for k, v in zip(FEATURE_COLS, rf_final.feature_importances_)
        },
        "feature_importance_shap": shap_pct,
        "ano_max_treino": int(df["ano"].max()),
        "features_labels": ROTULOS_FEATURES,
    }

    salvar = {
        "random_forest.pkl": rf_final,
        "scaler.pkl": scaler_final,
        "encoder_uf.pkl": enc_uf,
        "encoder_tipo.pkl": enc_tipo,
        "feature_columns.pkl": FEATURE_COLS,
        "tfidf_vectorizer.pkl": tfidf_if,
        "isolation_forest.pkl": iso,
        "text_risk_model.pkl": modelo_texto,
        "calibracao.pkl": calibrador,
        "shap_background.pkl": pd.DataFrame(background, columns=FEATURE_COLS),
        "shap_values_sample.pkl": shap_values,
        "shap_feature_values.pkl": pd.DataFrame(
            amostra_shap, columns=FEATURE_COLS
        ),
    }
    for nome, objeto in salvar.items():
        with open(SAVED_DIR / nome, "wb") as f:
            pickle.dump(objeto, f, protocol=5)
        tamanho = (SAVED_DIR / nome).stat().st_size / 1024 / 1024
        print(f"  {nome:32s} {tamanho:6.1f} MB")

    # O TreeExplainer e reconstruido no runtime a partir do Random Forest.
    # Serializar o explainer inflava o deploy em ~34 MB sem ganho.
    antigo_explainer = SAVED_DIR / "shap_explainer.pkl"
    if antigo_explainer.exists():
        antigo_explainer.unlink()
        print("  shap_explainer.pkl removido (reconstruido no runtime)")

    with open(SAVED_DIR / "metricas.json", "w", encoding="utf-8") as f:
        json.dump(metricas, f, indent=2, ensure_ascii=False)
    with open(SAVED_DIR / "feature_labels.json", "w", encoding="utf-8") as f:
        json.dump(ROTULOS_FEATURES, f, indent=2, ensure_ascii=False)
    with open(SAVED_DIR / "orgao_profile.json", "w", encoding="utf-8") as f:
        json.dump(perfil_orgaos, f, ensure_ascii=False)
    with open(PUBLIC_DATA_DIR / "orgaos.json", "w", encoding="utf-8") as f:
        json.dump(top_orgaos, f, indent=1, ensure_ascii=False)

    print(f"\n  metricas.json, feature_labels.json, orgao_profile.json")
    print(f"  public/data/orgaos.json ({len(top_orgaos)} orgaos para autocomplete)")
    print(f"\nTempo total: {time.time() - inicio:.0f}s")
    print("TREINAMENTO CONCLUIDO.")


if __name__ == "__main__":
    treinar()
