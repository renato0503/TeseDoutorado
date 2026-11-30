"""
Gera as figuras do Artigo 2 a partir dos artefatos reais do PubliCopilot v3.4.

O script reproduce o split de treino/teste (random_state=42) e o modelo de
holdout (80 mil contratos), aplica o calibrador salvo e gera:

    fig1_arquitetura.png          diagrama conceitual da v3.4
    fig2_roc.png                  curvas ROC comparativas
    fig3_confusao.png             matriz de confusão no limiar operacional
    fig4_shap_beeswarm.png        SHAP summary (modelo final, 300 amostras)
    fig5_shap_force.png           SHAP waterfall de uma predição
    fig8_scatter.png              vigência × valor × risco calibrado
    fig9_gini_shap.png            Gini vs SHAP (top 12)
    fig10_precision_recall.png    curvas precisão-recall
    fig11_interaction_heatmap.png heatmap real IF × vigência
    fig13_calibration.png         diagrama de confiabilidade
    fig14_before_after.png        v3.1 vs v3.4 (e correção de tautologia)
    fig15_threshold.png           F1/precisão/recall por limiar

Uso (ambiente de treino):
    cd PubliCopilot/functions
    .\\train_venv\\Scripts\\python.exe ..\\scripts\\gerar_figuras_artigo2.py
"""

import json
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib import rcParams
from sklearn.calibration import calibration_curve
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    average_precision_score, brier_score_loss, confusion_matrix, f1_score,
    precision_recall_curve, precision_score, recall_score, roc_curve, roc_auc_score,
)
from sklearn.model_selection import StratifiedKFold, train_test_split
from sklearn.preprocessing import StandardScaler

warnings.filterwarnings("ignore")

ROOT = Path(__file__).resolve().parents[2]
FUNCTIONS = ROOT / "PubliCopilot" / "functions"
sys.path.insert(0, str(FUNCTIONS))

from models import train_models as tm  # noqa: E402
from models.feature_utils import ROTULOS_FEATURES  # noqa: E402
from models.model_loader import (  # noqa: E402
    get_calibrador, get_isolation_forest, get_metricas,
    get_random_forest, get_scaler, get_shap_feature_values, get_shap_values_sample,
    get_vectorizer,
)

OUT_DIRS = [
    ROOT / "docs" / "figuras",
    ROOT / "PubliCopilot" / "public" / "artigos_congressos" / "BTCongress" /
    "Artigo-Tecnologico-Copiloto" / "figuras",
    ROOT / "Tese" / "artigos_tese" / "02-Artigo-Tecnologico-Copiloto" / "figuras",
]
for pasta in OUT_DIRS:
    pasta.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------------
# estilo
# ---------------------------------------------------------------------------
rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9,
    "axes.titlesize": 11,
    "axes.labelsize": 9,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "grid.linewidth": 0.6,
    "figure.dpi": 200,
    "savefig.dpi": 200,
    "savefig.bbox": "tight",
    "legend.frameon": False,
})
COR = {
    "rf": "#0F5F58",
    "rf11": "#7FA8A3",
    "lr": "#C2410C",
    "dummy": "#9CA3AF",
    "gold": "#B7791F",
    "red": "#B3261E",
    "ink": "#15212E",
}


def salvar(fig, nome):
    for pasta in OUT_DIRS:
        fig.savefig(pasta / nome, facecolor="white")
    plt.close(fig)
    print("  figura:", nome)


def pct(valor):
    return f"{valor * 100:.2f}".replace(".", ",") + "%"


# ---------------------------------------------------------------------------
# 1. Reproduzir features e holdout
# ---------------------------------------------------------------------------
print("[1/4] Carregando dados e reproduzindo features...")
df = tm._preparar(pd.read_csv(tm.TARGET_REAL))
full = tm._preparar(pd.read_csv(
    tm.CONTRATOS_FULL,
    usecols=[
        "orgao", "uf", "valor_global", "objeto", "tipo_contrato", "ano",
        "dataAssinatura", "vigencia_dias", "aditivo_valor",
        "multiplas_retificacoes", "is_complexa",
    ],
))
df = tm._features_objeto(df)
tm._encoders(df)

