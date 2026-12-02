# Pendências para finalizar a tese — checklist unificado

**Levantado em:** 30/11/2026
**Atualizado em:** 01/12/2026 (plano de sprints para a versão definitiva)
**Registro completo da sessão:** `Tese/HANDOFF.md` (decisões, números canônicos, o que mudou e o que falta).

## Sprints para a versão definitiva

Esta seção é o plano vigente. A entrega é o HTML definitivo da tese, com os três entregáveis integrados e evidências reproduzíveis. O ponto de partida é a versão de 30/11/2026 e a base de referência de 614.281 contratos. A pesquisa com servidores das instituições que usam o PubliCopilot ficará como proposta de pesquisa futura. Recrutamento, tramitação ética dessa etapa, coleta e resultados com servidores pertencem à agenda futura.

### Ordem de execução

**Formato de revisão.** Entregar sempre o link para `Tese/tese_draft.html`. A conferência desta rodada é no HTML. Gerar PDF quando solicitado.

**Fechamento do manuscrito.** Os três HTMLs avulsos são gerados a partir do integrado com `python scripts/sincronizar_artigos_tese.py`. O [relatório Crossref](auditoria_dois.json) cobre os 50 DOIs que permanecem no manuscrito. Para cada DOI, título, primeiro autor e ano conferem com o registro consultado. Em 01/12/2026 foram incorporadas 25 referências publicadas entre 2024 e 2026, distribuídas entre os três artigos e a lista consolidada; os HTMLs avulsos foram resincronizados. Obras sem DOI foram abrangidas pelo cruzamento interno de autor e ano, com verificações externas pontuais. A conclusão geral indica a evidência de cada artigo. A data de aprovação e os nomes da banca dependem de confirmação institucional. A anotação independente e o estudo com servidores permanecem na agenda futura.

**Classificação temática.** O manuscrito usa o dicionário como medida provisória de ocorrência de termos no objeto. A ficha de 400 objetos permanece disponível para anotação independente. O HTML registra a ausência de métricas de validação e a limitação do extrato para reconstruir datas de alterações. A comparação entre referências e citações começou pelos conceitos centrais e pelos DOIs com divergência aparente. A verificação integral permanece aberta.

**Diagnósticos complementares.** A [auditoria de sensibilidade](auditoria_sensibilidade.json) registra a retirada do 1% de maior valor, o balanço das duas covariáveis da ponderação e o desempenho da regressão textual por presença da unidade no treino. A triagem de semelhança compara textos de pelo menos 60 caracteres com as mesmas três palavras iniciais e finais e, entre esses pares, similaridade de sequência ≥ 0,95. Reproduzir com `python scripts/auditar_sensibilidade_tese.py --dados D:/Dev/PNCP/data/derivados/doutorado --saida Tese/auditoria_sensibilidade.json`. A associação e os limites de sobreposição estão no Artigo 1. A avaliação por unidade e a triagem estão no Artigo 2.

**Normalização.** O HTML integrado usa o Manual de Formatação e Normalização da Fucape de 2025 como referência. Foram ajustados fonte, margens, espaçamento, pré-textuais e estrutura dos três artigos. Cada artigo tem resumo, abstract e referências. O sumário tem navegação por links no HTML. Conferir a paginação e acrescentar os números de página ao sumário e às listas na eventual versão paginada. A data de aprovação e a composição da banca dependem de informação institucional. Conferir a correspondência entre citações e listas de referências artigo por artigo.

**Figuras, tabelas e quadros.** O HTML usa títulos numerados acima, fonte e notas abaixo, Arial 10 pt para os elementos editoriais e listas com links para os títulos do corpo. As tabelas usam filetes horizontais e os quadros usam grade. Os gráficos dos Artigos 1 e 2 são reproduzíveis pelos scripts `scripts/gerar_figuras_artigo1.py`, `scripts/gerar_figuras_reteste_artigo2.py` e `PubliCopilot/scripts/gerar_figuras_artigo2.py --somente-tese`.

