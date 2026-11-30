# PubliCopilot (Copiloto Algorítmico)

**Copiloto Algorítmico para Compras Públicas Complexas**

Plataforma de apoio à decisão para avaliação de editais e geração de cláusulas
para compras públicas complexas (inovação, TI, sustentabilidade), com **ML real**
servido 100% no Firebase.

**URL Produção:** https://publicopiloto.web.app
**Projeto Firebase:** publicopiloto
**Última atualização:** 17 de Novembro de 2026 (v3.4 — deploy concluído)

---

## Estado Atual (17/11/2026)

| Componente | URL/Local | Status |
|------------|-----------|--------|
| Front-end (Hosting) | https://publicopiloto.web.app | 🟢 Online |
| Acesso aos módulos | Código de acesso provisório (fase de demonstração) | 🟢 Ativo — login Firebase também aceito |
| Auth Firebase | Login/Cadastro/Google (Dashboard admin) | 🟢 Deployado |
| Firestore Rules | Regras de usuários/perfis | 🟢 Deployado |
| Cloud Function `analisar_minuta` | `us-central1-publicopiloto.cloudfunctions.net/analisar_minuta` | 🟢 `analisar-minuta-00019-pos` (420 s) |
| Chamada da API | Front chama a função **direto** (o rewrite `/api/**` do Hosting corta em 60 s) | 🟢 |
| Modelos ML | `functions/models/saved/` | 🟢 RF v3.4 + IF + texto + calibração (AUC 95,59%) |
| DeepSeek API | `deepseek-chat` — resumo leigo (Módulo 1) e gerador principal (Módulo 2) | 🟢 Chave no Secret Manager |
| Fase do ciclo de contratação | `functions/models/fase_ciclo.py` — documento, fase, modalidade, checklist legal | 🟢 Ativo |
| NVIDIA API | `nvidia/nemotron-3.5-bolt-e4b` (env `NVIDIA_MODEL`) | 🟢 Fallback da geração |
| Testes | 12 unitários + 35 de fumaça em produção | 🟢 35/35 (0 falhas) |
| Rate limiting | 1000 req/min por usuário (configurável via `MAX_REQ_PER_MIN`) | 🟢 Implementado |
| Security headers | X-Frame-Options, X-Content-Type-Options | 🟢 Configurados em `firebase.json` |
| Cadastro multi-orgão (SESP-MT, Politec-MT, TJPR, TJRN) | provisionamento via `scripts/admin_create_user.py` | 🟢 Pronto |
| Audit log em `logs/` | telemetria de UI + API | 🟢 Ativo |
| Dashboard admin com filtro por orgão | `dashboard/index.html` | 🟢 Ativo |
| Persistência de editais gerados | coleção `editais/` | 🟢 Ativo |

> **v3.4 no ar (17/11/2026):** Cloud Function `analisar-minuta-00019-pos` +
> Hosting. Smoke test **35/35** em `publicopiloto.firebaseapp.com`. O domínio
> `publicopiloto.web.app` apresentou reset de conexão a partir deste ambiente;
> validar em outra rede/navegador.

---

## Arquitetura

