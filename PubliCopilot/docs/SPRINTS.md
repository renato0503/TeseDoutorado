# Plano de sprints — PubliCopilot v3.5+

**Criado em:** 17/11/2026
**Baseline:** v3.4 em produção (`analisar-minuta-00019-pos`), 35/35 testes de fumaça
**App:** https://publicopiloto.firebaseapp.com (o `publicopiloto.web.app` está bloqueado na rede local)

## 0. Baseline científico e técnico

| Item | Valor atual |
|---|---|
| Alvo | aditivo de valor com `valorGlobal > 0` OU múltiplas retificações |
| Positivos | 2,15% (2.146 de 100.000) |
| Features | 32 |
| AUC-ROC (holdout) | 95,59% |
| PR-AUC | 46,25% |
| F1 / precisão / recall | 48,59% / 47,15% / 50,12% |
| Brier calibrado | 0,0148 |
| Limiar operacional | 19,5% (F1 out-of-fold) |
| Validação temporal | AUC 87,12% · F1 22,04% |
| Modelo em produção | Random Forest 120 árvores, profundidade 20, 14,3 MB |
| SHAP | `orgao_eventos_prior` 23,1% · `risco_textual` 17,7% |

**Problema central desta fase:** o modelo melhorou, mas a tese/Artigo 2 ainda podem estar com os números antigos (2,48% de positivos, AUC 93,10%, F1 31,27%). Além disso, o produto ainda é “colar texto”, sem upload, histórico ou exportação, e a explicação precisa separar melhor “risco do órgão” de “risco da minuta”.

---

## 1. Como os sprints funcionam

- **Duração:** 2 semanas por sprint (Sprint 0 tem 3 dias).
- **Cadência:** demo no último dia, com métricas e artefatos; atualização do `STATUS.md`.
- **Branch:** `sprint/sN-<tema>`; merge só com testes verdes.
- **Definition of Done (DoD):**
  - código + testes automatizados;
  - documentação atualizada (README/STATUS/MODEL_CARD/artigo);
  - métricas reprodutíveis (comando + manifesto);
  - deploy em staging (Hosting channel) e, quando aplicável, produção;
  - smoke test e checagem de que nenhum segredo foi exposto.
- **Papéis:** Pesquisa (Renato), ML/Back, Front, Jurídico/Conteúdo, QA.
- **Regra de ouro:** nenhum sprint fecha com número inventado, figura sem dados ou cláusula sem base legal verificável.

### Sprint 0 — Bloqueadores de segurança (3 dias, pré-requisito)
Fora das trilhas 2–5, mas necessário antes de abrir para novos órgãos:

- [ ] Rotacionar a NVIDIA API key (exposta no env da função e no histórico do git).
- [ ] Rotacionar a DeepSeek key e as senhas dos usuários de teste.
- [ ] Trocar o código compartilhado (`142536`) por login real; remover `acesso.js` e `CODIGO_ACESSO_SHA256`.
- [ ] Configurar domínio próprio (ex.: `publi.cerrado.tech`) para contornar o bloqueio de `*.web.app`.
- [ ] Revisar `firestore.rules` (logs anônimos, admin por claim, retenção LGPD).
- [ ] Adicionar CSP e `noindex` se o site não for público.

**Critério de saída:** nenhuma credencial exposta; login real funcionando; URL estável.

---

## 2. Mapa dos sprints

