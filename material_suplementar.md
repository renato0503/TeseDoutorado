# MATERIAL SUPLEMENTAR

**Última atualização:** 26/10/2026

Para garantir a total transparência e a reprodutibilidade empírica desta pesquisa, os dados consolidados, os códigos de programação e o artefato de software encontram-se disponibilizados publicamente.

## 1. Base de dados utilizada

O arquivo contendo a base de dados tratada e consolidada (após auditoria e saneamento), efetivamente carregada no ambiente de execução, pode ser acessado na íntegra através do seguinte link:

**https://raw.githubusercontent.com/renato0503/TeseDoutorado/main/Base_de_Dados_e_APIs/Raw_Data/Artigos_Quanti/18_Compliance_Algoritmico/dados_pncp_2024.csv**

A base de dados original foi obtida a partir do Portal Nacional de Contratações Públicas (PNCP) via repositório governamental dados.gov.br, referente ao exercício financeiro de 2024. Após saneamento — remoção de outliers extremos (valores superiores a R$ 1 bilhão), filtragem temporal para 2024 e correção de falsos positivos no dicionário de inovação — a base final contém **273.309 registros** de contratações públicas.

### 1.1. Base canônica do Copiloto Algorítmico

O modelo de Machine Learning do artefato é treinado sobre o corpus completo de contratos do PNCP, consolidado no projeto PNCP e processado por um pipeline reproduzível:

**Script:** `scripts/construir_datasets_pncp.py` (fonte: DuckDB `D:\Dev\PNCP\data\pncp.duckdb`)

| Dataset | Registros | Uso |
|---|---|---|
| `pncp_contratos_full.csv` | 614.281 | Corpus completo (TF-IDF, Isolation Forest, compras complexas) |
| `pncp_target_real.csv` | 100.000 | Treino do Random Forest (target observável) |
| `pncp_compras_complexas.csv` | 8.059 | Compras de inovação/sustentabilidade (1,31%) |
| `target_distribution.json` | — | Distribuição do target e contribuição de cada critério |

O **target observável** (variável dependente ex-post) é definido como 1 quando ocorre aditivo de valor com montante positivo (`valorGlobal > 0`) ou múltiplas retificações contratuais. Na amostra de treino, o alvo estrito representa **2,15% dos registros** — classe rara, o que exige leitura conjunta de AUC-ROC e F1, e não de acurácia isolada.

## 2. Scripts em Python

### 2.1. Script econométrico (Artigo Científico 1)
Script utilizado para tratamento final dos dados, estimação do modelo de regressão logística, execução do Random Forest e extração de métricas de performance:

**https://raw.githubusercontent.com/renato0503/TeseDoutorado/main/Base_de_Dados_e_APIs/Raw_Data/Artigos_Quanti/18_Compliance_Algoritmico/script_colab_artigo18.py**

Etapas: (i) carregamento e tratamento da base PNCP 2024; (ii) construção do escore ordinal de risco processual; (iii) estimação da regressão logística; (iv) Random Forest com validação cruzada estratificada; (v) extração de métricas (acurácia, F1 Macro, Kappa de Cohen); (vi) geração de tabelas e matrizes de confusão.

### 2.2. Pipeline de datasets do Copiloto (26/10/2026)
**Script:** `scripts/construir_datasets_pncp.py`

Constrói, a partir do banco DuckDB do PNCP, os três datasets canônicos do artefato e as estatísticas de distribuição do target, aplicando os mesmos critérios de saneamento e deduplicação (um registro por `numeroControlePNCP`, última atualização) aplicados na versão anterior do pipeline.

### 2.3. Artefato de software (Artigo Tecnológico 2 — Copiloto Algorítmico)
O código-fonte completo do Copiloto Algorítmico está disponível em:

**https://github.com/renato0503/TeseDoutorado/tree/main/Tese/artigos_tese/03-Produto-Copiloto**

E a versão em produção (backend + modelos + regras de segurança) em:

**https://github.com/renato0503/TeseDoutorado/tree/main/PubliCopilot**

Estrutura principal:
- `models/preprocessor.py` — NLP: regex (16 padrões), detecção de lacunas, scoring de conformidade
- `models/risk_engine.py` — Motor de risco: Random Forest + SHAP + contrafactuais dinâmicos
- `models/anomaly_detector.py` — Isolation Forest + TF-IDF para detecção de anomalias textuais
- `models/xai_explainer.py` — Templates XAI com fundamentos acadêmicos (Williamson, LGPD, LC 182)
- `models/train_models.py` — Treinamento do modelo de produção (32 features, target observável)
- `models/gerar_manifest.py` — Manifesto com SHA-256 dos artefatos serializados

Modelos treinados (`.pkl`), disponíveis no ambiente de execução e reproduzíveis:
- TF-IDF Vectorizer (500 features, 15.000 objetos PNCP)
- Isolation Forest (100 árvores, contamination=0.1)
- Random Forest Classifier (120 árvores, **32 features**, 100.000 contratos)
- SHAP TreeExplainer (explicabilidade em tempo real)
- Ordinal Encoders (UF e instrumento contratual)
- Scaler e colunas de feature

> Os `.pkl` não são versionados no Git (peso elevado); a integridade é
> atestada pelo manifesto `models/saved/manifest.json` (SHA-256 de cada
> artefato) e o treinamento é integralmente reproduzível a partir dos scripts
> e dos datasets publicados.

**Métricas do modelo em produção** (v3.4, 17/11/2026):

| Métrica | Valor |
|---|---|
| Acurácia (limiar 19,5%) | 97,72% |
| AUC-ROC | 95,59% |
| PR-AUC | 46,25% |
| F1-Score | 48,59% |
| Precisão / Recall | 47,15% / 50,12% |
| Positivos (alvo estrito) | 2,15% |
| Brier calibrado | 0,0148 |
| Validação temporal (AUC / F1) | 87,12% / 22,04% |