# risco textual out-of-fold, exatamente como no treino
textos = df["objeto"].values
y = df["target"].values
tf = TfidfVectorizer(
    max_features=4000, ngram_range=(1, 2), min_df=3, sublinear_tf=True
)
matriz_texto = tf.fit_transform(textos)
modelo_texto = LogisticRegression(
    max_iter=2000, class_weight="balanced", C=1.0, solver="liblinear"
)
oof = np.zeros(len(df))
for a, b in StratifiedKFold(5, shuffle=True, random_state=42).split(matriz_texto, y):
    modelo_texto.fit(matriz_texto[a], y[a])
    oof[b] = modelo_texto.predict_proba(matriz_texto[b])[:, 1]
df["risco_textual"] = oof

# Isolation Forest salvo
tfidf_if = get_vectorizer()
iso = get_isolation_forest()
matriz_if = tfidf_if.transform(df["objeto"]).toarray()
scores_if = iso.score_samples(matriz_if)
preds_if = iso.predict(matriz_if)
df["if_anomaly_score"] = scores_if
df["if_is_anomaly"] = (preds_if == -1).astype(int)
df["interacao_if_valor"] = scores_if * df["valor_log"]
df["interacao_if_vigencia"] = scores_if * df["vigencia_log"]

# perfil do órgão (somente contratos anteriores)
diario = tm._tabela_orgaos(full)
df = tm._orgao_prior(df, diario)

X = tm._matriz(df, tm.FEATURE_COLS)
y = df["target"].values
indices = np.arange(len(df))
tr, te = train_test_split(
    indices, test_size=tm.TEST_SIZE, random_state=tm.RANDOM_SEED, stratify=y
)
scaler = StandardScaler().fit(X[tr])
Xtr = scaler.transform(X[tr])
Xte = scaler.transform(X[te])
ytr, yte = y[tr], y[te]

print("[2/4] Retreinando o modelo de holdout e os baselines...")
rf = RandomForestClassifier(**tm.MODELO_RF).fit(Xtr, ytr)
proba_bruto = rf.predict_proba(Xte)[:, 1]
calibrador = get_calibrador()
proba = np.clip(calibrador.predict(proba_bruto), 0, 1)
metricas = get_metricas()
limiar = float(metricas["limiar_operacional"])
limiar_alto = float(metricas["limiar_alto"])
limiar_baixo = float(metricas["limiar_baixo"])

# baseline de 11 features (mesma configuração)
Xb = tm._matriz(df, tm.FEATURE_COLS_BASELINE)
scaler_b = StandardScaler().fit(Xb[tr])
Xbtr, Xbte = scaler_b.transform(Xb[tr]), scaler_b.transform(Xb[te])
rf_b = RandomForestClassifier(**tm.MODELO_RF).fit(Xbtr, ytr)
proba_b = rf_b.predict_proba(Xbte)[:, 1]

# regressão logística com as 32 features
lr = LogisticRegression(max_iter=3000, class_weight="balanced").fit(Xtr, ytr)
proba_lr = lr.predict_proba(Xte)[:, 1]

# dummy
dummy = DummyClassifier(strategy="prior").fit(Xtr, ytr)
proba_dummy = dummy.predict_proba(Xte)[:, 1]

