# Resumo Executivo para o Orientador

**Renato de Oliveira Rosa | Fucape Business School | 30 de Novembro de 2026**

---

## Tema

**Copiloto Algorítmico para Compras Públicas Complexas:** um artefato de apoio à decisão para redução de assimetrias na contratação de inovação e sustentabilidade.

**Metodologia:** Design Science Research (DSR).

---

## Problema de Pesquisa

Como desenvolver e avaliar um copiloto algorítmico que apoie gestores na avaliação de riscos e na elaboração de editais de compras públicas complexas, reduzindo assimetrias informacionais e preservando transparência e accountability?

---

## Base de Dados (v3.4)

| Métrica | Valor |
|---|---|
| Contratos PNCP | **614.281** (2021-2025) |
| Compras complexas (NLP) | **8.059** (1,31%) |
| Fornecedores / órgãos complexos | 4.354 / 2.968 |
| Amostra | 100.000 |
| Amostra inferencial (vigência ≥ 30) | 73.354 (1.187 complexas) |

---

## Principais Resultados

### Artigo 1 — Diagnóstico empírico

| Achado | Métrica |
|---|---|
| Efeito da compra complexa | **OR = 1,509** [1,191; 1,912] |
| Vigência (exposição cumulativa) | OR = 1,468 [1,388; 1,552] |
| Valor | OR = 1,309 [1,288; 1,330] |
| Interação com orçamento do órgão | **OR = 0,538** (p = 0,014) |
| Efeito médio nos tratados (IPTW) | **+1,67 pp** [0,34; 3,10] |
| Concentração de fornecedores | **Gini = 0,982** (top 10 = 65,5%) |
| Taxa de eventos adversos | 7,08% (complexas) vs. 2,73% (normais) |

**Interpretação:** o fracasso em compras complexas decorre de fatores estruturais — assimetria informacional, concentração de mercado, racionalidade limitada e weak buyer problem —, e não apenas de omissão comportamental do gestor. O efeito é atenuado em órgãos de maior capacidade orçamentária.

### Artigo 2 — Artigo tecnológico (v3.4)

| Métrica | Valor |
|---|---|
| Features | 32 |
| AUC-ROC | **95,59%** |
| PR-AUC | 46,25% |
| F1 / precisão / recall | **48,59% / 47,15% / 50,12%** |
| Brier calibrado | 0,0148 |
| Limiar operacional | 19,5% |
| Validação temporal | AUC 87,12%; F1 22,04% |

**Contribuição:** cinco princípios de design para XAI no setor público (ancoragem normativa, acoplamento IF-RF, explicabilidade em camadas, contrafactuais jurídicos e auditoria preservando propriedade intelectual).

### Produto — PubliCopilot v3.4

Aplicação web em produção (Firebase Hosting + Cloud Functions + Firestore + Auth), com avaliação de minutas (16 regex + ML + SHAP), geração de editais (DeepSeek/NVIDIA/templates) e dashboard administrativo.

---

## Tese Integrada

- `Tese/tese_draft.html` e `Tese/tese_draft.pdf` (112 páginas).
- Os três artigos completos como capítulos (3, 4 e 5).
- 91 referências consolidadas, com DOI.
- Listas de figuras e tabelas e sumário com paginação.

---

## Contribuições

- **Teóricas:** evidência empírica de fatores estruturais; efeito moderador da capacidade institucional; princípios de design para XAI pública.
- **Metodológicas:** ciclo DSR completo; modelo logístico sequencial com erros-padrão clusterizados e IPTW; protocolo de avaliação com especialistas.
- **Práticas:** PubliCopilot em produção; código aberto; documentação técnica.

---

## Pendências

1. Aprovação no CEP da Fucape e execução do Delphi enxuto (5-6 especialistas) com a SESP/MT.
2. Validação NLP (anotação manual de 400 contratos).
3. Rotação de chaves e senhas de teste.
4. Submissão ao CTDG-SI 2027 (ficha de submissão, carta do orientador e comprovante de defesa).

---

## CTDG-SI 2027

- **Evento:** IX Concurso de Teses, Dissertações e Trabalhos de Graduação em SI (SBSI 2027).
- **Categoria:** Tese de Doutorado.
- **Submissão:** 29/01/2027, via JEMS3.
- **Documentos:** texto completo da tese, comprovante de defesa, ficha de submissão (até 3 páginas) e carta do orientador com assinatura digital.

---

**Contato:** gestor.renatorosa@gmail.com
**Repositório:** github.com/renato0503/TeseDoutorado
