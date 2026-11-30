# PLANO DE REMEDIACAO — PASTA `Tese/` (Artigo 1 + Artigo 2 + Produto + Scripts)

**Ultima atualizacao:** 09/11/2026

**09/11/2026 — Parceria SESP/MT.** Elaborados o Termo de Consentimento Livre e Esclarecido (10 pag., Resolucoes CNS 466/2012 e 510/2016 + LGPD, 6 itens de consentimento granulares, anonimizacao em dois niveis) e a proposta de oficio de colaboracao (5 pag.) para a Secretaria de Estado de Seguranca Publica de Mato Grosso, em `Tese/apendices/`. Revisao de escrita e formatacao em 2a rodada (justificacao explicita, correcoes de redacao e de layout, fonte unica HTML -> DOCX). Detalhamento na secao "PARCERIA SESP/MT".
**02/11/2026 — Passe de consistencia pos-regeneracao.** Alinhamento dos numeros ao modelo de producao de 26/10/2026 (92,62% acc · 93,10% AUC · 31,27% F1 · 2,48% positivos): `Tese/tese_draft.html` (Tabela 6 e texto 4.4; URL do produto; resumo em ingles; nota sobre as bases 572.045/611.896; precisao/recall), `Tese/artigos_tese/02-Artigo-Tecnologico-Copiloto/artigo_02_tecnologico.html` (resumo EN, Tabela 1, discussao 2.3, nota da Tabela 5), `Tese/artigos_tese/03-Produto-Copiloto/produto_tecnologico.html` (v3.3, SHAP, matriz de confusao, curva ROC, 97,52% negativos), `docs/guia_banca.md`, `docs/arquitetura.md`, `docs/slides_outline.md`, `docs/screencast_roteiro.md`, `README.md`, figuras de `documentacao_v2/` e `models/model_loader.py`.

**26/10/2026 — Regeneracao do ambiente e recuperacao dos modelos de ML.** Os 9 `.pkl` do modelo estavam perdidos desde a migracao do Firebase (causa raiz: `.gcloudignore` heredava `#!include:.gitignore`, que ignora `*.pkl`, impedindo o upload dos artefatos). Datasets reconstruidos a partir do DuckDB do PNCP (611.896 contratos) via `scripts/construir_datasets_pncp.py`; modelos retreinados em ambiente identico ao runtime (Python 3.11 / scikit-learn 1.9.1 / shap 0.49.1) e deployados (revisao `analisar-minuta-00008-fos`). **Metricas vigentes do modelo implantado: acuracia 92,62% · AUC-ROC 93,10% · F1 31,27% · 2,48% positivos** (substituem 93,36% / 90,83% / 26,39% / 1,99% citados neste documento, que se referem ao modelo de 19/07/2026). Bug critico adicional: `meta/llama-3.3-70b-instruct` foi descontinuado pela NVIDIA em 26/08/2026 e a Geracao caia silenciosamente no fallback de templates — substituido por `nvidia/nemotron-3.5-bolt-e4b` (env `NVIDIA_MODEL`). Uniformizacao do `if_anomaly_score` (treino e runtime), unificacao do encoder entre tese e producao, baselines e curva ROC agora calculados no MESMO split, e figuras do Artigo 2 regeneradas com dados reais. Detalhe completo em `docs/regeneracao_2026-10-26.md` e `CHANGELOG.md`.
**Objetivo:** corrigir inconsistencias criticas, metodologicas e de layout dos entregaveis da pasta `Tese/`, tornando-os publicaveis e defensaveis perante a banca.
**Fonte canonica de numeros:** `dados/processed/*.csv`, `resultados_reais.json`, `stats_compras_complexas.json`, `target_distribution.json`.

**STATUS: ✅ EXECUCAO CONCLUIDA (31/07/2026) — todas as sprints R1-R8 aplicadas.**
**Apos execucao:** commit `6e6a86d` enviado ao GitHub; NVIDIA_API_KEY removida do repo.

---