| Sprint | Semanas | Trilha | Objetivo | Entregável principal | Depende de |
|---|---|---|---|---|---|
| **S1** | 1–2 | Tese | Regenerar dados com alvo corrigido | CSVs + `target_distribution.json` + teste de qualidade | S0 |
| **S2** | 3–4 | Tese | Atualizar Artigo 2, tese e figuras | Figuras ROC/matriz/SHAP + texto revisado | S1 |
| **S3** | 5–6 | Tese/ML | Model card + ablações + challenger | `MODEL_CARD.md` + tabela de ablações + relatório HGB | S1 |
| **S4** | 5–6 (paralelo) | Produto | Upload PDF/DOCX/OCR | Tela de upload + extração + preenchimento | S0 |
| **S5** | 7–8 | Produto | Lacunas no texto + glossário/agrupamento SHAP | Viewer com destaque + tooltips + visão agrupada | S4 |
| **S6** | 9–10 | Produto | Histórico, comparação, export, limiar e PNCP | “Meus pareceres” + DOCX/PDF + slider + multi-doc | S5 |
| **S7** | 11–12 | ML/XAI | Incerteza, drift, feedback e CI/staging | Conformal + painel de drift + feedback + CI | S3, S6 |
| **S8** | 13–14 | Jurídico/LLM | RAG legal + verificação de citações + checklist semântico | Índice da Lei 14.133/LC 182 + citações verificadas | S3 |
| **S9** | 15–16 | Jurídico/LLM | Cláusulas reais do PNCP + guardrails | Banco de cláusulas + RAG + guardrails + links | S8 |

Com as trilhas de produto e jurídico em paralelo à tese, o caminho crítico fica em **~16 semanas**. Se houver só uma pessoa, priorize S1 → S2 → S3 e depois S4 → S5 → S6.

---

## 3. Sprint cards

### S1 — Dados corrigidos e base reprodutível (semanas 1–2)

**Objetivo:** garantir que os CSVs, o `target_distribution.json` e o modelo usam exatamente o mesmo alvo corrigido (`valorGlobal > 0`).

**Tarefas**
- [x] Fazer backup dos CSVs atuais (`pncp_target_real.csv`, `pncp_contratos_full.csv`, `pncp_compras_complexas.csv`, `target_distribution.json`).
- [x] Rodar `python scripts/construir_datasets_pncp.py`.
- [x] Validar: 614.281 contratos; `aditivo_valor=1` com `valor_global<=0` = **0**; alvo estrito **2,16%** na base e **2,15%** na amostra; nenhum órgão com 100% artificial.
- [x] Rodar `train_models.py` de novo: AUC **95,59%** / F1 **48,59%** (calibrado), Brier 0,0148.
- [x] Regenerar `manifest.json` e conferir checksums.
- [x] Adicionar teste/assertiva no pipeline: falhar se houver aditivo com valor zero.
- [x] Atualizar README/STATUS/CHANGELOG com os números corretos.

**Resultado (17/11/2026)**
- População: **614.281** contratos (antes 611.896; novos dados no DuckDB).
- Compras complexas: **8.059** (1,31%).
- Alvo estrito na base: **13.281** (2,162%); amostra: **2.146** (2,146%).
- `aditivo_valor=1` com `valorGlobal<=0`: **0**; `valorGlobal<=0`: 6.513.
- Modelo: AUC **95,59%**, PR-AUC **46,25%**, F1 **48,59%**, precisão **47,15%**, recall **50,12%**, Brier **0,0148**, limiar **19,5%**.
- Temporal: AUC **87,12%**, F1 **22,04%**.
- `target_distribution.json` agora tem `alvo_estrito`, `qualidade` e a amostra com `alvo_estrito`/`aditivo_zero`.
- Deduplicação ganhou desempate determinístico (data de assinatura, valor e objeto) — a amostra é reprodutível entre execuções.

**Critérios de aceite**
- `target_distribution.json` e `metricas.json` contam a mesma história.
- Pipeline reproduz os números em uma máquina limpa.
- Nenhuma análise futura usa `aditivo_valor` antigo.

**Riscos:** os números do Artigo 1 podem mudar; alinhar com o orientador antes de publicar.

---

### S2 — Artigo 2, tese e figuras (semanas 3–4)

**Objetivo:** substituir todos os números e figuras antigas pelas métricas do alvo corrigido.

