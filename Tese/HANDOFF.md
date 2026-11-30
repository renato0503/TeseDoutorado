# HANDOFF — Tese e PubliCopilot

**Última atualização:** 30/11/2026
**Objetivo deste arquivo:** registrar o que foi feito, as decisões, os números canônicos e o que falta, para retomada futura sem depender da memória da sessão.

---

## 1. Estado em uma frase

A tese foi **integrada com os três artigos completos**, todos os entregáveis passaram a usar a **base única de 614.281 contratos** e o modelo **v3.4**, o PDF final tem **112 páginas / 91 referências**, e o trabalho foi commitado e enviado ao GitHub. A submissão ao **CTDG-SI 2027 foi abandonada** por decisão do autor em 30/11/2026 (o pacote fica como rascunho).

---

## 2. Decisões tomadas nesta rodada

| Decisão | Escolha |
|---|---|
| Estrutura da tese | Integrar os **3 artigos completos** como capítulos (3, 4 e 5) |
| Base do Artigo 1 | **Migrar para 614.281** contratos (2021-2025) e reexecutar a análise |
| Validação do artefato | **Delphi enxuto**, 5 a 6 especialistas (previsto; ainda não executado) |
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
| Amostra inferencial (vigência ≥ 30) | 73.354 (1.187 complexas; 2.052 eventos) |

### Artigo 1 — resultados principais

| Métrica | Valor |
|---|---|
| Taxa de eventos — complexas | 7,077% |
| Taxa de eventos — normais | 2,727% |
| OR bruto | 2,716 (z = 9,014) |
| OR de `is_complexa` (Modelo 1) | **1,5093** [1,1914; 1,9119] |
| OR de `vigencia_log` | 1,4678 [1,3879; 1,5523] |
| OR de `valor_log` | 1,3089 [1,2880; 1,3301] |
| Pseudo R² / AUC (Modelo 1) | 0,0905 / 0,7476 |
| OR de `is_complexa` (Modelo 2, + esfera) | 1,3815 [1,0881; 1,7540] |
| OR de `is_complexa` (Modelo 3) | 1,5572 [1,2127; 1,9995] |
| Interação `is_complexa × alto_orcamento` | **0,5378** [0,3274; 0,8835] (p = 0,0143) |
| Pseudo R² / AUC (Modelo 3) | 0,1016 / 0,7574 |
| IPTW ATT | **+1,668 pp** [0,342; 3,100] |
| Erros-padrão clusterizados por órgão | OR 1,5093 [1,1591; 1,9653] |

**Definições:**
- Compra complexa: classificação NLP por dicionário semântico de 16 termos (inovação/tecnologia/sustentabilidade).
- Alvo estrito: aditivo de valor com `valorGlobal > 0` **ou** múltiplas retificações.
- Filtro inferencial: vigência ≥ 30 dias.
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
- Números do Artigo 1 atualizados (OR 1,51; Gini 0,982; vigência 1,468; interação 0,538).
- Referência de Pärn/Crespin corrigida.

### Produto
`Tese/artigos_tese/03-Produto-Copiloto/produto_tecnologico.html`
- Atualizado para v3.4 (32 features, AUC 95,59%, F1 48,59%, Brier 0,0148, limiar 19,5%).
- Figuras reais no lugar dos SVGs desenhados à mão; figuras renumeradas (1 a 12).
- `README.md`, `docs/arquitetura.md`, `docs/guia_banca.md`, `docs/screencast_roteiro.md` e `docs/slides_outline.md` atualizados; seção “Freemium” removida.

### Tese integradora
`Tese/tese_draft.html` e `Tese/tese_draft.pdf`
- 3 artigos completos nos capítulos 3, 4 e 5.
- 38 seções; 91 referências consolidadas; listas de figuras/tabelas; sumário com páginas.
- PDF com 112 páginas, numeração romana (i–xv) na pré-textual e arábica (1–97) no corpo.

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

### Bloqueadores de defesa
1. **CEP da Fucape**: submeter protocolo + TCLE.
2. **SESP/MT**: enviar o Protocolo de Avaliação (não foi no e-mail de 09/11/2026) e definir os 3–5 servidores.
3. **Delphi enxuto**: executar com 5–6 especialistas; calcular IVC e concordância; substituir o “resultado esperado” pelo resultado real.
4. **Validação NLP**: anotação manual de 400 contratos (Precisão, Revocação, F1).

### Consistência e qualidade
5. Auditoria final de todas as referências do Artigo 2 e do Produto (as do Artigo 1 já foram revisadas).
6. Conferir se o `tese_draft.pdf` final será o PDF de depósito (hoje ele tem 112 páginas e sumário com páginas).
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

Antes de qualquer nova submissão ou depósito, fechar a frente ética:

1. Submeter o protocolo ao CEP da Fucape.
2. Enviar o Protocolo de Avaliação à SESP/MT.
3. Agendar e executar o Delphi enxuto (5–6 especialistas).
4. Atualizar o Apêndice A e o resumo/abstract com os resultados reais da avaliação.

Depois disso, o caminho crítico é: **PDF final → revisão de paginação → depósito**.
