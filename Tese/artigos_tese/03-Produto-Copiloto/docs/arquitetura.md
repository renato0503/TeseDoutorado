# Arquitetura do Copiloto (Design Science Research)

Este documento detalha o *pipeline* de dados e as engrenagens algoritmicas do Copiloto, fundamentado nas entregas academicas do Doutorado na Fucape Business School.

**Ultima atualizacao:** 02/11/2026 (alinhamento as metricas de producao de 26/10/2026)

---

## 1. Visao Geral do Sistema

O sistema e construido sobre tres pilares de inteligencia:

1. **NLP Engine (Vetorizacao):** Transforma textos juridicos (editais/minutas) em features numericas via TF-IDF (500 features) e engenharia de features (11 variaveis: textuais, estruturais e interacoes com o IF).

2. **Motor de Anomalia (Nao Supervisionado):** Utiliza `Isolation Forest` (100 arvores, contamination=0.1) treinado na matriz TF-IDF de 15.000 objetos de contratos do PNCP. Identifica padroes atipicos que podem indicar direcionamento ou redacao irregular.

3. **Motor Preditivo (Supervisionado):** Utiliza `Random Forest` (120 arvores, max_depth=20) treinado em 100.000 contratos do PNCP com 11 features. Prediz o risco de fracasso contratual com 92.62% de acuracia, AUC-ROC de 93.10% e F1-Score de 31.27% (2.48% de positivos).

## 2. Explainable AI (XAI) - O Diferencial

Modelos preditivos tradicionais retornam apenas um valor final (ex: "78% de risco"). No setor publico brasileiro, isso fere o principio da Motivacao. 
Por isso, a saida do Random Forest e interceptada pela biblioteca **SHAP (SHapley Additive exPlanations)**.

### Fluxo de Execucao SHAP:
- O `TreeExplainer` do SHAP calcula a contribuicao marginal de cada feature.
- As features com maior impacto SHAP sao destacadas no grafico de barras.
- O usuario visualiza quais caracteristicas do texto mais contribuiram para o score de risco.
- Explicacoes textuais em portugues traduzem os valores SHAP para linguagem acessivel.

### Features Utilizadas (Random Forest) - v3.4 (32 features):
| # | Feature | SHAP (%) | Descricao |
|---|---------|----------|-----------|
| 1 | `uf_encoded` | 22.47% | Unidade Federativa (27 estados) |
| 2 | `tipo_encoded` | 22.15% | Tipo de contrato (Empenho, Contrato, etc.) |
| 3 | `vigencia_log` | 14.36% | Log natural da duracao do contrato (dias) |
| 4 | `interacao_if_vigencia` | 9.72% | Interacao IF score x vigencia (modulacao de risco) |
| 5 | `valor_log` | 7.72% | Log natural do valor global do contrato |
| 6 | `interacao_if_valor` | 6.44% | Interacao IF score x valor (modulacao de risco) |
| 7 | `if_anomaly_score` | 5.86% | Escore de atipicidade do Isolation Forest |
| 8 | `objeto_palavras` | 5.81% | Numero total de palavras no objeto |
| 9 | `complexidade_lexica` | 4.34% | Razao entre palavras unicas e total |
| 10 | `if_is_anomaly` | 0.77% | Indicador binario de atipicidade |
| 11 | `score_tecnico` | 0.35% | Contagem de termos tecnicos (tecnologia, software, etc.) |

## 3. Integracao de Dados (PNCP)

A ferramenta foi treinada utilizando a base censitaria do PNCP (Portal Nacional de Contratacoes Publicas):

| Metrica | Valor |
|---------|-------|
| Contratos totais | 614.281 |
| Periodo | Set/2021 - Ago/2024 |
| Amostra de treino | 100.000 |
| Compras complexas (filtro NLP) | 8.059 (1,31%) |
| Positivos (evento adverso) | 2.48% |

### Pipeline de Dados:
```
PNCP Raw (CSV/JSON)
    -> consolidar_dados_pncp.py (614.281 contratos)
    -> identificar_compras_complexas.py (NLP: 8.059 complexas)
    -> enriquecer_cnpjs_apis.py (BrasilAPI: 200 CNPJs + proxies orgaos)
    -> train_models.py (TF-IDF + Isolation Forest + Random Forest + SHAP)
    -> model_loader.py (cache em memoria)
    -> Streamlit app (inferencia em tempo real)
```

