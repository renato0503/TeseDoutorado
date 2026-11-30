# PubliCopilot (Copiloto Algorítmico para Compras Públicas Complexas)

[![Status](https://img.shields.io/badge/Status-Produ%C3%A7%C3%A3o-green.svg)]()
[![Auth](https://img.shields.io/badge/Auth-Firebase_+_JWT-blue.svg)]()
[![Model](https://img.shields.io/badge/AI-Explainable_(XAI)-purple.svg)]()
[![ML](https://img.shields.io/badge/ML-Treinado_(PNCP)-orange.svg)]()
[![Deploy](https://img.shields.io/badge/Deploy-Firebase_Blaze-red.svg)]()
[![Version](https://img.shields.io/badge/Version-3.3_(30_10_2026)-yellow.svg)]()

Bem-vindo ao **PubliCopilot**, o exoesqueleto cognitivo criado para apoiar pregoeiros e gestores públicos na estruturação de **Compras Complexas** (Inovação, TI, ESG).

Desenvolvido como produto empírico da Tese de Doutorado na Fucape Business School, este artefato resolve a dor da assimetria informacional e da latência decisória, garantindo **Accountability**, explicabilidade via XAI e legalidade aos processos licitatórios.

## O Problema que Resolvemos

Gestores públicos sofrem com o "apagão técnico" ao tentar redigir editais de tecnologia avançada contra um mercado privado oligopolista e hiper-especializado. A insegurança jurídica leva a editais direcionados ou mal formulados, que são sumariamente punidos por Tribunais de Contas ou impugnados pelo mercado.

## Status Atual (v3.4 — 17/11/2026)

| Componente | URL/Local | Status |
|------------|-----------|--------|
| Front-end (Firebase Hosting) | https://publicopiloto.web.app | 🟢 Online |
| Cloud Function `analisar_minuta` | /api/analisar | 🟢 Deployada |
| Cloud Function `set_admin_claim` | /set_admin_claim | ⚠️ Pendente deploy |
| Firebase Authentication | login email/senha + Google | 🟢 Ativo |
| Firestore Rules (RBAC) | isAdminByClaim / isOwner | 🟢 Ativo |
| 18 artefatos de ML + JSON | functions/models/saved/ | 🟢 ~18 MB |

## Como Funciona (XAI + Design Science Research)

Ao submeter a minuta do Edital (texto via textarea), o backend Python passa o texto por cinco filtros integrados:

1. **NLP/Regex (16 padrões):** Identifica cláusulas contratuais obrigatórias (Lei 14.133/2021) → cláusulas + lacunas.
2. **TF-IDF + Isolation Forest:** Vetoriza o objeto em 500 features e detecta anomalias contra 15.000 contratos do PNCP.
3. **Random Forest (32 features):** Prediz risco com modelo treinado em 100.000 contratos PNCP.
4. **SHAP TreeExplainer:** Explica qual feature mais contribuiu para o score, garantindo transparência.
5. **Contrafactuais normativos:** Recomendações de ajustes com fundamentação jurídica.

**Métricas oficiais (v3.4, 17/11/2026):**
- **Acurácia (limiar 19,5%):** 97,72%
- **AUC-ROC:** 95,59%
- **PR-AUC:** 46,25%
- **F1-Score:** 48,59% (precisão 47,15%; recall 50,12%; 2,15% de positivos)
- **Brier calibrado:** 0,0148
- **Validação temporal (AUC / F1):** 87,12% / 22,04%

> Nota: A acurácia isolada é métrica enganosa em problemas com classes desbalanceadas. Um classificador trivial que sempre prediz "sem evento" obteria ~97,9% de acurácia. AUC-ROC, PR-AUC e F1 oferecem visão complementar da qualidade discriminante.

## Sistema de Autenticação (v3.4)

O PubliCopilot v3.4 implementa **autenticação obrigatória** com Firebase Authentication:

### Fluxo de Cadastro
1. Usuário clica em **"Solicitar Acesso"** no header da landing page.
2. Preenche: **Nome completo** (3-100 chars), **WhatsApp com DDD** (10-11 dígitos), **E-mail**, **Senha forte** (≥8 chars, 1 maiúscula, 1 minúscula, 1 número), **Confirmação de Senha**.
3. Resolve um **CAPTCHA matemático** (anti-bot: `a OP b = ?`).
4. Conta criada via `firebase.auth.createUserWithEmailAndPassword`.
5. Perfil salvo em `usuarios/{uid}` no Firestore com `papel: 'usuario'`.

### Fluxo de Login
- **Email + Senha** (tradicional) — Firebase Auth SDK
- **Google OAuth** (popup) — `signInWithPopup(GoogleAuthProvider)`
- Token JWT ID é gerado e enviado no header `Authorization: Bearer <token>` para a Cloud Function

### RBAC (Role-Based Access Control)
- **Custom claim `admin: true`** no token JWT (definida via Cloud Function `set_admin_claim`)
- Coleção `usuarios` no Firestore com campo `papel: 'admin'|'usuario'`
- Firestore Rules checam `request.auth.token.admin == true` para operações sensíveis

### Validação no Backend (`main.py`)
A função `_validar_token_firebase()` valida o token usando `firebase-admin` SDK:
- Verifica assinatura JWT
- Verifica `aud` (audience == project ID)
- Verifica `exp` (expiração)
- Retorna `uid` e `email` do usuário autenticado

Para desenvolvimento local, defina `SKIP_AUTH=1` para bypassar a validação.

## Modelo de acesso e uso

### Uso acadêmico e institucional
- Código-fonte aberto sob licença MIT.
- Autenticação obrigatória e controle de acesso por papel (RBAC).
- Análise de minutas com ML real, detecção de lacunas e explicações SHAP.
- Documentação técnica e protocolo de avaliação com especialistas disponíveis no repositório.

### Uso em produção
- A aplicação é operada em ambiente institucional, com limites de uso e trilha de auditoria.
- A adoção por órgãos públicos é acompanhada de treinamento e de revisão humana obrigatória.
- O artefato é um apoio à decisão: não substitui o parecer jurídico nem a autoridade do gestor.

## Arquitetura (v3.4 — Firebase)

```
PubliCopilot/
├── firebase.json                      # Rewrites /api/** → function; runtime python311
├── firestore.rules                    # Regras RBAC com custom claim admin
├── limpar_modelos.py                  # Script de manutenção de modelos
├── README.md                          # Este arquivo
├── public/                            # FRONT-END (deployado)
│   ├── index.html                     # Landing page design elite
│   ├── theme.css                      # Design system (700+ linhas)
│   ├── publicopilot.png
│   ├── css/auth.css                   # Estilos modal auth + user menu
│   ├── js/firebase-init.js            # Singleton + whenFirebaseReady()
│   ├── js/auth.js                     # Sistema auth completo + captcha
│   ├── js/admin-seed.js               # Auto-seed do admin
│   ├── modulo_avaliacao/index.html    # Auth gate + Bearer token
│   └── modulo_geracao/index.html      # Auth gate
└── functions/                         # BACK-END
    ├── main.py                        # analisar_minuta + set_admin_claim
    ├── requirements.txt               # scikit-learn==1.9.0 + firebase-admin
    └── models/                       # 18 artefatos de ML (~18 MB)
        ├── preprocessor.py            # 16 regex, lacunas, scoring
        ├── risk_engine.py             # RF + SHAP + contrafactuais
        ├── anomaly_detector.py        # TF-IDF + Isolation Forest
        ├── xai_explainer.py           # Templates XAI normativos
        ├── model_loader.py            # Cache singleton .pkl
        ├── train_models.py
        └── saved/                     # 11 .pkl + metricas.json
```

## Stack Tecnológico

| Camada | Tecnologia |
|--------|-----------|
| Frontend | HTML5 + CSS3 + JS vanilla (design system elite McKinsey/OECD) |
| Hosting | Firebase Hosting (CDN global) |
| Auth | Firebase Authentication (email/senha + Google OAuth + IndexedDB persist) |
| Backend | Firebase Cloud Functions (Python 3.11) + functions-framework |
| ML Engine | Scikit-Learn 1.9.0 (Random Forest, Isolation Forest) |
| XAI | SHAP 0.43+ (TreeExplainer) + contrafactuais normativos |
| NLP | TF-IDF Vectorizer (500 features) + 16 regex cláusulas |
| Validação | firebase-admin 6.4+ (JWT validation) |
| Dados | Firestore (usuarios, avaliacoes, editais, logs) |
| Segurança | CORS whitelist + RBAC + Firestore Rules |

## Como Acessar

### Produção (Firebase)
Acesse: **https://publicopiloto.web.app**

1. Clique em **"Solicitar Acesso"** ou **"Entrar"** no header.
2. Faça login com Google ou email/senha.
3. Acesse os módulos: **Avaliação** ou **Geração**.

### Execução Local (Desenvolvimento)
```bash
# 1. Instalar dependências
cd PubliCopilot
pip install -r functions/requirements.txt

# 2. Rodar Cloud Function localmente
cd functions
functions-framework --target analisar_minuta --port 8080

# 3. Servir front-end
cd ../public
python -m http.server 8000

# 4. Acessar: http://localhost:8000
```

## Como Testar

```bash
cd PubliCopilot/functions
python -m pytest ../tests/test_models.py -v
```

## Modelos Treinados (9 arquivos .pkl + 2 JSON)

| Modelo | Tamanho | Função |
|--------|---------|--------|
| `random_forest.pkl` | 14,3 MB | Predição de risco (32 features, 120 árvores) |
| `shap_explainer.pkl` | 15,3 MB | Explicabilidade SHAP |
| `isolation_forest.pkl` | 761 KB | Detecção de anomalias (100 árvores) |
| `scaler.pkl` | 0,9 KB | Normalização de features |
| `tfidf_vectorizer.pkl` | 20 KB | Vetorização TF-IDF (500 features) |
| `shap_background.pkl` | 48 KB | Background para SHAP |
| `feature_columns.pkl` | 0,2 KB | Lista de features do modelo |
| `label_encoder_uf.pkl` | 0,4 KB | Encoding UF |
| `label_encoder_tipo.pkl` | 0,5 KB | Encoding tipo contratual |
| `counterfactual_templates.json` | 2 KB | Templates de contrafactuais |
| `metricas.json` | 3 KB | Métricas do modelo em produção |

**Total:** ~18 MB (modelo calibrado; o `shap_explainer.pkl` é construído no runtime).

## Como o Admin é Configurado

1. Abra o Firebase Console: https://console.firebase.google.com/project/publicopiloto/authentication/users
2. Crie o usuário `gestor.renatorosa@gmail.com` ou use um já existente.
3. Copie o **UID** (no exemplo: `0RezM8WDtqVp4Od3TMYNMKESPye2`).
4. Abra https://publicopiloto.web.app e faça login com o admin.
5. Abra o Console do navegador (F12) e execute:
   ```javascript
   await setAdminClaim('0RezM8WDtqVp4Od3TMYNMKESPye2', true, 'SuaSenhaSecreta')
   ```
6. Faça logout e login novamente para o token ser atualizado com a custom claim.
7. O documento `usuarios/{uid}` será criado/atualizado automaticamente com `papel: 'admin'`.

## Deploy

```bash
# Front-end
cd PubliCopilot
firebase deploy --only hosting --project publicopiloto

# Backend (Cloud Functions)
firebase deploy --only functions --project publicopiloto

# Firestore Rules
firebase deploy --only firestore:rules --project publicopiloto

# Tudo
firebase deploy --project publicopiloto
```

## Versões do Artefato

| Versão | Local | Descrição | Status |
|--------|-------|-----------|--------|
| `Copiloto/modulo_*` | Repo raiz | Protótipos HTML estáticos (referência de design) | Legado |
| `Tese/03-Produto-Copiloto/` | Local | MVP Streamlit (referência acadêmica) | Documentação |
| `PubliCopilot/` | Firebase | **Deploy v3.4 com auth + ML real** | 🟢 Produção |

## Documentação Adicional

- `Tese/artigos_tese/03-Produto-Copiloto/produto_tecnologico.html` — Documentação técnica em formato APA
- `Tese/artigos_tese/03-Produto-Copiloto/docs/arquitetura.md` — Arquitetura DSR detalhada
- `novo.imp.md` — Controle geral do projeto de Doutorado
- `imp.produto.md` — Histórico de sprints do produto
- `erros_firebase.md` — Histórico de problemas e soluções Firebase
- `docs/context.md` — Contexto geral da pesquisa
- `PubliCopilot/README.md` — Este arquivo

Para detalhes acadêmicos, consulte os artigos em `Tese/artigos_tese/`.
