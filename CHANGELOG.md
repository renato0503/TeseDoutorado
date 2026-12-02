# Changelog — Tese de Doutorado / PubliCopilot

Registro cronológico das versões relevantes do repositório. O detalhamento de
cada trabalho está no documento indicado na coluna "Detalhes".

---

## 2026-12-02 — Capacidade, pré-anotação e auditoria bibliográfica

- **Curva de capacidade de triagem:** Figura 17 e parágrafo inseridos no Artigo 2; dados em `Tese/auditoria_capacidade.json`; script `scripts/curva_capacidade_triagem.py`. RF sem histórico identifica 2,7/6,0/9,1/12,9/18,7 eventos por mil registros em capacidades de 10/25/50/100/200 por mil.
- **Pré-anotação dos 400 casos:** ficha assistida e relatório em `Tese/validacao_classificacao_pre_ia.md`; tema com precisão 74,0%, revocação 13,7%, F1 23,1% e acurácia 93,7%; complexidade com precisão 62,0%, revocação 13,7% e F1 22,5%. É pré-anotação assistida, não validação humana independente.
- **Auditoria bibliográfica final:** 34 referências sem DOI verificadas no Crossref/Open Library; correções em Bhatt et al. (2021), Bussmann et al. (2020) e Grimmelikhuijsen e Meijer (2022); relatório em `Tese/auditoria_bibliografica_final.md`.
- **PDF:** regenerado com 129 páginas; corpo 117; referências do corpo em 34, 74, 107 e 112; sumário e listas recalculados.
- **Revisão de acabamento (mesma data):** concordância e anglicismos residuais corrigidos; travessão removido; títulos secundários em caixa de frase; `alt` nas 11 imagens; chamadas de figura/tabela antecipadas; referências sem citação citadas ou removidas; duplicatas harmonizadas; lista geral com 79 entradas. Registro em `Tese/REGISTRO_REVISAO_FORMATACAO_2026-12-02.md`.
- **Registro completo:** `Tese/REGISTRO_SESSAO_2026-12-02.md`.

---

## 2026-12-01 — Revisão linguística, dicionário e paginação

- **Revisão linguística:** anglicismos evitáveis traduzidos (hazard, framework, holdout, recall, accountability, dummy, template, deploy, pipeline, feature, regex, what-if, black-box, machine learning, checklist, status, roadmap, workaround, runtime, backend, frontend, etc.); nomes próprios, siglas, algoritmos e métricas preservados. Registro em `Tese/REVISAO_LINGUISTICA.md`.
- **Dicionário temático:** descrição corrigida para as 17 entradas reais; sensibilidade com plurais: 8.442 registros (1,37%), com 737 casos adicionais (9,1% do original), concentrados em “softwares”.
- **Coorte de 2025:** investigada; 18,05% na população (5.890 registros), mediana de R$ 55.000 e 365 dias, 18,0% com múltiplas retificações; composição do extrato documentada na Seção 3.6.
- **Paginação do PDF:** 127 páginas; romanos i–xi na pré-textual e arábicos 1–115 no corpo; numeração carimbada via ReportLab + pypdf; sumário e listas com números de página. Auditoria em `Tese/AUDITORIA_PAGINACAO.md`.
- **Nomenclatura do alvo:** Artigo 2 e Produto passam a usar “alteração contratual registrada”.
- **`.md` legados:** notas de documento legado adicionadas.

---

## 2026-12-01 — Hipóteses, interpretação e consistência numérica do Artigo 1

