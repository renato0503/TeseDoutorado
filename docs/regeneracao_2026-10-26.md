# Registro de Regeneração e Recuperação do Ambiente — 26/10/2026

**Escopo:** movimentação do repositório de `C:\Users\Renato\Documents\Doutorado`
para `D:\Dev\Doutorado`, recuperação dos modelos de Machine Learning perdidos na
migração do Firebase, correção de bugs de produção e saneamento de segurança.

**Período:** 26/10/2026 (sessão única, ~3h)
**Responsável técnico:** Renato de Oliveira Rosa (com apoio de assistente de IA)
**Resultado:** sistema em produção com ML real operacionalizado, deploy
`analisar-minuta-00008-fos`, datasets PNCP reconstruídos e zero segredos no
working tree.

---

## 1. Contexto: o que estava quebrado

Três problemas independentes se sobrepunham:

1. **Perda dos modelos de ML.** Na migração do projeto Firebase
   (`publicopilot` → `publicopiloto`, 15/10/2026), os 9 arquivos `.pkl` do
   modelo nunca foram versionados: o `.gitignore` da raiz ignora `*.pkl` e o
   `.gcloudignore` da função inclui o `.gitignore`
   (`#!include:.gitignore`). Consequência dupla: os modelos não estavam no
   git **e** não subiam no upload da Cloud Function. O serviço passou a rodar
   apenas com o fallback heurístico (regex), sem Random Forest, Isolation
   Forest nem SHAP.

2. **Perda dos dados de treino.** Os CSVs processados
   (`pncp_contratos_full.csv`, `pncp_target_real.csv`) existiam apenas em
   `C:\Users\Renato\Documents\Doutorado\dados\processed\`, que não foi
   migrada. Buscas em C: e D: confirmaram que os arquivos não existem mais em
   nenhum disco.

3. **Caminhos absolutos.** 122 arquivos de código (`.py`) apontavam para
   `C:\Users\Renato\Documents\Doutorado`. Com a pasta movida, todos quebravam.

---

## 2. Ações executadas

### 2.1 Migração de caminhos (relativo ao repositório)

Criado o módulo `repo_paths.py` na raiz do repositório como âncora única:

```python
ROOT = Path(__file__).resolve().parent
THEPAPPER_ROOT = ROOT / "ThePapperAI"
ARTIGOS_2026_ROOT = ROOT / "Artigos 2026"
DATA_DIR = Path(r"D:\Dev\PNCP\data\derivados\doutorado")
DATA_RAW_DIR = Path(r"D:\Dev\PNCP\data\raw")
CSS_PATH = ROOT / "css" / "style_academico.css"
```

Em cada script migrado, o bootstrap localiza a raiz subindo a árvore de
diretórios até encontrar `repo_paths.py`:

```python
sys.path.insert(0, str(next(p for p in Path(__file__).resolve().parents
                           if (p / "repo_paths.py").is_file())))
