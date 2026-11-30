# Status do Projeto — PubliCopilot v3.4

**Última atualização:** 17/11/2026
**Projeto Firebase:** `publicopiloto` (gestor.renatorosa@gmail.com)
**Hosting:** `https://publicopiloto.web.app`
**Cloud Function:** `https://us-central1-publicopiloto.cloudfunctions.net/analisar_minuta`
**Revisão em produção:** `analisar-minuta-00019-pos` (timeout 420s, segredo `DEEPSEEK_API_KEY` montado)

> **Plano de sprints (v3.5+):** [`docs/SPRINTS.md`](docs/SPRINTS.md) — tese, produto, ML/XAI e conteúdo jurídico.
>
> **Handoff da sessão (17/11/2026):** [`HANDOFF.md`](HANDOFF.md) — o que foi feito, o que falta e comandos para continuar.

---

## ✅ O QUE FOI FEITO

### v3.4 — ML com features causais, calibração e navegação (17/11/2026)

- [x] **Correção do alvo**: o dataset marcava como "aditivo" contratos com `valorGlobal = 0` e `valorAcumulado > 0`. Eram **2.129 casos = 93,9% de todos os aditivos**, e contaminavam o alvo e o perfil do órgão (alguns órgãos apareciam com 100% de eventos). O alvo agora exige `valorGlobal > 0`. Positivos: **2,15%** na amostra (2,16% na base; antes 2,48%). O construtor `scripts/construir_datasets_pncp.py` também foi corrigido. **CSVs regenerados em 17/11/2026:** 614.281 contratos; alvo estrito 13.281 (2,162%); amostra 2.146 (2,146%); aditivo com valor zero = 0.
- [x] **32 features** (antes 11): perfil histórico do órgão (taxa de eventos e valor médio de contratos **anteriores**, via `merge_asof` por data), risco textual do objeto (TF-IDF 4.000 + regressão logística, OOF), estatísticas do objeto, léxico jurídico/técnico/inovação/sustentabilidade/urgência/risco, compra complexa, valor por dia/palavra e valor frente à média do órgão.
- [x] **Random Forest v3.4**: 120 árvores, profundidade 20, `class_weight=balanced_subsample`; 14,2 MB.
- [x] **Calibração isotônica** e limiar operacional de 19,5% escolhido por F1 out-of-fold (não 0,5). O Brier cai de 0,0241 para 0,0148.
- [x] **Métricas no holdout (20.000)**: AUC-ROC **95,59%**, PR-AUC **46,25%**, F1 **48,59%**, precisão **47,15%**, recall **50,12%**, acurácia no limiar **97,72%**.
- [x] **Baselines**: RF 11 var. AUC 90,99% / F1 34,15%; regressão logística 32 var. AUC 93,95% / F1 39,23%; dummy AUC 50%.
- [x] **Validação temporal** (treino até 2023, teste 2024-2026): AUC 87,12%, PR-AUC 17,79%, F1 22,04%, precisão 26,64%, recall 18,80%.
- [x] **Explicabilidade**: SHAP **assinado** (aumenta/reduz), rótulos legíveis, termos do objeto que mais puxaram o risco textual, perfil do órgão na tela e contrafactuais apenas para fatores positivos e ajustáveis (decil inferior do PNCP; sem deltas irrelevantes).
- [x] **Navegação e layout**: menu mobile unificado, índice do parecer com scrollspy, subnavegação por página, cartões de resumo, medidor de risco com limiar, exportar JSON, copiar/imprimir/baixar, autocomplete de 300 órgãos, dashboard com a mesma identidade e âncoras.
- [x] **Deploy mais leve**: `shap_explainer.pkl` (33,8 MB) deixou de ser serializado; o `TreeExplainer` é construído no primeiro uso a partir do Random Forest. Pacote de modelos: ~18 MB.
- [x] **`feature_utils.py`**: extração do objeto, normalização sem acentos, estatísticas e léxico compartilhados entre treino e inferência (elimina o desvio de domínio de features de texto).
- [x] **Ano saneado**: registros corrompidos (20024, 20224) limitados a 2021-2026.
- [x] **Testes locais**: 12 unitários passando; inferência local e API (`functions-framework`) validadas com o novo pipeline.

