# Registro da sessão — 02/12/2026

**Objetivo da sessão:** concluir três entregas pendentes da tese: (1) pré-anotação/validação dos 400 casos da ficha cega, (2) curva de capacidade de triagem do Artigo 2 e (3) auditoria bibliográfica final com Playwright. A conferência visual final do PDF e o alinhamento amplo dos documentos de apoio ficaram para depois da qualificação.

**Estado final:** PDF com **129 páginas** (corpo 117), Figura 17 integrada, pré-anotação assistida registrada e auditoria bibliográfica concluída. As alterações **não foram commitadas**; o working tree contém muitas modificações alheias a esta sessão.

---

## 1. Pré-anotação dos 400 casos

### O que foi feito

- Reconstrução da amostra estratificada da ficha cega: **400 objetos**, sendo **200 marcados** e **200 não marcados** pelo dicionário, com sementes 42 (amostra) e 43 (embaralhamento).
- Aplicação de rubrica temática e de complexidade sobre o campo `objeto`.
- Geração da ficha pré-anotada e do relatório de métricas.
- Integração de um parágrafo na **Seção 3.2** do Artigo 1 (Filtragem NLP e Protocolo de Validação).
- Atualização da limitação na **Seção 6.2** da tese.

### Arquivos

- `scripts/validar_classificacao_tematica.py`
- `Tese/ficha_anotacao_cega.csv` (entrada, 400 casos, ignorada pelo `.gitignore`)
- `Tese/ficha_anotacao_pre_ia.csv` (saída, ignorada pelo `.gitignore`)
- `Tese/validacao_classificacao_pre_ia.md` (relatório)
- `Tese/tese_draft.html` (parágrafo na Seção 3.2 e limitação na Seção 6.2)
- `Tese/artigos_tese/01-Artigo-Cientifico-Diagnostico/artigo_01_diagnostico.html` (sincronizado)

### Comando

```powershell
python scripts\validar_classificacao_tematica.py `
  --dados "D:\Dev\PNCP\data\derivados\doutorado" `
  --ficha "Tese\ficha_anotacao_cega.csv" `
  --saida "Tese\ficha_anotacao_pre_ia.csv" `
  --relatorio "Tese\validacao_classificacao_pre_ia.md"
```

### Métricas — tema

O dicionário é o teste; a pré-anotação é a referência. A ponderação reconstrói a população de 2021–2025 (7.359 marcados e 573.859 não marcados).

- Contagens amostrais: TP=148, FP=52, FN=12, TN=188.
- Matriz ponderada: TP=5.445,66; FP=1.913,34; FN=34.431,54; TN=539.427,46.
- **Precisão: 74,00%; revocação: 13,66%; F1: 23,06%; acurácia: 93,75%.**
- Casos usados: 400; indeterminados: 0.

### Métricas — complexidade

- Contagens amostrais: TP=124, FP=76, FN=10, TN=190.
- Matriz ponderada: TP=4.562,58; FP=2.796,42; FN=28.692,95; TN=545.166,05.
- **Precisão: 62,00%; revocação: 13,72%; F1: 22,47%; acurácia: 94,58%.**

### Ressalva metodológica (importante)

A anotação é uma **pré-anotação assistida por IA**, não anotação humana independente. Ela usa a mesma família de termos que orienta o dicionário e, por isso, tende a favorecer a concordância. Os casos discordantes são poucos (52 marcados sem tema e 12 não marcados com tema), mas a extrapolação para a população é sensível a esses casos. Os números servem para triagem e revisão, não como validação humana definitiva. A ficha cega original permanece disponível para anotação independente. O texto da tese foi redigido com essa ressalva explícita.

---

## 2. Curva de capacidade de triagem (Artigo 2)

### O que foi feito

- Cálculo dos eventos identificados por mil registros em cinco capacidades de revisão (10, 25, 50, 100 e 200 alertas por mil), no teste temporal de 37.313 registros e 1.112 positivos (prevalência de 29,8 por mil).
- Comparação entre Random Forest sem histórico do órgão, regressão textual e dicionário.
- Geração da Figura 17 e integração de figura, legenda, nota e parágrafo no Artigo 2.
- Inclusão da Figura 17 na lista de figuras.

### Arquivos

- `scripts/curva_capacidade_triagem.py`
- `Tese/auditoria_capacidade.json`
- `Tese/artigos_tese/02-Artigo-Tecnologico-Copiloto/figuras/fig17_capacidade_triagem.png`
- `Tese/tese_draft.html` (figura, legenda, nota, parágrafo e lista)
- `Tese/artigos_tese/02-Artigo-Tecnologico-Copiloto/artigo_02_tecnologico.html` (sincronizado)

### Resultados