**Resultados desta rodada.** A análise de porte por volume prévio está em [auditoria_porte_pncp.json](auditoria_porte_pncp.json), reproduzível com `python scripts/auditar_porte_pncp.py --dados D:/Dev/PNCP/data/derivados/doutorado --saida Tese/auditoria_porte_pncp.json`. A ficha cega foi preparada com o script `scripts/amostrar_anotacao_tese.py`. A conferência documental executou os 12 testes de fase e tipo de documento do PubliCopilot. O sumário do HTML usa links internos.

**Execução iniciada em 01/12/2026.** A auditoria confirmou a presença de 2026 e de anos inválidos no extrato de 614.281 registros. O recorte pelo ano contratual informado reteve 94.711 registros na amostra e 69.404 na análise com vigência mínima. O diagnóstico, os comparadores e o reteste do Random Forest sem histórico do órgão estão em [auditoria_pncp.json](auditoria_pncp.json), reproduzíveis com `python scripts/auditar_tese_pncp.py --dados D:/Dev/PNCP/data/derivados/doutorado --saida Tese/auditoria_pncp.json --random-forest`. O HTML integra os resultados, a análise de porte prévio e a proposta futura com servidores. Permanecem abertas a anotação humana da classificação textual, a auditoria bibliográfica integral e a conferência final dos capítulos. O reteste exclui o histórico de desfechos por falta de datas dos eventos no extrato.

| Etapa | Pré-requisito | Resultado que libera a próxima etapa |
|---|---|---|
| Sprint 1 — Dados e desenho | Versão de referência | Amostras, desfecho e datas de corte documentados |
| Sprint 2 — Artigo 1 | Sprint 1 | Estimativas, análises de sensibilidade e interpretação consolidadas |
| Sprint 3 — PubliCopilot | Sprint 1 | Avaliação preditiva e documentação da versão avaliada |
| Sprint 4 — Integração | Sprints 2 e 3 para fechar as conclusões | HTML consolidado e evidências rastreáveis |
| Sprint 5 — Versão definitiva | Sprint 4 | HTML conferido |

Os sprints 2 e 3 podem começar em paralelo. Se o Sprint 2 alterar a classificação textual usada como entrada do modelo, incorporar a definição aprovada antes do teste final do Sprint 3. A auditoria bibliográfica e a redação da proposta futura podem avançar desde o início. Os itens numerados em cada sprint seguem a ordem de execução.

### Ajuste de hipóteses e números (01/12/2026)

**Concluído.** O plano detalhado e o registro de execução estão em [PLANO_HIPOTESES_RESULTADOS.md](PLANO_HIPOTESES_RESULTADOS.md). A especificação principal do Artigo 1 passou a ser 69.404 (2021–2025, ano + erro agrupado por órgão); 73.354 ficou como sensibilidade. H1–H4, Quadro 1 e interpretação foram reescritos com “marcação temática” e “alterações contratuais registradas”, e H4 passou a reportar a inversão nas unidades de maior volume. As Tabelas 1, 4, 5, 6 e 7 e os dados canônicos foram reestimados; a introdução do Artigo 2 e as figuras 5–7 foram atualizadas; os três HTMLs avulsos foram resincronizados. Números principais: OR = 1,497 [1,127; 1,988]; vigência = 1,452 [1,167; 1,807]; valor = 1,320 [1,261; 1,381]; interação = 0,519 [0,292; 0,920]; IPTW = +1,50 pp [0,14; 3,08]. O registro completo da sessão está em [REGISTRO_SESSAO_2026-12-01.md](REGISTRO_SESSAO_2026-12-01.md). A auditoria de paginação está em [AUDITORIA_PAGINACAO.md](AUDITORIA_PAGINACAO.md). A revisão linguística está em [REVISAO_LINGUISTICA.md](REVISAO_LINGUISTICA.md): anglicismos evitáveis foram traduzidos, nomes próprios/siglas preservados, o dicionário foi corrigido para 17 entradas (sensibilidade com plurais: 8.442; +737; 9,1%) e o PDF passou a 127 páginas (romanos i–xi; arábicos 1–115).

### Sprint 1 — Fixar o desenho e auditar os dados