## NUMEROS CANONICOS (verificados nos dados reais)

| Metrica | Valor canonico | Fonte |
|---------|---------------|-------|
| Populacao PNCP | 572.045 contratos (Set/2021-Ago/2024) | resumo_pncp_contratos.json |
| Complexas identificadas por NLP (populacao) | **5.687** (0,99%) | stats_compras_complexas.json |
| Fornecedores unicos complexas | 3.098 | stats_compras_complexas.json |
| Orgaos unicos complexas | 1.622 | stats_compras_complexas.json |
| Amostra inferencial (pos-filtro vigencia≥30) | **73.201** | resultados_reais.json |
| Complexas na amostra | **19.245** (26,3%) | resultados_reais.json (n_complexas) |
| Normais na amostra | **53.956** | resultados_reais.json |
| Taxa base eventos | 2,6% | resultados_reais.json |
| Taxa complexas / normais | 4,48% / 1,93% (OR bruto 2,38; z=19,08) | resultados_reais.json tabela_7 |
| Pseudo R² (Modelo 1) | **0,062** (nao 0,153) | resultados_reais.json tabela_4_mod1 |
| AUC-ROC (Modelo 1) | **0,697** (nao 0,813) | resultados_reais.json tabela_4_mod1 |
| OR is_complexa | **1,708** [1,550-1,882] | resultados_reais.json tabela_4_mod1 |
| OR vigencia_log | **1,482** [1,399-1,571] | resultados_reais.json tabela_4_mod1 |
| OR valor_log | **1,201** [1,180-1,223] | resultados_reais.json tabela_4_mod1 |
| Modelo 2 | is_complexa 1,668; vigencia 1,471; valor 1,196; R² 0,0647 | resultados_reais.json tabela_5 |
| Modelo 3 | is_complexa **12,389**; vigencia 1,552; valor 1,217; R² 0,0797 | resultados_reais.json tabela_5 |
| Interacao is_complexa×maturidade | OR = **0,855** (p<0,001) | resultados_reais.json tabela_5 |
| LR test 1-2 | χ²=55,10 (p<0,001) | resultados_reais.json tabela_5 |
| LR test 2-3 | χ²=265,51 (p<0,001) | resultados_reais.json tabela_5 |
| PSM ATT | **+0,90 pp** (nao +4,2) | resultados_reais.json tabela_6_psm |
| Cox HR is_complexa | **1,85** | resultados_reais.json figura_4_cox |
| PSM balanceamento | p≈4,9e-10 (rejeita — mal interpretado no texto) | resultados_reais.json tabela_6_psm |
| target_real (amostra 100k) | 18.787 positivos (18,79%) | target_distribution/analise real |
| Total fornecedores | 119.558 CNPJs / 144.548 fornecedores | resumo_pncp_contratos.json |

**Nota sobre o paradoxo 5.687 vs 19.245:** 5.687 = complexas identificadas pelo NLP na POPULACAO (0,99%). 19.245 = complexas na AMOSTRA INFERENCIAL pos-filtro (26,3% de 73.201). A definicao de "complexa" usada nos modelos (is_complexa) e mais ampla que a identificacao NLP; o artigo deve explicitar essa distincao em vez de usar os numeros indistintamente.

---

## CAUSA-RAIZ DO LAYOUT (R8)

Os artigos 1 e 2 da Tese possuem `<base href="https://raw.githubusercontent.com/...">`, que faz o navegador resolver `../../../css/style_academico.css` contra o GitHub raw. Ao abrir localmente, se o repo nao tiver o CSS nesse caminho (ou estiver offline), o artigo renderiza **sem estilo**. O Produto (`produto_tecnologico.html`) nao possui `<base>`, por isso funciona.
**Correcao:** trocar `<base href>` para `<base href="./">` nos artigos 1 e 2 da Tese.

---

## SPRINTS