- **Especificação principal única:** 69.404 registros (2021–2025, vigência ≥ 30 dias), com dummies de ano e erros-padrão agrupados por órgão. A amostra de 73.354 (sem filtro de ano) passou a ser sensibilidade rotulada.
- **Novos números:** OR de `is_complexa` = 1,497 [1,127; 1,988], p = 0,005; vigência = 1,452 [1,167; 1,807]; valor = 1,320 [1,261; 1,381]; Modelo 2 = 1,361 [1,027; 1,804]; Modelo 3 = 1,569 [1,177; 2,090]; interação = 0,519 [0,292; 0,920], p = 0,025; interação contínua = 0,911 [0,832; 0,997], p = 0,042; IPTW = +1,50 pp [0,14; 3,08]; comparativo = 7,38% vs. 2,75% (OR bruto 2,818).
- **H1–H4 reescritas** com “marcação temática” e “alterações contratuais registradas”; Quadro 1 atualizado; literatura recente incorporada às hipóteses e à interpretação.
- **Tabelas 1, 4, 5, 6 e 7** reestimadas em 69.404; Tabela 8 mantida como sensibilidade; introdução do Artigo 2 atualizada.
- **Figuras 5–7** regeneradas (`scripts/gerar_figuras_artigo1_v35.py`); três HTMLs avulsos resincronizados.
- **Script canônico:** `scripts/reanalise_artigo01_v35.py`; `dados_canonicos.json`, `resultados_reais.json` e `stats_compras_complexas.json` regenerados.
- **Registro do plano:** `Tese/PLANO_HIPOTESES_RESULTADOS.md` (com seção de execução e verificação).
- **Registro completo da sessão:** `Tese/REGISTRO_SESSAO_2026-12-01.md` (referências, hipóteses, números, pendências, backups e reprodução).
- **Correções de pendências:** a Seção 3.2 do Produto agora descreve os pesos de regex como escolhas heurísticas, não calibradas pelo Artigo 1; a heterogeneidade da taxa de eventos por ano foi documentada na Seção 3.6 e na Tabela A1; o PDF foi regenerado a partir do HTML (`Tese/tese_draft.pdf`, 127 páginas).

---

## 2026-12-01 — Referencial recente (2024–2026)

- **25 referências novas** de 2024–2026 incorporadas ao Artigo 1 (12), Artigo 2 (12), Produto (6) e lista consolidada (25 únicas), cobrindo compras complexas, capacidade burocrática, favoritismo, compras verdes, IA em compras públicas, governança algorítmica, XAI, LLMs e valores públicos.
- **Artigo 1**: Forster et al. (2024), Romero (2024), Baránek e Titl (2024), Tammi et al. (2024), Hawkins et al. (2025), Hallberg (2025), Kodym (2024), Natan-Krup e Mizrahi (2024), Chiappinelli e Seres (2024), Nicolas et al. (2025), Hillo et al. (2025) e Wang et al. (2026).
- **Artigo 2**: Andersson et al. (2025), Balkan e Akyuz (2025), Hillo et al. (2025), Salazar et al. (2024), Aboelazm (2025), Abdulbari (2026), Hanninen et al. (2026), Nzobonimpa et al. (2026), Cordella e Gualdi (2026), Anastasopoulos (2026), Longo (2024) e Giraldi et al. (2024).
- **Produto**: Andersson et al. (2025), Hanninen et al. (2026), Hillo et al. (2025), Cordella e Gualdi (2026), Aboelazm (2025) e Abdulbari (2026).
- **Auditoria Crossref**: 50 DOIs, 0 sem resultado; título, primeiro autor e ano conferem (`Tese/auditoria_dois.json`).
- **Sincronização**: `scripts/sincronizar_artigos_tese.py` regenerou os três HTMLs avulsos; `tese_draft.html` mantém a lista consolidada com 80 referências.

---

## 2026-11-30 — Discurso único e tese integrada (3 artigos completos)

