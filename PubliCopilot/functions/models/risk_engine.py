"""
Motor de avaliacao de risco contratual com Random Forest, calibracao e SHAP.

Pipeline (v3.4):
    1. Cláusulas por regex (16 padrões da Lei 14.133/2021)
    2. Lacunas contratuais e score heurístico (0-100)
    3. Features do objeto (texto, léxico, complexidade)
    4. Risco textual (TF-IDF + regressão logística)
    5. Isolation Forest sobre o objeto (atipicidade)
    6. Perfil histórico do órgão (somente contratos anteriores no treino)
    7. Random Forest com 33 features
    8. Calibração isotônica da probabilidade
    9. SHAP assinado + contrafactuais normativos

O alvo é o evento adverso observável do PNCP: aditivo de valor
(valorAcumulado > valorGlobal * 1.10) ou múltiplas retificações
(numeroRetificacao >= 2). A base tem 2,5% de positivos.

References:
    PNCP (2021-2024), 611.896 contratos deduplicados.
    Lundberg & Lee (2017), SHAP.
    Williamson (1985), The Economic Institutions of Capitalism.
    Lei 14.133/2021.
"""

import logging
import unicodedata
from datetime import datetime

import numpy as np
import pandas as pd

from models.feature_utils import (
    chave_orgao, extrair_objeto, features_texto, rotulo_feature,
)
from models.model_loader import (
    get_calibrador, get_encoder_tipo, get_encoder_uf, get_feature_columns,
    get_feature_labels, get_metricas, get_orgao_profile, get_random_forest,
    get_scaler, get_shap_background, get_shap_explainer, get_text_risk_model,
)
from models.preprocessor import calcular_score, detectar_lacunas, extrair_clausulas

logger = logging.getLogger(__name__)

# Features que fazem sentido em um contrafactual do próprio documento.
# Perfil do órgão e anomalia textual não são "ajustáveis" pelo redator.
FEATURES_CONTRAFACTUAIS = {
    "valor_log", "vigencia_log", "complexidade_lexica", "score_tecnico",
    "objeto_palavras", "risco_textual", "tipo_encoded", "uf_encoded",
    "interacao_if_valor", "interacao_if_vigencia", "pct_numeros",
    "valor_por_dia_log", "valor_por_palavra_log", "kw_risco",
    "kw_juridico", "kw_tecnico", "kw_urgencia", "kw_dispensa",
}

_PERFIL_CACHE = None
_LOOKUP_CACHE = {}


def _shap_pct(feature, metricas=None):
    """Percentual de importancia SHAP da feature, lido de metricas.json."""
    if metricas is None:
        try:
            metricas = get_metricas()
        except Exception:
            metricas = {}
    shap = (metricas or {}).get("feature_importance_shap") or {}
    valor = shap.get(feature)
    if valor is None:
        return "n/d"
    return f"{valor:.2f}".replace(".", ",")


def _codificar_categoria(encoder, valor, padrao=0):
    """Codifica um valor categorico usando o encoder treinado.

    O encoder foi treinado com as strings literais do PNCP (ex.: 'Contrato
    (termo inicial)'), portanto a comparacao precisa tolerar diferencas de
    caixa e espacos.
    """
    if encoder is None or valor is None:
        return padrao
    texto = str(valor).strip()
    if not texto:
        return padrao
    try:
        codigo = int(encoder.transform([[texto]])[0][0])
    except Exception:
        codigo = None
    if codigo is not None and codigo >= 0:
        return codigo
    try:
        categorias = list(encoder.categories_[0])
    except Exception:
        return codigo if codigo is not None else padrao
    alvo = texto.lower()
    for i, categoria in enumerate(categorias):
        if str(categoria).strip().lower() == alvo:
            return i
    return codigo if codigo is not None else padrao