> **Nota metodológica:** com apenas 2,15% de casos positivos, um classificador
> trivial que sempre prediz "sem evento" obteria ~97,9% de acurácia. Por isso
> a leitura conjunta de AUC-ROC, PR-AUC e F1 é indispensável, e a acurácia é
> reportada apenas como referência descritiva.

## 3. Deploy em produção (Firebase)

O MVP com ML real está servido 100% no Firebase (plano Blaze), com front-end estático em Hosting + backend Python em Cloud Function (2nd gen):

**URL da aplicação:** https://publicopiloto.web.app

**API de análise:** `POST https://publicopiloto.web.app/api/analisar`
```json
{
  "texto": "texto da minuta do edital...",
  "valor": 1500000,
  "vigencia_dias": 720,
  "uf": "MT",
  "tipo": "Contrato (termo inicial)"
}
```

> Os campos `valor`, `vigencia_dias`, `uf` e `tipo` são opcionais, mas
> recomendáveis: eles alimentam o Random Forest e a explicação SHAP. Sem eles
> o modelo assume os valores de referência (R$ 10.000 e 365 dias).

**Arquitetura:**
```
[Naveiro] -> modulo_avaliacao/index.html (Firebase Hosting)
    | POST /api/analisar  (Authorization: Bearer <idToken>)
    v
[Cloud Function] analisar_minuta (Python 3.11, Gen2, 512 MiB, timeout 240s)
    | carrega .pkl, executa: regex -> TF-IDF/IF -> RF -> SHAP -> contrafactuais
    v
[JSON] score, classificacao, lacunas, recomendacoes, features_shap,
       contrafactuais, rf_proba, risco_ml, metricas_treino, modelo_treinado
```

**Geração de minutas:** o Módulo de Geração utiliza a NVIDIA AI Foundation API
(modelo `nvidia/nemotron-3.5-bolt-e4b`, configurável pela variável de ambiente
`NVIDIA_MODEL`), com fallback automático para templates estáticos baseados na
Lei 14.133/2021 quando a API estiver indisponível.

## 4. Calculadora interativa

Para simular o escore de risco processual de qualquer contratação, acesse a calculadora interativa:

**https://renato0503.github.io/TeseDoutorado/docs/calculadora_compliance.html**

---

## 5. Repro processamento PNCP (Filtro Semântico)

Script utilizado para identificar compras complexas no PNCP via dicionário de Inovação e Sustentabilidade:

**Script:** `scripts/construir_datasets_pncp.py` (bloco `is_complexa`)

**Resultado (base canônica v3.4, 17/11/2026):** 8.059 Compras Complexas (1,31% de 614.281 contratos), 4.354 fornecedores únicos, 2.968 órgãos únicos. Esta é a base única usada no Artigo 1, no Artigo 2 e no Produto.

> A base de 572.045 contratos (5.687 compras complexas; 0,99%) e a base intermediária de 611.896 contratos (7.901 compras; 1,29%) são registros históricos e não devem ser usados nos textos finais da tese.

---

## 6. Reprodutibilidade

Para executar o pipeline completo localmente:

```bash
# 1. Clone o repositório
git clone https://github.com/renato0503/TeseDoutorado.git
cd TeseDoutorado

# 2. (Opcional) Reconstruir os datasets a partir do DuckDB do PNCP
python scripts/construir_datasets_pncp.py

# 3. Instale as dependencias (ambiente identico ao runtime da funcao)
cd PubliCopilot/functions
uv venv --python 3.11 train_venv
uv pip install --python train_venv/Scripts/python.exe -r requirements.txt

# 4. (Opcional) Retreine os modelos e gere o manifesto de integridade
./train_venv/Scripts/python.exe models/train_models.py
./train_venv/Scripts/python.exe models/gerar_manifest.py

# 5. Rode o app Streamlit (referencia local do Entregavel 3)
cd ../../Tese/artigos_tese/03-Produto-Copiloto
streamlit run app/app.py

# 6. Ou rode a Cloud Function localmente
cd ../../../../PubliCopilot/functions
./train_venv/Scripts/python.exe -m functions_framework --target analisar_minuta --port 8080
```

> Todos os scripts usam caminhos relativos ao repositório, resolvidos pelo
> módulo `repo_paths.py` na raiz. Mover o repositório para outra unidade não
> exige alteração de código.

---

## 7. Notas metodológicas (Sprint 6 — remediação concluída em 18/07/2026)

**Alvo ex-post:** a remediação metodológica do target foi concluída. O
`metricas.json` reflete o modelo com alvo estrito (aditivo com `valorGlobal >
0` ou múltiplas retificações), treinado sobre 100.000 registros e revalidado em
17/11/2026 com a base de 614.281 contratos. O F1 de 48,59% reflete a raridade da
classe positiva (2,15%), não uma falha de modelagem.

**Camada de NLP:** o histórico do órgão e o risco textual respondem pela maior
parte da explicação SHAP do modelo v3.4 (`orgao_eventos_prior` 22,39%,
`risco_textual` 18,85%, `tipo_encoded` 8,80%, `interacao_if_vigencia` 5,40%,
`pct_numeros` 4,83%, `vigencia_log` 4,76%), operando como camada complementar
de triagem semântica — e não como motor único de predição. A importância de
Gini subestima essas interações; por isso a leitura metodológica do Artigo 2
apoia-se no SHAP.

---

**Pesquisador:** Renato de Oliveira Rosa  
**Programa:** Doutorado Profissional em Ciências Contábeis e Administração — Fucape Business School  
**Data:** Julho de 2026  
**Última atualização:** 26/10/2026