- **Base única**: Artigo 1, Artigo 2, Produto e `tese_draft.html` passam a usar 614.281 contratos, 8.059 compras complexas (1,31%), amostra de 100.000 e amostra inferencial de 73.354.
- **Artigo 1 reanalisado**: OR de `is_complexa` = 1,509 [1,191; 1,912]; vigência 1,468; valor 1,309; interação com orçamento 0,538 (p = 0,014); IPTW ATT +1,67 pp [0,34; 3,10]; Gini 0,982. H2 reenunciada (exposição cumulativa); Cox removido (vigência planejada não é tempo-até-evento); PSM 1:1 substituído por IPTW.
- **Artigo 1**: 49 referências com DOI, incluindo 2023–2024; figuras geradas com dados reais; texto reescrito.
- **Artigo 2**: removidos “Espírito Santo”, “Freemium”, monetização e referência ao “Artigo 10”; números do Artigo 1 atualizados; seções 5.2/5.3 eliminadas.
- **Produto**: atualizado para v3.4 (32 features, AUC 95,59%, F1 48,59%, Brier 0,0148, limiar 19,5%); figuras reais no lugar dos SVGs desenhados; figuras renumeradas.
- **Tese integradora**: `tese_draft.html` reconstruída com os três artigos completos (38 seções; 106 páginas no PDF), resumo/abstract atualizados, listas de figuras/tabelas geradas, paginação i–xv + 1–91.
- **Dados canônicos**: `Tese/dados_canonicos.json`, `resultados_reais.json` e `stats_compras_complexas.json` regenerados; scripts `reanalise_artigo01_v34.py` e `gerar_figuras_artigo1.py`.
- **SESP/MT**: TCLE e proposta atualizados para as métricas v3.4 e PDFs regenerados; documentação técnica do produto gerada como `Produto_tecnologico_Publicopilot_v3-4.pdf`.
- **Pendências**: CEP + Delphi enxuto (5–6 especialistas), rotação de chaves/senhas e commit do trabalho.
- **CTDG-SI 2027**: pacote de submissão criado em `CTDG_SI_2027/` (ficha de 2 páginas, carta do orientador e checklist); submissão **abandonada por decisão do autor em 30/11/2026**, mantida como rascunho.

---

## 2026-11-17 — ML v3.4: features causais, calibração e navegação

**PubliCopilot v3.4** · Detalhes: [`PubliCopilot/STATUS.md`](PubliCopilot/STATUS.md)

- **Correção do alvo**: 2.129 contratos com `valorGlobal = 0` e `valorAcumulado > 0` eram marcados como aditivo (93,9% de todos os aditivos) e contaminavam o alvo e o perfil do órgão. O alvo agora exige `valorGlobal > 0`; positivos caem de 2,48% para 2,15% na amostra (2,16% na base)
- **Base regenerada (S1)**: 614.281 contratos; 8.059 compras complexas (1,31%); alvo estrito 13.281 (2,162%); amostra de 100.000 com 2.146 positivos (2,146%); `aditivo_valor=1` com `valorGlobal<=0` = 0. `target_distribution.json` agora separa alvo amplo e alvo estrito e registra a qualidade
- **Modelo**: 32 features (perfil histórico do órgão somente com contratos anteriores, risco textual TF-IDF+logística, estatísticas do objeto, léxico, compra complexa, valor por dia/palavra), Random Forest de 120 árvores e calibração isotônica
- **Métricas no holdout (alvo corrigido)**: AUC-ROC 95,59%, PR-AUC 46,25%, F1 48,59%, precisão 47,15%, recall 50,12%, Brier 0,0148. A comparação com os 93,10% de AUC e 31,27% de F1 da v3.1 é apenas indicativa: o alvo anterior incluía os 2.129 contratos com `valorGlobal = 0`
- **Limiar operacional** de 19,5% escolhido por F1 out-of-fold; a classificação de risco deixa de usar 0,5
- **Validação temporal** (treino até 2023, teste 2024-2026): AUC 87,12%, F1 22,04%
- **Explicabilidade**: SHAP assinado (aumenta/reduz), rótulos legíveis, termos do objeto e contrafactuais no decil inferior do PNCP
- **Navegação**: menu mobile unificado, índice do parecer com scrollspy, cartões de resumo, medidor de risco, exportar JSON, copiar/imprimir/baixar e autocomplete de órgãos
- **Deploy**: `shap_explainer.pkl` (33,8 MB) aposentado e reconstruído no runtime; pacote de modelos em ~18 MB
- **Consistência**: `feature_utils.py` compartilhado entre treino e inferência; anos corrompidos da base saneados
- **Deploy (17/11/2026)**: Cloud Function `analisar-minuta-00019-pos` + Hosting; smoke test **35/35** em `publicopiloto.firebaseapp.com`. O `.web.app` apresentou reset de conexão a partir deste ambiente; validar em outra rede
- **S2 em andamento (17/11/2026)**: `scripts/gerar_figuras_artigo2.py` regenera ROC, matriz, calibração, SHAP, PR, heatmap e before/after a partir do holdout real (confere com `metricas.json`); Artigo 2 atualizado e cópia pública sincronizada. Faltam a tese completa, o Artigo 1, o material suplementar, a verificação visual e o deploy do Hosting com o Artigo 2 novo
- **Pendente**: rotação das chaves NVIDIA/DeepSeek e das senhas de teste

