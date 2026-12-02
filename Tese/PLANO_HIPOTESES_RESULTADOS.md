# Plano — Ajuste de hipóteses, interpretação e consistência numérica

**Data:** 01/12/2026
**Escopo:** Artigo 1 (diagnóstico), Quadro 1, interpretação de H1–H4, Tabelas 1/4/5/6/7, introdução do Artigo 2 e dados canônicos.
**Arquivo de referência:** `Tese/tese_draft.html`
**Backup:** `_backups/`

---

## 1. Diagnóstico

O Artigo 1 tem hoje duas especificações concorrentes:

| Onde | n | OR de `is_complexa` | Observação |
|---|---|---|---|
| Tabelas 1, 4, 5, 6 e 7; interpretação de H1–H4 | 73.354 | 1,509 [1,191; 1,912] | Sem filtro de ano; erros convencionais na tabela principal |
| Tabela 8, resumo, abstract e conclusão | 69.404 | 1,50 [1,13; 1,99] | Recorte 2021–2025; ano + erro agrupado por órgão |
| Introdução do Artigo 2 | 73.354 | 1,51 [1,19; 1,91] | Repete a especificação antiga |

A seção 3.1 diz que a análise principal é 69.404. A seção 4.3 chama a Tabela 4 (73.354) de “especificação principal”. A seção 3.5 descreve ajuste por ano e erro agrupado, mas só a Tabela 8 tem esses elementos. `Tese/dados_canonicos.json` ainda guarda o modelo de 73.354.

Além disso, as hipóteses e a leitura dos coeficientes usam vocabulário que a própria tese já qualificou:

- “compras complexas” para uma **classificação temática provisória** por dicionário;
- “eventos adversos” para um desfecho dominado por **múltiplas retificações** (1.947 de 1.957 eventos);
- H4 fala em “atenuação” quando as probabilidades padronizadas mostram **inversão** nas unidades de maior volume;
- H4 testa uma subamostra com histórico positivo (32.234 de 68.769), não a amostra inteira.

---

## 2. Decisão de desenho

1. **Amostra principal única:** 69.404 registros (2021–2025; vigência ≥ 30 dias).
2. **Especificação principal:** logística de `alvo` sobre `is_complexa`, `vigencia_log`, `valor_log` e dummies de ano, com erros agrupados por órgão. É a especificação do `auditoria_pncp.json`, que produz OR 1,50 [1,13; 1,99].
3. **73.354 passa a ser sensibilidade:** amostra sem filtro de ano, explicitamente rotulada como “sem o filtro de ano” e não como principal.
4. **Tabelas 1, 4, 5, 6 e 7** serão reestimadas em 69.404. A Tabela 8 permanece como tabela de robustez/sensibilidade do desfecho e dos recortes.
5. **H1–H4** serão reescritas com o vocabulário correto:
   - H1: marcação temática → mais alterações contratuais registradas.
   - H2: vigência planejada → mais alterações; “exposição cumulativa” é interpretação, não tempo-até-evento.
   - H3: maior valor → mais alterações; monitoramento (agência) e favoritismo/captura (literatura recente) são mecanismos concorrentes.
   - H4: volume contratado anterior modera a associação; reportar ORs/probabilidades condicionais e a inversão; a subamostra é a de histórico positivo; “capacidade” é interpretação, não medida.
6. **Quadro 1** será atualizado para refletir a marcação temática, o volume prévio e a literatura nova.

### Literatura nova a usar nas hipóteses e na interpretação

- **H1:** Forster et al. (2024), Tammi et al. (2024), Romero (2024), Baránek e Titl (2024).
- **H2:** Hallberg (2025), Forster et al. (2024).
- **H3:** Jensen e Meckling (1976), Romero (2024), Baránek e Titl (2024).
- **H4:** Forster et al. (2024), Tammi et al. (2024), Hawkins et al. (2025), Romero (2024).

---

## 3. Mudanças por arquivo

### Scripts e dados
- Criar `scripts/reanalise_artigo01_v35.py` a partir do v3.4:
  - filtrar `ano` entre 2021 e 2025;
  - incluir dummies de ano nos Modelos 1, 2 e 3;
  - usar erros agrupados por órgão na especificação principal;
  - reestimar IPTW e comparativo na amostra de 69.404;
  - gerar `Tese/dados_canonicos.json`, `resultados_reais.json` e `stats_compras_complexas.json`.
- Regenerar as figuras 5–7 do Artigo 1 se os dados canônicos mudarem.

### `Tese/tese_draft.html`
- Seção 3.4: reescrever H1–H4.
- Quadro 1: atualizar teorias, proxies e hipóteses.
- Tabela 1: n = 69.404 (ou manter 73.354 apenas como nota de sensibilidade).
- Tabela 4: Modelo 1 em 69.404, com ano e erro agrupado.
- Tabela 5: Modelos 1–3 em 69.404.
- Tabela 6: IPTW em 69.404.
- Tabela 7: comparativo complexas vs. normais em 69.404.
- Parágrafos de interpretação de H1–H4: números, linguagem e literatura nova.
- Seção 4.6 e Tabela 8: conferir se continuam consistentes com a nova especificação principal.
- Introdução do Artigo 2: trocar 1,51 [1,19; 1,91] por 1,50 [1,13; 1,99].
- Varredura de menções antigas: 73.354, 1,509, 1,191, 1,912, 1,51, 1,19, 1,91, 1,187, 2.052, 7,08%, 2,73%.

### Sincronização e documentação
- Rodar `scripts/sincronizar_artigos_tese.py`.
- Rodar `scripts/auditar_dois_tese.py`.
- Atualizar `CHANGELOG.md`, `Tese/PENDENCIAS_TESE.md` e `Tese/HANDOFF.md`.