```
PubliCopilot/
├── firebase.json                      # Rewrites /api/** -> function; runtime python311
├── firestore.rules                    # Regras de segurança do Firestore
├── limpar_modelos.py                  # Script de limpeza (manutenção)
├── README.md                          # Este arquivo
├── public/                            # FRONT-END (deployado)
│   ├── index.html                     # Landing "Minuta anotada" + botões Login/Cadastro
│   ├── css/landing.css                # Identidade da landing (docs/v3.3_landing_minuta_anotada_2026-10-30.md)
│   ├── theme.css
│   ├── publicopilot.png
│   ├── css/auth.css                   # Estilos do modal de auth
│   ├── css/modulos.css                # Estilos dos módulos (compat. com theme.css v2.0)
│   ├── css/modulos-minuta.css         # Identidade "Minuta anotada" nos módulos
│   ├── css/app.css                    # Navegação, índice do parecer, SHAP e impressão
│   ├── js/firebase-init.js            # Inicialização Firebase (App, Auth, Firestore)
│   ├── js/auth.js                     # Sistema de autenticação completo
│   ├── js/acesso.js                   # Acesso provisório por código + URL da API
│   ├── js/app-ui.js                   # Menu mobile, scrollspy, copiar/baixar/imprimir
│   ├── data/orgaos.json               # 300 órgãos para autocomplete
│   ├── modulo_avaliacao/index.html    # Avaliação + risco calibrado + SHAP assinado
│   └── modulo_geracao/index.html      # Geração (DeepSeek) com base legal e XAI
├── scripts/smoke_test.py              # 35 testes de fumaça em produção
└── functions/                         # BACK-END (Cloud Function Gen2, Python 3.11)
    ├── main.py                        # Modos avaliacao/resumo/geracao; CORS; auth JWT ou código
    ├── requirements.txt               # Versões fixadas = stack de treino
    ├── tests/test_fase_ciclo.py       # 12 testes unitários (fora do deploy)
    └── models/
        ├── deepseek_client.py         # DeepSeek: resumo leigo + geração de edital
        ├── fase_ciclo.py              # Fase do ciclo, checklist legal, anonimização LGPD
        ├── nvidia_client.py           # NVIDIA NIM (fallback da geração)
        ├── preprocessor.py            # Regex 16 clausulas + TF-IDF
        ├── feature_utils.py           # Features de texto compartilhadas treino/inferência
        ├── risk_engine.py             # RF + calibração + SHAP assinado + contrafactuais
        ├── anomaly_detector.py        # Isolation Forest
        ├── xai_explainer.py           # Templates XAI
        ├── model_loader.py            # Cache singleton (.pkl) e perfil de órgãos
        ├── train_models.py            # Treino v3.4 (32 features + calibração)
        └── saved/                     # ~18 MB (shap_explainer reconstruído no runtime)
            ├── random_forest.pkl              (14,2 MB, 32 features)
            ├── isolation_forest.pkl           (0,8 MB)
            ├── text_risk_model.pkl            (0,2 MB)
            ├── calibracao.pkl                 (2 KB)
            ├── orgao_profile.json             (2,1 MB)
            ├── feature_labels.json            (1,6 KB)
            ├── scaler.pkl                     (1 KB)
            ├── tfidf_vectorizer.pkl           (20 KB)
            ├── shap_background.pkl            (129 KB)
            ├── shap_values_sample.pkl         (77 KB)
            ├── shap_feature_values.pkl        (78 KB)
            ├── feature_columns.pkl            (0,6 KB)
            ├── encoder_uf.pkl / encoder_tipo.pkl
            ├── counterfactual_templates.json
            ├── metricas.json
            └── models_keep.txt
```

---

## Pipeline de ML (Módulo de Avaliação)

O front (`modulo_avaliacao`) faz `POST /api/analisar` com `{texto, valor?, vigencia_dias?}`.
A Cloud Function executa, em Python 3.11 real:

1. **NLP/Regex** — 16 padrões de cláusulas (Lei 14.133/2021) → cláusulas + lacunas.
2. **Score heurístico** (0–100) com pesos por cláusula.
3. **Features do objeto** — estatísticas textuais, léxico jurídico/técnico, complexidade e valor por dia/palavra.
4. **Risco textual** — TF-IDF (4.000 termos) + regressão logística, treinada out-of-fold.
5. **Isolation Forest + TF-IDF** (15k objetos PNCP) → atipicidade textual.
6. **Perfil histórico do órgão** — taxa de eventos e valor médio de contratos **anteriores** ao contrato analisado (merge_asof por data; sem vazamento do desfecho).
7. **Random Forest** (100k contratos, 32 features, 120 árvores) → `rf_proba_bruto`.
8. **Calibração isotônica** → `rf_proba` calibrada e limiar operacional de 19,5%.
9. **SHAP TreeExplainer** → contribuição **assinada** por fator, termos do objeto e contrafactuais.
10. Recomendações híbridas (lacunas + SHAP) com fundamentos (Williamson, LGPD, LC 182).
7. **Fase do ciclo de contratação** (`fase_ciclo.py`, local, sem IA externa) — identifica o
   documento (DFD, ETP, TR, edital, aviso, contrato, ARP, aditivo, fiscalização), a fase
   (planejamento → seleção → contratação → execução), a modalidade e verifica o checklist
   legal da fase (art. 6º XXIII, 18, 25, 72, 74, 92...). Campo `fase_ciclo` na resposta.

Depois de exibir o relatório, o front pede `modo: "resumo"`: o **DeepSeek** recebe o resultado,
o checklist da fase e um trecho do documento **anonimizado** (CPF, e-mail, telefone e matrícula
mascarados) e escreve "Entenda o resultado (linguagem simples)" — começando pela fase do ciclo e
cobrando apenas o que a lei exige naquela fase.