pred = (proba >= limiar).astype(int)
cm = confusion_matrix(yte, pred, labels=[0, 1])
vn, fp, fn, vp = cm.ravel()
metricas_teste = {
    "limiar": round(float(limiar), 4),
    "auc_roc": round(float(roc_auc_score(yte, proba)), 4),
    "pr_auc": round(float(average_precision_score(yte, proba)), 4),
    "acuracia": round(float((pred == yte).mean()), 4),
    "f1": round(float(f1_score(yte, pred)), 4),
    "precisao": round(float(precision_score(yte, pred, zero_division=0)), 4),
    "recall": round(float(recall_score(yte, pred, zero_division=0)), 4),
    "brier": round(float(brier_score_loss(yte, proba)), 4),
    "vn": int(vn), "fp": int(fp), "fn": int(fn), "vp": int(vp),
    "positivos": int(yte.sum()), "n_teste": int(len(yte)),
    "pct_positivos": round(float(yte.mean() * 100), 2),
}
print("  holdout reproduzido:", json.dumps(metricas_teste, ensure_ascii=False))

# checagem contra metricas.json
m_cm = metricas.get("matriz_confusao") or {}
if m_cm:
    iguais = all(metricas_teste[k] == m_cm[k] for k in ("vn", "fp", "fn", "vp"))
    print("  matriz confere com metricas.json:", iguais)
    if not iguais:
        print("  metricas.json:", {k: m_cm.get(k) for k in ("vn", "fp", "fn", "vp")})

# ---------------------------------------------------------------------------
# 3. Figuras
# ---------------------------------------------------------------------------
print("[3/4] Gerando figuras...")

# --- fig1: arquitetura conceitual v3.4 ---
fig, ax = plt.subplots(figsize=(11, 8.0))
ax.set_xlim(0, 10)
ax.set_ylim(-0.1, 10)
ax.axis("off")
blocos = [
    ("Entrada", "Edital, contrato, TR ou aditivo\n(texto colado ou PDF/DOCX)", 8.45, "#E8F1EF", COR["rf"]),
    ("Pré-processamento", "Normalização, extração do objeto,\nTF-IDF (500 termos) e estatísticas textuais", 6.55, "#F3EFE3", COR["gold"]),
    ("Features (32)", "Contrato: valor, vigência, UF e tipo\nObjeto/texto: risco textual, léxico e complexidade\nAnomalia: Isolation Forest\nÓrgão: taxa histórica, valor médio e volume", 4.25, "#EAF0F6", "#2F5D8A"),
    ("Modelo", "Random Forest (120 árvores, profundidade 20)\n+ calibração isotônica\nlimiar operacional de 19,5%", 2.05, "#F0E9F6", "#5B3F8C"),
    ("Explicação e saída", "SHAP assinado + contrafactuais + fase do ciclo\nrisco calibrado, lacunas, cláusulas e resumo", 0.35, "#FBEDEC", COR["red"]),
]
for titulo, texto, ypos, cor, borda in blocos:
    caixa = FancyBboxPatch(
        (0.35, ypos - 0.75), 9.3, 1.65,
        boxstyle="round,pad=0.02,rounding_size=0.06",
        facecolor=cor, edgecolor=borda, linewidth=1.2,
    )
    ax.add_patch(caixa)
    ax.text(0.55, ypos + 0.62, titulo.upper(), fontsize=8.5,
            fontweight="bold", color=COR["ink"], va="center")
    ax.text(0.55, ypos + 0.34, texto, fontsize=7.2, color="#3D4956",
            va="top", linespacing=1.35)
for y1, y2 in [(8.45, 6.55), (6.55, 4.25), (4.25, 2.05), (2.05, 0.35)]:
    ax.annotate("", xy=(5.0, y2 + 0.95), xytext=(5.0, y1 - 0.78),
                arrowprops=dict(arrowstyle="-|>", color="#6B7480", lw=1.2))
ax.set_title("PubliCopilot v3.4 — fluxo de avaliação de uma minuta", fontsize=12,
             fontweight="bold", color=COR["ink"], pad=12)
salvar(fig, "fig1_arquitetura.png")

