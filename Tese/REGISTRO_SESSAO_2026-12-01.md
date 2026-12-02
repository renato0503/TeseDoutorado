# Registro da sessão — 01/12/2026

**Escopo:** atualização do referencial 2024–2026, revisão das hipóteses e da interpretação dos resultados, correção da consistência numérica do Artigo 1, correção de pendências e regeneração do PDF.

**Arquivo principal:** `Tese/tese_draft.html`
**Plano e execução:** `Tese/PLANO_HIPOTESES_RESULTADOS.md`

---

## 1. Referencial 2024–2026

- **25 referências únicas** de 2024–2026 incorporadas ao texto e às listas.
- Distribuição: **12 no Artigo 1**, **12 no Artigo 2**, **6 no Produto** (com sobreposições entre listas) e **25 únicas na lista consolidada**.
- Contagens finais: Artigo 1 com **39 refs**, Artigo 2 com **41**, Produto com **22** e lista consolidada com **80**.
- **4 quase-duplicatas** antigas removidas da lista consolidada: Coase (1937), Doshi-Velez (2017), Gregor e Hevner (2013) e Hevner et al. (2004), mantendo a versão com DOI.
- **Auditoria Crossref:** 50 DOIs, **0 sem resultado**, **0 divergências** de título, primeiro autor ou ano (`Tese/auditoria_dois.json`).
- As referências foram integradas ao corpo (não apenas anexadas), em parágrafos novos ou frases de extensão/qualificação.

### Principais entradas por artigo

**Artigo 1**
- Compras complexas e capacidades: Forster et al. (2024), Tammi et al. (2024), Hawkins et al. (2025), Hallberg (2025), Kodym (2024).
- Capacidade e favoritismo: Romero (2024), Baránek e Titl (2024).
- Sustentabilidade: Chiappinelli e Seres (2024), Nicolas et al. (2025).
- Accountability: Natan-Krup e Mizrahi (2024).
- Governança algorítmica: Hillo et al. (2025), Wang et al. (2026).

**Artigo 2**
- IA em compras: Andersson et al. (2025), Balkan e Akyuz (2025), Salazar et al. (2024), Hanninen et al. (2026).
- Contratação de IA e accountability: Aboelazm (2025), Abdulbari (2026).
- Legitimidade, valores públicos e discricionariedade: Hillo et al. (2025), Cordella e Gualdi (2026), Anastasopoulos (2026).
- LLM e adoção: Nzobonimpa et al. (2026), Longo (2024), Giraldi et al. (2024).

**Produto e conclusão geral**
- Produto: Andersson et al. (2025), Hanninen et al. (2026), Hillo et al. (2025), Cordella e Gualdi (2026), Aboelazm (2025), Abdulbari (2026).
- Conclusão geral: Wang et al. (2026), Cho et al. (2026), Hofisi e Lamidi (2026).

---

## 2. Hipóteses, interpretação e consistência numérica

### Script canônico
- Criado `scripts/reanalise_artigo01_v35.py` a partir do v3.4, com:
  - filtro `ano` entre 2021 e 2025;
  - dummies de ano nos Modelos 1, 2 e 3;
  - erros-padrão agrupados por órgão;
  - IPTW e comparativo reestimados em 69.404.
- `Tese/dados_canonicos.json`, `Tese/artigos_tese/01-Artigo-Cientifico-Diagnostico/dados/resultados_reais.json` e `stats_compras_complexas.json` regenerados.

### Amostra principal
- **69.404** registros (2021–2025; vigência ≥ 30 dias).
- **1.071** registros com marcação temática (1,54%).
- **1.957** eventos (2,82%).
- **73.354** (sem filtro de ano) passou a ser sensibilidade explicitamente rotulada.

### Resultados principais
| Especificação | Resultado |
|---|---|
| Modelo 1 — OR de `is_complexa` | **1,4969** [1,1272; 1,9880], p = 0,005 |
| Modelo 1 — vigência | 1,4521 [1,1672; 1,8065] |
| Modelo 1 — valor | 1,3196 [1,2611; 1,3807] |
| Modelo 1 — Pseudo R² / AUC | 0,1094 / 0,7602 |
| Modelo 2 — OR de `is_complexa` | 1,3611 [1,0268; 1,8042] |
| Modelo 3 — OR de `is_complexa` | 1,5686 [1,1772; 2,0903] |
| Modelo 3 — interação | **0,5185** [0,2924; 0,9196], p = 0,0247 |
| Modelo 3 — Pseudo R² / AUC | 0,1257 / 0,7784 |
| Interação contínua (proxy contemporâneo) | 0,9108 [0,8322; 0,9968], p = 0,0424 |
| IPTW ATT | **+1,503 pp** [0,142; 3,083] |
| Comparativo | 7,376% vs. 2,748%; OR bruto 2,818; z = 9,079 |