O Módulo de Geração usa `modo: "geracao"` com `escopo` `completo` ou `clausulas`. Cadeia:
**DeepSeek → NVIDIA → templates estáticos** (campo `fonte` indica qual gerou). Cada cláusula traz
`fundamento_legal` e justificativa XAI; a resposta inclui `pontos_atencao` antes de publicar.

Detalhes da v3.2: [`docs/v3.2_ia_fase_ciclo_2026-10-26.md`](docs/v3.2_ia_fase_ciclo_2026-10-26.md).

---

## Integração NVIDIA IA (25/07/2026)

O Módulo de Geração agora usa a **NVIDIA AI Foundation API** com o modelo `nvidia/nemotron-3.5-bolt-e4b`.

**Arquivo:** `functions/models/nvidia_client.py`

### Funcionalidades
1. **Gerar minuta de edital:** `gerar_minuta()` — recebe tipo, descrição, valor, vigência; retorna JSON com minuta completa, cláusulas e justificativas XAI
2. **Sugestão de reescrita:** `gerar_sugestao_reescrita()` — preenche lacunas contratuais com IA

### Segurança
- Chave API em `env/.env` (protegido por `.gitignore`)
- Em produção, configurada via env var `NVIDIA_API_KEY` no Cloud Function
- Fallback automático para templates estáticos se API indisponível

---

## Métricas Reportadas (v3.4 — Produção)

- **Acurácia no limiar operacional:** 97,72%
- **AUC-ROC:** 95,59%
- **PR-AUC (average precision):** 46,25%
- **F1-Score:** 48,59% · **Precisão:** 47,15% · **Recall:** 50,12%
- **Brier calibrado:** 0,0148 (bruto: 0,0241)
- **Limiar operacional:** 19,5% (escolhido por F1 out-of-fold; não 0,5)
- **N observados:** 100.000 contratos PNCP (amostra de 614.281 deduplicados)
- **Features:** 32 (texto, órgão, valor, vigência, anomalia e risco textual)
- **Treino:** 17/11/2026 · `functions/models/saved/metricas.json`

**Baselines no mesmo holdout (20.000 contratos):**

| Modelo | Precisão | Recall | F1 | AUC-ROC |
|---|---|---|---|---|
| RF v3.4 (32 var., calibrado) | 47,15% | 50,12% | **48,59%** | **95,59%** |
| RF 11 var. (retreinado no alvo corrigido) | 27,88% | 44,06% | 34,15% | 90,99% |
| Regressão logística (32 var.) | 30,70% | 54,31% | 39,23% | 93,95% |
| Dummy (classe majoritária) | 0,00% | 0,00% | 0,00% | 50,00% |

**Validação temporal** (treino até 2023, teste 2024-2026): AUC 87,12% ·
PR-AUC 17,79% · F1 22,04% · precisão 26,64% · recall 18,80%. É o teste mais
honesto de generalização: o modelo é retreinado apenas com o passado.

> **Nota metodológica:** A acurácia isolada é métrica enganosa em problemas
> com classes desbalanceadas. Um classificador trivial que sempre prediz "sem
> evento" obteria ~97,5% de acurácia. AUC-ROC, PR-AUC, F1 e Brier oferecem
> visão complementar da qualidade discriminante e da calibração.

> **Alvo:** evento adverso observável do PNCP — aditivo de valor
> (`valorAcumulado > valorGlobal * 1.10`, com `valorGlobal > 0`) ou múltiplas
> retificações (`numeroRetificacao >= 2`). 2,15% de positivos (2,16% na base completa). O construtor
> `scripts/construir_datasets_pncp.py` também exige `valorGlobal > 0`; regenere
> os CSVs antes de análises que usem `aditivo_valor`. `vigencia_curta`,
> `adesao_ata` e `remanejamento` ficam fora deste alvo: são fenômenos
> diferentes e inflariam a classe positiva com contratos de rotina.

---

## Planejamento (v3.5+)

O plano de sprints para tese, produto, ML/XAI e conteúdo jurídico está em
[`docs/SPRINTS.md`](docs/SPRINTS.md). Ele parte do baseline v3.4 (alvo corrigido,
AUC 95,59%, F1 48,59%) e organiza as melhorias em 9 sprints de 2 semanas.

O registro da sessão de 17/11/2026 — o que foi feito, o que falta e os comandos
para continuar — está em [`HANDOFF.md`](HANDOFF.md).