## 4. Metodo Cientifico (Design Science Research)

O desenvolvimento segue o framework DSR de Peffers et al. (2007):

1. **Identificacao do Problema:** Assimetria informacional em compras complexas (inovacao, TI, ESG).
2. **Objetivos da Solucao:** Ferramenta XAI que audita editais e explica riscos.
3. **Design e Desenvolvimento:** MVP Streamlit com modelos Scikit-Learn + SHAP.
4. **Demonstracao:** App funcional com 2 modulos e dados reais do PNCP.
5. **Avaliacao:** Metricas honestas de acuracia (92.62%), AUC (93.10%) e F1 (31.27%), validadas por cross-validation (92.58%).
6. **Comunicacao:** Artigos academicos, repositorio GitHub, defesa de tese.

## 5. Estrutura do Codigo

```
Tese/artigos_tese/03-Produto-Copiloto/
├── app/
│   ├── app.py                     # Home: metricas, status modelos, navegacao
│   └── pages/
│       ├── 01_Avaliacao.py        # Modulo 1: analise com ML real
│       └── 02_Geracao.py          # Modulo 2: geracao de minutas XAI
├── models/
│   ├── preprocessor.py            # NLP: regex (16 padroes), TF-IDF, lacunas
│   ├── risk_engine.py             # Random Forest + SHAP + fallback
│   ├── anomaly_detector.py        # Isolation Forest + fallback
│   ├── xai_explainer.py           # Templates XAI (16 referencias)
│   ├── model_loader.py            # Cache singleton de modelos
│   ├── train_models.py            # Script de treinamento
│   └── saved/                     # Modelos treinados (.pkl + .json)
├── docs/
│   ├── arquitetura.md             # Este documento
│   ├── screencast_roteiro.md      # Roteiro para gravacao da demo
│   ├── slides_outline.md          # Estrutura dos slides de defesa
│   └── guia_banca.md              # Guia de uso para banca examinadora
├── requirements.txt
└── README.md
```

## 6. Deploy e Infraestrutura

O produto esta deployado no Firebase (Hosting + Cloud Functions + Firestore + Authentication):

- Frontend: `PubliCopilot/public/` (modulos de avaliacao, geracao e dashboard admin)
- Backend: `PubliCopilot/functions/` — Cloud Function `analisar_minuta` (Python 3.11, 512MB/420s)
- URL publica: `https://publicopiloto.web.app`
- Deploy: `cd PubliCopilot && firebase deploy`

> Nota: a versao Streamlit (`streamlit run app/app.py`) permanece como referencia academica no repositorio, mas a producao oficial e 100% Firebase.

## 7. Stack Tecnologico

| Camada | Tecnologia | Versao |
|--------|-----------|--------|
| Frontend | HTML/CSS/JS (Firebase Hosting) | — |
| Backend | Cloud Functions (Python) | 3.11 |
| ML Engine | Scikit-Learn | ==1.9.1 |
| XAI | SHAP | ==0.49.1 |
| IA Generativa | DeepSeek (gerador principal) + NVIDIA nemotron-3.5-bolt (fallback) | — |
| Dados | Pandas, NumPy | >=2.0.0, >=1.24.0 |
| Auth | Firebase Authentication + RBAC | — |
| Banco | Firestore | — |
| Infra | Firebase (Hosting/Functions/Blaze) | — |

## 8. Referencias Academicas

- Williamson, O. E. (1985). *The Economic Institutions of Capitalism*.
- Jensen, M. C., & Meckling, W. H. (1976). Theory of the firm.
- Peffers, K. et al. (2007). A design science research methodology.
- Lundberg, S. M., & Lee, S. I. (2017). A unified approach to interpreting model predictions (SHAP).
- Liu, F. T., Ting, K. M., & Zhou, Z. H. (2008). Isolation Forest.
- Mazzucato, M. (2014). *The Entrepreneurial State*.
- Lei 14.133/2021. Nova Lei de Licitacoes e Contratos Administrativos.
- Lei Complementar 182/2021. Marco Legal das Startups.
- Lei 13.709/2018. Lei Geral de Protecao de Dados (LGPD).

---

*Para metricas detalhadas, execute `python models/train_models.py`.*
*Para rodar o app: `streamlit run app/app.py`*
