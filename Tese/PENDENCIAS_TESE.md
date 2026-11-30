# Pendências para finalizar a tese — checklist unificado

**Levantado em:** 30/11/2026
**Atualizado em:** 30/11/2026 (execução do discurso único e integração dos 3 artigos)
**Registro completo da sessão:** `Tese/HANDOFF.md` (decisões, números canônicos, o que mudou e o que falta).

## Status da execução (30/11/2026)

Concluído nesta rodada:

- [x] **Base numérica única**: Artigo 1, Artigo 2, Produto e `tese_draft.html` passam a usar 614.281 contratos, 8.059 compras complexas (1,31%), amostra de 100.000 e amostra inferencial de 73.354.
- [x] **Reanálise do Artigo 1**: regressão logística re-executada na base v3.4; OR de `is_complexa` = 1,509 [1,191; 1,912]; vigência 1,468; valor 1,309; interação com orçamento 0,538 (p = 0,014); IPTW ATT +1,67 pp [0,34; 3,10]; Gini 0,982.
- [x] **Artigo 1 reescrito**: H2 reenunciada (exposição cumulativa), modelo de Cox removido (vigência planejada não é tempo-até-evento), IPTW no lugar do PSM 1:1, 7 figuras geradas com dados reais.
- [x] **Artigo 2**: removidos “Espírito Santo”, “Freemium”, monetização e a referência ao “Artigo 10”; seções 5.2/5.3 eliminadas; números do Artigo 1 atualizados.
- [x] **Produto**: atualizado para v3.4 (32 features, AUC 95,59%, F1 48,59%, Brier 0,0148, limiar 19,5%), com figuras reais no lugar dos SVGs desenhados à mão; figuras renumeradas.
- [x] **Tese integradora**: `tese_draft.html` reconstruída com os três artigos completos (38 seções/páginas), resumo/abstract atualizados, listas de figuras/tabelas geradas, paginação i–xv + 1–97.
- [x] **Referências consolidadas**: lista única com 91 obras (artigos + introdução/conclusão), com DOI quando disponível.
- [x] **PDF final**: `Tese/tese_draft.pdf` regenerado (112 páginas), com numeração romana na pré-textual e arábica no corpo.
- [x] **Referências do Artigo 1**: 49 referências com DOI, incluindo 2023–2024 (Knight et al., Sanderson et al., Jacobsson & Vasa, Daouk & Bryde, Soltes et al., Cirera & Lage); referências não verificadas substituídas; Pärn/Crespin corrigidos.
- [x] **Dados canônicos**: `Tese/dados_canonicos.json`, `.../dados/resultados_reais.json` e `.../dados/stats_compras_complexas.json` regenerados.

Ainda pendente (ver seções abaixo):

- [ ] CEP + envio do Protocolo de Avaliacao a SESP/MT; execucao do Delphi enxuto (5–6 especialistas).
- [ ] Rotacao de chaves NVIDIA/DeepSeek e senhas de teste.
- [ ] Auditoria final de todas as referencias do Artigo 2 e do Produto.
- [ ] Commit do trabalho no git (ultimo commit: 30/10/2026).
- [ ] Atualizar `docs/context.md` e `docs/resumo_orientador.md` (fora da pasta `Tese/`).

---
**Escopo:** tudo o que falta para fechar os três entregáveis (Artigo 1, Artigo 2, Produto) e a tese integradora, incluindo consistência numérica, ética/CEP, segurança, avaliação e depósito.
**Fontes varridas:** `remediacao_tese.md`, `PubliCopilot/HANDOFF.md`, `PubliCopilot/STATUS.md`, `PubliCopilot/docs/SPRINTS.md`, `Tese/apendices/REGISTRO_SESP-MT.md`, `docs/context.md`, `docs/sprints_artigo01.md`, `docs/resumo_orientador.md`, `CHANGELOG.md`, os HTMLs dos três entregáveis e o `tese_draft.html`.

> Legenda de prioridade: **[P0]** bloqueia defesa/depósito ou expõe risco (segurança, ética); **[P1]** bloqueia a consistência científica do documento; **[P2]** melhoria/polimento ou roadmap.
> Legenda de estado: `[ ]` pendente · `[~]` em andamento · `[x]` concluído (atualizar aqui).

---

## 0. Estado em uma frase

O **Artigo 2 já está atualizado** para o modelo v3.4 (17/11/2026); **faltam** atualizar o `tese_draft.html`, o Artigo 1, o Produto e os documentos de apoio com os números novos, gerar o PDF final, resolver a frente ética (CEP + SESP/MT) e concluir a avaliação com especialistas. A segurança do produto (chaves e senhas expostas no histórico do git) segue como bloqueador independente.