1. [ ] Documentar coortes, datas de assinatura e publicação, data da extração, deduplicação, filtros, origem de cada variável e anos efetivos de cada conjunto. Reconciliar PNCP 2021–2025 com o teste descrito como 2024–2026 e com o script que registra 2024.
2. [ ] Explicitar a regra do código para o alvo, incluindo aumento superior a 10% no valor acumulado ou duas ou mais retificações. Auditar valores ausentes, vigências implausíveis, identificadores de fornecedores e a distinção entre campos originais e atualizados.
3. [ ] Fixar, antes do reteste, o momento da previsão, a janela do desfecho e o tempo mínimo de observação. Verificar quais campos e eventos estavam disponíveis naquele momento. Se não houver datas de ocorrência ou publicação dos eventos, definir análise por coortes maduras e uma versão preditiva sem histórico de desfechos retrospectivos. Registrar o alcance de cada alternativa.
4. [ ] Incluir um fluxograma da extração até cada amostra, com exclusões e perdas por ano e esfera. Comparar a base de referência, a amostra de 100 mil e os 73.354 casos elegíveis. Registrar a unidade de análise, como versões de um mesmo contrato foram tratadas e qual população os resultados representam.

**Aceite** — ficha de dados e desenho versionados, com coortes, contagens, temporalidade, definição do alvo e limitações verificadas.



### Sprint 2 — Validar a classificação textual e reestimar o Artigo 1

1. [ ] Executar a anotação cega de 200 casos classificados como complexos e 200 como normais, com rubrica que distinga temática e complexidade. Registrar erros recorrentes e estimar métricas e intervalos com ponderação pela frequência dos estratos. Esta anotação metodológica é distinta da pesquisa futura com usuários. Se faltar anotação defensável, explicitar o alcance do dicionário e reformular o constructo como classificação temática provisória.
2. [ ] Na anotação, registrar casos ambíguos, prever dupla leitura independente de uma subamostra quando viável e reportar a incerteza da revocação. Se houver poucos positivos reais no estrato previsto como negativo, ampliar a amostra desse estrato ou explicitar a imprecisão da estimativa.

   A [ficha cega](ficha_anotacao_cega.csv) contém 400 objetos e três campos a preencher. Para **tema**, usar `sim`, `não` ou `indeterminado` conforme inovação, tecnologia ou sustentabilidade façam parte do objeto. Para **complexidade**, usar as mesmas categorias e exigir indícios textuais de incerteza técnica, solução sob medida, integração não trivial ou requisitos multidisciplinares. Uma palavra técnica isolada não basta. Usar `indeterminado` quando o objeto for insuficiente e registrar o trecho ou a razão na justificativa. Os estratos na base elegível têm 7.359 e 573.859 registros. A segunda leitura pode ser registrada em cópia independente da ficha antes da conciliação.
3. [ ] Reestimar a associação pelo alvo composto e pelos componentes separados. Testar janelas comparáveis entre coortes e a sensibilidade ao filtro de 30 dias e aos erros do dicionário. Apresentar odds e probabilidades ajustadas com seus intervalos.
4. [ ] Testar porte por volume contratado anterior ao contrato, com versões binária e contínua e probabilidades ajustadas por grupo. Para o IPTW, conferir balanço, sobreposição e pressupostos. Tratar a interpretação como observacional.
5. [ ] Mostrar quanto as conclusões dependem de ano, órgão e contratos de valor extremo. Verificar a estabilidade com controles de coorte, dependência entre contratos do mesmo órgão e sensibilidade à retirada de órgãos dominantes. Distinguir análises principais de explorações e reportar resultados instáveis ou inconclusivos.
6. [ ] Reconciliar a AUC do Modelo 3 (0,757 versus 0,763), os intervalos convencionais e agrupados do OR e os números das figuras. Descrever o Gini como concentração do valor contratado e delimitar o alcance das interpretações sobre capacidade institucional e mercado.

**Aceite** — scripts reexecutados, tabelas e figuras rastreáveis e texto consistente com a definição e a validade de cada medida.



### Sprint 3 — Refazer a avaliação preditiva e documentar o artefato