> **Deploy concluído em 17/11/2026**: Cloud Function revisão `analisar-minuta-00019-pos` e Hosting. Smoke test **35/35** em `https://publicopiloto.firebaseapp.com` (o domínio `publicopiloto.web.app` apresentou reset de conexão a partir deste ambiente; o conteúdo é o mesmo). As chaves NVIDIA/DeepSeek e as senhas de teste continuam pendentes de rotação (ver abaixo).

### S2 — Artigo 2 e figuras (17/11/2026, em andamento)

- [x] **Figuras novas** (`scripts/gerar_figuras_artigo2.py`): ROC, matriz de confusão, calibração, SHAP beeswarm/waterfall, PR, heatmap IF × vigência e risco textual × órgão, dispersão, Gini vs SHAP, before/after e limiar. O holdout reproduzido confere exatamente com `metricas.json`.
- [x] **Artigo 2 atualizado** (`Tese/artigos_tese/02-Artigo-Tecnologico-Copiloto/artigo_02_tecnologico.html`): resumo, Tabelas 1/2/3a/3b/4/5, Figuras 1–13, validação temporal, conclusões e apêndice C2/C3. O estudo de caso fabricado (E01–E05) foi removido.
- [x] **Cópia pública do Artigo 2 sincronizada** (caminho de figuras `figuras/`).
- [ ] **Tese completa** (`Tese/tese_draft.html`) com os números novos.
- [ ] **Artigo 1** com 614.281 / 8.059 / 1,31% e regressão re-executada (se for usada).
- [ ] **Material suplementar** e demais documentos que citam métricas antigas.
- [x] **Verificação visual** do Artigo 2 (13 figuras, 0 quebradas, 0 erros de JS); falta **deploy do Hosting** + smoke test.
- [ ] **PDF da tese** regenerado.

### v3.3 — Landing com a identidade "Minuta anotada" (30/10/2026)

Detalhamento e guia da identidade: [`docs/v3.3_landing_minuta_anotada_2026-10-30.md`](docs/v3.3_landing_minuta_anotada_2026-10-30.md)

- [x] **Landing refeita** (`public/index.html` + `public/css/landing.css`) no método das marcas de `D:\Dev\cerradofinancas\marketing\brand\`: a página é um documento de licitação anotado pelo copiloto (cabeça corrida, seções §, minuta com notas na margem, quadro com filetes, ressalva)
- [x] **Cores e fontes:** papel `#f5f2eb`, tinta `#15212e`, petróleo `#0f5f58`, vermelho só para risco; Source Serif 4, Public Sans e IBM Plex Mono
- [x] **Conteúdo corrigido:** mockup com números inventados trocado por exemplo ilustrativo; base 572k → 611.896; "8.547 acórdãos TCU" e "Análise de jurisprudência" removidos (sem base no código); Quadro 1 com os 4 modelos e ressalva sobre o desbalanceamento
- [x] **Seções novas:** fases do ciclo, explicabilidade + anonimização, método DSR, nota "não substitui o parecer jurídico"
- [x] **Links:** artigo tecnológico, leis no Planalto e `docs/jornada-diagrama.html` no lugar dos `href="#"`
- [x] `auth.js` e telemetria intactos; módulos e dashboard continuam com `theme.css`
- [x] Verificado em 1440 px e 390 px (sem rolagem lateral, sem erro de JS); deploy do Hosting em 30/10, commit `6b2296a`
- [x] **Módulos na mesma identidade** (`public/css/modulos-minuta.css`, carregado por último): cabeçalho, título, cartões, formulários e o resultado como "Parecer do PubliCopilot"; tela do código de acesso restilizada
- [x] **Módulos, conteúdo:** "8.547 acórdãos TCU", "3.291 TCE", "NER" e "Jurisprudência TCU" removidos; textos fixos acentuados; **bug das abas da Geração** corrigido (`showTab` sem `event`)

### v3.2 — IA DeepSeek, fase do ciclo e acesso provisório (26/10/2026)

Detalhamento completo: [`docs/v3.2_ia_fase_ciclo_2026-10-26.md`](docs/v3.2_ia_fase_ciclo_2026-10-26.md)