from repo_paths import ROOT
```

**Resultado:** 122 arquivos, 190 pontos de caminho substituídos. Verificado:
0 erro de sintaxe, 0 arquivo com quebras de linha misturadas, 0 referência
residual a `C:\Users\Renato` em código.

O caminho passa a ser resolvido a partir da localização do próprio arquivo —
mover o repositório para outra unidade não exige alteração de código.

### 2.2 Reconstrução dos datasets PNCP

A base do projeto PNCP (`D:\Dev\PNCP\data\pncp.duckdb`, 1,4 GB) consolida os
mesmos arquivos brutos de contratos que alimentavam o pipeline antigo. Criado
o script canônico `scripts/construir_datasets_pncp.py`, que substitui o par
`construir_target_real.py` + `identificar_compras_complexas.py` (que liam CSV
brutos com caminhos absolutos).

Saídas em `D:\Dev\PNCP\data\derivados\doutorado`:

| Arquivo | Registros | Tamanho |
|---|---|---|
| `pncp_contratos_full.csv` | 611.896 (deduplicados por `numeroControlePNCP`) | 191,7 MB |
| `pncp_target_real.csv` | 100.000 (amostra `reservoir`, seed 42) | 31,3 MB |
| `pncp_compras_complexas.csv` | 7.901 (1,29%) | 3,8 MB |
| `target_distribution.json` | métricas de distribuição | — |

**Target observável** (mesma definição de `construir_target_real.py`):
`target_real = 1` se ocorrer qualquer um de — aditivo > 10%
(`valorAcumulado > valorGlobal × 1,10`), ≥ 2 retificações, vigência entre 1 e
29 dias, adesão a ATA ou remanejamento.

Distribuição na base completa: aditivo 0,37% · múltiplas retificações 2,15% ·
vigência curta 16,66% · adesão ATA 0,04% · remanejamento 0,03%.
Na amostra de treino o alvo restrito (aditivo OU múltiplas retificações),
usado pelo Random Forest de produção, resulta em **2,48% positivos**.

### 2.3 Retreinamento dos modelos

**Ambiente de treino isolado e idêntico ao runtime:** `uv venv --python 3.11`
em `PubliCopilot/functions/train_venv` (Python 3.11.14), com as mesmas
versões resolvidas pela Cloud Function — `numpy 2.4.6`, `pandas 2.3.3`,
`scikit-learn 1.9.1`, `shap 0.49.1`, `joblib 1.6.0`, `scipy 1.17.1`.
`functions/requirements.txt` passou a fixar essas versões exatas, porque
pickles de scikit-learn/shap não carregam sob versões diferentes
(`InconsistentVersionWarning`).

**Modelos de produção** (`PubliCopilot/functions/models/train_models.py`):
11 features, target observável, Random Forest (100 árvores, `class_weight="balanced"`),
Isolation Forest (100 árvores, `contamination=0.1`) sobre TF-IDF (500 features,
bigramas), SHAP `TreeExplainer` com 500 amostras de background.

Artefatos gerados em `functions/models/saved/`:

| Arquivo | Função |
|---|---|
| `tfidf_vectorizer.pkl` | vetorizador 500 features |
| `isolation_forest.pkl` | detecção de anomalias textuais |
| `random_forest.pkl` | predição de risco |
| `scaler.pkl` | normalização (StandardScaler) |
| `encoder_uf.pkl` / `encoder_tipo.pkl` | OrdinalEncoder (UF e instrumento) |
| `feature_columns.pkl` | lista das 11 features |
| `shap_explainer.pkl` | explicabilidade |
| `shap_background.pkl` | background do SHAP |
| `metricas.json` | métricas de treino |
| `counterfactual_templates.json` | templates de contrafactual |
| `manifest.json` | **novo** — SHA-256 de cada artefato |

**Modelos do MVP Streamlit** (`Tese/artigos_tese/03-Produto-Copiloto`), via
`scripts/train_all_models.py`: Modelo A (9 features, sem vigência) e Modelo B
(11 features, com vigência), com `LabelEncoder` e SHAP.

### 2.4 Métricas — antes e depois

| Métrica | Modelo perdido (19/07/2026) | **Modelo implantado (26/10/2026)** |
|---|---|---|
| Registros de treino | 100.000 | 100.000 |
| População de origem | 572.045 | 611.896 |
| Positivos (target restrito) | 1,99% | 2,48% |
| Acurácia | 90,96% | **92,62%** |
| AUC-ROC | 91,05% | **93,10%** |
| F1-Score | 22,67% | **31,27%** |
| Precisão / Recall | — | 20,33% / 67,74% |
| CV 5-fold | 90,80% (±0,26%) | 92,58% (±0,32%) |
| Matriz de confusão | — | VN 18.187 · FP 1.317 · FN 160 · VP 336 |

**Baselines comparativos** (mesmo split de teste — 20.000 registros, 2,48% positivos):

| Modelo | Acurácia | Precisão | Recall | F1 | AUC-ROC |
|---|---|---|---|---|---|
| **RF integrado (11 vars, com IF)** | **92,62%** | 20,33% | 67,74% | **31,27%** | **93,09%** |
| RF sem IF (9 vars) | 91,67% | 18,11% | 66,94% | 28,51% | 91,26% |
| Árvore de Decisão (max_depth=20) | 90,79% | 16,21% | 65,12% | 25,95% | 79,51% |
| Regressão Logística (9 vars) | 71,92% | 6,57% | 78,02% | 12,11% | 80,35% |
| Dummy (classe majoritária) | 97,52% | 0,00% | 0,00% | 0,00% | 50,00% |

> **Acurácia isolada é métrica enganosa**: o Dummy atinge 97,52% de acurácia sem
> qualquer poder preditivo. AUC-ROC e F1-Score são as métricas discriminantes.
>
> A camada de NLP (Isolation Forest + TF-IDF) e os termos de interação
> acrescentam **+1,83 pp de AUC-ROC** e **+2,76 pp de F1** sobre o RF sem IF —
> sustentando empiricamente a contribuicao do artifacto.

**Importância SHAP (Modelo B)** — lida de `functions/models/saved/metricas.json`:

| Feature | SHAP |
|---|---|
| `uf_encoded` | 22,47% |
| `tipo_encoded` | 22,15% |
| `vigencia_log` | 14,36% |
| `interacao_if_vigencia` | 9,72% |
| `valor_log` | 7,72% |
| `interacao_if_valor` | 6,44% |
| `if_anomaly_score` | 5,86% |
| `objeto_palavras` | 5,81% |
| `complexidade_lexica` | 4,34% |
| `if_is_anomaly` | 0,77% |
| `score_tecnico` | 0,35% |

> A camada semântica (interações + score de anomalia) responde por **~22%** da
> explicação SHAP — funcionalmente relevante, e não mera decoracao.
>
> Observação metodológica: a importância de Gini **subestima** as features de
> interação (no modelo de produção, antes da correção do `if_anomaly_score`,
> `interacao_if_valor` e `interacao_if_vigencia` apareciam com 0,00% no Gini
> e >10% no SHAP). É a divergência clássica Gini × SHAP — a narrativa
> metodológica do Artigo 2 deve se apoiar no SHAP.

Modelo A da Tese (9 features, sem vigência): acurácia 91,67% · AUC-ROC 91,26% · F1 28,51%.

### 2.5 Correção do `.gcloudignore`

O `.gcloudignore` da função terminava com `#!include:.gitignore`, herdando a
regra `*.pkl` da raiz. Corrigido com exceções explícitas (a última regra
correspondente prevalece):