### R1 — Alertas criticos do Artigo 1 (obrigatorio imediato)
| # | Acao | Arquivo/Linha |
|---|------|--------------|
| R1.1 | Remover citacao fantasma "Hacked & Alsheikh (2024)" do texto (L80) e das referencias (L348); substituir no texto por Zuiderwijk et al. (2021) | artigo_01_diagnostico.html |
| R1.2 | Padronizar numeros: Resumo "19.245 complexos (26,3% da amostra pos-filtro)" em vez de "25,6%"; clarificar que 5.687 = NLP na populacao | Resumo L32, Metodologia L124 |
| R1.3 | Titulo: remover "ANALISE CENSITARIA" → "UMA ANALISE EMPIRICA EM LARGA ESCALA"; alinhar L108 (populacao de referencia) e L46 | L26, L108, L46 |
| R1.4 | Corrigir T1 (1.320/1,32%) e Figura 7 para usar contagem canonica (19.245 complexas pos-filtro; 5.687 NLP populacao) | T1 L117, Fig7 L296-300 |

### R2 — Metodologia do Artigo 1
| # | Acao |
|---|------|
| R2.1 | Documentar mean-centering no Modelo 3 e explicar OR=12,389 (multicolinearidade com interacao) |
| R2.2 | Corrigir interpretacao H2/Figura 7: OR vigencia positivo (1,482) = risco cumulativo, NAO "concentracao em baixa vigencia" (L296) |
| R2.3 | Validadcao NLP: substituir "em fase de execucao" por resultados de validacao piloto real OU marcar como limitacao explicita |
| R2.4 | n=26 fornecedores: reformular como proxy defensavel (CNPJs truncados como identificador de fornecedor) |

### R3 — Coerencia interna do Artigo 1
| # | Item | Valor canonico |
|---|------|---------------|
| R3.1 | Pseudo R² 0,153 (L216) → 0,062 | resultados_reais.json |
| R3.2 | AUC 0,813 (L216) → 0,697 | resultados_reais.json |
| R3.3 | OR intervalo [0,58;0,61] (L217) → [1,399-1,571] | resultados_reais.json |
| R3.4 | LR test "p>0,10" (L217) → χ²=55,10*** (rejeita) | resultados_reais.json |
| R3.5 | PSM +4,2 pp (L261) → +0,90 pp; ATE→ATT | resultados_reais.json |
| R3.6 | GLMM placeholder (T5) → rotular como estimacao distinta ou recalcular |
| R3.7 | "teste de balanceamento p=0,000" (T6) → interpretar como rejeicao de balanceamento |
| R3.8 | Frase duplicada L108-109 → remover |
| R3.9 | Figuras sem acentuacao → padronizar |
| R3.10 | Siglas: VD, PLN/NLP, GLMM, OR, AUC, HR, IC, CNAE → expandir 1a mencao |
| R3.11 | Erros: atuarou, ejecutou-se, aggravada, L310 → corrigir |
| R3.12 | Refs orfas (Husted & Shapiro; Pärn et al.) → citar ou remover |
| R3.13 | Intervalos de pagina truncados → corrigir |
| R3.14 | Conclusao L312/L317 contradiz T4/T7 → reconciliar |

### R4 — Produto: riscos criticos
| # | Acao |
|---|------|
| R4.1 | SHAP vigencia_log 76,11% → 14,40% (Tabela 5, Figura 6, L271/352/368) |
| R4.2 | Matriz de confusao 98,89% (L346) → alinhar a Tabela 6 (93,36%) |
| R4.3 | Identidade Firebase: padronizar para projeto real `publicopilot` / `publicopilot.web.app` |
| R4.4 | Remover fragmento orfao `product_tecnologico.html` (381B) |