---

## 1. Números canônicos (fonte da verdade)

Base de referência técnica (v3.4, `PubliCopilot/HANDOFF.md`, `functions/models/saved/metricas.json`):

| Item | Valor canônico |
|---|---|
| Contratos na base | **614.281** |
| Compras complexas (NLP) | **8.059** (1,31%) |
| Fornecedores complexos | 4.354 |
| Órgãos complexos | 2.968 |
| Positivos estritos na base | 13.281 (2,162%) |
| Amostra | 100.000 com 2.146 positivos (**2,15%**) |
| Features | **32** |
| AUC-ROC (holdout) | **95,59%** |
| PR-AUC | 46,25% |
| F1 / precisão / recall | **48,59% / 47,15% / 50,12%** |
| Acurácia no limiar | 97,72% |
| Brier calibrado | 0,0148 (bruto 0,0241) |
| Limiar operacional | 19,5% |
| Validação temporal | AUC 87,12% · F1 22,04% |
| Confusão (limiar 19,5%) | VN 19.330 · FP 241 · FN 214 · VP 215 |
| Modelo | Random Forest 120 árvores, profundidade 20 |
| SHAP top | órgão 22,39% · risco textual 18,85% · tipo 8,80% |

Base congelada **histórica (não usar nos textos finais)**: 572.045 contratos, 5.687 complexas (0,99%), amostra inferencial 73.201 / 19.245 (26,3%), OR 1,708, Pseudo R² 0,062, AUC 0,697, HR Cox 1,85, ATT +0,90 pp, Gini 0,89.
Base **intermediária** (v3.1, ainda citada na tese): 92,62% / 93,10% / 31,27% / 2,48% / 20,33% / 67,74%.

### Divergências a resolver (mapa)

| Arquivo | O que ainda está desatualizado |
|---|---|
| `Tese/tese_draft.html` | 100.000/572.045, 5.687, 19.245, OR 1,71, Gini 0,89, AUC 93,10, F1 31,27, 2,48%, 11 features, v3.3, 21 referências, numeração de tabelas inconsistente |
| `Tese/artigos_tese/01-.../artigo_01_diagnostico.html` | 572.045 / 5.687 / 73.201 / 19.245 e regressão não re-executada na base 614.281 |
| `Tese/artigos_tese/02-.../artigo_02_tecnologico.html` | **Atualizado** (v3.4) — conferir apenas sincronismo com a tese |
| `Tese/artigos_tese/03-.../produto_tecnologico.html` | Atualizado para **v3.4** em 30/11/2026 (32 features, AUC 95,59%, F1 48,59%) |
| `Tese/artigos_tese/03-.../documentacao_v2/figuras/*` | Figuras da v3.3 (ROC, SHAP, métricas) |
| `material_suplementar.md`, `declaracao_usO_IA.md`, `revisao_literatura.md` | Verificar e alinhar métricas/versões |
| `docs/resumo_orientador.md` | Documento de julho/2026 (25 artigos, `comprapublica.web.app`); desatualizado |
| `docs/slides_outline.md`, `docs/screencast_roteiro.md`, `docs/guia_banca.md` | Conferir números v3.4 |
| `docs/context.md`, `imp.produto.md`, `erros_firebase.md` | Ainda citam `C:\Users\Renato\Documents\Doutorado` |

---

## 2. [P0] Bloqueadores de segurança (produto)

- [ ] Rotacionar a **NVIDIA API key** (exposta no env da função e no histórico público do git; commits `4dec2c8`, `5ab828f`, `daa334b`, `fa0e4df`, `04ef6d4`).
- [ ] Rotacionar a **DeepSeek key** (foi compartilhada em chat).
- [ ] Trocar as **senhas dos usuários de teste** (admin + 4 contas; publicadas no `jornada-diagrama.html` e no histórico).
- [ ] Remover o acesso provisório por código (`public/js/acesso.js` + `CODIGO_ACESSO_SHA256`) e voltar ao login real.
- [ ] Revisar `firestore.rules` (logs anônimos, admin por claim, retenção LGPD) e adicionar CSP/`noindex` se o site não for público.
- [ ] Configurar **domínio próprio** (ex.: `publi.cerrado.tech`) para contornar o bloqueio de `*.web.app`.
- [ ] (Opcional) Limpar o histórico do git com `git-filter-repo` — só com autorização explícita (force-push).

---

## 3. [P0] Bloqueadores éticos e institucionais (CEP + SESP/MT)