```
#!include:.gitignore

!models/saved/*.pkl
!models/saved/metricas.json
!models/saved/counterfactual_templates.json
!models/saved/models_keep.txt
```

Verificado por simulação da semântica de ignore: os 9 `.pkl` são enviados;
`venv/`, `train_venv/` e `__pycache__/` permanecem excluídos.

### 2.6 Bugs de produção corrigidos

| # | Bug | Impacto | Correção |
|---|---|---|---|
| 1 | `meta/llama-3.3-70b-instruct` descontinuado pela NVIDIA em **26/08/2026** (HTTP 410 "reached its end of life") | O Módulo de Geração caía **silenciosamente** no fallback de templates há ~2 meses. O modelo nunca foi substituído. | Modelo configurável por env var `NVIDIA_MODEL`, padrão `nvidia/nemotron-3.5-bolt-e4b` (selecionado por benchmark contra os 14 modelos acessíveis à chave) |
| 2 | `valor` numérico no corpo da requisição quebrava `.replace()` | HTTP 500 no Módulo de Geração via API | `_normalizar_valor()` em `main.py`: aceita número, string BR (`1.500.000,00`) e `R$ ...` |
| 3 | `.lower()` aplicado ao instrumento **antes** do encoder | `tipo_encoded` era sempre `-1` (categoria desconhecida) — feature com 18% da importância do Random Forest | `_codificar_categoria()` com resolução case-insensitive contra `encoder.categories_`, em ambas as cópias do `risk_engine.py` |
| 4 | A interface de avaliação não coletava valor, vigência, UF nem instrumento | O RF usava sempre os defaults (R$ 10.000 e 365 dias): ~78% da importância do modelo ficava sem sinal | 4 campos opcionais adicionados ao formulário e propagados ao backend via `uf`/`tipo` em `_tratar_corpo()` |
| 5 | `shap_values` 3D (shap ≥ 0.45) | A importância SHAP do Modelo A/B era calculada sobre a média das duas classes | `scripts/train_all_models.py` extrai `[:, :, 1]` |
| 6 | `models_keep.txt` e `limpar_modelos.py` listavam `label_encoder_*.pkl`, mas o treinamento grava `encoder_*.pkl` | `limpar_modelos.py --aplicar` apagaria os encoders e quebraria o runtime | Listas alinhadas aos nomes efetivamente gerados (com alias legado preservado) |
| 7 | `streamlit_app.py` apontava para `Tese/03-Produto-Copiloto` (pasta inexistente) | O app do entregável 3 não subia | Corrigido para `Tese/artigos_tese/03-Produto-Copiloto` |
| 8 | `Tese/.../03-Produto-Copiloto/models/train_models.py` usava target heurístico `risk_score` (7 features) enquanto o `metricas.json` do diretório descreve Modelo A/B (11 features) | Treinamento e métricas do entregável 3 divergentes | Treinamento oficial passa a ser `scripts/train_all_models.py` |
| 9 | `scripts/identificar_compras_complexas.py` usava caminhos relativos `dados/processed/...` | Script quebrado | Superado por `scripts/construir_datasets_pncp.py` |
| 10 | **`if_anomaly_score` com três definições divergentes**: sigmoide+clip no treino de produção, sigmoide no runtime, score bruto no treino da tese | A feature colapsava em ~0 no modelo de produção e as interações do Isolation Forest ficavam com importância 0,00% — **a camada semântica estava inerte**, contrariando a tese | Definição única: score bruto do Isolation Forest (`score_samples`), idêntica em treino e inferência; `anomaly_detector.py` expõe `score_raw` (feature) e `score_anomalia` (display) |
| 11 | **Modelo A e Modelo B treinados em splits diferentes** | Métricas não comparáveis entre si | Split único compartilhado por todos os modelos (`scripts/train_all_models.py`) |
| 12 | **Baselines nunca treinados**: o artigo declarava Regressão Logística, Árvore de Decisão e Dummy, mas `train_all_models.py` importava as classes sem usá-las | A Figura 7 (curva ROC) trazia AUCs inventadas (0,9887 / 0,9770 / 0,8153) e afirmava que o RF sem IF superava o RF integrado — **contradizendo a própria tese** | Baselines treinados e avaliados no mesmo split; `roc_comparacao.json` gerado com as curvas reais; a Figura 7 passou a mostrar a hierarquia correta: RF integrado (0,9309) > RF sem IF (0,9126) > Logística (0,8035) > Árvore (0,7951) > Dummy (0,5000) |
| 13 | **Figuras do Artigo 2 com valores sintéticos**: a matriz de confusão mostrava F1 de 95,15% (impossible com 2,48% de positivos) e o beeswarm SHAP usava `np.random` | Evidência visual incorreta no texto acadêmico | `figuras_paper.py` passou a ler `metricas.json` e `roc_comparacao.json`; a matriz de confusão e o beeswarm usam os dados reais do holdout |
| 14 | **Percentuais SHAP fixos no texto das recomendações** (`"SHAP: 13,91%"`, `"10,40%"`, `"11,31%"`) | O Copiloto atribuía ao gestor percentuais do **modelo perdido**, sem relação com o modelo em uso | `_shap_pct()` lê `metricas.json` em tempo de execução; os percentuais acompanham o modelo implantado |
| 15 | **Encoder divergente entre tese e produção** (`LabelEncoder` na tese, `OrdinalEncoder` em produção) | Dois modelos diferentes com métricas diferentes (92,48% vs 92,62%) para o mesmo artefato | Unificado em `OrdinalEncoder` (com `unknown_value=-1`); aliases `encoder_*.pkl` e `label_encoder_*.pkl` gravados; corpus de TF-IDF/IF unificado (contratos completos) e tratamento de vigência alinhado — **os dois modelos passaram a convergir** (92,62% / 93,09% / 31,27%) |
| 16 | `functions/.env.yaml` continha placeholder e foi usado inadvertently em um deploy | Sobrescreveu a `NVIDIA_API_KEY` da função, desabilitando a geração por IA | Arquivo reescrito como "receita, não usar em deploy"; chave restaurada; verificação pós-deploy automatizada |
| 17 | `.gcloudignore` herdava `#!include:.gitignore` (ignora `*.pkl`) | Os modelos nunca eram enviados no upload da função | Exceções explícitas para `models/saved/*.pkl` |