### R5 — Produto: versao, features, docs
| # | Acao |
|---|------|
| R5.1 | Atualizar para v2.1 (NVIDIA llama-3.3, rate limiting, OrdinalEncoder, XSS, dashboard admin) |
| R5.2 | Corrigir features (remover sla_presenca, dotacao_presenca, escore_if; sincronizar com Modelo B 11 features) |
| R5.3 | Reconciliar metricas academicas (93,36/90,83/26,39) vs producao (90,96/91,05/22,67) |
| R5.4 | Corpus "19.640 editais" → alinhar com numero canonico |
| R5.5 | Docs de apoio: remover narrativa Streamlit Cloud → Firebase |
| R5.6 | Artefatos de edicao (caracteres CJK isolados, "recomendarecomenda", etc.) → corrigir |
| R5.7 | Refs listadas sem citacao → citar ou remover |

### R6 — Scripts geradores e rascunhos
| # | Acao |
|---|------|
| R6.1 | `scripts/montar_tese.py` / `reconstruir_tese_v2.py`: substituir metricas viciadas (98,27/98,97/95,22) e narrativa Streamlit |
| R6.2 | `artigo_cientifico_diagnostico.md`: atualizar esqueleto |
| R6.3 | `artigo_tecnologico_copiloto.md`: corrigir 94,88% → 93,36% |

### R7 — QA final
- Validacao numerica cruzada (todas as mencoes de n, OR, AUC, R², PSM, SHAP batendo entre Resumo/Corpo/Tabelas)
- Ausencia total de "Hacked", "comprapublica" (quando devia ser publicopilot), "Streamlit Cloud", "em fase de execucao"
- HTML integro, refs em ordem alfabetica, siglas expandidas

### R8 — LAYOUT HTML (artigos 1 e 2 da Tese)
| # | Acao |
|---|------|
| R8.1 | Artigo 1: trocar `<base href="https://raw.githubusercontent.com/...">` → `<base href="./">` |
| R8.2 | Artigo 2: idem |
| R8.3 | Validar renderizacao local (CSS + figuras carregam) |

---

## ORDEM DE EXECUCAO
R8 (layout, baixo risco) → R1 (criticos) → R2 (metodologia) → R3 (coerencia) → R4/R5 (produto) → R6 (scripts) → R7 (QA).

## CRITERIOS DE ACEITE
- Todos os numeros batem com os JSONs canonicos.
- Zero ocorrencias de "Hacked", "CENSITARIA" (titulo), "25,6%", "0,153", "0,813", "+4,2", "98,89%", "76,11%", "Streamlit Cloud".
- Artigos 1 e 2 da Tese renderizam com estilo ao abrir localmente.

---

## PENDENCIAS ABERTAS (09/11/2026)

- **Kappa 0,86 — RESOLVIDO (09/11/2026).** O resumo PT/EN da tese e o Apêndice A passaram a registrar o Kappa de Fleiss = 0,86 como **resultado esperado** (coleta ainda nao executada), em vez de resultado obtido.
- **TCLE + proposta SESP/MT — ELABORADOS (09/11/2026).** Ver secao "PARCERIA SESP/MT" abaixo.
- **Titulo final** do Artigo 2 e da tese: decisao com o orientador.
- **Integracao dos artigos completos** no `tese_draft.html`: decidir se a tese sera composta pelos 3 artigos integrais ou pela sintese atual ampliada.
- **Referencias:** se integrar os artigos, consolidar as 44 (Artigo 1) e 31 (Artigo 2) na lista unica da tese.
- **PDF final e deposito para qualificacao** (prazo do calendario).
- **Produto:** rotacionar NVIDIA/DeepSeek, trocar senhas dos usuarios de teste, remover o acesso provisorio por codigo, implementar reCAPTCHA e concluir a validacao multi-orgao (SESP-MT, Politec-MT, TJPR, TJRN).

---

## PARCERIA SESP/MT — TCLE E PROPOSTA (09/11/2026)

**Origem:** contato de Milton (SESP/MT) em 09/11/2026 encaminhando proposta de colaboracao com a pesquisa de doutorado; destinatario indicado: Fernando Giroto Santiago — Ten. Cel. PM, Secretario Adjunto de Administracao Sistematica (gabsaas@sesp.mt.gov.br).