---

## 2026-10-26 — IA DeepSeek, fase do ciclo de contratação e acesso provisório

**PubliCopilot v3.2** · Detalhes: [`PubliCopilot/docs/v3.2_ia_fase_ciclo_2026-10-26.md`](PubliCopilot/docs/v3.2_ia_fase_ciclo_2026-10-26.md) · Revisão `analisar-minuta-00017-kaz`

- **Senhas expostas removidas**: admin e 4 usuários de teste estavam em texto aberto na página pública `jornada-diagrama.html` e no GitHub. Removidas dos 3 arquivos; troca das senhas pendente (histórico do git)
- **Acesso provisório por código** (fase de testes): `public/js/acesso.js` + header `X-Codigo-Acesso` validado por hash SHA-256 na API; login Firebase continua aceito; Dashboard admin segue exigindo login
- **CSS dos módulos restaurado**: as páginas usavam 16 tokens e componentes do design system antigo ausentes no `theme.css` v2.0 → novo `public/css/modulos.css`
- **Bug `_clear is not defined`** que travava a seção de Explicabilidade corrigido; F1 passou a vir da API (31,27%, antes exibia 26,39% fixo); top SHAP ordenado por impacto
- **Limite de texto** 50 mil → 300 mil caracteres (Termos de Referência reais)
- **DeepSeek integrado** (chave só no Secret Manager): resumo "Entenda o resultado (linguagem simples)" no Módulo 1; gerador principal do Módulo 2 (fallback NVIDIA → templates) com prompt ancorado na Lei 14.133, LC 182 e LGPD, base legal por cláusula, pontos de atenção e "Gerar Apenas Cláusulas" com escopo próprio
- **Justificativas XAI da Geração voltaram a aparecer**: a IA devolvia `explicacao_xai` e a tela lia `explicacao` → `_normalizar_clausulas()`
- **Fase do ciclo de contratação** (`functions/models/fase_ciclo.py`): identifica documento (DFD, ETP, TR, edital, aviso, contrato, ARP, aditivo, fiscalização), fase (planejamento → seleção → contratação → execução), modalidade e checklist legal (art. 6º XXIII, 18, 25, 72, 74, 92...). A IA analisa **de acordo com a fase**
- **LGPD**: CPF, e-mail, telefone e matrícula mascarados antes de qualquer envio ao DeepSeek (testado)
- **Limite de 60 s do Firebase Hosting** contornado: front chama a Cloud Function direto; timeout da função 420 s (o edital completo chegou a > 60 s e retornava 502)
- **Testes**: `functions/tests/test_fase_ciclo.py` (12 unitários) e `scripts/smoke_test.py` (35 verificações em produção) — todos passando

---

## 2026-10-26 — Regeneração do ambiente e recuperação dos modelos de ML

**PubliCopilot v3.1** · Detalhes: [`docs/regeneracao_2026-10-26.md`](docs/regeneracao_2026-10-26.md)