---

## 4. Passos de execução

1. Fazer backup de `tese_draft.html`, `dados_canonicos.json`, `resultados_reais.json`, `stats_compras_complexas.json` e `reanalise_artigo01_v34.py`.
2. Criar e rodar `scripts/reanalise_artigo01_v35.py`.
3. Conferir os coeficientes completos do Modelo 1 (is_complexa, vigência, valor, ano) e dos Modelos 2–3.
4. Conferir IPTW e comparativo em 69.404.
5. Atualizar os JSONs canônicos.
6. Reescrever H1–H4, Quadro 1 e os parágrafos de interpretação.
7. Atualizar Tabelas 1, 4, 5, 6 e 7.
8. Atualizar a introdução do Artigo 2.
9. Regenerar figuras 5–7, se necessário.
10. Sincronizar os HTMLs avulsos.
11. Verificar consistência numérica, citações e referências.
12. Atualizar a documentação.

---

## 5. Critérios de aceite

- **Um único n principal:** 69.404 nas Tabelas 1, 4, 5, 6 e 7 e no texto. 73.354 aparece apenas como sensibilidade rotulada.
- **OR de `is_complexa` = 1,50 [1,13; 1,99]** no resumo, na Tabela 4, na Tabela 8, na conclusão e na introdução do Artigo 2.
- **H1–H4** usam “marcação temática” e “alterações contratuais registradas”, não “compras complexas” e “eventos adversos”.
- **H4** reporta ORs/probabilidades condicionais e diz explicitamente que há inversão nas unidades de maior volume; o teste é da subamostra com histórico positivo.
- **Literatura nova** aparece nas hipóteses e na interpretação, não só na revisão de literatura.
- **Nenhuma citação órfã** e nenhuma referência sem citação.
- **HTML íntegro** e três artigos avulsos sincronizados.

---

## 6. Riscos e rollback

- Se a reestimação em 69.404 alterar a significância de H4, registrar o novo resultado e ajustar o texto; não forçar a conclusão antiga.
- Se houver divergência entre o novo script e `auditoria_pncp.json`, priorizar a especificação do audit (ano + erro agrupado) e documentar a diferença.
- Backup em `_backups/` antes de qualquer alteração; o HTML anterior já está em `_backups/tese_draft_antes_refs_2026-12-01.html`.

---

## 7. Execução (01/12/2026) — concluída

### Script canônico
- Criado `scripts/reanalise_artigo01_v35.py` a partir do v3.4, com:
  - filtro `ano` entre 2021 e 2025;
  - dummies de ano nos Modelos 1, 2 e 3;
  - erros-padrão agrupados por órgão na especificação principal;
  - IPTW e comparativo reestimados em 69.404.
- `Tese/dados_canonicos.json`, `Tese/artigos_tese/01-Artigo-Cientifico-Diagnostico/dados/resultados_reais.json` e `stats_compras_complexas.json` regenerados.

### Novos números principais (69.404)
- **Modelo 1:** OR de `is_complexa` = 1,497 [1,127; 1,988], p = 0,005; `vigencia_log` = 1,452 [1,167; 1,807]; `valor_log` = 1,320 [1,261; 1,381]; Pseudo R² = 0,109; AUC = 0,760.
- **Modelo 2:** OR de `is_complexa` = 1,361 [1,027; 1,804].
- **Modelo 3:** OR de `is_complexa` = 1,569 [1,177; 2,090]; interação = 0,519 [0,292; 0,920], p = 0,025; Pseudo R² = 0,126; AUC = 0,778.
- **Interação contínua:** OR = 0,911 [0,832; 0,997], p = 0,042.
- **IPTW:** ATT = +1,50 pp [0,14; 3,08]; tratados = 1.071.
- **Comparativo:** 7,38% vs. 2,75%; OR bruto = 2,818; z = 9,08.
- **Amostra:** 69.404; 1.071 marcações (1,54%); 1.957 eventos (2,82%).

### Texto e tabelas
- H1–H4 reescritas com “marcação temática” e “alterações contratuais registradas”; literatura nova incorporada.
- Quadro 1 atualizado.
- Tabelas 1, 4, 5, 6 e 7 atualizadas; Tabela 8 mantida como sensibilidade.
- H1–H4 interpretadas com os novos coeficientes; H4 reporta a inversão nas unidades de maior volume.
- Introdução do Artigo 2 atualizada para 1,50 [1,13; 1,99], 1,452 e 0,519.
- Figuras 5–7 regeneradas com o script `scripts/gerar_figuras_artigo1_v35.py`.
- HTMLs avulsos resincronizados.

### Verificação
- Números antigos remanescentes apenas na nota de sensibilidade da Tabela 1 (73.354; 1.187; 2.052), explicitamente rotulados.
- `scripts/auditar_dois_tese.py`: 50 DOIs, 0 sem resultado; auditoria sem divergências.
- HTML íntegro (tags `<p>` balanceadas).

### Pendências corrigidas em seguida (01/12/2026)
- A Seção 3.2 do Produto agora descreve os pesos de regex como escolhas heurísticas, não calibradas pelo Artigo 1.
- A heterogeneidade da taxa de eventos por ano foi documentada na Seção 3.6 e na Tabela A1 (0,63% em 2021; 1,90% em 2022; 2,29% em 2023; 3,13% em 2024; 19,22% em 2025).
- O PDF foi regenerado a partir do HTML (`Tese/tese_draft.pdf`, 129 páginas; corpo 117).