| Capacidade (por mil) | RF (eventos/mil) | RF recall | RF precisão | Dicionário | Logística |
|---:|---:|---:|---:|---:|---:|
| 10 | 2,7 | 8,9% | 26,5% | 0,8 | 2,3 |
| 25 | 6,0 | 20,2% | 24,1% | 1,6 | 4,2 |
| 50 | 9,1 | 30,5% | 18,2% | 2,2 | 6,1 |
| 100 | 12,9 | 43,3% | 12,9% | 3,4 | 10,9 |
| 200 | 18,7 | 62,9% | 9,4% | 6,3 | 16,6 |

### Posição no PDF

- Figura 17 no corpo, página **68** (PDF página 80).
- Lista de figuras, página **8**.
- Parágrafo explicativo imediatamente após a figura.

---

## 3. Auditoria bibliográfica final

### O que foi feito

- Reescrita do script de auditoria para usar `page.request.get` do Playwright, com retentativas, consulta ao Crossref por DOI e por título e consulta à Open Library para livros.
- Verificação das **34 referências sem DOI** da lista consolidada.
- Correção de três referências com erro factual.
- Geração de relatório legível e JSON.

### Arquivos

- `scripts/auditar_bibliografia_playwright.py`
- `Tese/auditoria_bibliografica_final.json`
- `Tese/auditoria_bibliografica_final.md`

### Correções aplicadas

- **Bhatt et al. (2021):** o último autor não era Foerster; a referência passou a usar `Bhatt, U., Antorán, J., Zhang, Y., Liao, Q. V., Sattigeri, P., et al.` DOI confirmado: `10.1145/3461702.3462571`.
- **Bussmann et al. (2020):** título corrigido para `Explainable AI in Fintech Risk Management` (sem o subtítulo `A survey of applications`); o artigo é o nº 26 do volume 3, não a página 101. DOI: `10.3389/frai.2020.00026`.
- **Grimmelikhuijsen e Meijer (2022):** subtítulo corrigido para `Six threats and the need for a calibrated institutional response`. DOI: `10.1093/ppmgov/gvac008`.

### DOIs confirmados em referências sem DOI no texto

- Brammer e Walker (2011): `10.1108/01443571111119551` (o candidato anterior, `...542`, estava errado).
- Mittelstadt, Russell e Wachter (2019): `10.1145/3287560.3287574` (o candidato anterior, `...564`, estava errado).
- Wachter, Mittelstadt e Russell (2018): `10.2139/ssrn.3063289` é o DOI do preprint SSRN; o artigo da Harvard JOLT não possui DOI e está com URL.
- Lundberg e Lee (2017): anais do NeurIPS, sem DOI; URL já presente.
- Doshi-Velez e Kim (2017): arXiv, sem DOI.
- Livros clássicos (Bain, Carlton e Perloff, Mazzucato 2013/2014, Simon, Williamson 1985): verificados por editora/Open Library, sem DOI. O relatório marca alguns como “livro provável” porque edições e anos variam; a conferência manual é recomendada.
- North (1990): DOI de livro `10.1017/CBO9780511808678`.
- Williamson (1996): confirmado na Open Library.

### Comando

```powershell
python scripts\auditar_bibliografia_playwright.py
```

---

## 4. PDF, paginação e sumário

- PDF regenerado a partir de `Tese/tese_draft.html` com Chrome headless.
- Numeração carimbada por `scripts/numerar_pdf.py`.
- **129 páginas** no total; pré-textual **i–xi** (12 páginas com a capa sem número); corpo **1–117**.
- O corpo começa na página **13** do PDF.
- Referências do corpo nas páginas **34, 74, 107 e 112**.
- Sumário e listas de figuras/tabelas/quadros recalculados após a inserção da Figura 17 e do parágrafo de pré-anotação.
- A tabela detalhada de `Tese/AUDITORIA_PAGINACAO.md` foi levantada na versão de 127 páginas; o arquivo recebeu nota explicando que o total passou a 129/117 e que a estrutura de quebras não mudou.

### Comandos

```powershell
& "C:\Program Files\Google\Chrome\Application\chrome.exe" `
  --headless=new --disable-gpu --no-sandbox --no-pdf-header-footer `
  --print-to-pdf="D:\Dev\Doutorado\Tese\tese_draft.pdf" `
  "file:///D:/Dev/Doutorado/Tese/tese_draft.html"

python scripts\numerar_pdf.py