- Repositório movido de `C:\Users\Renato\Documents\Doutorado` para `D:\Dev\Doutorado`; 122 arquivos de código migrados para caminhos relativos via novo `repo_paths.py`
- **9 modelos de ML (`.pkl`) recuperados**: datasets PNCP reconstruídos a partir do DuckDB (611.896 contratos) e retreinamento em ambiente idêntico ao runtime (Python 3.11 / scikit-learn 1.9.1 / shap 0.49.1)
- Causa raiz da perda identificada: `.gcloudignore` heredava `#!include:.gitignore`, que ignora `*.pkl` → modelos nunca eram enviados no deploy. Corrigido com exceções explícitas
- `functions/requirements.txt` com versões fixadas no stack exato de treino
- **Modelo NVIDIA descontinuado corrigido**: `meta/llama-3.3-70b-instruct` saiu de mercado em 26/08/2026 (HTTP 410) e o Módulo de Geração caía em fallback de templates há ~2 meses → `nvidia/nemotron-3.5-bolt-e4b` (env `NVIDIA_MODEL`)
- HTTP 500 na Geração com `valor` numérico corrigido (`_normalizar_valor`)
- `tipo_encoded` era sempre `-1` por `.lower()` antes do encoder → `_codificar_categoria()` com resolução case-insensitive
- Interface de avaliação passou a coletar valor, vigência, UF e instrumento (sem eles ~78% da importância do modelo ficava sem sinal)
- `shap_values` 3D (shap ≥ 0.45) corrigido em `scripts/train_all_models.py`
- **`if_anomaly_score` unificado**: havia três definições divergentes (sigmoide+clip no treino de produção, sigmoide no runtime, score bruto na tese) — a camada semântica estava inerte no modelo de produção. Agora é o score bruto do Isolation Forest, idêntico em treino e inferência
- **Splits unificados**: Modelo A e Modelo B eram treinados em splits diferentes (métricas incomparáveis)
- **Baselines finalmente treinados** (Regressão Logística, Árvore de Decisão, Dummy) no mesmo split — a curva ROC do Artigo 2 trazia AUCs inventadas e afirmava que o RF sem IF superava o RF integrado, contradizendo a própria tese
- **Figuras do Artigo 2 regeneradas com dados reais**: a matriz de confusão exibia F1 de 95,15% (impossible com 2,48% de positivos) e o beeswarm SHAP usava `np.random`
- **Percentuais SHAP das recomendações agora lidos de `metricas.json`** — o Copiloto atribuía ao gestor percentuais do modelo perdido
- **Encoder e corpus unificados entre tese e produção** (`OrdinalEncoder`, contratos completos para TF-IDF/IF): os dois modelos passaram a convergir
- `models_keep.txt` / `limpar_modelos.py` alinhados aos nomes de arquivo realmente gerados
- `streamlit_app.py` corrigido (`Tese/03-Produto-Copiloto` → `Tese/artigos_tese/03-Produto-Copiloto`)
- `Tese/.../03-Produto-Copiloto/models/train_models.py` legado convertido em wrapper do treinamento oficial
- `functions/.env.yaml` reescrito como "receita, não usar em deploy" (o placeholder havia sobrescrito a chave em produção)
- Deploy da Cloud Function `analisar-minuta-00008-fos` (timeout 120 s → 240 s) e do Hosting; validado end-to-end em produção
- Service account JSON e arquivos de substituição com a key removidos; `.gitignore` reforçado; varredura confirma **0 segredos reais** no working tree (apenas a `apiKey` Web do Firebase, pública por design)
- Documentos atualizados: `STATUS.md`, `README.md`, `docs/context.md`, `docs/documentacao.md`, `docs/processo.md`, `docs/monitor_dados.md`, `docs/pesquisa.md`, `docs/checklist_seguranca.md`, `docs/avaliacao_especialistas.md`, `docs/estudo_caso_validacao.md`, `docs/resumo_orientador.md`, `material_suplementar.md`, `declaracao_usO_IA.md`, `imp.produto.md`, `novo.imp.md`, `remediacao_tese.md`, `Tese/tese_draft.html`, Artigo 2 e Produto (HTML), `Acompanhamento_de_Mercado/`