- [x] **Senhas removidas** da página pública `jornada-diagrama.html` e de `docs/jornada-cliente.md` (troca das senhas pendente — ver PENDENTE)
- [x] **Acesso provisório por código** nos módulos (`public/js/acesso.js` + header `X-Codigo-Acesso`, hash SHA-256 em `CODIGO_ACESSO_SHA256`); login Firebase continua aceito; Dashboard segue com login
- [x] **CSS dos módulos** restaurado (`public/css/modulos.css` mapeia o design system antigo para o `theme.css` v2.0)
- [x] **Bugs do Módulo 1**: `_clear is not defined`, F1 fixo em 26,39%, SHAP sem ordenação
- [x] **Limite de texto** 50 mil → 300 mil caracteres (`MAX_TAMANHO_TEXTO`)
- [x] **DeepSeek** (`functions/models/deepseek_client.py`, chave no Secret Manager):
  - Módulo 1 — "Entenda o resultado (linguagem simples)" via `modo: "resumo"`
  - Módulo 2 — gerador principal (DeepSeek → NVIDIA → templates), `escopo` completo/cláusulas, base legal + justificativa XAI por cláusula, pontos de atenção, copiar minuta
- [x] **Fase do ciclo de contratação** (`functions/models/fase_ciclo.py`): documento, fase, modalidade, confiança e checklist legal; a IA analisa de acordo com a fase; card com stepper das 4 fases
- [x] **Anonimização** (CPF, e-mail, telefone, matrícula) antes de enviar trechos ao DeepSeek
- [x] **Chamada direta à Cloud Function** (limite de 60 s do rewrite do Hosting causava 502 na geração completa); timeout 420 s
- [x] **Testes**: 12 unitários (`functions/tests/`) + 35 de fumaça em produção (`scripts/smoke_test.py`) — todos OK

| Operação (produção) | Tempo típico |
|---|---|
| Avaliação (quente / cold start) | 2-9 s / ~20 s |
| Resumo em linguagem simples | 3-4 s |
| Geração — cláusulas / edital completo | 17-21 s / 23-33 s |

### Recuperação dos modelos de ML (26/10/2026)

Os 9 arquivos `.pkl` do modelo de Machine Learning estavam perdidos desde a
migração do projeto Firebase. A cadeia de recuperação foi:

1. **Datasets reconstruídos** a partir do banco DuckDB do projeto PNCP
   (`D:\Dev\PNCP\data\pncp.duckdb`), que consolida os mesmos arquivos brutos
   de contratos: `scripts/construir_datasets_pncp.py`.
   - `pncp_contratos_full.csv` — 611.896 contratos deduplicados (191,7 MB)
   - `pncp_target_real.csv` — amostra de 100.000 contratos (31,3 MB)
   - `pncp_compras_complexas.csv` — 7.901 compras complexas (1,29%) (3,8 MB)
2. **Modelos retreinados** em ambiente idêntico ao runtime da Cloud Function
   (Python 3.11.14 + numpy 2.4.6 + pandas 2.3.3 + scikit-learn 1.9.1 +
   shap 0.49.1) via `PubliCopilot/functions/models/train_models.py`.
3. **`.gcloudignore` corrigido** — o `.gitignore` da raiz ignora `*.pkl`, e o
   `.gcloudignore` includia o `.gitignore`, o que excluía os modelos do upload.
   Agora há exceções explícitas para `models/saved/*.pkl`.
4. **Deploy** da Cloud Function (revisão 00008) e do Hosting.

#### Métricas dos modelos em produção

| Métrica | Modelo em produção (Modelo B) | `metricas.json` anterior (19/07/2026) |
|---|---|---|
| Registros de treino | 100.000 | 100.000 |
| População de origem | 611.896 | 572.045 |
| Positivos (evento adverso) | 2,48% | 1,99% |
| Acurácia | 92,62% | 90,96% |
| AUC-ROC | 93,10% | 91,05% |
| F1-Score | 31,27% | 22,67% |
| Precisão / Recall | 20,33% / 67,74% | — |
| CV 5-fold | 92,58% (± 0,32%) | 90,80% (± 0,26%) |
| Matriz de confusão (n=20.000) | VN 18.187 · FP 1.317 · FN 160 · VP 336 | — |

> A acurácia isolada é enganosa: a classe positiva é rara (2,48%) e o classificador
> Dummy atinge 97,52%. O F1 baixo é esperado e reflete a dificuldade de prever
> eventos raros.

**Baselines comparativos** (mesmo split de teste, 20.000 registros):