# --- fig2: ROC ---
fig, ax = plt.subplots(figsize=(5.2, 4.4))
for nome, prob, cor, estilo in [
    ("RF v3.4 (32 var.)", proba, COR["rf"], "-"),
    ("RF 11 var. (versão anterior)", proba_b, COR["rf11"], "--"),
    ("Regressão logística (32 var.)", proba_lr, COR["lr"], "-."),
]:
    fpr, tpr, _ = roc_curve(yte, prob)
    auc_val = roc_auc_score(yte, prob)
    ax.plot(fpr, tpr, color=cor, linestyle=estilo, lw=2.0,
            label=f"{nome} · AUC {auc_val:.3f}")
fpr_d, tpr_d, _ = roc_curve(yte, proba_dummy)
ax.plot(fpr_d, tpr_d, color=COR["dummy"], linestyle=":", lw=1.6,
        label="Dummy · AUC 0,500")
ax.plot([0, 1], [0, 1], color="#B8BFC7", lw=0.8, linestyle=":")
ax.set_xlabel("Taxa de falsos positivos")
ax.set_ylabel("Taxa de verdadeiros positivos")
ax.set_title("Curvas ROC no holdout (n = 20.000)")
ax.legend(loc="lower right", fontsize=7.4)
ax.set_xlim(0, 1)
ax.set_ylim(0, 1.01)
salvar(fig, "fig2_roc.png")

# --- fig3: matriz de confusão ---
fig, ax = plt.subplots(figsize=(4.2, 3.6))
matriz = np.array([[vn, fp], [fn, vp]])
im = ax.imshow(matriz, cmap="Greens", vmin=0, vmax=matriz.max())
for i in range(2):
    for j in range(2):
        valor = matriz[i, j]
        cor_texto = "white" if valor > matriz.max() * 0.55 else COR["ink"]
        contagem = f"{valor:,}".replace(",", ".")
        percentual = f"{valor / len(yte) * 100:.2f}".replace(".", ",")
        ax.text(j, i, f"{contagem}\n({percentual}%)",
                ha="center", va="center", fontsize=10, color=cor_texto,
                fontweight="bold")
ax.set_xticks([0, 1], ["Normal", "Risco"])
ax.set_yticks([0, 1], ["Normal", "Risco"])
ax.set_xlabel("Predito")
ax.set_ylabel("Real")
ax.set_title("Matriz de confusão — limiar 19,5%")
ax.grid(False)
salvar(fig, "fig3_confusao.png")

# --- fig4: SHAP beeswarm ---
import shap  # noqa: E402
shap_values = get_shap_values_sample()
shap_features = get_shap_feature_values()
if isinstance(shap_values, list):
    shap_values = shap_values[1]
if getattr(shap_values, "ndim", 2) == 3:
    shap_values = shap_values[:, :, 1]
labels = [ROTULOS_FEATURES.get(c, c) for c in shap_features.columns]
plt.figure(figsize=(7.4, 5.0))
shap.summary_plot(
    shap_values, features=shap_features, feature_names=labels,
    max_display=12, show=False, plot_size=None,
)
plt.title("SHAP summary — contribuição das 12 variáveis mais importantes",
          fontsize=10.5, fontweight="bold", color=COR["ink"])
plt.xlabel("Valor SHAP (log-odds)")
for eje in plt.gcf().axes:
    if eje.get_ylabel() == "Feature value":
        eje.set_ylabel("Valor da variável")
        eje.set_yticklabels(["Baixo", "Alto"])
plt.tight_layout()
salvar(plt.gcf(), "fig4_shap_beeswarm.png")

# --- fig5: SHAP waterfall (probabilidade) ---
rf_final = get_random_forest()
scaler_final = get_scaler()
raw_features = scaler_final.inverse_transform(shap_features.values)
raw_df = pd.DataFrame(raw_features, columns=shap_features.columns)
explainer_prob = shap.TreeExplainer(
    rf_final, data=shap_features.values[:100],
    feature_perturbation="interventional", model_output="probability",
)
proba_final = rf_final.predict_proba(shap_features.values)[:, 1]
idx = int(np.argmax(proba_final))
sv_prob = explainer_prob.shap_values(shap_features.values[idx:idx + 1])
if isinstance(sv_prob, list):
    sv_prob = sv_prob[1]
