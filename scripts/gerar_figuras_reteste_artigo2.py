"""Gera figuras do reteste temporal com as métricas registradas na auditoria."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1] / "Tese"
OUTPUT = ROOT / "artigos_tese" / "02-Artigo-Tecnologico-Copiloto" / "figuras"
RESULT = json.loads((ROOT / "auditoria_pncp.json").read_text(encoding="utf-8"))
TEST = RESULT["temporal_objetos_ineditos"]
RF = TEST["rf_sem_historico"]
MODELS = {
    "Dicionário": "dicionario",
    "Regressão textual": "logistica_textual",
    "RF": "rf_sem_historico",
    "RF sem risco textual": "rf_sem_historico_e_risco_textual",
    "RF sem anomalia": "rf_sem_historico_e_anomalia",
}

plt.rcParams.update({"font.family": "Arial", "font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.axisbelow": True})


def save(fig, filename):
    fig.savefig(OUTPUT / filename, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def decimal(value, digits):
    return f"{value:.{digits}f}".replace(".", ",")


def comparison():
    fig, ax = plt.subplots(figsize=(6.6, 3.25), layout="constrained")
    values = [TEST[key]["acertos_por_mil"] for key in MODELS.values()]
    bars = ax.barh(list(MODELS), values, color=["#777777", "#648294", "#174b67", "#648294", "#174b67"])
    ax.bar_label(bars, [decimal(value, 1) for value in values], padding=5)
    ax.set(xlim=(0, 11), xlabel="Eventos identificados por mil registros")
    ax.invert_yaxis()
    ax.grid(axis="x", alpha=0.2)
    save(fig, "fig16_reteste_triagem.png")


def confusion():
    hits = RF["acertos"]
    false_alarm = RF["alertas"] - hits
    missed = RF["perdidos"]
    true_negative = RF["n"] - RF["positivos"] - false_alarm
    cells = [[true_negative, false_alarm], [missed, hits]]
    fig, ax = plt.subplots(figsize=(5.2, 3.2), layout="constrained")
    # Use row proportions so the rare-event row remains legible.
    ax.imshow([[n / sum(row) for n in row] for row in cells], cmap="Blues", vmin=0, vmax=1)
    for i, row in enumerate(cells):
        for j, n in enumerate(row):
            ax.text(j, i, f"{n:,}".replace(",", "."), ha="center", va="center",
                    color="white" if n / sum(row) > 0.6 else "#112332", fontsize=10)
    ax.set(xticks=[0, 1], xticklabels=["Sem alerta", "Com alerta"],
           yticks=[0, 1], yticklabels=["Sem evento", "Com evento"])
    save(fig, "fig17_reteste_confusao.png")


def brier():
    scores = {
        "RF bruto": RF["brier_bruto"],
        "RF calibrado": RF["brier"],
        "Prevalência do treino": TEST["brier_prevalencia_treino"],
        "Regressão textual": TEST["logistica_textual"]["brier"],
    }
    fig, ax = plt.subplots(figsize=(6.5, 2.9), layout="constrained")
    bars = ax.barh(list(scores), list(scores.values()), color=["#648294", "#174b67", "#777777", "#648294"])
    ax.bar_label(bars, [decimal(value, 4) for value in scores.values()], padding=5)
    ax.set(xlim=(0, 0.072), xlabel="Escore de Brier (menor é melhor)")
    ax.invert_yaxis()
    ax.grid(axis="x", alpha=0.2)
    save(fig, "fig18_reteste_brier.png")


def development():
    milestones = [
        ("I0", "Mai/2026", "Protótipos HTML"),
        ("I1", "Jun/2026", "Modelos em scripts"),
        ("I2", "Jun/2026", "Interface e regras textuais"),
        ("I3", "Jul/2026", "Treino com alvo sintético"),
        ("I4", "Jul/2026", "Eventos registrados no PNCP"),
        ("I5", "Nov/2026", "Revisão do alvo e calibração"),
    ]
    fig, ax = plt.subplots(figsize=(6.6, 3.1), layout="constrained")
    ax.set(xlim=(0, 1), ylim=(-0.5, len(milestones) - 0.5))
    ax.invert_yaxis()
    ax.vlines(0.06, 0, len(milestones) - 1, color="#648294")
    for i, (step, date, label) in enumerate(milestones):
        ax.scatter(0.06, i, color="#174b67", zorder=3)
        ax.text(0.10, i, step, va="center", weight="bold")
        ax.text(0.19, i, date, va="center")
        ax.text(0.37, i, label, va="center")
    ax.axis("off")
    save(fig, "fig12_timeline.png")

    fig, ax = plt.subplots(figsize=(6.6, 2.9), layout="constrained")
    for positions, version, values, color in [
        ([0.18, 1.18], "v3.1", [92.62, 31.27], "#648294"),
        ([-0.18, 0.82], "v3.4", [97.72, 48.59], "#174b67"),
    ]:
        bars = ax.barh(positions, values, height=0.29, color=color, label=version)
        ax.bar_label(bars, [decimal(v, 2) + "%" for v in values], padding=5)
    ax.set(yticks=[0, 1], yticklabels=["Acurácia", "F1"], xlim=(0, 112), xlabel="Percentual")
    ax.invert_yaxis()
    ax.legend(loc="lower right")
    ax.grid(axis="x", alpha=0.2)
    save(fig, "fig6_iterations.png")


if __name__ == "__main__":
    development()
    comparison()
    confusion()
    brier()