### 2.6.1 Documentos e números alinhados

Todos os documentos que descrevem o modelo implantado foram atualizados para
as métricas vigentes (92,62% / 93,10% / 31,27% / 2,48%):

- `PubliCopilot/STATUS.md` · `PubliCopilot/README.md` · `PubliCopilot/public/index.html` · `PubliCopilot/public/modulo_avaliacao/index.html`
- `docs/context.md` · `docs/monitor_dados.md` · `docs/avaliacao_especialistas.md` · `docs/estudo_caso_validacao.md` · `docs/resumo_orientador.md` · `docs/processo.md` · `docs/checklist_seguranca.md` · `docs/pesquisa.md` · `docs/documentacao.md`
- `material_suplementar.md` · `declaracao_usO_IA.md` · `CHANGELOG.md` · `imp.produto.md` · `novo.imp.md` · `remediacao_tese.md` (nota datada, preservando o registro histórico)
- `Tese/tese_draft.html` · `Tese/artigos_tese/02-Artigo-Tecnologico-Copiloto/artigo_02_tecnologico.html` · `Tese/artigos_tese/03-Produto-Copiloto/produto_tecnologico.html` · `artigos_congressos/BTCongress/Artigo-Tecnologico-Copiloto/` (e o espelho publicado)
- `Acompanhamento_de_Mercado/` (relatórios de produção técnica)