if getattr(sv_prob, "ndim", 2) == 3:
    sv_prob = sv_prob[:, :, 1]
base_arr = np.asarray(explainer_prob.expected_value).ravel()
base = float(base_arr[1] if len(base_arr) == 2 else base_arr[0])
expl = shap.Explanation(
    values=sv_prob[0],
    base_values=base,
    data=raw_df.iloc[idx].values,
    feature_names=labels,
)
plt.figure(figsize=(7.6, 4.8))
shap.plots.waterfall(expl, max_display=10, show=False)
plt.gcf().canvas.draw()
for eje in plt.gcf().axes:
    etiquetas = [t.get_text() for t in eje.get_yticklabels()]
    if any("other features" in e for e in etiquetas):
        eje.set_yticklabels([e.replace("other features", "outras variáveis") for e in etiquetas])
plt.gcf().canvas.draw()
plt.figtext(0.5, 0.015, "Probabilidade de evento adverso", ha="center", fontsize=9)
plt.subplots_adjust(bottom=0.16)
plt.title("SHAP waterfall — exemplo de minuta com maior risco previsto",
          fontsize=10.5, fontweight="bold", color=COR["ink"])
salvar(plt.gcf(), "fig5_shap_force.png")

# --- fig9: Gini vs SHAP ---
importancias = metricas.get("feature_importance_shap", {})
gini = metricas.get("feature_importance_gini", {})
top = sorted(importancias.items(), key=lambda x: -x[1])[:12]
nomes = [ROTULOS_FEATURES.get(k, k) for k, _ in top]
shap_vals = np.array([v for _, v in top])
gini_vals = np.array([gini.get(k, 0) * 100 for k, _ in top])
gini_norm = gini_vals
fig, ax = plt.subplots(figsize=(7.2, 4.6))
ypos = np.arange(len(nomes))
ax.barh(ypos - 0.2, shap_vals, height=0.38, color=COR["rf"], label="SHAP")
ax.barh(ypos + 0.2, gini_norm, height=0.38, color=COR["gold"], label="Gini")
ax.set_yticks(ypos, nomes)
ax.invert_yaxis()
ax.set_xlabel("Importância relativa (%)")
ax.set_title("Gini vs SHAP — 12 variáveis mais importantes")
ax.legend(loc="lower right")
salvar(fig, "fig9_gini_shap.png")

# --- fig10: precision-recall ---
fig, ax = plt.subplots(figsize=(5.2, 4.4))
for nome, prob, cor, estilo in [
    ("RF v3.4 (32 var.)", proba, COR["rf"], "-"),
    ("RF 11 var.", proba_b, COR["rf11"], "--"),
    ("Regressão logística", proba_lr, COR["lr"], "-."),
]:
    prec, rec, _ = precision_recall_curve(yte, prob)
    ap = average_precision_score(yte, prob)
    ax.plot(rec, prec, color=cor, linestyle=estilo, lw=2.0,
            label=f"{nome} · AP {ap:.3f}")
ax.axhline(yte.mean(), color="#6B7480", linestyle=":", lw=1.0,
           label=f"Taxa base ({yte.mean()*100:.2f}%)")
ax.set_xlabel("Recall")
ax.set_ylabel("Precisão")
ax.set_title("Curvas Precisão-Recall no holdout")
ax.legend(loc="upper right", fontsize=7.4)
ax.set_xlim(0, 1)
ax.set_ylim(0, 1.01)
salvar(fig, "fig10_precision_recall.png")