| Modelo | Acurácia | Precisão | Recall | F1 | AUC-ROC |
|---|---|---|---|---|---|
| RF integrado (11 vars, com IF) | 92,62% | 20,33% | 67,74% | 31,27% | **93,09%** |
| RF sem IF (9 vars) | 91,67% | 18,11% | 66,94% | 28,51% | 91,26% |
| Árvore de Decisão (max_depth=20) | 90,79% | 16,21% | 65,12% | 25,95% | 79,51% |
| Regressão Logística (9 vars) | 71,92% | 6,57% | 78,02% | 12,11% | 80,35% |
| Dummy (classe majoritária) | 97,52% | 0,00% | 0,00% | 0,00% | 50,00% |

> A camada de NLP (Isolation Forest + TF-IDF) e os termos de interação
> acrescentam **+1,83 pp de AUC-ROC** e **+2,76 pp de F1** sobre o RF sem IF,
> sustentando empiricamente a contribuicao do artifacto.

**Importância SHAP (Modelo B)** — `functions/models/saved/metricas.json`:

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

> A camada semantica (interacoes + score de anomalia) responde por **~22%** da
> explicacao SHAP. A importancia de Gini subestima as interacoes — por isso a
> leitura metodologica apoia-se no SHAP.

**Modelo do MVP Streamlit** (`Tese/artigos_tese/03-Produto-Copiloto`), via
`scripts/train_all_models.py`:
- Modelo A (sem vigência): acurácia 91,53% · AUC 91,38% · F1 28,21%
- Modelo B (com vigência): acurácia 92,48% · AUC 92,97% · F1 32,14%

### Correções de bugs em produção

| Bug | Impacto | Correção |
|---|---|---|
| `meta/llama-3.3-70b-instruct` descontinuado pela NVIDIA em 26/08/2026 (HTTP 410) | Módulo de Geração caía silenciosamente no fallback de templates há ~2 meses | Modelo agora é configurável (`NVIDIA_MODEL`), padrão `nvidia/nemotron-3.5-bolt-e4b` |
| `valor` numérico no corpo da requisição quebrava `.replace()` | HTTP 500 no Módulo de Geração via API | `_normalizar_valor()` em `main.py` (aceita número e formato BR) |
| `.lower()` aplicado ao instrumento antes do encoder | `tipo_encoded` era sempre `-1` (categoria desconhecida) — feature com 18% da importância do modelo | `_codificar_categoria()` com resolução case-insensitive nas duas cópias do `risk_engine.py` |
| Interface de avaliação não coletava valor/vigência/UF/instrumento | O RF usava sempre os defaults (R$ 10.000 e 365 dias), ignorando 78% da importância do modelo | 4 campos opcionais adicionados ao formulário e propagados ao backend |
| `shap_values` 3D (shap ≥ 0.45) | Importância SHAP do Modelo A/B calculada sobre a média das duas classes | `scripts/train_all_models.py` extrai `[:, :, 1]` |
| `models_keep.txt` / `limpar_modelos.py` listavam `label_encoder_*.pkl`, mas o treinamento grava `encoder_*.pkl` | `limpar_modelos.py --aplicar` apagaria os encoders e quebraria o runtime | Listas alinhadas aos nomes efetivamente gerados |
| `if_anomaly_score` com **três definições divergentes** (sigmoide+clip no treino de produção, sigmoide no runtime, score bruto no treino da tese) | A feature de anomalia colapsava em ~0 no modelo de produção e as interações do IF recebiam importância 0,00% — a camada semântica estava inerte | Definição única: score bruto do Isolation Forest (`score_samples`), idêntica em treino e inferência |
| Modelo A e Modelo B treinados em **splits diferentes** | Métricas não comparáveis entre si | Split único compartilhado por todos os modelos |
| Baselines (Regressão Logística, Árvore, Dummy) declarados no artigo mas **nunca treinados**; a curva ROC da Figura 7 trazia AUCs inventadas (0,9887 / 0,9770 / 0,8153) | A figura afirmava que o RF sem IF superava o RF integrado — contradizendo a própria tese | Baselines treinados e avaliados no mesmo split; curva ROC gerada dos dados reais |
| `features/.gcloudignore` ignorava os `.pkl` do modelo | Modelos nunca subiam no deploy | Exceções explícitas para `models/saved/*.pkl` |
| `functions/.env.yaml` continha placeholder e foi usado em um deploy | Sobrescreveu a `NVIDIA_API_KEY` da função, desabilitando a geração por IA | Arquivo marcado como "receita, não usar em deploy"; verificação pós-deploy obrigatória |
| `streamlit_app.py` apontava para `Tese/03-Produto-Copiloto` (pasta inexistente) | App não subia | Corrigido para `Tese/artigos_tese/03-Produto-Copiloto` |