**STATUS: E-MAIL ENVIADO em 09/11/2026.** Foram anexados a proposta (6 p.), o TCLE (10 p.) e a documentacao tecnica do PubliCopilot (31 p.). **O Protocolo de Avaliacao com Especialistas (6 p.) NAO foi enviado** — e necessario encaminha-lo em mensagem de complementacao (texto pronto em `Tese/apendices/REGISTRO_SESP-MT.md`, Secao 4).

**Registro completo do envio:** `Tese/apendices/REGISTRO_SESP-MT.md` (identificacao do contato, anexos e situacao, integra do e-mail enviado, texto da complementacao pendente, correcoes aplicadas, base legal da LGPD e checklist de proximos passos).

**Entregaveis:** `Tese/apendices/`

| Arquivo | Descricao |
|---|---|
| `tcle_sesp_mt.html` | **FONTE UNICA do TCLE** — versao web (visual academico, imprime em A4) |
| `TCLE_SESP-MT.docx` | TCLE — 10 pag., TNR 12, corpo 1,5, margens ABNT, campos de assinatura |
| `TCLE_SESP-MT.pdf` | TCLE — gerado do DOCX via Word (10 pag.) |
| `proposta_sesp_mt.html` | **FONTE UNICA da proposta** |
| `Proposta_Colaboracao_SESP-MT.docx` | Proposta de oficio de colaboracao — 5 pag. |
| `Proposta_Colaboracao_SESP-MT.pdf` | Proposta — gerada do DOCX via Word (5 pag.) |
| `gerar_tcle_docx.py` | Script gerador do TCLE (python-docx + BeautifulSoup) |
| `gerar_proposta_docx.py` | Script gerador da proposta (python-docx + BeautifulSoup) |
| `gerar_protocolo_docx.py` | Script gerador do protocolo (markdown -> DOCX) |
| `Protocolo_Avaliacao_Especialistas.docx` / `.pdf` | Apêndice A — Protocolo de Avaliação com Especialistas (6 p.) |
| `Produto_tecnologico_Publicopilot_v3-3.pdf` | Entregável 3 — documentação técnica do PubliCopilot v3.3 (31 p., gerado do HTML por Chromium headless) |

**Pendencias resolvidas (09/11/2026):**
- **Endereco institucional da Fucape** preenchido com o endereco oficial: **Av. Fernando Ferrari, 1358, Boa Vista, Vitoria/ES, CEP 29075-505** (fonte: site institucional). O placeholder "[Preencher o endereco institucional...]" foi removido do TCLE.
- **CEP:** o rodape do TCLE nao contem mais placeholder de protocolo. O texto passou a declarar o estado real do processo (protocolo submetido ao CEP; coleta so apos a formalizacao da aprovacao; numero de protocolo informado aos participantes e a SESP/MT apos a aprovacao), que e eticamente defensavel e nao promete o que ainda nao existe.
- **Higiene de caracteres CJK:** varredura de todo o repositorio (regex `[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]`). Corrigidas **32 corrupcoes** em texto portugues (fragmentos CJK isolados inseridos no meio de frases) em: `novo.imp.md`, `remediacao_tese.md`, `Tese/artigos_tese/01-.../fichamento_bibliografico.md` (3), `Copiloto/modulo_avaliacao/index.html` (3), `Copiloto/modulo_geracao/index.html` (3), `Artigos/16-.../gerar_artigo.py`, `Artigos/22-.../artigo_22.html`, `Artigos 2026/arquivos.md/documentacao.md`, `Artigos 2026/arquivos.md/pesquisa.md`, `Artigos 2026/unique_v2_paragraphs.txt`, `Artigos 2026/Prontos-Submissao/HTML_Convertidos/Paradoxo_Produtividade_IA.html`, `Artigos 2026/Prontos-Submissao/HTML_Corrigido/Paradoxo_Produtividade_IA.html`, `ThePapperAI/papers/framework-compliance-ia-blockchain/04-secoes/01-titulo.md`, `ThePapperAI/papers/paper-algoritmica-ia-blockchain-compras-publicas/` (8 arquivos), `ThePapperAI/papers/paradoxo-produtividade-ia/` (5 arquivos).
- **Legitimos mantidos** (nao sao corrupcao): referencias a artigos em chines nas bases de dados brutas (`Base_de_Dados_e_APIs/Raw_Data/`, `Artigos_Bolsa_ICTI/Base_AI_Coding/dados/corpus.csv`, `base_completa.csv`), o codigo do MiroFish (`Artigos_Bolsa_ICTI/Comunidade_Preditiva/mirofish/` — projeto bilíngue com `locales/zh.json` e `README-ZH.md`), e o `Whitepapper` (idioma de origem dos textos de origem).
- **Verificacao final:** os 4 PDFs da pasta `Tese/apendices/` conferidos por extracao de texto — CJK = 0 e nenhum placeholder de preenchimento pendente.