1. [ ] Identificar as variáveis disponíveis em minutas na etapa pré-publicação e documentar diferenças em relação aos objetos contratuais do PNCP. Descrever SHAP como atribuição do modelo e contrafactuais normativos como sugestões de revisão. Registrar a validação prospectiva com minutas reais e desfechos observados na proposta futura.
2. [ ] Conferir duplicidades e textos quase idênticos entre partições. Comparar o desempenho em órgãos já vistos e em órgãos ausentes do treino quando houver tamanho amostral suficiente. Reportar contagens e incerteza, especialmente em grupos com poucos eventos.
3. [ ] Auditar o histórico do órgão pela data em que os desfechos ficaram disponíveis. Revisar o cálculo cumulativo e o pareamento por data. Repetir a análise com e sem histórico do órgão e documentar o tratamento dado a órgãos sem histórico.
4. [ ] Separar treino e teste antes de ajustar encoders, TF-IDF, regressão textual, Isolation Forest e demais transformações. Gerar o risco textual do treino dentro dos folds e transformar o teste com componentes ajustados apenas com dados de treino. Ajustar calibração, hiperparâmetros e limiar sem consultar o teste.
5. [ ] Reexecutar teste aleatório e temporal com comparadores, prevalência, PR-AUC, AUC-ROC, Brier, calibração, precisão, revocação, F1 e volume de alertas em limiares úteis para triagem. Reconciliar as métricas, as matrizes, a janela de teste e a versão do modelo avaliado em todos os entregáveis.
6. [ ] Comparar com uma regra simples de triagem e com regressão logística usando o mesmo conjunto de teste. Rodar ablações dos blocos de histórico, texto e anomalia. Traduzir os limiares em alertas, acertos e eventos perdidos por mil contratos, incluindo um cenário com capacidade de revisão limitada. Se o ganho incremental for pequeno, refletir isso na recomendação de uso.
7. [x] Fazer uma avaliação documental do artefato com casos ilustrativos e saídas esperadas. O corpo da tese registra os 12 cenários de fase e tipo de documento e o resultado para entrada sem marcadores.

**Aceite** — resultados reproduzíveis em conjuntos independentes, documentação compatível com a versão de produto descrita e posicionamento como artefato de triagem experimental para revisão humana.



### Sprint 4 — Reescrever e integrar os três entregáveis

1. [ ] Montar uma matriz que ligue problema empírico, requisito de projeto, funcionalidade, evidência e limitação. Explicitar a contribuição acadêmica de cada entregável e quais princípios de projeto podem ser reaproveitados em outros contextos. Separar, na proposta futura, a avaliação de utilidade percebida da avaliação de desempenho em tarefas, considerando que os participantes já usam o sistema.
2. [ ] Alinhar título, pergunta, objetivos, hipóteses, resumo, abstract e conclusão ao diagnóstico observacional e à avaliação retrospectiva. Tratar redução de assimetrias e melhora da decisão como objetivos a investigar. Descrever as etapas DSR executadas e as que a proposta futura prevê.
3. [ ] Descrever o estudo futuro com servidores das instituições usuárias do PubliCopilot, incluindo funções, tempo de uso e tarefas. Prever percepções de utilidade, clareza e confiança e, para investigar qualidade de decisão, tarefas comparáveis com e sem o artefato. Definir na proposta o papel das rodadas de consenso, se adotadas, e a tramitação aplicável antes da coleta.
4. [ ] Retirar projeções de médias Likert e outras passagens que soem como resultados de avaliação humana. Harmonizar a descrição da proposta com os apêndices. Eventuais instrumentos e TCLE devem aparecer identificados como materiais propostos.
5. [ ] Auditar referências, DOIs, citações cruzadas e afirmações normativas centrais. Atualizar capítulos integrados, versões avulsas e documentação de apoio com os resultados consolidados.

**Aceite** — leitura contínua compatível com o estado da evidência e proposta futura coerente com o público definido pelo autor.



### Sprint 5 — Gerar e conferir a versão definitiva