- [ ] **Enviar o Protocolo de Avaliação com Especialistas** à SESP/MT (não foi anexado no e-mail de 09/11/2026; texto pronto em `Tese/apendices/REGISTRO_SESP-MT.md`, Seção 4).
- [ ] **Submeter o protocolo de pesquisa e o TCLE ao CEP da Fucape** antes de qualquer coleta.
- [ ] Inserir o **número do protocolo do CEP** no rodapé do TCLE e informá-lo à SESP/MT e aos participantes.
- [ ] Definir com a SESP/MT os **3 a 5 servidores** participantes.
- [ ] Agendar as **sessões guiadas** (somente após aprovação ética).
- [ ] Redigir o **instrumento institucional** (termo de convênio/colaboração) — o TCLE cobre o servidor individual, não a autorização da instituição (acesso a dados, uso da marca, não vinculação).
- [ ] Entregar o **relatório técnico** à SESP/MT antes de qualquer divulgação externa.
- [ ] Decidir com a SESP/MT a **autorização de menção ao nome** da instituição nas publicações.

---

## 4. [P1] Entregável 1 — Artigo 1 (diagnóstico empírico)

Arquivo: `Tese/artigos_tese/01-Artigo-Cientifico-Diagnostico/artigo_01_diagnostico.html`

- [ ] **Decidir com o orientador** se o Artigo 1 mantém a base congelada de **572.045** contratos (defesa da extração original) ou migra para a base de **614.281** — a regressão **não foi re-executada** na base nova.
- [ ] Se migrar: rodar o pipeline, atualizar `dados/resultados_reais.json` e `stats_compras_complexas.json`, e revisar **todos** os números (OR, IC, z, Pseudo R², AUC, Cox HR, PSM ATT, Gini, taxas base, n).
- [ ] Atualizar a contagem de compras complexas: 5.687 (0,99%) → **8.059 (1,31%)** (se a base mudar).
- [ ] Atualizar n da amostra e da amostra inferencial pós-filtro.
- [ ] Reconciliar o paradoxo 5.687 (NLP na população) vs 19.245 (complexas na amostra inferencial) no texto.
- [ ] Confirmar título: já está "UMA ANÁLISE EMPÍRICA EM LARGA ESCALA" no artigo; o `tese_draft.html` (Cap. 3) ainda traz "Uma Análise Censitária" — alinhar.
- [ ] Revalidar referencial (44 refs) e ausência de citações fantasmas.
- [ ] Conferir figuras e tabelas (T1–T7) contra os JSONs canônicos.

> Pendência de decisão: `HANDOFF.md` §2.1 e `SPRINTS.md` §S1/§S2 apontam esse item como o principal risco de mudança de números.

---

## 5. [P1] Entregável 2 — Artigo 2 (copiloto XAI)

Arquivo: `Tese/artigos_tese/02-Artigo-Tecnologico-Copiloto/artigo_02_tecnologico.html`

- [x] Texto, tabelas (1, 2, 3a, 3b, 4, 5) e 13 figuras atualizados para a v3.4.
- [x] Estudo de caso fabricado (E01–E05) removido; validação temporal incluída.
- [x] Verificação visual no navegador (13 figuras, 0 quebradas, 0 erros de JS).
- [ ] Adicionar **apêndice de reprodutibilidade** (comando, versões, `manifest.json`, `metricas_figuras.json`).
- [ ] Conferir que os números do Artigo 2 batem exatamente com `metricas.json`.
- [ ] Confirmar título definitivo com o orientador (proposta atual: "Desenvolvimento de um Copiloto Algorítmico Baseado em Inteligência Artificial Explicável para Apoio à Decisão em Compras Públicas Complexas").

---

## 6. [P1] Entregável 3 — Produto (PubliCopilot)

Arquivo: `Tese/artigos_tese/03-Produto-Copiloto/produto_tecnologico.html` (**v3.4**)

- [ ] Atualizar para **v3.4**: 32 features, RF 120 árvores, calibração isotônica, limiar 19,5%.
- [ ] Substituir métricas: AUC **95,59%**, F1 **48,59%**, precisão 47,15%, recall 50,12%, PR-AUC 46,25%, Brier 0,0148, acurácia 97,72%.
- [ ] Substituir positivos 2,48% → **2,15%** e base 611.896 → **614.281**.
- [ ] Atualizar SHAP (órgão 22,39% / risco textual 18,85% / tipo 8,80%; blocos órgão 30,19% / texto 33,14% / contrato 25,74% / anomalia 10,93%).
- [ ] Regenerar figuras de `documentacao_v2/` (ROC, matriz, SHAP, métricas) para a v3.4.
- [ ] Atualizar `README.md`, `docs/arquitetura.md`, `docs/guia_banca.md`, `docs/slides_outline.md`, `docs/screencast_roteiro.md` do produto.
- [ ] Sincronizar a cópia pública em `PubliCopilot/public/artigos_congressos/BTCongress/...`.
- [ ] Reconciliar as métricas do producto com as do Artigo 2 (mesma fonte).
- [ ] Conferir que a versão citada na tese (v3.3) seja atualizada para v3.4.