**Arquitetura de fonte unica (09/11/2026):** o texto vive **apenas no HTML**. Os scripts DOCX apenas *renderizam* o HTML (parse com BeautifulSoup), portanto DOCX e HTML nao podem divergir. Para alterar a redacao, edite o `.html` e regenere com `python gerar_tcle_docx.py` / `python gerar_proposta_docx.py`.

**Escopo do TCLE:** participacao de servidores da SESP/MT na sessao guiada + questionario TAM (15 itens Likert, 5 dimensoes). 11 secoes + Anexo I (questionario e ficha de sessao). Base etica: Resolucoes CNS 466/2012 e 510/2016 + Lei 13.709/2018 (LGPD).

**Revisao de portugues (09/11/2026, 3a rodada).** Revisao integral dos dois documentos e do e-mail, com correcao de: "pregoao" -> "pregao"; "A nominação" -> "A mencao ao nome"; "findando entao a sua eliminacao" -> "e, decorrido esse prazo, serao eliminados"; "restricao de uso ao perimetro" -> "ao ambito"; "Preencha as notas" -> "Atribua notas"; "encarregado de dados (DPO)" -> "Contato para protecao de dados" (o pesquisador nao e DPO formal); "de desempenho registrado de acuracia de" -> "com acuracia registrada de"; "editais de tecnologia complexos" -> "editais complexos de tecnologia"; "treinado sobre objetos de" -> "sobre os objetos de"; "cessao ... dedicada pela SESP/MT" -> "por parte da SESP/MT"; "Tenente Cel. PM" -> "Tenente-Coronel PM"; "Excelentissimo Senhor" + "Vossa Senhoria" (tratamento incoerente) -> "Senhor Secretario Adjunto" + "Vossa Senhoria"; "A publicacao de resultados sera apresentada" (concordancia) -> "Os resultados serao publicados"; "que a ferramenta nao abordou e deveria focar" -> "que a ferramenta nao contemplou e que deveria ser considerada"; C3 do questionario reescrito. **Base legal da LGPD corrigida:** dados de identificacao e de pesquisa passam a ter "Consentimento (art. 7o, I)" (antes citavam "execucao de contrato"); dados anonimizados passam a citar o **art. 12** (antes art. 11, II, "c", que so se aplica a dados sensiveis); registros tecnicos ficam em "Legitimo interesse (art. 7o, IX)" (removida a citacao indevida do art. 11, II, f). Formas de tratamento inclusivas restauradas no TCLE ("convidado(a)", "informado(a)", "submetido(a)"). Cronograma da proposta passou a ser contado **a partir da aprovacao etica** (antes dizia "Semana 1: aprovacao no CEP", prazo irreal).