def _perfil_orgao(nome):
    """Perfil historico do orgao com correspondencia tolerante a acentos."""
    global _PERFIL_CACHE
    if _PERFIL_CACHE is None:
        _PERFIL_CACHE = get_orgao_profile() or {}
    perfil = _PERFIL_CACHE
    global_stats = perfil.get("global") or {}
    orgaos = perfil.get("orgaos") or {}
    chave = chave_orgao(nome) if nome else ""

    if chave in _LOOKUP_CACHE:
        return _LOOKUP_CACHE[chave]

    info = orgaos.get(chave)
    if info is None and chave:
        import difflib
        candidatos = difflib.get_close_matches(
            chave, list(orgaos.keys()), n=1, cutoff=0.82
        )
        if candidatos:
            info = orgaos[candidatos[0]]

    if info is None:
        resultado = {
            "nome": None,
            "n": 0,
            "taxa_evento": float(global_stats.get("taxa_evento", 0.025)),
            "valor_medio": float(global_stats.get("valor_medio", 10000)),
            "reconhecido": False,
        }
    else:
        resultado = {
            "nome": info.get("nome"),
            "n": int(info.get("n", 0)),
            "taxa_evento": float(info.get("taxa_evento", 0.025)),
            "valor_medio": float(info.get("valor_medio", 10000)),
            "reconhecido": True,
        }
    _LOOKUP_CACHE[chave] = resultado
    return resultado


def _risco_textual(objeto):
    """Probabilidade do modelo textual (TF-IDF + regressao logistica)."""
    modelo = get_text_risk_model()
    if not modelo:
        return 0.0
    try:
        vetor = modelo["vectorizer"].transform([objeto])
        return float(modelo["model"].predict_proba(vetor)[0][1])
    except Exception as exc:
        logger.warning("Falha no risco textual: %s", exc)
        return 0.0


_STOPWORDS = {
    "para", "com", "dos", "das", "que", "uma", "por", "ser", "como",
    "mais", "nos", "nas", "pelo", "pela", "aos", "das", "art", "lei",
}


def _termos_risco(objeto, limite=8):
    """Termos do objeto que mais empurraram o risco textual para cima.

    É uma leitura local do coeficiente da regressão logística: tf-idf do
    termo no documento × peso aprendido. Não substitui o SHAP do Random
    Forest; serve para o usuário ver *o que no texto* chamou atenção.
    """
    modelo = get_text_risk_model()
    if not modelo:
        return []
    try:
        vetor = modelo["vectorizer"]
        matriz = vetor.transform([objeto])
        nomes = vetor.get_feature_names_out()
        coeficientes = modelo["model"].coef_[0]
        contribuicoes = matriz.toarray()[0] * coeficientes
        ordem = np.argsort(contribuicoes)[::-1]
        termos = []
        for i in ordem:
            termo = str(nomes[i])
            if contribuicoes[i] <= 0:
                break
            if len(termo) < 4 or termo in _STOPWORDS:
                continue
            termos.append({
                "termo": termo,
                "contribuicao": round(float(contribuicoes[i]), 4),
            })
            if len(termos) >= limite:
                break
        return termos
    except Exception as exc:
        logger.warning("Falha nos termos de risco: %s", exc)
        return []


def _extrair_features_ml(texto, metadados=None):
    """Extrai as 33 features do modelo a partir do texto e dos metadados."""
    if metadados is None:
        metadados = {}

    objeto = extrair_objeto(texto)
    features = features_texto(objeto)

    valor = metadados.get("valor", 10000)
    if valor is None or valor <= 0:
        valor = 10000
    vigencia = metadados.get("vigencia_dias", 365)
    if vigencia is None or vigencia <= 0:
        vigencia = 365

    features["valor_log"] = float(np.log1p(valor))
    features["vigencia_log"] = float(np.log1p(vigencia))
    features["valor_por_dia_log"] = float(np.log1p(valor / vigencia))
    features["valor_por_palavra_log"] = float(np.log1p(
        valor / max(1, features.get("objeto_palavras", 1))
    ))

    uf = str(metadados.get("uf", "BR")).strip().upper()[:2]
    tipo = str(metadados.get("tipo", "desconhecido")).strip()
    features["uf_encoded"] = _codificar_categoria(get_encoder_uf(), uf)
    features["tipo_encoded"] = _codificar_categoria(get_encoder_tipo(), tipo)

    features["risco_textual"] = _risco_textual(objeto)

    perfil = _perfil_orgao(metadados.get("orgao"))
    n_orgao = perfil["n"]
    valor_medio = perfil["valor_medio"]
    features["orgao_n_log"] = float(np.log1p(n_orgao))
    features["orgao_eventos_prior"] = float(perfil["taxa_evento"])
    features["orgao_valor_medio_prior"] = float(valor_medio)
    features["valor_vs_orgao_log"] = float(np.log1p(valor / max(1.0, valor_medio)))

    metricas = get_metricas() or {}
    ano_max = int(metricas.get("ano_max_treino", 2024))
    try:
        ano = int(metadados.get("ano") or datetime.now().year)
    except (TypeError, ValueError):
        ano = datetime.now().year
    features["ano"] = float(min(max(ano, 2021), ano_max))

    # Preenchidas depois da chamada ao Isolation Forest.
    features["if_anomaly_score"] = 0.0
    features["if_is_anomaly"] = 0
    features["interacao_if_valor"] = 0.0
    features["interacao_if_vigencia"] = 0.0
    return features


