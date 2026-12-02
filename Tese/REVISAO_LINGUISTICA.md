# Revisão linguística — 01/12/2026

**Arquivo revisado:** `Tese/tese_draft.html`
**Escopo:** palavras e expressões em outro idioma no corpo da tese, com correção dos anglicismos evitáveis e preservação de nomes próprios, siglas e termos técnicos consagrados.
**Método:** extração do texto do corpo, exclusão das referências (`.ref-entry`), do abstract em inglês (`lang="en"`), de trechos de código (`code`, `pre`, `script`, `style`) e de URLs; substituição por equivalentes em português brasileiro; conferência de contexto e de concordância.

---

## 1. Termos traduzidos

| Original | Equivalente adotado | Observação |
|---|---|---|
| hazard / hazard ratios | risco / razões de risco / estimativa de risco temporal | “não como hazard” passou a “não como uma estimativa de risco temporal” |
| framework(s) | arcabouço(s) | inclui “Framework de Accountability” → “Arcabouço de Responsabilização” |
| holdout | amostra de teste | “no holdout” → “na amostra de teste” |
| recall | revocação | tabelas e métricas |
| score | escore | “Propensity Score Matching” → “Pareamento por Escore de Propensão” |
| F1-Score | F1-escore | tabelas e texto |
| dummy (modelo) | modelo ingênuo | “Dummy (classe majoritária)” → “Modelo ingênuo (classe majoritária)” |
| dummies (variáveis) | variáveis indicadoras | “dummies de ano/macrorregião” → “variáveis indicadoras de ano/macrorregião” |
| templates | modelos | “Templates de contrafactuais jurídicos” → “Modelos de contrafactuais jurídicos” |
| deploy | implantação | inclui “deployed” → “implantado” |
| pipeline | fluxo | “pipeline completo” → “fluxo completo” |
| features | variáveis | “Dez features” → “Dez variáveis” |
| regex | expressão regular | “16 regex” → “16 expressões regulares” |
| what-if | simulação de cenários | “simulações what-if” → “simulações de cenários” |
| black-box | caixa-preta | removida a repetição “caixa-preta (black-box)” |
| machine learning | aprendizado de máquina | |
| checklist | lista de verificação | |
| status | situação | “status de resolução” → “situação de resolução” |
| roadmap | roteiro | “Roadmap de Desenvolvimento” → “Roteiro de Desenvolvimento” |
| workaround | solução paliativa | tabela de riscos |
| runtime | ambiente de execução | tabela de stack |
| backend | servidor | “camada de backend” → “camada de servidor” |
| frontend | interface | “SDK frontend” → “SDK da interface” |
| governance | governança | no corpo; o abstract em inglês foi preservado |
| accountability | responsabilização | “requisitos de accountability” → “requisitos de responsabilização” |
| weak buyer problem | problema do comprador fraco | primeira menção mantém a explicação do conceito |
| custom claims | declarações personalizadas | tabela de autenticação |
| Whitelist CORS | lista de origens permitidas (CORS) | tabela e texto de segurança |
| serverless | sem servidor | “lógica sem servidor” |
| auto-scaling | escalonamento automático | |
| singleton | instância única | “Cache de instância única” |
| endpoint | ponto de acesso | “ponto de acesso de consulta” |
| vanilla | puro | “HTML/CSS/JS puro” |
| scripts (genérico) | rotinas | caminhos de arquivo em `code` foram preservados |
| out-of-fold | fora da amostra | validação cruzada |
| propensity score | escore de propensão | |
| NLP / XAI (expansões) | Processamento de Linguagem Natural / Inteligência Artificial Explicável | listas de abreviaturas |

---

## 2. Termos mantidos (nomes próprios, siglas e termos consagrados)

- **Algoritmos e métodos:** Random Forest, Isolation Forest, SHAP, XAI, TF-IDF, ROC, AUC-ROC, PR-AUC, F1, Brier.
- **Siglas:** DSR, PPI, NLP, LLM, PSM, RBAC, JWT, CORS, TLS, API, JSON, HTML, CSS, JS, SDK, MIT, LGPD, LINDB, PNCP, TCU.
- **Produtos e tecnologias:** Firebase, Firestore, Cloud Functions, Hosting, GitHub, Python, Scikit-Learn, OAuth.
- **Termos técnicos sem equivalente português unívoco no contexto:** token (autenticação), type-token (complexidade léxica), Cloud Functions e Hosting (nomes de produtos).
- **Termos internacionais definidos no texto:** Public Procurement of Innovation (PPI), Design Science Research (DSR).

Esses termos foram mantidos porque são nomes próprios, siglas, métricas consagradas ou expressões técnicas cuja tradução literal reduziria a precisão. O abstract em inglês e as referências bibliográficas não foram alterados.

---

## 3. Correção relacionada: dicionário temático

Aproveitou-se a revisão para corrigir a descrição do dicionário na Seção 3.2:

- A lista efetiva tem **17 entradas** (9 de inovação e 8 de sustentabilidade), não “16 termos”.
- Foram removidos termos que não estavam no código (“aprendizado de máquina”, “sustentabilidade”, “energia renovável”, “blockchain”).
- Registrou-se que o regex usa fronteiras de palavra e não captura plurais.
- Sensibilidade com formas plurais: **8.442** registros (1,37%) contra **8.059** (1,31%), com **737** casos adicionais (0,12% da população; 9,1% do total original), concentrados em “softwares”. A análise principal mantém a lista conservadora.

---

## 4. Verificação

- Abstract em inglês preservado.
- Referências preservadas (ex.: “Peeking inside the black-box”).
- Nomes de variáveis e caminhos de código preservados (`score_tecnico`, `if_anomaly_score`, `counterfactual_templates.json`, `scripts/retrain_pipeline.ps1`).
- HTML com tags `<p>` balanceadas (657/657) e 11 SVGs preservados.
- Os HTMLs avulsos serão resincronizados e o PDF regenerado após esta revisão.
