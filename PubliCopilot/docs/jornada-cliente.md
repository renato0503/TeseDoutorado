# Jornada do Cliente — PubliCopilot

**plataforma:** `https://publicopiloto.web.app`  
**Cloud Function:** `https://us-central1-publicopiloto.cloudfunctions.net/analisar_minuta`  
**Status:** Produção (Blaze) — 15/10/2026 · atualizado 26/10/2026 (v3.2: acesso por código, DeepSeek, fase do ciclo)

---

## Mapa de Telas

```
Landing
  ├── / (index.html)                    Landing page + navbar + CTA
  │     ├── Login Modal (overlay)       auth.js PubliAuth.Modal
  │     └── Cadastro Modal (overlay)   auth.js PubliAuth.Modal
  │
  ├── /modulo_avaliacao/               Módulo 1 — Análise de Editais
  │     ├── Avaliar Minuta             → POST /api/analisar_minuta
  │     ├── Exemplos pré-carregados     → SELECT `exemplos`
  │     ├── Resultado (score + risco)  ← API response
  │     └── Telemetria completa        → registrarEvento()
  │
  ├── /modulo_geracao/                 Módulo 2 — Geração de Cláusulas
  │     ├── Aba 1: Templates           → Templates Lei 14.133
  │     ├── Aba 2: Sugestão IA         → NVIDIA API
  │     └── Salvar/editais             → Firestore /editais/
  │
  ├── /dashboard/                      Painel Admin (admin only)
  │     ├── Métricas por orgão         → Firestore orgaos/
  │     ├── Tabela de usuários         → Firestore usuarios/
  │     ├── Tabela de análises         → Firestore analises/
  │     ├── Tabela de editais          → Firestore editais/
  │     ├── Logs de eventos (300)      → Firestore logs/
  │     └── Exportar CSV               → Multi-escopo
  │
  └── /seed-admin.html                 Utilitário — seed admin (dev)
```

---

## Jornada 1 — Visitante Anônimo

```
1. Acessa https://publicopiloto.web.app/
   → Landing page com hero, módulos, metodologia

2. Clica em "Solicitar Acesso" ou "Acessar Avaliação"
   → Abre modal de cadastro (auth.js PubliAuth.Modal)

3. Preenche: Nome, Email, Senha, WhatsApp, CAPTCHA
   → PubliAuth.cadastrar() → Firebase Auth (email/password)
   → Firestore: doc usuarios/{uid} criado com papel=usuario

4. REDIRECIONAMENTO:
   → Permanece na landing (sem redirect automático)
   → Clica manualmente em "Acessar Avaliação" ou "Acessar Geração"

5. Acessa /modulo_avaliacao/
   → Se não logado: login anônimo automático
   → Se primeiroAcesso: abre ProfileModal para completar dados
   → Usuário define: Instituição, Perfil, Órgão

6. Cola texto de edital + informa valor estimado
   → POST /api/analisar_minuta (Bearer token)
   → Cloud Function: valida token → extrai cláusulas (regex 16 padrões)
   → Isolation Forest (se modelos disponíveis) + Random Forest
   → SHAP: top-3 features + contrafactuais normativos
   → Retorna: score (0-100), classificação (baixo/médio/alto),
              lacunas, cláusulas, explicações

7. Recebe relatório completo na tela
   → Score + badge de risco
   → Lista de lacunas contratuais detectadas
   → Recomendações com fundamento jurídico (Lei 14.133)
   → Explicabilidade SHAP (se modelos disponíveis)
   → Contrafactuais normativos

8.(Telemetria) Cada ação gera evento em logs/:
   → page_view, avaliar_click, avaliar_inicio, avaliar_sucesso/erro
   → Todos os eventos são gravados com uid/orgaoId/timestamp
```

---

## Jornada 1b — Demonstração com código de acesso (v3.2)

```
1. Recebe o código de acesso do administrador (não é e-mail/senha)

2. Abre /modulo_avaliacao/ ou /modulo_geracao/
   → Overlay "Digite o código de acesso" (public/js/acesso.js)
   → Código validado por hash SHA-256 e salvo no navegador

3. Módulo de Avaliação
   → Cola o documento (até 300 mil caracteres) + valor, vigência, UF, instrumento
   → Relatório técnico: nota, cláusulas, lacunas, recomendações, SHAP
   → Card "Fase do ciclo da contratação": documento, fase (1-4), modalidade,
     checklist legal da fase (Encontrado / Não encontrado)
   → Card "Entenda o resultado (linguagem simples)" (DeepSeek), começando
     pela fase do ciclo e cobrando só o que a lei exige nela

4. Módulo de Geração
   → "Gerar Edital Completo" (minuta integral) ou "Gerar Apenas Cláusulas"
   → Cláusulas com base legal + justificativa XAI, pontos de atenção,
     botão "Copiar minuta", selo da fonte (DeepSeek / NVIDIA / modelo padrão)

5. Telemetria: uid = "acesso:<ip>" (sem vínculo a órgão)
```

