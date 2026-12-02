# HANDOFF — Tese e PubliCopilot

**Revisão de acabamento (02/12/2026):** formatação, concordância, pontuação, legendas e referências revisadas; títulos secundários padronizados e citações ajustadas à APA. Registro em `Tese/REGISTRO_REVISAO_FORMATACAO_2026-12-02.md`. PDF com **129 páginas** (romanos i–xi; arábicos 1–117).

**Decisão de 01/12/2026** — O plano vigente está em [Sprints para a versão definitiva](PENDENCIAS_TESE.md#sprints-para-a-versão-definitiva). A tese será fechada com a evidência documental e retrospectiva. A pesquisa com servidores das instituições usuárias do PubliCopilot passa à agenda futura. As pendências e a ordem de execução deste handoff registram o estado anterior.

**Atualização de 01/12/2026:** incorporadas 25 referências de 2024–2026 (ver `CHANGELOG.md`); auditoria Crossref com 50 DOIs e 0 erros; lista consolidada com 80 referências; os três HTMLs avulsos foram resincronizados. **Concluído em 01/12/2026:** ajuste de H1–H4, Quadro 1 e interpretação; especificação principal em 69.404 (OR 1,497 [1,127; 1,988]) e 73.354 como sensibilidade; Tabelas 1, 4, 5, 6 e 7, dados canônicos e figuras 5–7 atualizados; plano em `Tese/PLANO_HIPOTESES_RESULTADOS.md` e registro completo em `Tese/REGISTRO_SESSAO_2026-12-01.md`. **Revisão linguística:** anglicismos evitáveis traduzidos; nomes próprios/siglas preservados; dicionário corrigido (17 entradas; sensibilidade 8.442) e coorte de 2025 documentada. PDF com **127 páginas** (romanos i–xi; arábicos 1–115). Commits: `d327010` (conte?do) e `bea3716` (pagina??o).

**Atualização de 02/12/2026:** curva de capacidade de triagem (Figura 17) e parágrafo de pré-anotação assistida dos 400 casos inseridos no Artigo 1; relatório em `Tese/validacao_classificacao_pre_ia.md`. Auditoria bibliográfica final em `Tese/auditoria_bibliografica_final.md` (34 referências sem DOI; correções em Bhatt, Bussmann e Grimmelikhuijsen). PDF com **129 páginas** (romanos i–xi; arábicos 1–117). Registro completo: `Tese/REGISTRO_SESSAO_2026-12-02.md`.

**Última atualização:** 02/12/2026
**Objetivo deste arquivo:** registrar o que foi feito, as decisões, os números canônicos e o que falta, para retomada futura sem depender da memória da sessão.

---

## 1. Estado em uma frase

A tese foi **integrada com os três artigos completos**, todos os entregáveis passaram a usar a **base única de 614.281 contratos** e o modelo **v3.4**, o PDF de 02/12 tem **129 páginas**; a lista consolidada tem **79 referências**, e o trabalho foi commitado e enviado ao GitHub. A submissão ao **CTDG-SI 2027 foi abandonada** por decisão do autor em 30/11/2026 (o pacote fica como rascunho).

---

## 2. Decisões tomadas nesta rodada

| Decisão | Escolha |
|---|---|
| Estrutura da tese | Integrar os **3 artigos completos** como capítulos (3, 4 e 5) |
| Base do Artigo 1 | **Migrar para 614.281** contratos (2021-2025) e reexecutar a análise |
| Validação do artefato | Evidência documental e retrospectiva (decisão de 01/12/2026). Delphi e estudo com servidores passaram à agenda futura |
| Conteúdo comercial do Artigo 2 | Remover “Espírito Santo”, “Freemium”, monetização e referência ao “Artigo 10” |
| CTDG-SI 2027 | **Desistir da submissão**; manter o pacote como rascunho |

---

## 3. Números canônicos (fonte única)

Arquivos de referência:
- `Tese/dados_canonicos.json`
- `Tese/artigos_tese/01-Artigo-Cientifico-Diagnostico/dados/resultados_reais.json`
- `Tese/artigos_tese/01-Artigo-Cientifico-Diagnostico/dados/stats_compras_complexas.json`
- `PubliCopilot/functions/models/saved/metricas.json`

### População e amostra

| Item | Valor |
|---|---|
| Contratos na base | **614.281** |
| Compras complexas (NLP) | **8.059** (1,31%) |
| Fornecedores únicos (complexas) | 4.354 |
| Órgãos únicos (complexas) | 2.968 |
| Valor total das complexas | R$ 20.699.965.939,14 |
| Top 10 fornecedores | 65,46% do valor |
| Gini de fornecedores | **0,9819** |
| Top 10 órgãos | 68,44% do valor |
| Amostra | 100.000 (1.311 complexas; 1,311%) |
| Positivos na amostra (alvo estrito) | 2.146 (2,146%) |
| Amostra inferencial (2021–2025; vigência ≥ 30) | **69.404** (1.071 marcações; 1.957 eventos); 73.354 como sensibilidade sem filtro de ano |

### Artigo 1 — resultados principais

| Métrica | Valor |
|---|---|
| Taxa de eventos — com marcação | 7,376% |
| Taxa de eventos — sem marcação | 2,748% |
| OR bruto | 2,818 (z = 9,079) |
| OR de `is_complexa` (Modelo 1, 69.404) | **1,4969** [1,1272; 1,9880] |
| OR de `vigencia_log` | 1,4521 [1,1672; 1,8065] |
| OR de `valor_log` | 1,3196 [1,2611; 1,3807] |
| Pseudo R² / AUC (Modelo 1) | 0,1094 / 0,7602 |
| OR de `is_complexa` (Modelo 2, + esfera) | 1,3611 [1,0268; 1,8042] |
| OR de `is_complexa` (Modelo 3) | 1,5686 [1,1772; 2,0903] |
| Interação `is_complexa × alto_orcamento` | **0,5185** [0,2924; 0,9196] (p = 0,0247) |
| Pseudo R² / AUC (Modelo 3) | 0,1257 / 0,7784 |
| IPTW ATT | **+1,503 pp** [0,142; 3,083] |
| Erros-padrão clusterizados por órgão | Modelo 1 já usa erros agrupados: OR 1,4969 [1,1272; 1,9880] |

**Definições:**
- Marcação temática: classificação provisória por dicionário de termos de inovação, tecnologia e sustentabilidade.
- Alterações contratuais registradas: aditivo de valor com `valorGlobal > 0` e `valorAcumulado > valorGlobal × 1,10` **ou** duas ou mais retificações.
- Filtro inferencial: 2021–2025 e vigência ≥ 30 dias (n = 69.404); 73.354 como sensibilidade sem filtro de ano.
- **Cox removido**: a vigência planejada não é tempo-até-evento observado.
- **PSM 1:1 substituído por IPTW** (ATT com pesos estabilizados).

### Artigo 2 / Produto — modelo v3.4

| Métrica | Valor |
|---|---|
| Features | 32 |
| Modelo | Random Forest (120 árvores, profundidade 20) + Isolation Forest + calibração isotônica |
| AUC-ROC | **95,59%** |
| PR-AUC | 46,25% |
| F1 / precisão / recall | **48,59% / 47,15% / 50,12%** |
| Acurácia no limiar de 19,5% | 97,72% |
| Brier calibrado | 0,0148 (bruto: 0,0241) |
| Validação temporal | AUC 87,12%; F1 22,04% |
| SHAP top | `orgao_eventos_prior` 22,39%; `risco_textual` 18,85%; `tipo_encoded` 8,80% |

---

## 4. O que mudou em cada arquivo

### Artigo 1
`Tese/artigos_tese/01-Artigo-Cientifico-Diagnostico/artigo_01_diagnostico.html`
- Reescrito com a base 614.281 e os resultados acima.
- H2 reenunciada como **exposição cumulativa** (OR > 1).
- Removidos Cox e Kaplan-Meier; incluído IPTW.
- 7 figuras geradas por `scripts/gerar_figuras_artigo1.py` em `dados/figuras/`.
- 49 referências com DOI; novas referências 2023–2024; corrigidos Pärn/Crespin e substituídas as não verificadas (Albano, Chatzikyriakopoulos, Lins & Goldberg).

### Artigo 2
`Tese/artigos_tese/02-Artigo-Tecnologico-Copiloto/artigo_02_tecnologico.html`
- Removidos “Espírito Santo”, “Freemium”, monetização e referência ao “Artigo 10”.
- Seções 5.2/5.3 eliminadas; 5.1 (princípios de design) mantida.
- Números do Artigo 1 atualizados (OR 1,497; Gini 0,982; vigência 1,452; interação 0,519), conforme a especificação de 69.404 registros.
- Referência de Pärn/Crespin corrigida.

### Produto
`Tese/artigos_tese/03-Produto-Copiloto/produto_tecnologico.html`
- Atualizado para v3.4 (32 features, AUC 95,59%, F1 48,59%, Brier 0,0148, limiar 19,5%).
- Figuras reais no lugar dos SVGs desenhados à mão; figuras renumeradas (1 a 12).
- `README.md`, `docs/arquitetura.md`, `docs/guia_banca.md`, `docs/screencast_roteiro.md` e `docs/slides_outline.md` atualizados; seção “Freemium” removida.

### Tese integradora
`Tese/tese_draft.html` e `Tese/tese_draft.pdf`
- 3 artigos completos nos capítulos 3, 4 e 5.
- 38 seções; 79 referências consolidadas; listas de figuras/tabelas; sumário com páginas.
- PDF com 129 páginas, numeração romana na pré-textual e arábica no corpo.

### Documentos de apoio
- `material_suplementar.md`: métricas v3.4 e base 614.281.
- `docs/context.md`: contexto atualizado.
- `docs/resumo_orientador.md`: reescrito para o estado atual.
- `CHANGELOG.md`: entrada de 30/11/2026.
- `Tese/PENDENCIAS_TESE.md`: status e pendências.
- `Tese/artigos_tese/artigo_cientifico_diagnostico.md` e `artigo_tecnologico_copiloto.md`: números atualizados.

### SESP/MT
`Tese/apendices/`
- `tcle_sesp_mt.html`, `proposta_sesp_mt.html` e `REGISTRO_SESP-MT.md` atualizados para as métricas v3.4.
- `TCLE_SESP-MT.docx/.pdf` e `Proposta_Colaboracao_SESP-MT.docx/.pdf` regenerados.
- `Produto_tecnologico_Publicopilot_v3-4.pdf` gerado a partir do HTML atualizado.

### CTDG-SI 2027 (abandonado)
`CTDG_SI_2027/`
- `ficha_submissao_CTDG-SI-2027.docx/.pdf` (2 páginas).
- `carta_orientador_CTDG-SI-2027.docx/.pdf` (rascunho).
- `CHECKLIST_CTDG-SI-2027.md` e `README.md`.
- **Decisão de 30/11/2026:** não submeter. O pacote permanece como rascunho.

---

## 5. Como reproduzir

```powershell
# 1. Reanálise do Artigo 1 (base v3.4)
python scripts\reanalise_artigo01_v34.py

# 2. Figuras do Artigo 1
python scripts\gerar_figuras_artigo1.py

# 3. PDF final da tese
#    Abrir Tese\tese_draft.html no Chrome e imprimir/salvar como PDF,
#    ou usar o fluxo de stamping já aplicado (numeração romana/arábica).

# 4. DOCX/PDF do TCLE e da proposta (requer Word)
cd Tese\apendices
python gerar_tcle_docx.py
python gerar_proposta_docx.py
```

**Arquivos de referência para conferência de números:**
`Tese/dados_canonicos.json` e `PubliCopilot/HANDOFF.md` §5.

---

## 6. Commits e repositório

- `eafcaba` — `feat(tese): discurso unico v3.4 e tese integrada com os tres artigos`
- `6ca4f11` — `docs(ctdg): pacote de submissao ao CTDG-SI 2027 (ficha, carta e checklist)`
- Remoto: `https://github.com/renato0503/TeseDoutorado.git` (branch `main`)

Ficaram **fora** desses commits as mudanças antigas de `Artigos/`, `Base_de_Dados_e_APIs/`, `artigos_congressos/` e alguns scripts não relacionados à tese. Se quiser um repositório limpo, é preciso decidir o que fazer com elas (commitar em outro commit ou descartar).

---

## 7. Pendências para retomar

### Agenda futura (fora do fechamento da tese, decisão de 01/12/2026)
1. **CEP da Fucape**: submeter protocolo + TCLE quando o estudo com servidores for retomado.
2. **SESP/MT**: enviar o Protocolo de Avaliação (não foi no e-mail de 09/11/2026) e definir os 3–5 servidores.
3. **Delphi enxuto**: executar com 5–6 especialistas; calcular IVC e concordância.
4. **Validação NLP**: a pré-anotação assistida por IA dos 400 casos foi feita em 02/12/2026; falta a anotação humana independente (Precisão, Revocação, F1).

### Consistência e qualidade
5. Auditoria final de todas as referências do Artigo 2 e do Produto (as do Artigo 1 já foram revisadas).
6. Conferir se o `tese_draft.pdf` final será o PDF de depósito (hoje ele tem 129 páginas e sumário com páginas).
7. Atualizar `docs/context.md`/`docs/resumo_orientador.md` se houver novas mudanças.

### Produto e segurança
8. Rotacionar **NVIDIA API key** e **DeepSeek key**.
9. Trocar senhas dos usuários de teste e remover o acesso provisório por código.
10. Revisar `firestore.rules`, CSP e `noindex`.
11. Configurar domínio próprio (o `.web.app` apresenta reset em algumas redes).

### Depósito
12. Gerar o PDF definitivo e depositar para a qualificação/defesa.
13. Se a defesa ocorrer em 2026 e o CTDG for reconsiderado, o pacote já está pronto (ficha, carta e checklist).

---

## 8. Próximo passo recomendado

Pela decisão de 01/12/2026, a tese fecha com a evidência documental e retrospectiva. A frente ética (CEP, SESP/MT, Delphi) fica na agenda futura da seção 7.

1. Commitar as alterações de 02/12/2026 (pré-anotação, Figura 17, auditoria bibliográfica e revisão textual).
2. Conferir o HTML integrado e os três HTMLs avulsos (`python scripts/sincronizar_artigos_tese.py`).
3. Caminho crítico: **PDF final → revisão de paginação → depósito**.

**Revisão textual de 02/12/2026 (tarde):** retirada a linguagem causal da leitura do forest plot (Artigo 1); dois-pontos em pares substituídos por vírgulas ou parênteses em seis trechos (1.1, 2.2, Artigos 1 e 2, Produto); concordância “da lista de verificação” (4.4.1); “simulações simulação” corrigido; ressalva da pré-anotação assistida explicitada na seção 6.2; quadro do capítulo 6 renumerado para Quadro 2.