def _gerar_contrafactual(feature_nome, valor_atual, shap_peso, feature_cols,
                         rf_model, X_base, scaler):
    """Gera explicacao contrafactual para uma feature ajustavel."""
    if feature_nome not in FEATURES_CONTRAFACTUAIS:
        return None
    try:
        idx = feature_cols.index(feature_nome)
        X_mod = X_base.copy()
        atual = float(X_base.iloc[0, idx])
        background = get_shap_background()
        if background is not None and feature_nome in background.columns:
            # Leva a feature ao decil inferior observado no treino. E uma
            # intervencao mais realista do que subtrair 1 desvio padrao.
            alvo = float(background[feature_nome].quantile(0.10))
            if atual <= alvo:
                return None
            X_mod.iloc[0, idx] = alvo
        else:
            X_mod.iloc[0, idx] = atual - 1.0
        proba_original = rf_model.predict_proba(X_base)[0][1]
        proba_modificada = rf_model.predict_proba(X_mod)[0][1]
        delta = proba_original - proba_modificada
        if abs(delta) < 0.002:
            return None
    except Exception as exc:
        logger.error("Falha ao gerar contrafactual para %s: %s", feature_nome, exc)
        return None

    TRADUCAO_JURIDICA = {
        "vigencia_log": (
            "duração prevista do contrato (vigência)",
            "a alteração da vigência para prazos recomendados de mercado atende ao "
            "princípio do planejamento e eficiência (Art. 5º, Lei 14.133/2021).",
        ),
        "valor_log": (
            "valor estimado do contrato",
            "o parcelamento do objeto (Art. 40, § 2º) ou o redimensionamento do "
            "escopo pode reenquadrar a contratação em faixas de menor complexidade.",
        ),
        "valor_por_dia_log": (
            "valor por dia de vigência",
            "a revisão da relação entre valor e prazo evita concentração de "
            "execução e facilita a fiscalização contratual.",
        ),
        "valor_por_palavra_log": (
            "valor frente ao detalhamento do objeto",
            "o detalhamento proporcional do objeto reduz a assimetria "
            "informacional ex-ante.",
        ),
        "complexidade_lexica": (
            "densidade de termos técnicos no objeto",
            "a simplificação descritiva reduz a ambiguidade informacional, "
            "ampliando a participação de proponentes (Art. 5º, Lei 14.133/2021).",
        ),
        "score_tecnico": (
            "termos de tecnologia/inovação no objeto",
            "a especificação clara de termos técnicos e métricas objetivas de "
            "entrega afasta riscos de inexecução (Art. 6º, XXIII).",
        ),
        "objeto_palavras": (
            "detalhamento da descrição do objeto",
            "a expansão do detalhamento descritivo reduz a assimetria "
            "informacional ex-ante.",
        ),
        "risco_textual": (
            "redação do objeto que mais se associa a eventos adversos",
            "a revisão da redação do objeto, aproximando-a dos padrões do PNCP, "
            "reduz o risco textual estimado.",
        ),
        "pct_numeros": (
            "densidade de números no objeto",
            "a padronização de quantitativos e unidades de medida reduz "
            "ambiguidades de execução.",
        ),
        "interacao_if_valor": (
            "atipicidade textual associada ao valor",
            "a audiência pública ex-ante para grandes vultos com objetos "
            "complexos resguarda a legalidade (Art. 21).",
        ),
        "interacao_if_vigencia": (
            "atipicidade textual associada à vigência",
            "SLAs e garantias claras atenuam riscos de vigências prolongadas "
            "(Art. 96).",
        ),
        "kw_risco": (
            "termos de risco contratual (multa, rescisão, glosa)",
            "a clareza sobre sanções e hipóteses de rescisão reduz litígios "
            "ex-post (Art. 156 e Art. 137).",
        ),
    }
    if feature_nome not in TRADUCAO_JURIDICA:
        return None
    nome_traduzido, mitigacao_texto = TRADUCAO_JURIDICA[feature_nome]
    direcao = "reduziria" if delta > 0 else "aumentaria"
    return (
        f"Para mitigar o risco associado ao '{nome_traduzido}' "
        f"(risco atual: {proba_original*100:.1f}%), {mitigacao_texto} "
        f"Levar esse fator ao decil inferior observado no PNCP {direcao} o risco "
        f"estimado para {proba_modificada*100:.1f}% "
        f"(delta: {abs(delta)*100:.1f} pp)."
    )