---

## Jornada 2 — Servidor de Órgão (SESP-MT, TJPR, etc.)

```
1. Recebe acesso do admin (email + senha temporária)

2. Login em https://publicopiloto.web.app/
   → Email: {usuario}@sesp.mt.gov.br (exemplo)
   → Senha: {senha temporária do admin_create_user.py}

3. Firestore: custom claims aplicados automaticamente:
   → orgaoId: "SESP-MT"
   → perfil: "pregoeiro"
   → papel: "usuario" (não admin)

4. Acessa /modulo_avaliacao/
   → Todos os editais analisados ficam vinculados ao seu orgaoId
   → Dashboard mostra métricas do seu órgão apenas

5. Analisa editais normalmente
   → /editais/{id} salvo com orgaoId = SESP-MT

6. Telemetria: todos os eventos incluem orgaoId e uid
```

---

## Jornada 3 — Administrador (Gestor)

```
1. Login: gestor.renatorosa@gmail.com
   → Custom claim: admin: true, papel: admin, orgaoId: gestor

2. Acessa /dashboard/
   → Acesso total: todos os órgãos, todos os usuários
   → Pode ver logs de eventos de todos

3. Funções do dashboard:
   → Seed de órgãos (seed-orgaos): SESP-MT, POLITEC-MT, TJPR, TJRN
   → Criação de usuários via admin_create_user.py (CLI)
   → Visualização de métricas por órgão (cards clicáveis)
   → Exportar CSV de: usuários / análises / editais / logs / tudo

4. Acessa /seed-admin.html (ferramenta de dev)
   → Para uso em desenvolvimento/staging apenas
```

---

## Fluxo de Autenticação (detalhado)

```
┌─────────────────┐
│  Landing page   │  onAuthStateChanged listener ativo
│  (/index.html)  │
└────────┬────────┘
         │ usuário clica "Entrar"
         ▼
┌─────────────────┐
│  Modal login    │  PubliAuth.abrirLogin()
│  (overlay)      │  • Email/senha → signInWithEmailAndPassword
└────────┬────────┘  • Google → signInWithPopup
         │ OK       • Anônimo → signInAnonymously
         ▼
┌─────────────────────────────────────┐
│  onAuthStateChanged dispara (auth.js)│
│  → atualizaUI()                      │
│    • Mostra/esconde botões nav        │
│    • Grava ultimoAcesso no Firestore  │
│    • Detecta primeiroAcesso → ProfileModal│
└─────────────────────────────────────┘
         │
         ▼
┌─────────────────┐
│  Usuário na     │  Telemetria: login_sucesso
│  landing logado  │  (uid/email/orgaoId em logs/)
└─────────────────┘
```

---

## Fluxo de Análise de Minuta (API)

```
Browser                        Cloud Function              Firestore
   │                               │                          │
   │ POST /api/analisar_minuta      │                          │
   │ Authorization: Bearer {token} │                          │
   │ {texto, valor}                │                          │
   │───────────────────────────────▶│                          │
   │                               │                          │
   │                          1. Extrair uid/email/claims   │
   │                          2. Verificar rate limit       │
   │                               │                          │
   │                          3. validar_token_firebase()    │
   │                             ✅ Token válido?             │
   │                               │                          │
   │                          4. Pipeline ML:               │
   │                             extrair_clausulas()         │
   │                             detectar_lacunas()           │
   │                             calcular_score()  ← heurística │
   │                             (RF, IF, SHAP) ← só se .pkl│
   │                               │                          │
   │                          5. Se ENABLE_AUDIT_LOG=1:     │
   │                               │                          │
   │                               │  set(doc logs/{id}, {    │
   │                               │    tipo: "analise",      │
   │                               │    uid, email, orgaoId,  │
   │                               │    duracao_ms, status }) │
   │                               │─────────────────────────▶│
   │                               │                          │
   │◀──────────────────────────────│                          │
   │  {score, risco, lacunas,       │                          │
   │   clausulas, explicacoes,       │                          │
   │   metricas, fase_ciclo}        │                          │
```

### Atualizações da v3.2