### Migração de caminhos (C: → D:)

Todos os scripts com caminhos absolutos `C:\Users\Renato\Documents\Doutorado`
foram migrados para caminhos relativos ao repositório via o novo módulo
`repo_paths.py` (raiz do repo), que expõe `ROOT`, `DATA_DIR`, `DATA_RAW_DIR`,
`THEPAPPER_ROOT`, `ARTIGOS_2026_ROOT` e `CSS_PATH`.

Os arquivos `.md` ainda citam o caminho antigo — mantido como registro
histórico. Para referência vigente, ver `docs/context.md`.

### Migração de projeto Firebase (15/10/2026)

- [x] Projeto `publicopilot` (comercial@cerradofinancas.com.br, billing `conta1` CLOSED) abandonado
- [x] Criado novo projeto `publicopiloto` sob `gestor.renatorosa@gmail.com` com plano **Blaze**
- [x] **Firebase Hosting** — em `publicopiloto.web.app`
  - Landing (`/`), Módulo Avaliação (`/modulo_avaliacao/`), Módulo Geração (`/modulo_geracao/`), Dashboard Admin (`/dashboard/`), Seed Admin (`/seed-admin.html`)
- [x] **Cloud Function** — `analisar_minuta` no ar (Gen2, Python 3.11, 512 MiB, timeout 240 s, maxInstances 10)
- [x] **Firestore Rules + Indexes** — ativos
- [x] Rate limit: 1000 req/min por UID · Audit log em `logs/` a cada chamada
- [x] Diagrama visual — `publicopiloto.web.app/docs/jornada-diagrama.html`

### Autenticação e usuários

- [x] Gestor admin: `gestor.renatorosa@gmail.com` (`admin:true`, `papel:admin`, `orgaoId:gestor`)
- [x] 4 órgãos no Firestore (`orgaos/`): SESP-MT, POLITEC-MT, TJPR, TJRN
- [x] 4 usuários de teste provisioned via `scripts/admin_create_user.py`
- [x] **Fase de demonstração (v3.2):** Módulos de Avaliação e Geração abertos por **código de acesso único** (entregue pelo administrador; não versionado). A API aceita token Firebase **ou** `X-Codigo-Acesso`. Para desligar: `CODIGO_ACESSO_SHA256=""`

### Código e configuração

- [x] `.firebaserc` — `default: publicopiloto`
- [x] `firebase.json` — hosting `public`, rewrite `/api/**` → `analisar_minuta`, runtime `python311`
- [x] `public/js/firebase-init.js` — config do projeto `publicopiloto`
- [x] `functions/main.py` — `_validar_token_firebase()`, CORS por whitelist, rate limit, audit log
- [x] `functions/.env.yaml` — receita das env vars (sem segredos)
- [x] `functions/requirements.txt` — versões **fixadas** no stack exato do treino
- [x] `functions/.gcloudignore` — exceção explícita para os `.pkl` do modelo
- [x] `scripts/admin_create_user.py` — CLI de provisionamento
- [x] `scripts/construir_datasets_pncp.py` — pipeline canônico de datasets (fonte DuckDB)
- [x] `scripts/smoke_test.py` — 35 testes de fumaça em produção (`PUBLI_CODIGO_ACESSO` via env)
- [x] Secret Manager — `DEEPSEEK_API_KEY` (acesso da compute SA via `roles/secretmanager.secretAccessor`)

### Documentação

- [x] `docs/jornada-cliente.md` · `docs/jornada-diagrama.html` · `docs/fase_testes.md`
- [x] `docs/diagrams/01..08-*.md` — 8 diagramas Mermaid + `README.md` índice
- [x] `docs/v3.2_ia_fase_ciclo_2026-10-26.md` — registro da v3.2

---

## ⚠️ PENDENTE

### 🔴 Crítico — Trocar as senhas dos usuários de teste

As senhas do admin e das 4 contas de teste ficaram publicadas na página
`jornada-diagrama.html` e no GitHub. Foram removidas dos arquivos (v3.2), mas
**continuam no histórico do git**. Trocar no Firebase Console →
Authentication → Usuários → Redefinir senha.

### 🟡 Fase de demonstração (v3.2/v3.4)