---

## 7. [P1] Tese integradora — `Tese/tese_draft.html`

- [ ] Resumo PT (L336) e Abstract EN (L348): atualizar base, complexas, OR, Gini e AUC para a v3.4 (ou explicitar a base congelada do Artigo 1).
- [ ] Cap. 3 (L565): trocar "Uma Análise Censitária..." por "Uma Análise Empírica em Larga Escala...".
- [ ] Cap. 3 resumo/metodologia/resultados/tabela (L572, L587, L593–597, L602): alinhar números ao Artigo 1 (decisão de base).
- [ ] Cap. 4 (L622, L630, L645, L648, L654–659): atualizar AUC/F1, 32 features/120 árvores, baselines e pipeline.
- [ ] Cap. 5 (L679, L683, L692, L698–702, L716): atualizar v3.4, métricas, 32 features e roadmap.
- [ ] Considerações finais (L727, L730): atualizar P/R/F1 de validação NLP e F1 31,27%.
- [ ] **Numeração de tabelas/figuras**: a lista (L385–400) e o corpo divergem (ex.: Cap. 3 usa "Tabela 2" onde a lista diz "Tabela 4"; Cap. 4 usa "Tabela 4/6" onde a lista diz "8–12"). Padronizar.
- [ ] Reconciliar **referências**: a tese tem 21 obras; o Artigo 1 tem 44 e o Artigo 2 tem 31. Decidir se a tese consolida a lista única.
- [ ] Atualizar lista de figuras/tabelas/abreviaturas após as mudanças.
- [ ] Conferir links de apêndices (A = Protocolo TAM; B = TCLE) e inserir o Apêndice A revisado.

---

## 8. [P1] Documentos de apoio e repositório

- [ ] `material_suplementar.md`: atualizar métricas e versão do modelo.
- [ ] `declaracao_usO_IA.md`: conferir se cita números/versões antigas.
- [ ] `revisao_literatura.md`: conferir alinhamento.
- [ ] `docs/resumo_orientador.md`: atualizar (25 artigos → modelo de 3 entregáveis; `comprapublica.web.app` → `publicopiloto.firebaseapp.com`).
- [ ] `docs/context.md`, `imp.produto.md`, `erros_firebase.md`, `STATUS.md`: remover caminhos `C:\Users\Renato\Documents\Doutorado`.
- [ ] **Commitar** o trabalho da v3.4 (o último commit é `6b2296a`, de 30/10; as mudanças de 17/11 estão fora do git).
- [ ] Atualizar `STATUS.md` e `docs/SPRINTS.md` marcando o **S2** como concluído (ou o que restar).

---

## 9. [P1] PDF final e depósito

- [ ] **Regenerar `Tese/tese_draft.pdf`** (o PDF atual é de 02/11 e está defasado em relação ao HTML de 09/11 e à v3.4).
- [ ] Revisar **paginação** e sumário após as atualizações.
- [ ] Conferir folha de aprovação, capa, folha de rosto e dados institucionais (Vitória/2026).
- [ ] Rodar varredura final: `Hacked`, `CENSITÁRIA` (título), `25,6%`, `0,153`, `0,813`, `+4,2`, `98,89%`, `76,11%`, `Streamlit Cloud`, `comprapublica`, caracteres CJK isolados.
- [ ] **Depositar para a qualificação** conforme o calendário.

---

## 10. [P1] Avaliação do artefato (especialistas / TAM)

- [ ] Executar a **coleta com especialistas** (TAM, 15 itens Likert, 5 dimensões) — hoje registrada como *resultado esperado* (Kappa de Fleiss = 0,86), não obtido.
- [ ] Definir avaliadores (pregoeiro, auditor, advogado, fornecedor, pesquisador).
- [ ] Calcular o **Kappa de Fleiss** real e substituir o texto de "esperado" pelo resultado.
- [ ] Consolidar o **estudo de caso com editais reais** (o Artigo 2 agora declara a limitação da validação empírica).
- [ ] Revisar o Apêndice A (Protocolo de Avaliação) e o Apêndice B (TCLE) na tese.