---

## Retreinamento dos Modelos

Os modelos são serializados com `pickle`, então a versão do scikit-learn/shap
usada no treino **precisa** ser a mesma do runtime — caso contrário o
carregamento falha com `InconsistentVersionWarning`.

`functions/requirements.txt` está com versões **fixadas** exatamente no stack
de treino. Para reproduzir:

```powershell
cd PubliCopilot/functions
uv venv --python 3.11 train_venv
uv pip install --python train_venv\Scripts\python.exe -r requirements.txt
.\train_venv\Scripts\python.exe models\train_models.py
```

Antes de treinar, regenere os datasets a partir do DuckDB do projeto PNCP:

```powershell
python ..\scripts\construir_datasets_pncp.py
```

> Os `.pkl` estão no `.gitignore` da raiz (repositório leve), mas o
> `.gcloudignore` da função tem exceção explícita para `models/saved/*.pkl` —
> sem ela os modelos não são enviados no deploy.

---

## Pré-requisitos

- **Plano Blaze** no Firebase (a Cloud Function Python exige cobrança habilitada;
  o plano Spark gratuito não roda Cloud Functions).
- Node.js 20+ e Firebase CLI: `npm install -g firebase-tools`
- Python 3.11 local (para treinar/testar a função; use `uv venv --python 3.11`)
- `uv` para gerenciar o ambiente isolado de treino

---

## Deploy

### Cloud Function (via gcloud)
```powershell
cd D:\Dev\Doutorado\PubliCopilot
gcloud config set account gestor.renatorosa@gmail.com
gcloud functions deploy analisar_minuta --gen2 --region=us-central1 `
  --project=publicopiloto --source=functions --entry-point=analisar_minuta `
  --trigger-http --allow-unauthenticated --runtime=python311 `
  --memory=512MiB --timeout=420s --max-instances=10 --min-instances=0 `
  --concurrency=1 --ingress-settings=all `
  --service-account=1054968391009-compute@developer.gserviceaccount.com `
  --set-secrets=DEEPSEEK_API_KEY=DEEPSEEK_API_KEY:latest
```

> Sem `--env-vars-file`, o deploy **mantém** as variáveis já configuradas na função.
> `--env-vars-file` substitui o conjunto inteiro: variáveis não listadas são
> **removidas** (ver `functions/.env.yaml`, que é só a receita). A chave do
> DeepSeek vem do Secret Manager e nunca entra em arquivo.

### Testes
```powershell
cd PubliCopilot\functions
.\train_venv\Scripts\python.exe -m pytest tests -q          # 12 unitários

$env:PUBLI_CODIGO_ACESSO = "<codigo>"
python ..\scripts\smoke_test.py                             # 35 em produção
python ..\scripts\smoke_test.py --sem-ia                    # sem consumir DeepSeek/NVIDIA
```

### Hosting + Functions (via Firebase CLI)
```bash
cd PubliCopilot
firebase login
firebase use publicopiloto
firebase deploy          # hosting + functions
firebase deploy --only functions
firebase deploy --only hosting
```