**Tarefas**
- [x] Regenerar ROC, matriz de confusão, curva de calibração, SHAP beeswarm/force, precisão-recall e a figura de limiar a partir de `models/saved/` e `metricas.json`.
- [x] Atualizar o texto do Artigo 2: 2,15% de positivos na amostra (2,16% na base); AUC 95,59%; PR-AUC 46,25%; F1 48,59%; precisão 47,15%; recall 50,12%; Brier 0,0148; limiar 19,5%.
- [x] Inserir a validação temporal (AUC 87,12% / F1 22,04%) e explicar a queda.
- [x] Atualizar `Tese/artigos_tese/02-...` e `artigos_congressos/.../artigo_02_tecnologico.html` (cópia pública com `figuras/`).
- [ ] Atualizar `Tese/tese_draft.html`, `material_suplementar.md` e o Artigo 1 (614.281 / 8.059 / 1,31%).
- [x] Procurar e remover menções antigas no Artigo 2 (as menções históricas de tautologia foram mantidas de propósito).
- [ ] Adicionar apêndice de reprodutibilidade (comando, versões, manifesto) — o `metricas_figuras.json` e o script já existem.
- [x] Verificação visual do Artigo 2 (13 figuras, 0 quebradas, 0 erros de JS).
- [ ] Deploy do Hosting + smoke test.

**Resultado parcial (17/11/2026)**
- `scripts/gerar_figuras_artigo2.py` gera 12 figuras e `docs/figuras/metricas_figuras.json`; o holdout reproduzido confere exatamente com `metricas.json` (VN 19.330 · FP 241 · FN 214 · VP 215).
- Artigo 2 atualizado: resumo, Tabelas 1/2/3a/3b/4/5, Figuras 1–13, validação temporal, conclusões e apêndice C2/C3; estudo de caso fabricado removido.
- Cópia pública sincronizada, mas **ainda não deployada**.
- Pendente: tese completa, Artigo 1, material suplementar, deploy do Hosting e PDF.

**Critérios de aceite**
- Nenhuma figura com dados sintéticos ou números antigos.
- HTML/PDF da tese e do Artigo 2 consistentes entre si.
- Tabela de métricas com a mesma fonte (`metricas.json`).

---

### S3 — Model card, ablações e challenger (semanas 5–6)

**Objetivo:** documentar o modelo com transparência e separar o efeito de cada bloco de features.

**Tarefas**
- [ ] Criar `PubliCopilot/docs/MODEL_CARD.md`: uso pretendido, alvo, features, treino, métricas, calibração, limitações, LGPD, riscos, não substituição do parecer jurídico.
- [ ] Rodar ablações no mesmo split e na validação temporal:
  - completo (32 features);
  - sem perfil do órgão (`orgao_*`);
  - sem risco textual (`risco_textual`);
  - sem Isolation Forest (`if_*`);
  - RF 11 features (baseline histórica).
- [ ] Salvar `metricas_ablacoes.csv` e figura de barras (AUC/F1 por ablação).
- [ ] Calcular a participação SHAP por grupo: órgão × texto × condições contratuais.
- [ ] Treinar HistGradientBoosting com as mesmas features/splits; comparar AUC, PR-AUC, F1, Brier e tamanho. Manter RF se o ganho não for material.
- [ ] Adicionar à tese um parágrafo sobre dependência do histórico do órgão e o que o modelo **não** captura.

**Critérios de aceite**
- Model card revisado e linkado no README.
- Ablações reproduzíveis e incluídas no Artigo 2/tese.
- Relatório HGB com decisão justificada.

---

### S4 — Ingestão de documentos (semanas 5–6, paralelo)

**Objetivo:** substituir “colar texto” por upload de PDF/DOCX/TXT, com extração de texto e metadados.

**Tarefas**
- [ ] Front: input de arquivo + drag/drop + limite de tamanho + barra de progresso + fallback para colar.
- [ ] Extração de texto no navegador (PDF.js/Mammoth) para preservar privacidade; OCR server-side apenas quando necessário (Tesseract/Cloud Vision), com aviso de custo.
- [ ] Extrair e pré-preencher órgão, valor, vigência, UF e objeto por heurística; usuário confirma.
- [ ] Não armazenar o arquivo; descartar após extração; LGPD no aviso.
- [ ] Testes com editais reais em PDF, DOCX e PDF escaneado.
- [ ] Estados de erro: arquivo protegido, sem texto, acima do limite, OCR falhou.

**Critérios de aceite**
- Edital real em PDF extrai texto e metadados utilizáveis.
- Nenhum arquivo é retido no servidor.
- Mobile e desktop funcionam.

---

### S5 — Lacunas no texto e leitura do SHAP (semanas 7–8)