---

## 11. [P2] Roadmap do produto (não bloqueia a tese, mas consta nos sprints)

Detalhe em `PubliCopilot/docs/SPRINTS.md`:

- [ ] **S3:** model card (`docs/MODEL_CARD.md`), ablações (sem órgão, sem risco textual, sem IF), challenger HistGradientBoosting.
- [ ] **S4:** upload PDF/DOCX/OCR + extração de metadados.
- [ ] **S5:** destaque de lacunas no texto + glossário SHAP + visão agrupada.
- [ ] **S6:** histórico/comparação/export DOCX-PDF + slider de limiar + calibração por UF/órgão + multi-documento.
- [ ] **S7:** conformal prediction, drift, feedback e CI/staging.
- [ ] **S8:** RAG da Lei 14.133/LC 182 + verificação de citações + checklist semântico.
- [ ] **S9:** banco de cláusulas do PNCP + guardrails + links Planalto/PNCP.

---

## 12. [P2] Publicações e derivados

- [ ] **RPPI** — submissão 82508 em análise (aguardar parecer; se aceito, traduzir para inglês/espanhol).
- [ ] **Segunda revista** ainda não definida — registrar quando houver.
- [ ] **Feedback ENAFEI**: considerar o artigo de Prabhakar (2019), *Financial inclusion: a tale of two literatures* (indicado em `Tese/feedback enafei.txt`).

---

## 13. Decisões pendentes (com o orientador)

- [ ] Base do Artigo 1: **572.045 congelada** vs **614.281** (impacta todos os números do diagnóstico).
- [ ] Título definitivo do Artigo 2 e da tese (a decisão editorial de 02/11 manteve os atuais; confirmar).
- [ ] Modelo da tese: **3 artigos integrais** vs **síntese integradora atual ampliada** (a decisão de 02/11 manteve a síntese + entregáveis separados; confirmar no depósito).
- [ ] Se os artigos forem integrais: consolidar as referências (44 + 31) na lista única.
- [ ] Escopo da avaliação com especialistas (quantos, quais perfis, via SESP/MT).

---

## 14. Ordem de execução sugerida (caminho crítico)

1. **[P0] Segurança + CEP/SESP** em paralelo (não travam a escrita, mas travam a coleta e o uso público).
2. **[P1] Decidir a base do Artigo 1** com o orientador (destrava todo o bloco numérico).
3. Atualizar **Artigo 1** (se a base mudar, re-rodar a regressão).
4. Atualizar **Produto** e figuras `documentacao_v2/` para a v3.4.
5. Atualizar **`tese_draft.html`** (números, numeração, referências, listas).
6. Atualizar **documentos de apoio** e commitar.
7. Regenerar **PDF**, revisar paginação e **depositar**.
8. Executar **avaliação com especialistas** e atualizar o Kappa.

---

## 15. Fontes e comandos úteis

- Consistência numérica: `PubliCopilot/HANDOFF.md` §5 e `functions/models/saved/metricas.json`.
- Figuras do Artigo 2: `PubliCopilot/scripts/gerar_figuras_artigo2.py` (reproduz o holdout e confere com `metricas.json`).
- Retreino (só se os dados mudarem): `scripts/construir_datasets_pncp.py` → `models/train_models.py` → `models/gerar_manifest.py`.
- Deploy: `firebase deploy --only hosting --project publicopiloto`; smoke test com `PUBLI_CODIGO_ACESSO`.
- PDF: abrir `Tese/tese_draft.html` no navegador e "Imprimir / Salvar PDF" (ou Chromium headless).

---

## 16. Registro de progresso

| Bloco | Itens | Concluídos | Estado |
|---|---|---|---|
| P0 Segurança | 7 | 0 | [ ] |
| P0 Ética/CEP/SESP | 8 | 0 | [ ] |
| Art. 1 | 8 | 0 | [ ] |
| Art. 2 | 7 | 3 | [~] |
| Produto | 10 | 0 | [ ] |
| Tese integradora | 11 | 0 | [ ] |
| Documentos de apoio/git | 7 | 0 | [ ] |
| PDF/depósito | 5 | 0 | [ ] |
| Avaliação especialistas | 5 | 0 | [ ] |
| Roadmap produto | 7 | 0 | [ ] |
| Publicações | 3 | 0 | [ ] |
| Decisões com orientador | 5 | 0 | [ ] |

> Ao concluir um item, marque `[x]` na seção correspondente e atualize esta tabela.