### Mudanças de texto
- **H1–H4 reescritas** com “marcação temática” e “alterações contratuais registradas”; H4 passou a usar o volume contratado anterior como teste principal e a reportar a inversão nas unidades de maior volume.
- **Quadro 1** atualizado com a mesma linguagem e a literatura nova.
- **Tabelas 1, 4, 5, 6 e 7** reestimadas em 69.404; **Tabela 8** mantida como sensibilidade.
- **H1–H4 interpretadas** com os novos coeficientes; H4 relata 0,43 e 0,73 no volume prévio, probabilidades 3,45% → 6,40% (abaixo/na mediana) e 4,22% → 3,71% (acima), explicitando a inversão.
- **Introdução do Artigo 2** atualizada para 1,50 [1,13; 1,99], 1,452 e 0,519.
- **Figuras 5–7** regeneradas com `scripts/gerar_figuras_artigo1_v35.py`; legendas e textos atualizados. As figuras 1–4 também foram regeradas pelo mesmo script.
- Os três HTMLs avulsos foram resincronizados com `scripts/sincronizar_artigos_tese.py`.

---

## 3. Pendências corrigidas

1. **Produto — Seção 3.2:** a alegação de que os pesos de regex foram “calibrados” pelo Artigo 1 foi substituída por uma descrição honesta: os pesos são escolhas heurísticas de design, o Artigo 1 não analisou omissões em editais e a calibração empírica permanece como agenda futura.
2. **Heterogeneidade por ano:** documentada na Seção 3.6 e na Tabela A1, com eventos e taxas por ano: 0,63% (2021), 1,90% (2022), 2,29% (2023), 3,13% (2024) e 19,22% (2025); a nota explica janelas desiguais e coortes pequenas em 2021/2025.
3. **PDF:** regenerado a partir do HTML atual com Chrome headless: `Tese/tese_draft.pdf`, **127 páginas** (antes 112). Backup do anterior em `_backups/tese_draft_2026-11-30.pdf`.

---

## 4. Arquivos alterados

| Arquivo | Mudança |
|---|---|
| `Tese/tese_draft.html` | Referências 2024–2026; H1–H4; Quadro 1; Tabelas 1/4/5/6/7; interpretação; Tabela A1; Seção 3.6; Produto 3.2; Artigo 2; figuras 5–7 |
| `Tese/artigos_tese/01-Artigo-Cientifico-Diagnostico/artigo_01_diagnostico.html` | Sincronizado a partir do HTML integrado |
| `Tese/artigos_tese/02-Artigo-Tecnologico-Copiloto/artigo_02_tecnologico.html` | Sincronizado a partir do HTML integrado |
| `Tese/artigos_tese/03-Produto-Copiloto/produto_tecnologico.html` | Sincronizado a partir do HTML integrado |
| `Tese/dados_canonicos.json` | Regerado pelo v3.5 |
| `Tese/artigos_tese/01-.../dados/resultados_reais.json` | Regerado pelo v3.5 |
| `Tese/artigos_tese/01-.../dados/stats_compras_complexas.json` | Regerado pelo v3.5 |
| `Tese/artigos_tese/01-.../dados/figuras/fig1–fig7.svg` | Regeradas pelo v3.5 |
| `Tese/tese_draft.pdf` | Regenerado (127 páginas) |
| `Tese/auditoria_dois.json` | Auditoria Crossref (50 DOIs, 0 erros) |
| `scripts/reanalise_artigo01_v35.py` | Novo script canônico |
| `scripts/gerar_figuras_artigo1_v35.py` | Novo script de figuras |
| `Tese/PLANO_HIPOTESES_RESULTADOS.md` | Plano + execução + pendências corrigidas |
| `Tese/PENDENCIAS_TESE.md` | Status do ajuste e nota histórica |
| `Tese/HANDOFF.md` | Estado atual, números canônicos e páginas do PDF |
| `CHANGELOG.md` | Entradas de referencial e de hipóteses/números |
| `docs/context.md` (`CONTEXT.md`) | Números canônicos e caminhos dos scripts v3.5 |
| `docs/resumo_orientador.md` | Números e interpretação atualizados |

---

## 5. Backups

- `_backups/tese_draft_antes_refs_2026-12-01.html`
- `_backups/dados_canonicos.json.bak_2026-12-01`
- `_backups/resultados_reais.json.bak_2026-12-01`
- `_backups/stats_compras_complexas.json.bak_2026-12-01`
- `_backups/reanalise_artigo01_v34.py.bak_2026-12-01`
- `_backups/figuras_artigo1_2026-12-01/`
- `_backups/tese_draft_2026-11-30.pdf`

---