- **Autenticação:** a API aceita `Authorization: Bearer <token Firebase>` **ou**
  `X-Codigo-Acesso: <código>` (acesso provisório).
- **Chamada direta:** o front chama
  `https://us-central1-publicopiloto.cloudfunctions.net/analisar_minuta` (não mais
  `/api/**` do Hosting, que corta em 60 s). Timeout da função: 420 s.
- **Passo extra na avaliação:** `identificar_fase(texto)` → `fase_ciclo`
  (documento, fase, modalidade, confiança, checklist legal, % de obrigatórios).
- **Segunda chamada (resumo):**

```
Browser                        Cloud Function                 DeepSeek
   │ {modo:"resumo",                │                              │
   │  resultado, texto}             │                              │
   │───────────────────────────────▶│ extrair_trecho(texto)        │
   │                                │ anonimizar() → CPF/e-mail/   │
   │                                │   telefone/matrícula [MASK]  │
   │                                │ prompt: fase + checklist +   │
   │                                │   resultado + trecho         │
   │                                │─────────────────────────────▶│
   │                                │◀─────────────────────────────│
   │◀───────────────────────────────│ {resumo, fonte:"deepseek"}   │
```

- **Geração:** `{modo:"geracao", escopo:"completo"|"clausulas", ...}` →
  DeepSeek → NVIDIA → templates; resposta com `fonte`, `clausulas[]`
  (`titulo`, `texto`, `fundamento_legal`, `explicacao`, `obrigatoria`) e `pontos_atencao[]`.

---

## Estrutura de Dados Firestore

```
/usuarios/{uid}
  email, nome, papel, perfil, orgaoId,
  provedor, ativo, primeiroAcesso,
  totalAnalises, whatsapp, instituicao,
  dataCriacao, ultimoAcesso

/orgaos/{orgaoId}        ← criado via seed-orgaos
  nome, sigla, estado, tipo, regiao,
  ativo, dataCriacao

/editais/{editalId}       ← criado pelo módulo de geração
  orgaoId, titulo, tipo, valor,
  clausulasGeradas[], dataCriacao,
  uid (criador)

/analises/{analiseId}     ← criado pelo módulo de avaliação
  uid, orgaoId, texto, score,
  risco, lacunas[], dataCriacao

/logs/{logId}             ← audit trail automático
  tipo, uid, email, orgaoId, claims{},
  duracao_ms, status, ip, userAgent,
  extras{}, timestamp
```

---

## Usuários de Teste (ambiente de validação)

> Senhas não são registradas neste documento (entregues por canal seguro).

| Email | Órgão | Papel |
|---|---|---|
| `gestor.renatorosa@gmail.com` | gestor | admin |
| `sesp-teste@sesp.mt.gov.br` | SESP-MT | pregoeiro |
| `politec-teste@politec.mt.gov.br` | POLITEC-MT | pregoeiro |
| `tjpr-teste@tjpr.jus.br` | TJPR | pregoeiro |
| `tjrn-teste@tjrn.jus.br` | TJRN | pregoeiro |

---

## Testes de Smoke

```bash
# Landing
curl -s -o /dev/null -w "%{http_code}" https://publicopiloto.web.app/
# Esperado: 200

# Dashboard
curl -s -o /dev/null -w "%{http_code}" https://publicopiloto.web.app/dashboard/
# Esperado: 200

# Módulo Avaliação
curl -s -o /dev/null -w "%{http_code}" https://publicopiloto.web.app/modulo_avaliacao/
# Esperado: 200

# Módulo Geração
curl -s -o /dev/null -w "%{http_code}" https://publicopiloto.web.app/modulo_geracao/
# Esperado: 200

# API sem token
curl -s -X POST https://us-central1-publicopiloto.cloudfunctions.net/analisar_minuta \
  -H "Content-Type: application/json" \
  -d '{"texto":"teste","valor":1000}'
# Esperado: {"erro":"Token de autenticacao ausente...","code":"unauthorized"}

# API com token inválido
curl -s -X POST https://us-central1-publicopiloto.cloudfunctions.net/analisar_minuta \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer INVALID" \
  -d '{"texto":"teste","valor":1000}'
# Esperado: {"erro":"Token invalido...","code":"unauthorized"}
```

> **v3.2:** a bateria completa (35 verificações: páginas, segurança, validação,
> fase do ciclo para edital/TR/contrato/aditivo, resumo DeepSeek e geração) está em
> `scripts/smoke_test.py`:
>
> ```powershell
> $env:PUBLI_CODIGO_ACESSO = "<codigo>"
> python scripts\smoke_test.py
> ```