- **Deploy da v3.4**: concluído em 17/11/2026 (Cloud Function `analisar-minuta-00019-pos` + Hosting). Smoke test 35/35 em `publicopiloto.firebaseapp.com`. O `.web.app` apresentou reset de conexão a partir deste ambiente; validar em outra rede/navegador.
- Rotacionar a chave DeepSeek ao fim dos testes (foi compartilhada em chat):
  `gcloud secrets versions add DEEPSEEK_API_KEY --data-file=<arquivo> --project=publicopiloto`
- Refazer a tela de login e remover o acesso por código (`CODIGO_ACESSO_SHA256=""` + remover `acesso.js`)
- Checklist da fase é por palavras-chave (pode dar falso negativo) — evoluir para classificação semântica
- Nota heurística de conformidade é calibrada para editais/contratos — ponderar pela fase do documento

### 🔴 Crítico — Rotacionar a NVIDIA API Key

A key da NVIDIA está **exposta no histórico git público** do repositório
`github.com/renato0503/TeseDoutorado` (commits `4dec2c8`, `5ab828f`,
`daa334b`, `fa0e4df`, `04ef6d4`). O commit `c447417` removeu a key dos
arquivos, mas o histórico ainda a contém.

**Ação obrigatória (somente o titular da conta pode executar):**

1. Acesse <https://build.nvidia.com/settings/api-keys>
2. **Delete** a key atual
3. **Crie** uma nova
4. Atualize a Cloud Function:
   ```powershell
   # edite functions/.env.yaml com a nova key e:
   cd PubliCopilot
   gcloud functions deploy analisar_minuta --gen2 --region=us-central1 `
     --project=publicopiloto --source=functions --entry-point=analisar_minuta `
     --trigger-http --allow-unauthenticated --runtime=python311 `
     --memory=512MiB --timeout=420s --max-instances=10 --min-instances=0 `
     --concurrency=1 --ingress-settings=all `
     --service-account=1054968391009-compute@developer.gserviceaccount.com `
     --set-secrets=DEEPSEEK_API_KEY=DEEPSEEK_API_KEY:latest `
     --update-env-vars=NVIDIA_API_KEY=<nova-key>
   ```
   > Não use `--env-vars-file`: ele substitui **todas** as variáveis da função.
5. (Opcional, recomendado) Mova a key para o Secret Manager:
   ```powershell
   firebase functions:secrets:set NVIDIA_API_KEY --project publicopiloto
   ```
   e referencie-a com `--set-secrets=NVIDIA_API_KEY=NVIDIA_API_KEY:latest`

**Limpeza do histórico git** (requer force-push; só com autorização explícita):
```bash
pip install git-filter-repo
git filter-repo --path PubliCopilot/migration-backup/service-account-publicopiloto.json \
                --path replace.txt --replace-text <(echo 'nvapi-==>NVIDIA_API_KEY_REDACTED')