**Objetivo:** transformar o parecer em algo acionável no próprio documento.

**Tarefas**
- [ ] Backend: retornar evidências com `inicio`/`fim` para cláusulas e lacunas (ou reexecutar regex no cliente com o mesmo padrão).
- [ ] Front: viewer somente leitura com destaque; clicar na lacuna rola até o trecho; “copiar trecho”.
- [ ] Glossário dos 32 fatores: tooltip/expansão com “o que é”, “como ler” e “o que fazer”.
- [ ] Visão agrupada do SHAP: órgão × texto × condições contratuais, com participação percentual.
- [ ] Seção “como ler este parecer” e legenda de cores.
- [ ] Testes de acessibilidade (foco, contraste, leitor de tela).

**Critérios de aceite**
- Destaques corretos em pelo menos 3 editais reais.
- Glossário cobre 100% das features exibidas.
- Visão agrupada soma 100% e é compreensível por um servidor não técnico.

---

### S6 — Histórico, comparação, exportação e limiar (semanas 9–10)

**Objetivo:** permitir salvar, revisitar, comparar e exportar pareceres; dar controle de precisão × recall.

**Tarefas**
- [ ] Página “Meus pareceres” com lista, busca, filtro por órgão/data e abertura do parecer.
- [ ] Persistir resultado completo + metadados + versão do modelo; rules por dono/admin; paginação.
- [ ] Comparar duas versões: diff de score, risco, lacunas e cláusulas.
- [ ] Exportar DOCX (com cabeçalho, data, versão do modelo e ressalva) e PDF; manter JSON.
- [ ] Slider de limiar com presets “triagem” (recall alto), “operacional” (F1) e “conservador” (precisão alta), mostrando P/R esperados do OOF.
- [ ] Avaliar calibração por UF/porte/órgão (quando n suficiente); se os dados não sustentarem, registrar como limitação e manter o limiar global.
- [ ] Pré-preencher metadados via PNCP/Compras.gov quando possível; análise multi-documento (edital + TR + contrato) com relatório consolidado.
- [ ] Retenção LGPD: prazo, exclusão e exportação dos próprios dados.

**Critérios de aceite**
- Salvar → reabrir → comparar → exportar funciona.
- Isolamento entre usuários/órgãos garantido por rules.
- Slider altera a classificação e mostra a métrica esperada.
- Multi-documento não duplica lacunas.

---

### S7 — Incerteza, drift, feedback e CI (semanas 11–12)

**Objetivo:** dar confiança ao número, monitorar o modelo e criar o ciclo de melhoria.

**Tarefas**
- [ ] Conformal prediction (split conformal) para intervalo da probabilidade ou da classe; validar cobertura no holdout.
- [ ] Exibir faixa de confiança no parecer (“risco 12% [8–18]”) e aviso quando a cobertura for baixa.
- [ ] Monitorar drift: distribuição das features, PSI/KS por mês, taxa de eventos e desempenho por órgão/UF/porte; painel no dashboard.
- [ ] Feedback: “útil/não útil” e “lacuna correta/incorreta” por item; armazenar sem PII; exportar para active learning.
- [ ] Protocolo de retreino: gatilho, validação temporal, versionamento e rollback.
- [ ] Testes: `feature_utils`, correção do alvo, calibração, modos da API (`avaliacao`, `resumo`, `geracao`), rules no emulador e smoke Playwright.
- [ ] CI: `pytest`, lint, build, smoke em staging; GitHub Actions com secrets.
- [ ] Staging: projeto Firebase separado ou canal de Hosting; deploy preview antes de produção.

**Critérios de aceite**
- Cobertura do intervalo próxima do nominal.
- Painel de drift com dados reais.
- Feedback gravado e exportável.
- CI verde e staging acessível.

---

### S8 — RAG jurídico, citações e checklist semântico (semanas 13–14)

**Objetivo:** fundamentar cada cláusula e reduzir falso negativo do checklist.