python "C:\Users\Renato\AppData\Local\Temp\opencode\recalcular_paginas_sumario.py"
```

O script `recalcular_paginas_sumario.py` está apenas na pasta temporária. Para reprodutibilidade, copiá-lo para `scripts/` em uma próxima sessão.

---

## 5. Documentos atualizados

- `Tese/HANDOFF.md` — parágrafo de 02/12/2026, PDF 129/117 e ponteiro para este registro.
- `Tese/PENDENCIAS_TESE.md` — checkboxes da curva, pré-anotação e auditoria; pendência de anotação humana.
- `Tese/REGISTRO_SESSAO_2026-12-01.md` — seção 9 com a atualização de 02/12.
- `Tese/PLANO_HIPOTESES_RESULTADOS.md` — PDF 129/117.
- `Tese/AUDITORIA_PAGINACAO.md` — 129/117 e nota sobre a Figura 17.
- `docs/context.md` — PDF 129 e paginação i–xi / 1–117.
- `docs/resumo_orientador.md` — PDF 129/117.
- `CHANGELOG.md` — entrada de 02/12/2026.
- `Tese/validacao_classificacao_pre_ia.md` — relatório da pré-anotação.
- `Tese/auditoria_bibliografica_final.md` — relatório da auditoria.

---

## 6. Git — estado no fim da sessão

**Nenhum commit foi feito nesta sessão.** O working tree tem muitas alterações alheias à tese. Os arquivos desta sessão incluem:

- `Tese/tese_draft.html`, `Tese/tese_draft.pdf`
- `Tese/formatacao_fucape.css`
- `Tese/artigos_tese/01-Artigo-Cientifico-Diagnostico/artigo_01_diagnostico.html`
- `Tese/artigos_tese/02-Artigo-Tecnologico-Copiloto/artigo_02_tecnologico.html`
- `Tese/artigos_tese/02-Artigo-Tecnologico-Copiloto/figuras/fig17_capacidade_triagem.png`
- `Tese/auditoria_capacidade.json`
- `Tese/auditoria_bibliografica_final.json` e `.md`
- `Tese/validacao_classificacao_pre_ia.md`
- `Tese/REGISTRO_SESSAO_2026-12-02.md` (este arquivo)
- `scripts/curva_capacidade_triagem.py`
- `scripts/validar_classificacao_tematica.py`
- `scripts/auditar_bibliografia_playwright.py`
- `Tese/HANDOFF.md`, `Tese/PENDENCIAS_TESE.md`, `Tese/REGISTRO_SESSAO_2026-12-01.md`, `Tese/PLANO_HIPOTESES_RESULTADOS.md`, `Tese/AUDITORIA_PAGINACAO.md`, `docs/context.md`, `docs/resumo_orientador.md`, `CHANGELOG.md`

As fichas `Tese/ficha_anotacao_cega.csv` e `Tese/ficha_anotacao_pre_ia.csv` são ignoradas pelo `.gitignore` (`*.csv`); para versioná-las, usar `git add -f`.

---

## 7. Pendências para a próxima sessão

1. **Anotação humana independente** dos 400 casos (substituir ou complementar a pré-anotação assistida). O texto atual é transparente sobre a limitação; se a banca exigir validação humana, usar a ficha cega.
2. **Conferência visual final do PDF** (pré-textual, sumário, figuras, tabelas e quebras) antes do depósito.
3. **Alinhamento amplo dos documentos de apoio** (HANDOFF, PENDENCIAS, context, resumo) e eventual atualização da tabela detalhada de `AUDITORIA_PAGINACAO.md`.
4. **Copiar** `recalcular_paginas_sumario.py` da pasta temporária para `scripts/`.
5. **Commit e push** apenas dos arquivos da tese; o working tree tem muitas alterações alheias.
6. Decidir se os DOIs confirmados para Bhatt, Brammer, Bussmann, Mittelstadt e Grimmelikhuijsen serão inseridos no texto (a auditoria já os registra no relatório).

---

## 8. Como reproduzir o estado atual

```powershell
python scripts\validar_classificacao_tematica.py `
  --dados "D:\Dev\PNCP\data\derivados\doutorado" `
  --ficha "Tese\ficha_anotacao_cega.csv" `
  --saida "Tese\ficha_anotacao_pre_ia.csv" `
  --relatorio "Tese\validacao_classificacao_pre_ia.md"

python scripts\curva_capacidade_triagem.py --dados "D:\Dev\PNCP\data\derivados\doutorado"
python scripts\auditar_bibliografia_playwright.py
python scripts\sincronizar_artigos_tese.py

& "C:\Program Files\Google\Chrome\Application\chrome.exe" `
  --headless=new --disable-gpu --no-sandbox --no-pdf-header-footer `
  --print-to-pdf="D:\Dev\Doutorado\Tese\tese_draft.pdf" `
  "file:///D:/Dev/Doutorado/Tese/tese_draft.html"

python scripts\numerar_pdf.py
```

---

*Registro gerado em 02/12/2026.*
