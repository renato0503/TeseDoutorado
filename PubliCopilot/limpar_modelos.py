"""
limpar_modelos.py — Remove arquivos .pkl duplicados/redundantes do PubliCopilot.

Estrategia: manter apenas arquivos REFERENCIADOS pelo codigo em producao
(main.py, model_loader.py, risk_engine.py, xai_explainer.py).

Arquivos a MANTER (v3.4):
  - random_forest.pkl
  - isolation_forest.pkl
  - tfidf_vectorizer.pkl
  - scaler.pkl
  - shap_background.pkl
  - shap_values_sample.pkl
  - shap_feature_values.pkl
  - metricas.json
  - feature_columns.pkl
  - feature_labels.json
  - orgao_profile.json
  - text_risk_model.pkl
  - calibracao.pkl
  - encoder_uf.pkl / encoder_tipo.pkl
  - label_encoder_uf.pkl / label_encoder_tipo.pkl (aliases legados)
  - counterfactual_templates.json
  - models_keep.txt

O shap_explainer.pkl foi aposentado: o TreeExplainer e reconstruido no
runtime a partir do Random Forest (economiza ~34 MB no deploy).

Arquivos a DELETAR (espurios/duplicados):
  - random_forest_sem_vigencia.pkl
  - scaler_sem_vigencia.pkl
  - feature_columns_sem_vigencia.pkl
  - shap_explainer.pkl (legado)

Economia estimada: ~12,5 MB (reducao de 30% no tamanho do package de deploy).

Uso:
    python limpar_modelos.py            # dry-run (mostra o que faria)
    python limpar_modelos.py --aplicar  # executa a limpeza de fato
"""
import sys
from pathlib import Path

sys.path.insert(0, str(next(p for p in Path(__file__).resolve().parents if (p / "repo_paths.py").is_file())))
from repo_paths import ROOT

import os

SAVED_DIR = ROOT / "PubliCopilot" / "functions" / "models" / "saved"

# Lista de arquivos ESSENCIAIS (referenciados pelo codigo em runtime)
KEEP = {
    "random_forest.pkl",
    "isolation_forest.pkl",
    "tfidf_vectorizer.pkl",
    "scaler.pkl",
    "shap_background.pkl",
    "shap_values_sample.pkl",        # figuras do Artigo 2
    "shap_feature_values.pkl",       # figuras do Artigo 2
    "metricas.json",
    "feature_columns.pkl",           # usado por get_feature_columns()
    "feature_labels.json",           # rotulos legiveis do SHAP
    "orgao_profile.json",            # perfil historico por orgao
    "text_risk_model.pkl",           # TF-IDF + regressao logistica
    "calibracao.pkl",                # isotonic regression
    "encoder_uf.pkl",                # usado por get_encoder_uf()
    "encoder_tipo.pkl",              # usado por get_encoder_tipo()
    "label_encoder_uf.pkl",          # alias legado (get_encoder_uf fallback)
    "label_encoder_tipo.pkl",        # alias legado (get_encoder_tipo fallback)
    "counterfactual_templates.json",  # usado por xai_explainer.py
    "models_keep.txt",
    "manifest.json",
}

# Lista de arquivos a DELETAR (espurios/duplicados)
DELETE = {
    "random_forest_sem_vigencia.pkl",
    "scaler_sem_vigencia.pkl",
    "feature_columns_sem_vigencia.pkl",
    "shap_explainer.pkl",  # reconstruido no runtime
}

def main():
    aplicar = "--aplicar" in sys.argv
    modo = "EXECUCAO REAL" if aplicar else "DRY-RUN (use --aplicar para executar)"

    print("=" * 60)
    print(f"LIMPEZA DE MODELOS DUPLICADOS — {modo}")
    print("=" * 60)
    print(f"Diretorio: {SAVED_DIR}")
    print()

    if not SAVED_DIR.exists():
        print(f"ERRO: Diretorio nao encontrado: {SAVED_DIR}")
        sys.exit(1)

    # Listar arquivos atuais
    all_files = sorted([f.name for f in SAVED_DIR.iterdir() if f.is_file()])

    print(f"Total de arquivos atuais: {len(all_files)}")
    for f in all_files:
        marker = "[MANTER]" if f in KEEP else ("[DELETAR]" if f in DELETE else "[?]")
        size_kb = (SAVED_DIR / f).stat().st_size / 1024
        print(f"  {marker:<10} {f:<45} ({size_kb:>8.1f} KB)")

    # Calcular economia
    economia_bytes = sum((SAVED_DIR / f).stat().st_size for f in DELETE if (SAVED_DIR / f).exists())
    economia_kb = economia_bytes / 1024
    economia_mb = economia_kb / 1024

    print()
    print(f"Arquivos a deletar: {len(DELETE)}")
    print(f"Espaco a liberar:   {economia_mb:.2f} MB ({economia_kb:.1f} KB)")

    if not aplicar:
        print()
        print("[DRY-RUN] Nenhuma alteracao foi feita.")
        print("Para executar a limpeza de fato, rode: python limpar_modelos.py --aplicar")
        return

    # Execucao real
    print()
    print("Executando limpeza...")
    deletados = 0
    erros = 0
    for filename in DELETE:
        filepath = SAVED_DIR / filename
        if not filepath.exists():
            print(f"  [SKIP] {filename} (nao existe)")
            continue
        try:
            size_mb = filepath.stat().st_size / (1024 * 1024)
            filepath.unlink()
            print(f"  [OK]   {filename} deletado ({size_mb:.2f} MB liberados)")
            deletados += 1
        except Exception as e:
            print(f"  [ERRO] {filename}: {e}")
            erros += 1

    print()
    print("=" * 60)
    print(f"Limpeza concluida: {deletados} deletados, {erros} erros")
    print(f"Espaco liberado: {economia_mb:.2f} MB")
    print("=" * 60)
    print()
    print("Proximos passos:")
    print("  1. cd PubliCopilot")
    print("  2. firebase deploy --only functions --project publicopilot")
    print("  3. Validar que a Cloud Function carrega modelos corretamente")

if __name__ == "__main__":
    main()
