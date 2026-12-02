# Auditoria de paginação e espaços em branco — atualizada em 02/12/2026

**Arquivo:** `Tese/tese_draft.pdf`
**Páginas:** 129 no total.
**Pré-textual:** 12 páginas (capa sem número + i a xi).
**Corpo:** 117 páginas (1 a 117).
**Numeração:** `scripts/numerar_pdf.py` (ReportLab + pypdf), aplicada após a geração do PDF pelo Chrome.
**Referências do corpo:** páginas 34, 74, 107 e 112.

> Atualização de 02/12/2026: após a revisão de acabamento e a resolução dos pendentes (`REGISTRO_REVISAO_FORMATACAO_2026-12-02.md`), o PDF ficou com 129 páginas e o corpo com 117. As figuras e tabelas citadas foram reposicionadas para depois da chamada no texto, o que reorganizou os vazios; a tabela da seção 3 foi re-medida nesta versão.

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

## 3. Espaços em branco re-medidos em 02/12/2026

Medição no PDF final: espaço livre no rodapé até o limite de 2 cm. Todas as páginas abaixo têm mais de 120 pt livres; nenhuma é página em branco.

| Página PDF | Página do corpo | Livre (pt) | Início | Classificação |
|---|---|---|---|---|
| 15 | 3 | 358 | d) Disponibilizar o produto… | Fim do Cap. 1 / início do Cap. 2 |
| 32 | 20 | 172 | uniforme de acompanhamento… | Preservação da Tabela 2 seguinte |
| 33 | 21 | 350 | Tabela 2 – Distribuição… | Tabela grande preservada |
| 34 | 22 | 133 | Figura 2 – Distribuição… | Figura preservada |
| 38 | 26 | 166 | temática é atenuado… | Preservação da Tabela 5 seguinte |
| 42 | 30 | 210 | se reduz e se inverte… | Figura 6 preservada |
| 44 | 32 | 226 | poder de negociação… | Figura/tabela seguinte |
| 58 | 46 | 454 | administração delega… | Elemento preservado (no-break) |
| 60 | 48 | 130 | Figura 2 – Acurácia… | Figura preservada |
| 61 | 49 | 157 | Figura 3 – Comparação… | Figura preservada |
| 64 | 52 | 214 | que direciona a atenção… | Figura/tabela seguinte |
| 67 | 55 | 210 | menor do que na versão anterior… | Figura 6 seguinte |
| 68 | 56 | 234 | Tabela 4 – Stack… | Tabela preservada |
| 69 | 57 | 205 | Tabela 5 – Comparativo… | Tabela preservada |
| 71 | 59 | 170 | Figura 8 – Matriz… | Figura preservada |
| 77 | 65 | 316 | PNCP, os registros usados… | Tabela 6 preservada na página seguinte |
| 80 | 68 | 233 | Figura 16 – Escore de Brier… | Figura preservada |
| 88 | 76 | 340 | Miller (2019)… | Fim das referências do Artigo 2 |
| 91 | 79 | 232 | 2 ARQUITETURA TÉCNICA DETALHADA | Figura 1 preservada na página seguinte |
| 97 | 85 | 274 | 3–5, devolvendo novo escore… | Figura/tabela seguinte |
| 100 | 88 | 202 | contemplando instrumentos… | Tabela seguinte |
| 102 | 90 | 196 | As métricas foram calculadas… | Figuras 4–7 seguintes |
| 103 | 91 | 282 | Figura 4 – Curvas ROC… | Figura preservada |
| 104 | 92 | 220 | Figura 5 – Matriz… | Figura preservada |
| 105 | 93 | 344 | Figura 6 – SHAP summary… | Figura preservada |
| 107 | 95 | 298 | generoso para estágio… | Figura/tabela seguinte |
| 110 | 98 | 226 | transferência de custos fixos… | Tabela seguinte |
| 113 | 101 | 178 | terceiros e gerenciar claims… | Figura/tabela seguinte |
| 118 | 106 | 430 | CONCLUSÃO | Fim do Artigo 3 (conclusão curta) |
| 120 | 108 | 634 | Management Information Systems… | Fim das referências do Artigo 3 |
| 123 | 111 | 352 | e a modalidade de licitação… | Fim da conclusão geral / início das referências |
| 128 | 116 | 250 | https://doi.org/… | Fim das referências / início dos apêndices |
| 129 | 117 | 166 | APÊNDICES | Última página |

### Pré-textual

| Página PDF | Página | Conteúdo | Classificação |
|---|---|---|---|
| 4 | — | Dedicatória | Página curta obrigatória (Fucape) |
| 6 | — | Resumo | Página curta obrigatória (Fucape) |
| 7 | — | Abstract | Página curta obrigatória (Fucape) |
| 10 | — | Lista de Quadros | Lista curta em página própria (Fucape) |
| 11 | — | Lista de Abreviaturas | Página curta; conteúdo completo |
| 12 | — | Sumário | Sumário em uma página; números de página inseridos |

## 4. O que foi ajustado em 02/12/2026

- Revisão de concordância, anglicismos residuais, pontuação e conectivos (detalhes no registro próprio).
- Padronização dos títulos secundários em caixa de frase e atualização do sumário (inclusive das linhas condensadas dos artigos).
- Legendas e fontes conferidas; `alt` acrescentado às 11 imagens que não tinham.
- Figuras e tabelas que eram citadas depois de aparecer foram movidas para depois da chamada no texto; Figuras 4–7 do Artigo 3 e Tabela 6 do Artigo 2 receberam chamada própria.
- Referências sem citação no corpo foram citadas (métodos e DSR) ou removidas da lista do artigo; duplicatas entre listas foram harmonizadas.
- Itálico do volume e DOIs no padrão APA nas referências; lista geral com 79 entradas.
- PDF regenerado e numerado; sumário e listas recalculados até estabilizar.

## 5. O que permanece

- **Não há páginas completamente em branco.** As páginas com espaço livre são páginas curtas obrigatórias (pré-textual) ou páginas que preservam figuras, tabelas, quadros ou referências inteiras.
- A conferência visual final de pré-textual, sumário, figuras e tabelas foi feita por renderização nesta rodada (capa, folha de rosto, sumário, início do corpo, Figura 6, Figura 17, arquitetura do produto, referências e apêndices).
- Permanece apenas a conferência final do autor antes do depósito.
