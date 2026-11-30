"""
Carregador de modelos com lazy loading e cache singleton.

Modelos gerenciados (v3.4):
    - TF-IDF Vectorizer (500 features) e Isolation Forest
    - Random Forest Classifier (33 features, 100 mil contratos PNCP)
    - Modelo de risco textual (TF-IDF 4.000 + regressao logistica)
    - Calibrador isotonico das probabilidades
    - Perfil historico de orgaos (JSON)
    - SHAP TreeExplainer (construido no runtime a partir do Random Forest)
    - Encoders (UF e tipo), scaler, metricas e rotulos das features

Uso:
    from models.model_loader import get_random_forest, get_metricas
    rf = get_random_forest()
    metricas = get_metricas()
"""

import json
import pickle
from pathlib import Path

SAVED_DIR = Path(__file__).resolve().parent / "saved"

_cache = {}


def _carregar_pickle(nome):
    """Carrega um arquivo pickle do diretorio saved/ com cache."""
    if nome not in _cache:
        path = SAVED_DIR / nome
        if path.exists():
            with open(path, "rb") as f:
                _cache[nome] = pickle.load(f)
        else:
            _cache[nome] = None
    return _cache[nome]


def get_vectorizer():
    """TF-IDF treinado em 15.000 objetos do PNCP (500 features)."""
    return _carregar_pickle("tfidf_vectorizer.pkl")


def get_isolation_forest():
    """Isolation Forest (100 arvores, contamination=0.1)."""
    return _carregar_pickle("isolation_forest.pkl")


def get_random_forest():
    """RandomForestClassifier de producao (120 arvores, 33 features)."""
    return _carregar_pickle("random_forest.pkl")


def get_text_risk_model():
    """Modelo de risco textual: dicionario com 'vectorizer' e 'model'."""
    return _carregar_pickle("text_risk_model.pkl")


def get_calibrador():
    """IsotonicRegression ajustada nas probabilidades out-of-fold."""
    return _carregar_pickle("calibracao.pkl")


def get_encoder_uf():
    """OrdinalEncoder para UF (handle_unknown='use_encoded_value')."""
    return _carregar_pickle("encoder_uf.pkl") or _carregar_pickle("label_encoder_uf.pkl")


def get_encoder_tipo():
    """OrdinalEncoder para tipo de contrato (use_encoded_value=-1)."""
    return _carregar_pickle("encoder_tipo.pkl") or _carregar_pickle("label_encoder_tipo.pkl")


# Aliases para compatibilidade reversa
get_label_encoder_uf = get_encoder_uf
get_label_encoder_tipo = get_encoder_tipo


def get_feature_columns():
    """Lista ordenada das features usadas pelo Random Forest."""
    return _carregar_pickle("feature_columns.pkl")


def get_feature_labels():
    """Dicionario feature -> rotulo legivel para a interface."""
    path = SAVED_DIR / "feature_labels.json"
    if path.exists():
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (OSError, ValueError):
            return {}
    return {}


def get_orgao_profile():
    """Perfil historico por orgao: {'global': {...}, 'orgaos': {...}}."""
    path = SAVED_DIR / "orgao_profile.json"
    if path.exists():
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (OSError, ValueError):
            return {"global": {}, "orgaos": {}}
    return {"global": {}, "orgaos": {}}


def get_shap_explainer():
    """SHAP TreeExplainer, construido sob demanda a partir do Random Forest.

    A serializacao do explainer era o maior artefato do deploy (~34 MB) e
    nao trazia ganho: o explainer e uma leitura da propria floresta. Construir
    no primeiro uso reduz o pacote e mantem a explicacao identica.
    """
    if "shap_explainer" not in _cache:
        rf = get_random_forest()
        if rf is None:
            _cache["shap_explainer"] = None
        else:
            try:
                import shap
                _cache["shap_explainer"] = shap.TreeExplainer(rf)
            except Exception:
                _cache["shap_explainer"] = None
    return _cache["shap_explainer"]


def get_shap_background():
    """Amostra escalada usada como referencia das figuras SHAP."""
    return _carregar_pickle("shap_background.pkl")


def get_shap_values_sample():
    """Matriz SHAP de exemplo (300 amostras x features)."""
    return _carregar_pickle("shap_values_sample.pkl")


def get_shap_feature_values():
    """Valores escalados das features usadas na matriz SHAP de exemplo."""
    return _carregar_pickle("shap_feature_values.pkl")


def get_metricas():
    """Metricas de treinamento como dicionario."""
    path = SAVED_DIR / "metricas.json"
    if path.exists():
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def get_scaler():
    """StandardScaler usado para normalizar as features."""
    return _carregar_pickle("scaler.pkl")


def modelos_disponiveis():
    """Verifica quais modelos estao disponiveis no diretorio saved/."""
    return {
        "tfidf_vectorizer": (SAVED_DIR / "tfidf_vectorizer.pkl").exists(),
        "isolation_forest": (SAVED_DIR / "isolation_forest.pkl").exists(),
        "random_forest": (SAVED_DIR / "random_forest.pkl").exists(),
        "text_risk_model": (SAVED_DIR / "text_risk_model.pkl").exists(),
        "calibracao": (SAVED_DIR / "calibracao.pkl").exists(),
        "orgao_profile": (SAVED_DIR / "orgao_profile.json").exists(),
        "metricas": (SAVED_DIR / "metricas.json").exists(),
    }


def limpar_cache():
    """Limpa o cache de modelos, forcando recarregamento na proxima chamada."""
    _cache.clear()