# --- fig11: heatmaps reais (IF × vigência e texto × órgão) ---
cols = tm.FEATURE_COLS
raw_teste = df.iloc[te][cols].copy()
raw_base = raw_teste.median()
idx_if = cols.index("if_anomaly_score")
idx_vig = cols.index("vigencia_log")
idx_int_val = cols.index("interacao_if_valor")
idx_int_vig = cols.index("interacao_if_vigencia")
idx_valor = cols.index("valor_log")
idx_texto = cols.index("risco_textual")
idx_orgao = cols.index("orgao_eventos_prior")


def prever_linha(raw):
    vec = scaler.transform(raw[cols].values.reshape(1, -1))
    return float(calibrador.predict(rf.predict_proba(vec)[:, 1])[0])


# painel A: IF × vigência
grid_if = np.linspace(
    np.quantile(raw_teste["if_anomaly_score"], 0.05),
    np.quantile(raw_teste["if_anomaly_score"], 0.95), 28,
)
grid_vig = np.linspace(15, 730, 28)
grid_a = np.zeros((len(grid_vig), len(grid_if)))
for i, vig in enumerate(grid_vig):
    for j, ifs in enumerate(grid_if):
        raw = raw_base.copy()
        raw["if_anomaly_score"] = ifs
        raw["vigencia_log"] = np.log1p(vig)
        raw["interacao_if_valor"] = ifs * raw["valor_log"]
        raw["interacao_if_vigencia"] = ifs * np.log1p(vig)
        grid_a[i, j] = prever_linha(raw)

# painel B: risco textual × taxa histórica do órgão
grid_texto = np.linspace(0, max(0.3, raw_teste["risco_textual"].quantile(0.99)), 28)
grid_orgao = np.linspace(0, max(0.05, raw_teste["orgao_eventos_prior"].quantile(0.99)), 28)
grid_b = np.zeros((len(grid_orgao), len(grid_texto)))
for i, org in enumerate(grid_orgao):
    for j, txt in enumerate(grid_texto):
        raw = raw_base.copy()
        raw["risco_textual"] = txt
        raw["orgao_eventos_prior"] = org
        grid_b[i, j] = prever_linha(raw)

vmax = max(0.2, float(grid_a.max()), float(grid_b.max()))
fig, eixos = plt.subplots(1, 2, figsize=(9.6, 4.2), sharey=False)
im_a = eixos[0].imshow(
    grid_a, origin="lower", aspect="auto",
    extent=[grid_if[0], grid_if[-1], grid_vig[0], grid_vig[-1]],
    cmap="RdYlGn_r", vmin=0, vmax=vmax,
)
eixos[0].set_xlabel("Escore de anomalia (Isolation Forest)")
eixos[0].set_ylabel("Vigência (dias)")
eixos[0].set_title("IF × vigência")
im_b = eixos[1].imshow(
    grid_b, origin="lower", aspect="auto",
    extent=[grid_texto[0], grid_texto[-1], grid_orgao[0], grid_orgao[-1]],
    cmap="RdYlGn_r", vmin=0, vmax=vmax,
)
eixos[1].set_xlabel("Risco textual do objeto")
eixos[1].set_ylabel("Taxa histórica de eventos do órgão")
eixos[1].set_title("Risco textual × histórico do órgão")
cbar = fig.colorbar(im_b, ax=eixos, fraction=0.046, pad=0.04)
cbar.set_label("Probabilidade calibrada média")
fig.suptitle("Probabilidade calibrada média variando dois fatores por vez",
             fontsize=10.5, fontweight="bold", color=COR["ink"])
salvar(fig, "fig11_interaction_heatmap.png")

# --- fig13: calibração ---
fraction, mean_pred = calibration_curve(
    yte, proba, n_bins=10, strategy="quantile"
)
fig, ax = plt.subplots(figsize=(4.8, 4.2))
ax.plot([0, 1], [0, 1], color="#B8BFC7", linestyle=":", label="Calibração perfeita")
ax.plot(mean_pred, fraction, marker="o", color=COR["rf"], lw=1.8,
        label=f"RF v3.4 · Brier {brier_score_loss(yte, proba):.4f}".replace(".", ","))