git push --force --mirror origin
```

### 🟡 Service account do Firebase

O arquivo `migration-backup/service-account-publicopiloto.json` **nunca foi
commitado** (estava untracked) e foi removido do disco. Ele continua
necessário apenas se você for usar a CLI do `gcloud` com credencial de
service account. Para gerar um novo:
<https://console.cloud.google.com/iam-admin/serviceaccounts>

> Regra: `service-account*.json`, `*service-account-key*.json`, `*.pem` e
> `*.key` estão no `.gitignore` da raiz.

### 🟡 Recomendado

| Item | Descrição |
|---|---|
| Chave como Secret Manager | Migrar `NVIDIA_API_KEY` para Secret Manager (elimina a key de `gcloud functions describe`) |
| Limite de rate | Considerar baixar de 1000 para 100 req/min em produção |
| Logs cleanup | Criar rotina de cleanup para logs com mais de 90 dias |
| Monitoramento | Configurar alertas de custo no Firebase/Cloud |
| Identidade no dashboard | Levar a identidade "Minuta anotada" ao dashboard e ao modal de login; acentuar os textos gerados pelo JS dos módulos |
| Domínio próprio | Configurar domínio próprio (ex.: `publi.cerrado.tech`) no Hosting |
| Versionar datasets | Os CSVs processados vivem em `D:\Dev\PNCP\data\derivados\doutorado`; considerar Git LFS ou espelho no repositório de dados |
| Limpeza de caminhos em `.md` | `docs/context.md`, `imp.produto.md`, `erros_firebase.md` e `STATUS.md` ainda citam `C:\Users\Renato\Documents\Doutorado` |

---

## 📁 Estrutura de Arquivos Importantes

```
PubliCopilot/
├── public/
│   ├── index.html                    # Landing page
│   ├── dashboard/index.html          # Painel admin
│   ├── modulo_avaliacao/index.html   # Módulo de análise (inclui campos de contrato)
│   ├── modulo_geracao/index.html     # Módulo de geração
│   ├── docs/jornada-diagrama.html    # Diagramas visuais (Mermaid.js)
│   └── js/
│   ├── css/modulos.css               # Estilos dos módulos (compat. design system antigo → theme.css v2.0)
│   └── js/
│       ├── firebase-init.js          # Config Firebase SDK (⚠️ apiKey Web, é pública por design)
│       ├── auth.js                   # Lógica de auth
│       ├── acesso.js                 # Acesso provisório por código + URL direta da API
│       └── admin-seed.js             # Seed admin
├── functions/
│   ├── main.py                       # Cloud Function — analisar_minuta (modos: avaliacao, resumo, geracao)
│   ├── tests/test_fase_ciclo.py      # 12 testes unitários (fora do deploy)
│   ├── models/
│   │   ├── deepseek_client.py        # DeepSeek: resumo leigo + geração de edital
│   │   ├── fase_ciclo.py             # Fase do ciclo, checklist legal, anonimização
│   │   ├── risk_engine.py            # Pipeline ML (RF + SHAP + contrafactuais)
│   │   ├── model_loader.py           # Carregador de .pkl (cache singleton)
│   │   ├── preprocessor.py           # 16 regex + heurística
│   │   ├── anomaly_detector.py       # Isolation Forest
│   │   ├── xai_explainer.py          # Explicabilidade
│   │   ├── nvidia_client.py          # NVIDIA NIM API (modelo via NVIDIA_MODEL)
│   │   ├── train_models.py           # Treinamento dos modelos de produção
│   │   └── saved/                    # ✅ 9 .pkl + metricas.json + counterfactual_templates.json
│   ├── requirements.txt              # Versões fixadas = stack de treino
│   ├── .env.yaml                     # Receita das env vars (sem segredos)
│   ├── .gcloudignore                 # Inclui os .pkl no upload
│   └── train_venv/                   # Ambiente local de treino (gitignored)
├── scripts/
│   ├── admin_create_user.py          # CLI de provisionamento
│   └── smoke_test.py                 # 35 testes de fumaça em produção
├── firestore.rules                   # Regras de segurança
├── firestore.indexes.json            # Índices compostos
├── firebase.json
└── .firebaserc
```

---

## 🔑 Credenciais

### Firebase (publicopiloto)
| Item | Valor |
|---|---|
| Project ID | `publicopiloto` |
| Project Number | `1054968391009` |
| Auth Domain | `publicopiloto.firebaseapp.com` |
| Storage Bucket | `publicopiloto.firebasestorage.app` |

> A `apiKey` do Firebase Web (`public/js/firebase-init.js`) é pública por
> design — é distribuída a todo navegador. A proteção real está nas
> `firestore.rules`. Não use a `apiKey` como credencial de servidor.

### Cloud Function
| Item | Valor |
|---|---|
| URL | `https://us-central1-publicopiloto.cloudfunctions.net/analisar_minuta` |
| Runtime | Python 3.11 (Gen2) |
| Memory | 512 MiB |
| Timeout | 420 s (o front chama a função direto; o rewrite `/api/**` do Hosting corta em 60 s) |
| Max Instances | 10 |
| NVIDIA API Key | 🔴 **ROTACIONAR** — ver "PENDENTE" |
| Modelo NVIDIA | `nvidia/nemotron-3.5-bolt-e4b` (env `NVIDIA_MODEL`) — fallback da geração |
| DeepSeek API Key | Secret Manager `DEEPSEEK_API_KEY` (`--set-secrets`) — nunca em arquivo |
| Modelo DeepSeek | `deepseek-chat` (env `DEEPSEEK_MODEL`) — resumo leigo + gerador principal |
| Limite de texto | 300.000 caracteres (env `MAX_TAMANHO_TEXTO`) |
| Acesso provisório | env `CODIGO_ACESSO_SHA256` (hash do código; `""` desliga) |

### Service Account
```
firebase-adminsdk-fbsvc@publicopiloto.iam.gserviceaccount.com
```
Chave JSON: **não versionar** (já está no `.gitignore`).