def analisar_risco_contratual(texto, metadados=None):
    """Analisa o risco contratual de um texto de minuta/edital."""
    clausulas = extrair_clausulas(texto)
    lacunas = detectar_lacunas(texto)
    score = calcular_score(clausulas, lacunas)

    rf = get_random_forest()
    feature_cols = get_feature_columns()
    metricas = get_metricas() or {}
    explainer = get_shap_explainer()
    calibrador = get_calibrador()
    labels = get_feature_labels() or {}

    rf_proba_bruto = None
    rf_proba = None
    rf_score = None
    shap_features = []
    contrafactuais = []
    orgao_perfil = _perfil_orgao((metadados or {}).get("orgao"))
    termos_risco = []

    if rf is not None and feature_cols is not None:
        try:
            features_dict = _extrair_features_ml(texto, metadados)

            from models.anomaly_detector import detectar_anomalia
            anomalia = detectar_anomalia(texto)
            features_dict["if_anomaly_score"] = anomalia.get(
                "score_raw", anomalia.get("score_anomalia", 0)
            )
            features_dict["if_is_anomaly"] = 1 if anomalia.get("is_anomalia") else 0
            features_dict["interacao_if_valor"] = (
                features_dict["if_anomaly_score"] * features_dict["valor_log"]
            )
            features_dict["interacao_if_vigencia"] = (
                features_dict["if_anomaly_score"] * features_dict["vigencia_log"]
            )

            features_df = pd.DataFrame([features_dict])
            available_cols = [c for c in feature_cols if c in features_df.columns]
            features_df = features_df[available_cols].fillna(0)

            scaler = get_scaler()
            if scaler is not None:
                features_scaled = pd.DataFrame(
                    scaler.transform(features_df[available_cols]),
                    columns=available_cols, index=features_df.index,
                )
            else:
                features_scaled = features_df

            rf_proba_bruto = float(
                rf.predict_proba(features_scaled[available_cols])[0][1]
            )
            if calibrador is not None:
                try:
                    rf_proba = float(np.clip(
                        calibrador.predict([rf_proba_bruto])[0], 0.0, 1.0
                    ))
                except Exception:
                    rf_proba = rf_proba_bruto
            else:
                rf_proba = rf_proba_bruto

            limiar = float(metricas.get("limiar_operacional", 0.5))
            rf_score = int(rf_proba >= limiar)

            if explainer is not None:
                try:
                    shap_vals = explainer.shap_values(
                        features_scaled[available_cols]
                    )
                    if isinstance(shap_vals, list):
                        shap_vals = shap_vals[1]
                    if getattr(shap_vals, "ndim", 2) == 3:
                        shap_vals = shap_vals[:, :, 1]
                    shap_vals = shap_vals[0]

                    for i, col in enumerate(available_cols):
                        if i >= len(shap_vals):
                            continue
                        contribuicao = float(shap_vals[i])
                        shap_features.append({
                            "feature": col,
                            "rotulo": labels.get(col) or rotulo_feature(col),
                            "peso": round(abs(contribuicao), 4),
                            "contribuicao": round(contribuicao, 4),
                            "valor": round(float(features_df[col].iloc[0]), 4),
                            "direcao": "aumenta" if contribuicao > 0 else "reduz",
                        })
                    shap_features.sort(key=lambda x: x["peso"], reverse=True)

                    for item in shap_features[:5]:
                        cf = _gerar_contrafactual(
                            item["feature"], item["valor"], item["peso"],
                            available_cols, rf, features_scaled[available_cols],
                            scaler,
                        )
                        if cf:
                            contrafactuais.append({
                                "feature": item["feature"],
                                "peso": item["peso"],
                                "contrafactual": cf,
                            })
                except Exception as exc:
                    logger.error("Falha na extracao SHAP: %s", exc)

            termos_risco = _termos_risco(extrair_objeto(texto))
        except Exception as exc:
            logger.error("Falha no pipeline ML: %s", exc)
            rf_proba = None

    if not shap_features:
        importancias = metricas.get("feature_importance_shap") or {}
        shap_features = [
            {
                "feature": k,
                "rotulo": labels.get(k) or rotulo_feature(k),
                "peso": round(float(v) / 100, 4),
                "contribuicao": None,
                "valor": None,
                "direcao": None,
            }
            for k, v in sorted(importancias.items(), key=lambda x: -x[1])
        ]

    limiar_op = float(metricas.get("limiar_operacional", 0.5))
    limiar_alto = float(metricas.get("limiar_alto", 0.75))
    limiar_baixo = float(metricas.get("limiar_baixo", 0.25))

    risco_ml = None
    if rf_proba is not None:
        if rf_proba >= limiar_alto:
            risco_ml = "alto"
        elif rf_proba >= limiar_baixo:
            risco_ml = "medio"
        else:
            risco_ml = "baixo"

    classificacao = "adequado" if score >= 70 else ("alerta" if score >= 50 else "critico")

    return {
        "score": score,
        "classificacao": classificacao,
        "clausulas_encontradas": clausulas,
        "lacunas": lacunas,
        "features_shap": shap_features[:12],
        "termos_risco": termos_risco,
        "contrafactuais": contrafactuais,
        "total_palavras": len(texto.split()),
        "total_linhas": len(texto.split("\n")),
        "rf_score": rf_score,
        "rf_proba": round(float(rf_proba), 4) if rf_proba is not None else None,
        "rf_proba_bruto": (
            round(float(rf_proba_bruto), 4) if rf_proba_bruto is not None else None
        ),
        "risco_ml": risco_ml,
        "limiares": {
            "operacional": round(limiar_op, 4),
            "alto": round(limiar_alto, 4),
            "baixo": round(limiar_baixo, 4),
        },
        "orgao_perfil": orgao_perfil,
        "metricas_treino": {
            "versao_modelo": metricas.get("versao_modelo"),
            "acuracia": metricas.get("acuracia"),
            "auc_roc": metricas.get("auc_roc"),
            "pr_auc": metricas.get("pr_auc"),
            "f1_score": metricas.get("f1_score"),
            "precisao": metricas.get("precisao"),
            "recall": metricas.get("recall"),
            "brier_calibrado": metricas.get("brier_calibrado"),
            "n_features": metricas.get("n_features"),
            "limiar_operacional": limiar_op,
        },
        "target_definicao": metricas.get("target_definicao"),
        "modelo_treinado": rf is not None,
    }