### Permissões IAM (para acesso direto à URL da function)
Adicionar no [Firebase Console](https://console.firebase.google.com/project/publicopilot/functions) > Cloud Functions > `analisar_minuta` > Permissões > `allUsers` > `Cloud Functions Invoker`.

---

## Testar a função localmente

```bash
cd functions
python -m pip install -r requirements.txt
python -m pip install functions-framework
functions-framework --target analisar_minuta --port 8080

# em outro terminal:
curl -X POST http://localhost:8080/ -H "Content-Type: application/json" \
  -d '{"texto":"Contratacao de sistema de IA. Lei 14.133/2021. Vigencia 24 meses."}'
```

---

## URLs

- **Produção (Hospedagem):** https://publicopiloto.web.app
- **API de análise (usada pelo front):** https://us-central1-publicopiloto.cloudfunctions.net/analisar_minuta
- **Rewrite legado:** https://publicopiloto.web.app/api/analisar (limite de 60 s do Hosting)

---

## Segurança

- Regras de Firestore para operações autenticadas.
- Credenciais em `env/` (gitignored).
- **CORS restrito** (corrigido em 19/07/2026): apenas origens autorizadas via env var
  `ALLOWED_ORIGINS` (padrão: `https://publicopilot.web.app,https://publicopilot.firebaseapp.com`).
- Adicionado header `Vary: Origin` para cache CDN correto.
- Modelos pickle com `scikit-learn==1.9.0` fixado (evita `InconsistentVersionWarning`).

---

## Manutenção

### Limpar modelos duplicados

```bash
python limpar_modelos.py            # dry-run (mostra o que faria)
python limpar_modelos.py --aplicar  # executa a limpeza
```

**Arquivos mantidos (11):** random_forest.pkl, isolation_forest.pkl, tfidf_vectorizer.pkl, scaler.pkl, shap_explainer.pkl, shap_background.pkl, feature_columns.pkl, label_encoder_uf.pkl, label_encoder_tipo.pkl, counterfactual_templates.json, metricas.json.

**Arquivos deletados (4):** random_forest_sem_vigencia.pkl (12,4 MB), scaler_sem_vigencia.pkl (0,9 KB), feature_columns_sem_vigencia.pkl (0,2 KB), shap_values_sample.pkl (51,7 KB).

A lista canônica está em `functions/models/saved/models_keep.txt`.

---

## Autenticação (Firebase Auth)

> **Fase de demonstração (v3.2):** os Módulos de Avaliação e Geração estão abertos por
> um **código de acesso único** (`public/js/acesso.js`, header `X-Codigo-Acesso`, hash em
> `CODIGO_ACESSO_SHA256`), até a tela de login ser refeita. A API continua aceitando o
> token Firebase descrito abaixo, e o Dashboard admin continua exigindo login.
> Para desligar o acesso por código: `CODIGO_ACESSO_SHA256=""`.

O produto implementa **autenticação obrigatória** para acessar os módulos de avaliação e geração.

### Fluxo de Cadastro
1. Usuário clica em **"Cadastrar"** no header.
2. Preenche: **Nome completo**, **WhatsApp (com DDD)**, **E-mail**, **Senha** (≥8 chars, 1 maiúscula, 1 minúscula, 1 número), **Confirmação de Senha**.
3. Resolve um **CAPTCHA matemático** (anti-bot).
4. Conta criada via `firebase.auth.createUserWithEmailAndPassword`.
5. Perfil salvo em `usuarios/{uid}` no Firestore com campos `papel: 'usuario'`.

### Fluxo de Login
- **Email + Senha** (tradicional)
- **Google OAuth** (popup)
- Token JWT ID é gerado e enviado no header `Authorization: Bearer <token>` para a Cloud Function.

### Validação no Backend (`main.py`)
A função `_validar_token_firebase()` valida o token usando `firebase-admin` SDK:
- Verifica assinatura JWT
- Verifica `aud` (audience == project ID)
- Verifica `exp` (expiração)
- Retorna `uid` e `email` do usuário autenticado

Para desenvolvimento local, defina `SKIP_AUTH=1` para bypassar a validação.

### Regras Firestore (`firestore.rules`)
- **Coleção `usuarios`**: usuário lê apenas seu próprio perfil
- **Coleção `avaliacoes`**: leitura apenas do próprio usuário + admin
- **Coleção `editais`**: leitura apenas do próprio usuário + admin
- **Coleção `logs`**: leitura apenas admin, criação autenticada

---

## Histórico de Versões

| Data | Versão | Mudanças |
|------|--------|----------|
| 18/07/2026 | v1.0 | Deploy inicial (hosting only); front-end online |
| 19/07/2026 | v1.1 | Métricas honestas; CORS restrito; modelos limpos (-12,17 MB); requirements.txt sincronizado; front-end v1.1 deployado |
| 19/07/2026 | v1.2 | **Sistema de autenticação completo**: login email/senha, Google OAuth, cadastro com nome+whatsapp+email+senha+confirmação+CAPTCHA matemático. Validação JWT na Cloud Function via firebase-admin. Firestore Rules atualizadas. Front-end v1.2 deployado. |
| 19/07/2026 | v1.3 | Deploy da Cloud Function `analisar_minuta` com auth JWT, lazy load, retreino com target observável (AUC 91,05%) |
| 25/07/2026 | v2.1 | **NVIDIA IA integrada** — geração de editais com llama-3.3-70b. **Bug corrigido**: `uf_encoded`/`tipo_encoded` usando `OrdinalEncoder` real. **Logging estruturado** nos 4 módulos. **Counterfactual templates expandido** para 12 features. **XSS sanitizado** (modulo_geracao + modulo_avaliacao). **Rate limiting** (30 req/min). **Unicode normalization** (NFKD). **Menu mobile** + fix `showTab()`. |
| Outubro/2026 | v3.0 | **Fase de testes multi-orgão (SESP-MT, Politec-MT, TJPR, TJRN)**. Cadastro manual via `scripts/admin_create_user.py`. Coleção `orgaos/` populada automaticamente. Audit log completo (`logs/`) com telemetria de UI + API. Dashboard admin com métricas por orgão, persistência de editais em `editais/`. Rate limit configurável via `MAX_REQ_PER_MIN` (default 1000/min). Veja `docs/fase_testes.md` para detalhes. |
| 26/10/2026 | v3.1 | **Recuperação completa dos modelos de ML** (perdidos na migração): datasets reconstruídos a partir do DuckDB do PNCP (611.896 contratos), 9 `.pkl` retreinados em ambiente idêntico ao runtime (Python 3.11 / sklearn 1.9.1 / shap 0.49.1), `.gcloudignore` corrigido para enviar os modelos no deploy. **Bug do modelo NVIDIA descontinuado** (`meta/llama-3.3-70b-instruct` saiu de mercado em 26/08/2026 → HTTP 410) corrigido com `nvidia/nemotron-3.5-bolt-e4b`; a Geração voltou a usar IA. **HTTP 500** na Geração com `valor` numérico corrigido. **`tipo_encoded` sempre `-1`** corrigido (resolução case-insensitive do encoder). **UI de avaliação** agora coleta valor, vigência, UF e instrumento — sem eles o RF usava defaults e 78% da importância do modelo ficava sem sinal. Timeout da função 120s → 240s. Métricas de produção: acurácia 92,62% · AUC 93,10% · F1 31,27%. |
| 26/10/2026 | v3.2 | **DeepSeek integrado** (chave no Secret Manager): resumo "Entenda o resultado (linguagem simples)" no Módulo 1 e gerador principal do Módulo 2 (fallback NVIDIA → templates), com base legal por cláusula, pontos de atenção e escopo completo/cláusulas. **Fase do ciclo de contratação**: documento, fase, modalidade e checklist legal; a IA analisa de acordo com a fase; anonimização LGPD antes do envio. **Acesso provisório por código** nos módulos. **Senhas expostas** removidas das páginas. **CSS dos módulos** restaurado (`modulos.css`). Bugs: `_clear is not defined`, F1 fixo, SHAP sem ordem, justificativas XAI da Geração nunca exibidas. Limite de texto 50k → 300k. Front chama a função direto (limite de 60 s do Hosting causava 502); timeout 420 s. 12 testes unitários + 35 de fumaça. Detalhes: `docs/v3.2_ia_fase_ciclo_2026-10-26.md`. |
| 30/10/2026 | v3.3 | **Landing com a identidade "Minuta anotada"** (`css/landing.css`): a página vira um documento de licitação anotado (papel, tinta e petróleo; Source Serif 4, Public Sans, IBM Plex Mono), no método das marcas de `cerradofinancas/marketing`. Números alinhados ao STATUS (611.896 contratos, Quadro 1 com os baselines e ressalva do desbalanceamento); afirmações sem base no código removidas (8.547 acórdãos TCU, jurisprudência); links vazios corrigidos. Módulos na mesma identidade (`css/modulos-minuta.css`), com números sem base removidos e o bug das abas da Geração corrigido. Detalhes: `docs/v3.3_landing_minuta_anotada_2026-10-30.md`. |
| 17/11/2026 | v3.4 | **ML com features causais e calibração**: 32 features (perfil histórico do órgão somente com contratos anteriores, risco textual TF-IDF+logística, estatísticas do objeto, léxico, compra complexa, valor por dia/palavra); Random Forest calibrado por isotônica; limiar operacional de 19,5% escolhido por F1 out-of-fold. Métricas: AUC 95,59%, PR-AUC 46,25%, F1 48,59%, Brier 0,0148 (antes: AUC 93,10%, F1 31,27%). Validação temporal (treino até 2023): AUC 87,12%, F1 22,04%. **Navegação e leitura**: índice do parecer com scrollspy, menu mobile unificado, cartões de resumo, medidor de risco com limiar, SHAP assinado (aumenta/reduz), termos do objeto, perfil do órgão, exportar JSON, copiar/imprimir/baixar, autocomplete de 300 órgãos e dashboard com a mesma navegação. `shap_explainer.pkl` aposentado (reconstruído no runtime). |
