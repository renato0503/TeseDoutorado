# Auditoria de paginação e espaços em branco — 01/12/2026

**Arquivo:** `Tese/tese_draft.pdf`
**Páginas:** 129 no total.
**Pré-textual:** 12 páginas (capa sem número + i a xi).
**Corpo:** 117 páginas (1 a 117).
**Numeração:** `scripts/numerar_pdf.py` (ReportLab + pypdf), aplicada após a geração do PDF pelo Chrome.

> Nota: a tabela de quebras da seção 3 foi levantada na versão de 127 páginas. Com a Figura 17 (capacidade de triagem) e o parágrafo de pré-anotação, o total passou a 129 páginas e o corpo a 117; a estrutura de quebras não mudou.

---

## 1. Esquema de numeração

- Capa: sem número.
- Pré-textual: romanos minúsculos **i–xi**.
- Corpo: arábicos **1–117**.
- O corpo começa na página 13 do PDF; a primeira página do corpo é a página 1.
- O sumário e as listas de figuras, tabelas e quadros receberam os números das páginas do corpo no HTML (`<span class="page-num">`), com alinhamento à direita.

## 2. Quebras de página previstas na formatação Fucape

| Elemento | Regra aplicada |
|---|---|
| Capa, folha de rosto, aprovação, dedicatória, epígrafe, resumo, abstract, listas e sumário | Cada seção pré-textual começa em página nova (`break-before: page`) |
| Capítulos 1, 2 e 6; artigos 1, 2 e 3 | Começam em página nova (`#introducao`, `#fundamentacao`, `#consideracoes` e `h1.paper-title`) |
| Referências de cada artigo | Começam em página nova (`.referencias-artigo`) |
| Referências gerais | Começam em página nova (`#referencias`) |
| Apêndices | Começam em página nova (`#apendices`) |
| Corpo dos capítulos | Fluxo contínuo; `.paper-page.flow` não força quebra |

## 3. Espaços em branco: o que é quebra real e o que é página curta

### Pré-textual

| Página PDF | Página | Conteúdo | Classificação |
|---|---|---|---|
| 4 | — | Dedicatória | Página curta obrigatória (Fucape) |
| 6 | — | Resumo | Página curta obrigatória (Fucape) |
| 7 | — | Abstract | Página curta obrigatória (Fucape) |
| 10 | — | Lista de Quadros | Lista curta em página própria (Fucape) |
| 11 | — | Lista de Abreviaturas | Página curta; conteúdo completo |
| 12 | — | Sumário | Sumário em uma página; números de página inseridos |

A continuação quase vazia da **Lista de Figuras** foi eliminada com espaçamento simples (`line-height: 1.0`) nas listas. A lista de figuras agora cabe em uma página.

### Corpo

As páginas abaixo têm mais de 120 pt de espaço livre no rodapé. Todas são **quebras reais**, não “páginas em branco”:

| Página PDF | Página do corpo | Início | Motivo |
|---|---|---|---|
| 15 | 3 | d) Disponibilizar o produto… | Fim do Capítulo 1 / início do Capítulo 2 |
| 35 | 23 | Nesse ponto, os 10 maiores fornecedores… | Figura/tabela com `page-break-inside: avoid` |
| 37 | 25 | ROC = 0,760… | Tabela 4/5 preservada na página seguinte |
| 38 | 26 | Tabela 5 – Resultados dos modelos… | Tabela grande; título/cabeçalho mantidos juntos |
| 42 | 30 | Figura 6 – Taxa de alterações… | Figura preservada (`no-break`) |
| 44 | 32 | poder de negociação… | Tabela/figura seguinte |
| 58 | 46 | administração delega… | Figura/tabela preservada |
| 61 | 49 | Fonte: … Comparação em dois painéis | Nota de figura; figura seguinte |
| 65 | 53 | Nota: Probabilidade calibrada… | Nota de figura |
| 70 | 58 | Fonte: … Nota: Ma… | Nota de figura |
| 83 | 71 | atende aos requisitos legais… | Figura/tabela seguinte |
| 86 | 74 | Mazzucato, M. (2013)… | Fim das referências do Artigo 1 / início do Artigo 2 |
| 90 | 78 | segundo; as Functions… | Figura/tabela seguinte |
| 95 | 83 | conformidade como um círculo… | Figura preservada |
| 98 | 86 | contemplando instrumentos… | Tabela/figura seguinte |
| 100 | 88 | As métricas foram calculadas… | Figura 4 seguinte |
| 101 | 89 | Figura 4 – Curvas ROC… | Figura preservada |
| 102 | 90 | Figura 5 – Matriz de confusão… | Figura preservada |
| 103 | 91 | Figura 6 – SHAP summary… | Figura preservada |
| 112 | 100 | O Quadro 1 mapeia… | Tabela/quadro seguinte |
| 114 | 102 | 8.1 Matriz de Limitações | Tabela 12 preservada |
| 116 | 104 | viabilidade técnica… | Fim do Produto / início da conclusão |
| 118 | 106 | Lundberg, S. M., & Lee… | Fim das referências do Artigo 3 / referências gerais |
| 121 | 109 | 6.3 Pesquisas Futuras | Fim da conclusão / início das referências gerais |
| 126 | 114 | Spagnolo, G. (2012)… | Fim das referências / início dos apêndices |
| 129 | 117 | APÊNDICES | Última página do documento |

## 4. O que foi ajustado

- Removido o `min-height: 297mm` e o `padding` das seções no modo impressão; o texto passou a fluir no corpo, mantendo quebras apenas nos pontos exigidos pela Fucape.
- Inseridas quebras explícitas em pré-textuais, capítulos, artigos, referências e apêndices.
- Sumário e listas com espaçamento simples e números de página à direita.
- Lista de figuras condensada em uma página; eliminada a continuação quase vazia.
- Numeração romana/arábica carimbada por `scripts/numerar_pdf.py`.

## 5. O que permanece

- **Não há páginas completamente em branco.** As páginas com espaço livre são páginas curtas obrigatórias (pré-textual) ou páginas que preservam figuras/tabelas/referências inteiras.
- Se o orientador preferir reduzir os vazios do corpo, é possível permitir a divisão de tabelas grandes (com repetição de cabeçalho) ou reduzir a escala de figuras; isso altera a legibilidade e deve ser decidido editorialmente.
- Falta apenas a conferência visual final do PDF (pré-textual, sumário, figuras e tabelas) antes do depósito.