def gerar_recomendacoes(lacunas, clausulas, shap_features=None):
    """Gera recomendacoes hibridas: SHAP-driven + lacunas de regex."""
    recomendacoes = []
    if shap_features:
        TRADUCAO_REC = {
            "vigencia_log": (
                "A duração do contrato influi diretamente no perfil de risco. "
                "Considere readequar a vigência conforme o princípio da eficiência.",
                "Art. 5º da Lei 14.133/2021 e evidência estatística (SHAP: {SHAP_PCT}%).",
            ),
            "valor_log": (
                "O valor estimado impacta a complexidade de fiscalização e o risco "
                "de retificações. Assegure ampla pesquisa mercadológica.",
                "Art. 23 da Lei 14.133/2021 e evidência estatística (SHAP: {SHAP_PCT}%).",
            ),
            "valor_por_dia_log": (
                "A relação entre valor e prazo concentra execução e fiscalização. "
                "Revise o cronograma físico-financeiro.",
                "Art. 5º da Lei 14.133/2021 e evidência estatística (SHAP: {SHAP_PCT}%).",
            ),
            "complexidade_lexica": (
                "A densidade de termos técnicos pode elevar a assimetria "
                "informacional. Simplifique a redação do objeto.",
                "Art. 5º da Lei 14.133/2021 e evidência estatística (SHAP: {SHAP_PCT}%).",
            ),
            "risco_textual": (
                "A redação do objeto está próxima de padrões associados a eventos "
                "adversos. Revise termos e padronize a descrição.",
                "Evidência textual do PNCP (SHAP: {SHAP_PCT}%).",
            ),
            "score_tecnico": (
                "O objeto possui menção difusa a termos técnicos ou de inovação. "
                "Defina especificações objetivas.",
                "Art. 6º, XXIII da Lei 14.133/2021 (SHAP: {SHAP_PCT}%).",
            ),
            "objeto_palavras": (
                "Descrição sucinta amplia ambiguidades. Detalhe critérios de "
                "aceitabilidade do objeto.",
                "Art. 40 da Lei 14.133/2021 (SHAP: {SHAP_PCT}%).",
            ),
            "orgao_eventos_prior": (
                "O histórico do órgão concentra eventos adversos. Reforce a "
                "fiscalização contratual e o registro de ocorrências.",
                "Evidência histórica do PNCP (SHAP: {SHAP_PCT}%).",
            ),
            "interacao_if_valor": (
                "A atipicidade semântica associada ao valor exige justificativa "
                "detalhada e, quando cabível, audiência pública.",
                "Art. 21 da Lei 14.133/2021 (SHAP: {SHAP_PCT}%).",
            ),
            "interacao_if_vigencia": (
                "A atipicidade textual associada à vigência estendida indica risco "
                "de desalinhamento. Reforce SLAs e penalidades.",
                "Teoria dos Custos de Transação (Williamson, 1985) (SHAP: {SHAP_PCT}%).",
            ),
        }
        # Só recomendamos o que efetivamente empurrou o risco para cima.
        # Ordenar por peso absoluto produzia recomendações contraditórias
        # (ex.: "o histórico do órgão concentra eventos" quando a taxa é 0).
        candidatos = [
            sf for sf in shap_features
            if (sf.get("contribuicao") is None or sf.get("contribuicao") > 0)
        ]
        for sf in sorted(candidatos, key=lambda x: x.get("peso", 0), reverse=True)[:4]:
            nome = sf.get("feature")
            if nome in TRADUCAO_REC:
                texto, fundamento = TRADUCAO_REC[nome]
                recomendacoes.append({
                    "tipo": "IMPORTANTE",
                    "texto": texto,
                    "fundamento": fundamento.replace(
                        "{SHAP_PCT}", _shap_pct(nome)
                    ),
                })

    nomes = [l["item"] for l in lacunas]
    if "Clausula de Garantia" in nomes:
        recomendacoes.append({
            "tipo": "CRITICA",
            "texto": "Adicionar cláusula de garantia contratual (5%) para proteção do erário.",
            "fundamento": "Art. 96 da Lei 14.133/2021. Reduz risco de hold-up (Williamson, 1985).",
        })
    if "Confidencialidade/LGPD" in nomes:
        recomendacoes.append({
            "tipo": "CRITICA",
            "texto": "Incluir cláusula de confidencialidade e tratamento de dados conforme LGPD.",
            "fundamento": "Art. 6 da LGPD. Proteção de dados pessoais em contratos administrativos.",
        })
    if "Rescisao Contratual" in nomes:
        recomendacoes.append({
            "tipo": "CRITICA",
            "texto": "Detalhar condições de rescisão unilateral e consequências.",
            "fundamento": "Art. 137 da Lei 14.133/2021. Segurança jurídica para ambas as partes.",
        })
    if "Propriedade Intelectual" in nomes:
        recomendacoes.append({
            "tipo": "IMPORTANTE",
            "texto": "Definir titularidade do código-fonte e propriedade intelectual.",
            "fundamento": "Art. 9 do Marco Legal das Startups (LC 182/2021).",
        })
    if "Niveis de Servico (SLA)" in nomes:
        recomendacoes.append({
            "tipo": "IMPORTANTE",
            "texto": "Especificar métricas de desempenho (KPIs) com valores-alvo e glosas.",
            "fundamento": "Reduz custos de monitoramento ex-post (Teoria da Agência).",
        })
    if "Inovacao/Marco Startups" in nomes:
        recomendacoes.append({
            "tipo": "MELHORIA",
            "texto": "Incluir cláusula de transferência tecnológica ao término do contrato.",
            "fundamento": "Art. 13 da LC 182/2021. Evita lock-in tecnológico.",
        })
    if "Sustentabilidade" in nomes:
        recomendacoes.append({
            "tipo": "MELHORIA",
            "texto": "Incluir critérios de sustentabilidade conforme Art. 5 da Lei 14.133/2021.",
            "fundamento": "Art. 5 da Lei 14.133/2021. ODS 12 - Agenda 2030 da ONU.",
        })
    if "objeto" not in clausulas:
        recomendacoes.append({
            "tipo": "CRITICA",
            "texto": "Definir o objeto da contratação de forma clara e detalhada.",
            "fundamento": "Art. 6, XXIII da Lei 14.133/2021.",
        })
    return recomendacoes