**Tarefas**
- [ ] Indexar Lei 14.133/2021, LC 182/2021 e normas-chave (IN SEGES 65/2021) por artigo, com busca local (BM25/embeddings).
- [ ] Verificar cada `fundamento_legal` gerado: artigo existe? pertence ao diploma? sustenta a cláusula? Retornar `citacoes_verificadas` e `citacoes_suspeitas`.
- [ ] Adicionar links para o Planalto e para o artigo citado.
- [ ] Checklist semântico: rotular amostra por fase (DFD, ETP, TR, edital, contrato, aditivo), treinar classificador local (TF-IDF/embeddings) ou LLM com JSON estrito + evidência; comparar com baseline de palavras-chave.
- [ ] Retornar `atendido`, `evidencia`, `confianca`; UI mostra evidência e “revisar” quando baixa confiança.
- [ ] Fallback para regex quando o classificador não tiver confiança.

**Critérios de aceite**
- Nenhuma citação inexistente passa como “verificada”.
- Checklist semântico supera o baseline de palavras-chave em F1 no holdout.
- Toda resposta traz evidência textual.

---

### S9 — Cláusulas reais do PNCP e guardrails (semanas 15–16)

**Objetivo:** gerar cláusulas ancoradas em contratos reais, com limites claros.

**Tarefas**
- [ ] Construir banco de cláusulas a partir do PNCP: extrair seções, deduplicar, filtrar qualidade e anonimizar.
- [ ] Recuperação por objeto/tipo (BM25/embeddings); usar como few-shot/RAG na geração.
- [ ] Citar a fonte da cláusula (contrato/órgão/ano) sem expor dados pessoais.
- [ ] Guardrails: campos obrigatórios, “não encontrado”, confiança mínima, bloqueio de afirmações absolutas e exigência de revisão humana.
- [ ] Avaliação com especialista jurídico em uma amostra; medir precisão/cobertura.
- [ ] Links diretos para Planalto e PNCP no parecer.

**Critérios de aceite**
- Cláusulas geradas citam fonte real.
- Guardrails impedem cláusula sem base ou com citação inválida.
- Avaliação jurídica registrada.

---

## 4. Backlog posterior (não entra nos sprints 1–9)

- Login real com papéis (servidor, gestor, admin) e trilha de auditoria por órgão.
- Domínio próprio e certificado; monitoramento de uptime.
- PWA/offline e acessibilidade completa (WCAG AA).
- Integração com assinatura eletrônica e tramitação processual.
- Análise de preço de mercado e concentração de fornecedores (liga com os outros artigos da tese).
- Publicação de API para outros órgãos, com chave e cota.
- Dashboard público de impacto (número de análises, lacunas evitadas).

---

## 5. Métricas de acompanhamento por sprint

| Métrica | Meta |
|---|---|
| Testes automatizados | 100% verdes; cobertura crescente |
| Smoke test em staging | 100% |
| Números da tese vs. `metricas.json` | 0 divergências |
| Citações jurídicas inválidas | 0 |
| Upload → parecer (p95) | < 30 s para PDF de até 50 páginas |
| Feedback por análise | > 20% das análises com pelo menos 1 avaliação |
| Incidentes de segurança/segredos | 0 |

## 6. Riscos e mitigação

| Risco | Mitigação |
|---|---|
| Números da tese mudarem e afetarem Artigo 1 | Alinhar com orientador no S1; registrar a mudança no CHANGELOG e no model card |
| Dependência excessiva do histórico do órgão | Ablação no S3; exibir “risco do órgão” separado do “risco da minuta” |
| OCR/PDF caro ou lento | Extração no navegador; OCR só quando necessário; limite de páginas |
| RAG jurídico alucinar | Índice local + verificação de artigo + citação obrigatória + revisão humana |
| Feedback escasso | Botões de 1 clique; amostra dirigida com os órgãos parceiros |
| Deploy quebrar produção | Staging/canal de preview + smoke test + rollback de revisão |

## 7. Como acompanhar

- Atualizar `PubliCopilot/STATUS.md` ao fim de cada sprint com: o que entrou, métricas, pendências e links.
- Registrar decisões em `PubliCopilot/docs/` (um arquivo por sprint, se necessário).
- Marcar cada item concluído neste arquivo com `[x]` e a data.
- Não commitar `.pkl`; usar `manifest.json` para rastreabilidade.