Nas tabelas do Artigo 2, a comparação de modelos e a tabela de importância
SHAP foram reescritas com os valores reais; a figura ROC (Figura 7), a matriz
de confusão (Figura 8) e o beeswarm (Figura 10) foram regeneradas a partir dos
dados do modelo.

### 2.7 Deploy

Cloud Function (`analisar_minuta`, Gen2, Python 3.11):

| Parâmetro | Valor |
|---|---|
| Revisão | `analisar-minuta-00008-fos` |
| Memória | 512 MiB |
| Timeout | 240 s (era 120 s — insuficiente para o modelo NVIDIA atual) |
| Max instances | 10 · concorrência 1 |
| Ingress | `ALLOW_ALL` |
| Service account | `1054968391009-compute@developer.gserviceaccount.com` |
| Env vars | `NVIDIA_API_KEY`, `NVIDIA_MODEL`, `SKIP_AUTH=0`, `ALLOWED_ORIGINS`, `MAX_REQ_PER_MIN=1000`, `ENABLE_AUDIT_LOG=1`, `FIREBASE_PROJECT_ID` |

Hosting: `firebase deploy --only hosting` — 56 arquivos, landing + 3 módulos.

### 2.8 Validação end-to-end em produção

Login via Firebase Auth REST → `POST /analisar_minuta` com `Bearer <idToken>`:

| Cenário | Resultado |
|---|---|
| Avaliação com metadados | HTTP 200 · `modelo_treinado: true` · `rf_proba: 0.7698` · risco alto · 11 features SHAP · 3 contrafactuais · métricas 0.9035 / 0.9288 |
| Avaliação sem metadados | HTTP 200 · `rf_proba: 0.4172` · risco médio — confirma que os novos campos alteram a predição |
| Geração (NVIDIA) | HTTP 200 · `fonte: "nvidia"` · 3 cláusulas com fundamentação legal · minuta em português |
| Landing, avaliação, geração, dashboard | HTTP 200 (40.052 / 41.676 / 35.204 / 34.689 bytes) |

Testes unitários do entregável 3: **20 passed** (`Tese/artigos_tese/03-Produto-Copiloto/tests/`).

### 2.9 Segurança

| Item | Ação |
|---|---|
| Service account JSON | Removido do disco. **Nunca foi commitado** (estava untracked) — nenhum risco de exposição pública |
| `replace.txt` e `PubliCopilot/.gitfilter_replace.txt` | Removidos (arquivos de substituição sed com a key) |
| NVIDIA key nos arquivos | Redigida de todos os `.md` e `.py` |
| Varredura final | 0 arquivos com `nvapi-*` ou `BEGIN PRIVATE KEY` no working tree |
| `.gitignore` da raiz | Reforçado: `service-account*.json`, `*-service-account*.json`, `*service-account-key*.json`, `*.pem`, `*.key`, `.env`, `.env.local`, `venv/`, `train_venv/` |
| `.gitignore` da raiz | Repositórios/workspaces aninhados ignorados: `Artigos 2026/`, `Artigos_Bolsa_ICTI/`, `EscritaArtigos/`, `ThePapperAI/` |
| Credenciais fora do repo | Nenhuma. A `apiKey` do Firebase Web em `public/js/firebase-init.js` é pública por design (distribuída a todo navegador); a proteção real está nas `firestore.rules` |