**Revisao de escrita e formatacao (09/11/2026, 2a rodada).** Varredura integral dos dois documentos contra o PDF renderizado, com correcoes de:
- *Justificacao*: alinhamento agora **explicito** em cada paragrafo do DOCX (antes dependia de heranca do estilo `Normal`); no HTML, regra global `p, li, td, th { text-align: justify }`.
- *Erros de escrita*: "aSecretaria" (espaco faltando), "constatação empírica empírica" (duplicacao), "efeitos potentials", "desconforto ao participantes", "Explicitação" apos ponto e virgula, "ferramenta,abrangendo", "sessão or de infraestrutura", "anuais organização de equipe dedicated", "Bearão"/"opportuno" com maiuscula indevida, "adivulgaçãoicação", "aformalização", "Recrutamento por convite individual e nominal; declaração" (virgula), "administração Sistêmica" (cargo real: "Administração Sistêmica"), "Secretária de Estado" (feminino incorreto para o orgao).
- *Erro factual*: "Lei nº 18.202/2021 (LEIA)" — numero inexistente; substituido por **Lei nº 14.133/2021**, **LC nº 182/2021** e **Lei nº 13.709/2018**, alinhado ao `xai_explainer.py`.
- *Endereco*: Fucape e em **Vitoria/ES** (nao Belo Horizonte); rodape do TCLE deixado com placeholder a preencher.
- *Layout*: `colspan` das linhas de dimensao da escala Likert aplicado via `w:gridSpan` (antes as linhas sumiam); bloco de assinaturas em pagina propria, em tabela de 2 colunas (antes as colunas se fundiam); larguras de coluna explicitas (`data-widths` no HTML); paragrafo do DPO reestruturado (o e-mail longo inquebravel causava esticamento de linha na justificacao).
- *Numeros*: 92,62% / 93,10% / 31,27% / 2,48% / 100.000 / 15.000 / 16 conjuntos / 11 variaveis conferidos contra as metricas canonicas de producao.

**Decisoes de projeto aplicadas no TCLE:**
- 6 itens de consentimento **granulares** (Item 1 obrigatorio; Itens 2-6 opcionais): gravacao de audio, submissao de minutas institucionais, identificacao nominal, divulgacao do relatorio a SESP/MT e segunda sessao de uso assistido.
- **Anonimizacao em dois niveis**: folha de assinatura + lista de controle separadas do banco analitico (codigos P01...); lista nunca digitalizada nem em nuvem.
- **Nominação da SESP/MT** so mediante autorizacao expressa da instituicao, em documento apartado.
- **Telemetria da plataforma disclosed** como categoria autonoma na Tabela 2 (Firestore: data/hora, duracao, IP, user-agent), com ressalva de que e gerada independentemente do TCLE.
- **Risco de coerção hierarquica**addressado explicitamente (recrutamento nominal; declaracao de ausencia de efeito funcional; possibilidade de participacao anonima).
- Relatorio tecnico entregue a SESP/MT e a cada participante **antes** de qualquer divulgacao externa.
- Retencao: 5 anos apos a defesa; anonimizados preservados para reprodutibilidade.

**PENDENCIAS:**
- **CEP:** protocolo + TCLE precisam de submissao ao CEP da Fucape antes de qualquer coleta (numero do protocolo a inserir no rodape do TCLE).
- **Endereco institucional da Fucape** em Vitoria/ES a completar no rodape do TCLE.
- **Proposta:** adequar ao formato de oficio da SESP/MT (papel timbrado, numero do processo) e anexar institucional.
- **Instrumento institucional:** TCLE cobre o servidor individual; a **autorizacao institucional** (acesso a dados, uso da marca, nao vinculacao) exige instrumento proprio (termo de convenio/colaboracao) a ser redigido com a priaoria da SESP/MT.

---

> Artigos derivados da tese (nao os tres entregaveis que a compoem).

### RPPI — Revista Brasileira de Politicas Publicas e Internacionais (Qualis A4)