ax.set_xlabel("Probabilidade predita média")
ax.set_ylabel("Fração de positivos reais")
ax.set_title("Diagrama de confiabilidade")
ax.legend(loc="lower right", fontsize=7.5)
ax.set_xlim(0, 0.5)
ax.set_ylim(0, 0.5)
salvar(fig, "fig13_calibration.png")

# --- fig14: v3.1 vs v3.4 + tautologia histórica ---
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.4, 4.0),
                               gridspec_kw={"width_ratios": [1.0, 1.35]})
# painel A: tautologia (histórico)
labels_a = ["Acurácia", "SHAP vigência"]
antes = [98.27, 76.11]
depois = [92.62, 14.36]
x = np.arange(len(labels_a))
ax1.bar(x - 0.18, antes, 0.36, color="#D9A3A0", label="Antes (alvo sintético)")
ax1.bar(x + 0.18, depois, 0.36, color="#A8C7C2", label="Depois (v3.1)")
ax1.set_xticks(x, labels_a)
ax1.set_ylabel("Percentual (%)")
ax1.set_title("Correção de tautologia (histórico)")
ax1.legend(fontsize=7)
# painel B: v3.1 vs v3.4
labels_b = ["Acurácia", "AUC-ROC", "F1", "Precisão", "Recall"]
v31 = [92.62, 93.10, 31.27, 20.33, 67.74]
v34 = [
    metricas_teste["acuracia"] * 100, metricas_teste["auc_roc"] * 100,
    metricas_teste["f1"] * 100, metricas_teste["precisao"] * 100,
    metricas_teste["recall"] * 100,
]
x = np.arange(len(labels_b))
ax2.bar(x - 0.18, v31, 0.36, color="#D9A3A0", label="v3.1")
ax2.bar(x + 0.18, v34, 0.36, color=COR["rf"], label="v3.4")
for i, valor in enumerate(v34):
    ax2.text(i + 0.18, valor + 1, f"{valor:.1f}".replace(".", ","),
             ha="center", fontsize=7, color=COR["rf"], fontweight="bold")
ax2.set_xticks(x, labels_b)
ax2.set_ylabel("Percentual (%)")
ax2.set_title("v3.1 → v3.4 (alvo corrigido e novas features)")
ax2.legend(fontsize=7)
fig.suptitle("Evolução do modelo: da tautologia à versão calibrada", fontsize=11,
             fontweight="bold", color=COR["ink"])
plt.tight_layout()
salvar(fig, "fig14_before_after.png")

# --- fig15: limiar ---
limiares = np.linspace(0.02, 0.95, 180)
f1s, precision, recall = [], [], []
for t in limiares:
    p = (proba >= t).astype(int)
    f1s.append(f1_score(yte, p, zero_division=0))
    precision.append(precision_score(yte, p, zero_division=0))
    recall.append(recall_score(yte, p, zero_division=0))
fig, ax = plt.subplots(figsize=(5.6, 4.0))
ax.plot(limiares, f1s, color=COR["rf"], lw=2.0, label="F1")
ax.plot(limiares, precision, color=COR["gold"], lw=1.6, label="Precisão")
ax.plot(limiares, recall, color=COR["lr"], lw=1.6, label="Recall")
ax.axvline(limiar, color=COR["ink"], linestyle="--", lw=1.0,
           label=f"Limiar operacional ({limiar*100:.1f}%)".replace(".", ","))
ax.set_xlabel("Limiar de probabilidade")
ax.set_ylabel("Métrica")
ax.set_title("F1, precisão e recall por limiar")
ax.legend(fontsize=7.4)
ax.set_ylim(0, 1.0)
salvar(fig, "fig15_threshold.png")