**Pendência que exige ação do titular da conta:** a NVIDIA key permanece no
**histórico git público** do repositório `github.com/renato0503/TeseDoutorado`
(commits `4dec2c8`, `5ab828f`, `daa334b`, `fa0e4df`, `04ef6d4`). O commit
`c447417` removeu a key dos arquivos, mas não do histórico. **Rotacionar em
<https://build.nvidia.com/settings/api-keys> é obrigatório** — a rotação é o
único mecanismo que invalida a exposição; a limpeza do histórico é apenas
defensiva.

---

## 3. Arquivos criados

| Arquivo | Finalidade |
|---|---|
| `repo_paths.py` | Âncora única de caminhos do repositório |
| `scripts/construir_datasets_pncp.py` | Pipeline canônico de datasets (fonte DuckDB) |
| `PubliCopilot/functions/models/gerar_manifest.py` | Gera `manifest.json` (SHA-256 dos artefatos) |
| `PubliCopilot/functions/models/saved/manifest.json` | Checksums e metadados do treino |
| `docs/regeneracao_2026-10-26.md` | Este documento |
| `CHANGELOG.md` (raiz) | Índice cronológico das versões |

## 4. Arquivos modificados (por categoria)

- **Backend:** `functions/main.py` (`_normalizar_valor`, `_tratar_corpo`),
  `functions/models/nvidia_client.py` (modelo configurável, extração de JSON
  robusta, timeout 180 s), `functions/models/risk_engine.py`
  (`_codificar_categoria`), `functions/requirements.txt`,
  `functions/.gcloudignore`, `functions/models/saved/models_keep.txt`
- **Front-end:** `public/modulo_avaliacao/index.html` (4 campos de contrato),
  `public/index.html`, `public/modulo_avaliacao/index.html` (métricas)
- **Treino:** `scripts/train_all_models.py` (SHAP 3D),
  `PubliCopilot/functions/models/train_models.py`,
  `Tese/.../03-Produto-Copiloto/models/train_models.py`
- **Migração de caminhos:** 122 arquivos `.py` + `PubliCopilot/README.md`,
  `erros_firebase.md`, `PubliCopilot/migration-backup/INVENTARIO-MIGRACAO.md`
- **Documentação:** `PubliCopilot/STATUS.md`, `PubliCopilot/README.md`,
  `docs/context.md`, `docs/documentacao.md`, `docs/processo.md`,
  `docs/monitor_dados.md`, `docs/pesquisa.md`, `docs/checklist_seguranca.md`,
  `material_suplementar.md`, `declaracao_usO_IA.md`

---

## 5. Pendências registradas

### ✅ Resolvidas nesta sessão

| # | Pendência | Como foi resolvida |
|---|---|---|
| R1 | `risk_engine.py` citava percentuais SHAP do modelo perdido | `_shap_pct()` lê `metricas.json` em tempo de execução; o `metricas.json` de produção passou a gravar `feature_importance_shap` e `matriz_confusao` |
| R2 | Documentos e textos acadêmicos com métricas e população desatualizadas | 157 substituições em 12 arquivos + reescrita das tabelas comparativa e de importância SHAP do Artigo 2; regeneração das Figuras 7, 8 e 10 com dados reais (ver seção 2.6.1) |
| R3 | `Tese/.../03-Produto-Copiloto/models/train_models.py` legado | Convertido em wrapper que delega ao treinamento oficial `scripts/train_all_models.py` |
| R4 | `shap_values` 3D e baselines inexistentes | Corrigidos; baselines treinados no mesmo split; `roc_comparacao.json` gerado |
| R5 | `if_anomaly_score` com três definições divergentes | Unificada no score bruto do Isolation Forest, idêntico em treino e inferência |
| R6 | Encoder e corpus divergentes entre tese e produção | Unificados; os dois modelos agora convergem (92,62% / 93,09% / 31,27%) |

### 🔴 Críticas (restantes)