**Métricas de produção:** acurácia 92,62% · AUC-ROC 93,10% · F1 31,27% · precisão 20,33% · recall 67,74% · 2,48% positivos · 100.000 registros

**Baselines (mesmo split):** RF integrado 93,09% > RF sem IF 91,26% > Regressão Logística 80,35% > Árvore 79,51% > Dummy 50,00% — a camada de NLP acrescenta +1,83 pp de AUC-ROC e +2,76 pp de F1.

---

## Outubro/2026 — PubliCopilot v3.0

Detalhes: `PubliCopilot/docs/fase_testes.md`

- Fase de testes multi-órgão (SESP-MT, POLITEC-MT, TJPR, TJRN)
- Cadastro manual via `scripts/admin_create_user.py`; coleção `orgaos/` populada
- Audit log completo (`logs/`) com telemetria de UI + API
- Dashboard admin com métricas por órgão e persistência de editais (`editais/`)
- Rate limit configurável via `MAX_REQ_PER_MIN` (default 1000/min)

---

## 31/07/2026 — Remediação da Tese e dos artigos de congresso

Detalhes: `remediacao_tese.md` · `imp.produto.md` · `novo.imp.md`

- Sprints R1–R8 concluídos: remediação do Artigo 1 (diagnóstico empírico), Artigo 2 (copiloto com XAI) e produto
- Números canônicos consolidados: 572.045 contratos PNCP, 5.687 compras complexas (0,99%), 3.098 fornecedores únicos
- Correção do score SHAP reportado (76,11% → 14,36%)
- Modelos de ML limpos (-12,17 MB)

---

## 25/07/2026 — PubliCopilot v2.1

- **NVIDIA IA integrada** — geração de editais com LLM
- Correção de `uf_encoded`/`tipo_encoded` usando `OrdinalEncoder` real
- Logging estruturado nos 4 módulos · counterfactual templates expandido para 12 features
- XSS sanitizado (módulos de geração e avaliação) · rate limiting · normalização Unicode (NFKD)
- Menu mobile e correção de `showTab()`

---

## 19/07/2026 — PubliCopilot v1.0 → v1.3

- **v1.0** — deploy inicial (hosting only); front-end online
- **v1.1** — métricas honestas; CORS restrito; modelos limpos; `requirements.txt` sincronizado
- **v1.2** — sistema de autenticação completo (e-mail/senha, Google OAuth, cadastro com nome/WhatsApp/e-mail/confirmação/CAPTCHA), validação JWT na Cloud Function via `firebase-admin`, Firestore Rules atualizadas
- **v1.3** — deploy da Cloud Function `analisar_minuta` com auth JWT e lazy load; retreino com target observável (AUC 91,05%)

---

## 15/10/2026 — Migração do projeto Firebase

Detalhes: `PubliCopilot/migration-backup/INVENTARIO-MIGRACAO.md`

- Projeto `publicopilot` (billing encerrado) abandonado
- Novo projeto `publicopiloto` sob `gestor.renatorosa@gmail.com`, plano **Blaze**
- Export de Auth (10 usuários) e Firestore (6 perfis) para backup
- Cloud Function `analisar_minuta` Gen2 (Python 3.11, 512 MiB, 120 s, maxInstances 10)

> ⚠️ **Nota:** foi nesta migração que os 9 `.pkl` se perderam (nunca versionados
> por causa do `.gitignore`) — ver `docs/regeneracao_2026-10-26.md`.

---

## 18/07/2026 — Remediação metodológica do Artigo Tecnológico 2

- Correção de data leakage no target do modelo
- Pipeline de ML reestruturado com target observável (ex-post)
- Declaração de uso de IA generativa atualizada (`declaracao_usO_IA.md`)
- Material suplementar publicado (`material_suplementar.md`)

---

*Mantido por Renato de Oliveira Rosa — Doutorado Profissional em Ciências Contábeis e Administração, Fucape Business School.*