# --- fig8: dispersão vigência × valor ---
fig, ax = plt.subplots(figsize=(6.0, 4.4))
amostra = df.iloc[te].copy()
amostra["proba"] = proba
amostra = amostra[amostra["valor_global"] >= 100]
amostra = amostra.sample(min(6000, len(amostra)), random_state=42)
sc = ax.scatter(
    amostra["vigencia_dias"].clip(lower=1), amostra["valor_global"].clip(lower=1),
    c=amostra["proba"], cmap="RdYlGn_r", s=7, alpha=0.55,
    vmin=0, vmax=max(0.15, np.quantile(proba, 0.99)), linewidths=0,
)
ax.set_xscale("log")
ax.set_yscale("log")
ax.axvline(30, color=COR["red"], linestyle="--", lw=1.0, label="30 dias")
ax.axhline(10_000_000, color="#2F5D8A", linestyle="--", lw=1.0, label="R$ 10 mi")
ax.set_xlabel("Vigência (dias, escala log)")
ax.set_ylabel("Valor global (R$, escala log)")
ax.set_title("Vigência × valor — cor = probabilidade calibrada")
cbar = fig.colorbar(sc, ax=ax)
cbar.set_label("Probabilidade calibrada")
ax.legend(loc="lower right", fontsize=7)
salvar(fig, "fig8_scatter.png")

# ---------------------------------------------------------------------------
# 4. Métricas para o artigo
# ---------------------------------------------------------------------------
taxa_base = float(yte.mean())
q = (amostra["vigencia_dias"] < 30) & (amostra["valor_global"] > 10_000_000)
if q.sum() >= 20 and (~q).sum() >= 20:
    taxa_q = float(amostra.loc[q, "target"].mean()) if "target" in amostra else float(df.iloc[te].loc[amostra.index, "target"].mean())
    taxa_out = float(df.iloc[te].loc[~df.iloc[te].index.isin(amostra.index[q]), "target"].mean())
    razao = taxa_q / taxa_out if taxa_out else None
else:
    razao = None

blocos = {
    "contrato": [
        "valor_log", "vigencia_log", "uf_encoded", "tipo_encoded",
        "valor_por_dia_log", "valor_por_palavra_log", "ano",
    ],
    "objeto_texto": [
        "objeto_palavras", "objeto_palavras_unicas", "complexidade_lexica",
        "n_sentencas", "palavras_por_sentenca", "pct_palavras_longas",
        "pct_numeros", "score_tecnico", "is_complexa", "kw_juridico",
        "kw_tecnico", "kw_inovacao", "kw_sustentavel", "kw_urgencia",
        "kw_dispensa", "kw_risco", "risco_textual",
    ],
    "anomalia": [
        "if_anomaly_score", "if_is_anomaly", "interacao_if_valor",
        "interacao_if_vigencia",
    ],
    "orgao": [
        "orgao_n_log", "orgao_eventos_prior", "orgao_valor_medio_prior",
        "valor_vs_orgao_log",
    ],
}
shap_pct = metricas.get("feature_importance_shap", {})
blocos_shap = {
    nome: round(sum(shap_pct.get(c, 0) for c in cols), 2)
    for nome, cols in blocos.items()
}
metricas_figuras = {
    "holdout": metricas_teste,
    "metricas_json": {
        k: metricas.get(k) for k in [
            "acuracia", "auc_roc", "pr_auc", "f1_score", "precisao",
            "recall", "brier_bruto", "brier_calibrado", "limiar_operacional",
            "limiar_alto", "limiar_baixo",
        ]
    },
    "baselines_json": metricas.get("baselines"),
    "blocos_shap": blocos_shap,
    "shap_top": sorted(shap_pct.items(), key=lambda x: -x[1])[:12],
    "razao_quadrante": razao,
    "n_teste": int(len(yte)),
}
with open(OUT_DIRS[0] / "metricas_figuras.json", "w", encoding="utf-8") as f:
    json.dump(metricas_figuras, f, indent=2, ensure_ascii=False)
print("[4/4] metricas_figuras.json gravado")
print(json.dumps(metricas_figuras, indent=2, ensure_ascii=False))