| # | Pendência | Responsável |
|---|---|---|
| 1 | **Rotacionar a NVIDIA API key** (exposta no histórico git público) | Titular da conta — passos no `PubliCopilot/STATUS.md` |
| 2 | **Decidir o destino da base do Artigo 1**: congelar em 572.045 contratos (data freeze documentado) ou reexecutar a análise empírica sobre 611.896. As empíricas do Artigo 1 (Gini 0,89 · OR 1,71 · HR 1,85 · Kaplan-Meier) referem-se à base congelada | Pesquisador |
| 3 | Limpeza do histórico git (`git filter-repo` + force-push) | Requer autorização explícita para force-push |
| 4 | **Commit e push** das alterações (100+ arquivos modificados, 12 não rastreados) | Requer autorização explícita |

### 🟡 Consistência técnica

| # | Pendência |
|---|---|
| 5 | `scripts/construir_target_real.py` sobrescreve `pncp_target_real.csv` com amostragem pandas diferente da usada no treino — risco de desencontro entre modelo e dado. Convergir para o pipeline canônico (`scripts/construir_datasets_pncp.py`) |
| 6 | `scripts/identificar_compras_complexas.py` com caminhos relativos quebrados — remover ou converter em wrapper do script canônico |
| 7 | Streamlit não foi exercitado nesta sessão (os 20 testes unitários passam) |
| 8 | `PubliCopilot/public/artigos_congressos/` é cópia espelho de `artigos_congressos/` — risco de divergência entre o arquivo local e o publicado |
| 9 | `Copiloto/` (protótipo JS legado) e `Implementation.legado/` — arquivar ou remover |
| 10 | `Tese/artigos_tese/01-*/artigo_01_diagnostico.html` ainda cita a base de 572.045 contratos — coerente com o *data freeze*, mas convém declarar a decisão no texto |
| 11 | Figuras do Artigo 1 (`Tese/imagens/`) e dos artigos de congresso ainda referenciam métricas antigas — conferidas caso a caso |

### 🟢 Operação

| # | Pendência |
|---|---|
| 12 | Migrar `NVIDIA_API_KEY` para Secret Manager (elimina a key de `gcloud functions describe`) |
| 13 | Rate limit de 1000/min → avaliar 100/min em produção |
| 14 | Rotina de cleanup de logs com mais de 90 dias + alertas de custo |
| 15 | Domínio próprio no Hosting |
| 16 | Versionar os datasets processados (Git LFS ou espelho em repositório de dados) |
| 17 | Caminhos `C:` remanescentes em `.md` históricos (`imp.produto.md`, `novo.imp.md`, `Implementation.legado/`, `Tese/legado/`) |
| 18 | Consolidar a cópia espelho do artigo tecnológico: passar a gerar `PubliCopilot/public/artigos_congressos/` a partir de `artigos_congressos/` no deploy, em vez de cópia manual |

---

## 6. Como reproduzir

```powershell
# 1. Datasets a partir do DuckDB do projeto PNCP
python scripts\construir_datasets_pncp.py

# 2. Ambiente de treino idêntico ao runtime
cd PubliCopilot\functions
uv venv --python 3.11 train_venv
uv pip install --python train_venv\Scripts\python.exe -r requirements.txt

# 3. Treinar (produção) e checar integridade
.\train_venv\Scripts\python.exe models\train_models.py
.\train_venv\Scripts\python.exe models\gerar_manifest.py

# 4. Testes do entregável 3
cd ..\..\Tese\artigos_tese\03-Produto-Copiloto
..\..\..\PubliCopilot\functions\train_venv\Scripts\python.exe -m pytest tests\ -q

# 5. Deploy
cd D:\Dev\Doutorado\PubliCopilot
gcloud functions deploy analisar_minuta --gen2 --region=us-central1 `
  --project=publicopiloto --source=functions --entry-point=analisar_minuta `
  --trigger-http --allow-unauthenticated --runtime=python311 `
  --memory=512MiB --timeout=240s --max-instances=10 --min-instances=0 `
  --concurrency=1 --ingress-settings=all `
  --service-account=1054968391009-compute@developer.gserviceaccount.com `
  --env-vars-file=functions/.env.yaml
firebase deploy --only hosting --project publicopiloto
```

> ⚠️ `--env-vars-file` substitui **todo** o conjunto de variáveis da função:
> variáveis ausentes do arquivo são removidas.

---

**Documentos relacionados:**
`PubliCopilot/STATUS.md` · `PubliCopilot/README.md` · `docs/context.md` ·
`docs/checklist_seguranca.md` · `CHANGELOG.md`