- **Dossie/tema:** Politicas Publicas, Gestao Publica e Relacoes Internacionais.
- **Escopo:** recebe **artigos, resenhas e notas de pesquisa** que abordem as diversas faces dos estudos em Politicas Publicas, Gestao Publica, Relacoes Internacionais e relatos de outras pesquisas que dialoguem com esses grandes temas.
- **Prazo:** submissoes ate **20/11/2026** concorrem ao **1o numero de 2027 (1o quadrimestre)**.
- **Link:** https://periodicos.ufpb.br/index.php/rppi/announcement/view/1189
- **Editor-chefe:** Cristiano Correa. Dossie: Adriana Marinho e Nilvane Fernandes.
- **Licenca:** CC BY 4.0.
- **Indexacao:** Latindex, ERIH PLUS, WorldCat, BASE, Portal de Periodicos CAPES, Google Scholar, DOAJ, LIVRE, EZB e Spell.
- **Artigo escolhido:** "Design Science Research na Contabilidade Publica: mapeamento de artefatos, tipologias de contribuicao e lacunas para a governanca algoritmica" (Renato de Oliveira Rosa; Olavo Venturim Caldas), apresentado no VIII ENAFEI (28-30/10/2026).
- **Arquivo de trabalho:** `artigos_congressos/Enafei/Artigo - DESIGN SCIENCE RESEARCH NA CONTABILIDADE PÚBLICA.pdf` (20 p.); versao HTML com 31 refs em `artigos_congressos/BTCongress/Artigo17-DSR-Contabilidade-Publica/artigo_17.html`.
- **Aderencia:** o artigo trata de gestao publica, contratacoes publicas, e-government e GovTech — dentro do escopo da RPPI. Ajustar a moldura para "politicas publicas/gestao publica" no titulo, resumo e introducao.
- **Checklist de submissao:** adaptar ao template e as normas da RPPI; garantir anonimato (avaliacao cega); resumo e palavras-chave em PT e EN; revisar as 31 referencias e as figuras; confirmar a politica de ineditismo (o artigo foi apresentado em evento, mas nao publicado em periodico); submeter pelo OJS ate 20/11/2026.
- **Manuscrito preparado em 02/11/2026:** `artigos_congressos/Enafei/RPPI_2027_DSR_Contabilidade_Publica.docx` (6.022 palavras; 5 tabelas; 31 referencias; anonimizado; Times New Roman 12, corpo em espaco duplo, resumo/abstract/tabelas em espaco simples, margens 3/2 cm, paginacao no canto superior direito) e `METADADOS_RPPI.md` (titulo PT/EN, resumo, abstract, palavras-chave, autores e checklist). Revisao de escrita concluida: sem travessoes, sem adjetivacao avaliativa, conectivos variados e tabelas compactas. PDF de conferencia em `RPPI_2027_DSR_Contabilidade_Publica.pdf` (22 paginas).
- **Submissao realizada em 02/11/2026:** RPPI, secao ARTIGOS, idioma Portugues, **submissao 82508** (https://periodicos.ufpb.br/index.php/rppi/authorDashboard/submission/82508). Status: aguardando parecer editorial. Confirmacao por e-mail de `periodicos@avisos.ufpb.br` em 02/11/2026, 15:03 (Prof. Dr. Cristiano Correa, editor-chefe). Apos eventual aceite, providenciar a traducao integral para ingles ou espanhol.

### Segunda revista

- A mensagem menciona duas revistas, mas apenas a RPPI foi informada. Registrar aqui quando a segunda for definida.

---

## DECISAO EDITORIAL (02/11/2026)

- **Titulo do Artigo 2 mantido:** "Desenvolvimento de um Copiloto Algoritmico Baseado em Inteligencia Artificial Explicavel para Apoio a Decisao em Compras Publicas Complexas".
- **Titulo da tese mantido:** "Copiloto Algoritmico para Compras Publicas Complexas: um artefato de apoio a decisao para reducao de assimetrias na contratacao de inovacao e sustentabilidade".
- **Modelo:** 3 entregaveis. O `tese_draft.html` permanece como sintese integradora; os artigos completos seguem como entregaveis separados (Artigo 1, Artigo 2 e Produto), sem duplicacao integral no corpo da tese.
- **Proximo passo:** gerar o PDF da tese, revisar a paginacao e depositar para a qualificacao.