## 6. Verificação

- HTML integrado e três avulsos com tags `<p>` balanceadas.
- Números antigos (1,509; 1,468; 1,309; 0,538; 0,101; 7,08; 2,73; 1,51) ausentes do texto principal.
- `73.354` aparece apenas na nota de sensibilidade da Tabela 1, explicitamente rotulada.
- PDF com 127 páginas e numeração romana/arábica conferida; novos trechos confirmados por extração de texto (limitação por ano, Produto e H1–H4).
- Auditoria Crossref mantida em 50 DOIs, 0 erros.

---

## 7. Pendências executadas (01/12/2026)

1. **Dicionário temático — corrigido.** A Seção 3.2 agora descreve as **17 entradas** reais (9 de inovação e 8 de sustentabilidade), sem os termos que não estavam no código. A sensibilidade com plurais encontrou **8.442** registros (1,37%) contra **8.059** (1,31%), com **737** casos adicionais (0,12% da população; 9,1% do total original), concentrados em “softwares”.
2. **Coorte de 2025 — investigada.** Na população, 2025 tem **5.890** registros e taxa de **18,05%** (2024: 2,04% em 285.680). A mediana de valor é R$ 55.000 e a de vigência é 365 dias (2024: R$ 2.954 e 88 dias), e 18,0% dos registros têm múltiplas retificações. A taxa elevada reflete a composição do subconjunto de 2025 no extrato (contratos maiores, mais longos e com mais retificações, concentrados em poucas unidades), não uma taxa de risco comparável.
3. **Paginação do PDF — corrigida.** O PDF tem **127 páginas**, com numeração romana **i–xi** na pré-textual e arábica **1–115** no corpo. A numeração é carimbada por `numerar_pdf.py` (overlay com ReportLab + pypdf). O sumário e as listas receberam os números de página; a auditoria de quebras e espaços está em `Tese/AUDITORIA_PAGINACAO.md`.
4. **Versões `.md` legadas — resolvidas.** `artigo_cientifico_diagnostico.md` e `artigo_tecnologico_copiloto.md` receberam nota de documento legado apontando para os HTMLs vigentes.
5. **Linguagem do alvo no Artigo 2/Produto — harmonizada.** O alvo passou a ser descrito como “alteração contratual registrada” nas definições e na tabela de limitações; as métricas e o modelo não mudaram.
6. **Revisão linguística — concluída.** Anglicismos evitáveis traduzidos; nomes próprios, siglas, algoritmos e métricas preservados. Relatório em `Tese/REVISAO_LINGUISTICA.md`. O abstract em inglês e as referências não foram alterados.
7. **Commits — realizados nesta rodada:** `d327010` (conteúdo) e `bea3716` (paginação), com os arquivos da tese, scripts de auditoria/reanálise e documentos de apoio.

### Ainda em aberto

- Números de página no sumário e nas listas de figuras/tabelas (passo manual após a paginação final).
- Conferência visual final do PDF (pré-textual, sumário, figuras e tabelas) antes do depósito.

---

## 8. Como reproduzir

```powershell
python scripts\reanalise_artigo01_v35.py
python scripts\gerar_figuras_artigo1_v35.py
python scripts\sincronizar_artigos_tese.py
python scripts\auditar_dois_tese.py
```

Para o PDF:

```powershell
& "C:\Program Files\Google\Chrome\Application\chrome.exe" `
  --headless=new --disable-gpu --no-sandbox --no-pdf-header-footer `
  --print-to-pdf="D:\Dev\Doutorado\Tese\tese_draft.pdf" `
  "file:///D:/Dev/Doutorado/Tese/tese_draft.html"

python scripts\numerar_pdf.py
```

---

## 9. Atualização de 02/12/2026

Detalhes completos em `Tese/REGISTRO_SESSAO_2026-12-02.md`.

- **Curva de capacidade:** Figura 17 e parágrafo inseridos no Artigo 2; dados em `Tese/auditoria_capacidade.json`; script `scripts/curva_capacidade_triagem.py`.
- **Pré-anotação dos 400 casos:** relatório em `Tese/validacao_classificacao_pre_ia.md`; precisão de 74,0%, revocação de 13,7% e F1 de 23,1% para tema. É pré-anotação assistida, não validação humana independente.
- **Auditoria bibliográfica final:** 34 referências sem DOI verificadas no Crossref/Open Library; correções em Bhatt, Bussmann e Grimmelikhuijsen; relatório em `Tese/auditoria_bibliografica_final.md`.
- **PDF:** 129 páginas; corpo 117; referências do corpo em 34, 74, 107 e 112. O sumário e as listas foram recalculados.
- **Ainda em aberto:** conferência visual final do PDF e eventual substituição da pré-anotação por anotação humana.