1. [ ] Reproduzir as tabelas e métricas centrais a partir dos insumos registrados, com instruções, versões de dependências e sementes. Documentar como obter insumos que não acompanham o repositório.
2. [ ] Conferir cada número central contra o resultado versionado e verificar se metodologia, conclusão e descrição do produto usam as mesmas definições. Registrar a versão dos dados, dos scripts e do modelo, bem como o que permanece em pesquisa futura.
3. [ ] Conferir no HTML capa, folha de aprovação, sumário, listas, tabelas, legibilidade de figuras, referências, links e apêndices.
4. [ ] Fazer uma leitura de banca do HTML com quatro perguntas. Qual é a contribuição original? O que a amostra representa? Qual evidência sustenta cada conclusão principal? Em que condições o artefato pode ser usado? Para cada resposta, indicar a seção e a evidência correspondente. Qualificar ou retirar afirmações que fiquem sem sustentação.
5. [ ] Após eventuais correções da leitura de banca, repetir as conferências afetadas no HTML. Aplicar as verificações de PDF quando houver solicitação de exportação.

**Aceite** — HTML definitivo conferido e pronto para circulação com o orientador.

## Registro histórico de 30/11/2026

Os números desta seção são o registro daquela rodada; a especificação principal atual (69.404) está na seção “Ajuste de hipóteses e números (01/12/2026)” e em `dados_canonicos.json`.

As seções abaixo preservam o checklist anterior. Seus bloqueadores, decisões e números devem ser lidos no contexto daquela revisão. Para a versão definitiva, prevalece a sequência de sprints acima.

### Status da execução em 30/11/2026

Concluído nesta rodada:

- [x] **Base numérica única**: Artigo 1, Artigo 2, Produto e `tese_draft.html` passam a usar 614.281 contratos, 8.059 compras complexas (1,31%), amostra de 100.000 e amostra inferencial de 73.354.
- [x] **Reanálise do Artigo 1**: regressão logística re-executada na base v3.4; OR de `is_complexa` = 1,509 [1,191; 1,912]; vigência 1,468; valor 1,309; interação com orçamento 0,538 (p = 0,014); IPTW ATT +1,67 pp [0,34; 3,10]; Gini 0,982.
- [x] **Artigo 1 reescrito**: H2 reenunciada (exposição cumulativa), modelo de Cox removido (vigência planejada não é tempo-até-evento), IPTW no lugar do PSM 1:1, 7 figuras geradas com dados reais.
- [x] **Artigo 2**: removidos “Espírito Santo”, “Freemium”, monetização e a referência ao “Artigo 10”; seções 5.2/5.3 eliminadas; números do Artigo 1 atualizados.
- [x] **Produto**: atualizado para v3.4 (32 features, AUC 95,59%, F1 48,59%, Brier 0,0148, limiar 19,5%), com figuras reais no lugar dos SVGs desenhados à mão; figuras renumeradas.
- [x] **Tese integradora**: `tese_draft.html` reconstruída com os três artigos completos (38 seções/páginas), resumo/abstract atualizados, listas de figuras/tabelas geradas, paginação i–xv + 1–97.
- [x] **Referências consolidadas**: lista única com 91 obras (artigos + introdução/conclusão), com DOI quando disponível.
- [x] **PDF final**: `Tese/tese_draft.pdf` regenerado (129 páginas; corpo 117), com numeração romana na pré-textual e arábica no corpo.
- [x] **Curva de capacidade**: Figura 17 e parágrafo inseridos no Artigo 2; `Tese/auditoria_capacidade.json` e `scripts/curva_capacidade_triagem.py`.
- [x] **Pré-anotação dos 400 casos**: ficha assistida e relatório com precisão 74,0%, revocação 13,7% e F1 23,1% para tema; `Tese/validacao_classificacao_pre_ia.md`. A anotação humana independente permanece pendente.
- [x] **Auditoria bibliográfica final**: 34 referências sem DOI verificadas no Crossref/Open Library; correções em Bhatt, Bussmann e Grimmelikhuijsen; `Tese/auditoria_bibliografica_final.md`.
- [x] **Registro da sessão de 02/12**: detalhes, comandos, métricas e pendências em `Tese/REGISTRO_SESSAO_2026-12-02.md`.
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
