# Registro da revisão de formatação, verificação e acabamento — 02/12/2026

**Arquivo revisado:** `Tese/tese_draft.html` (e PDF `Tese/tese_draft.pdf`)
**Backup:** `Tese/_backups/tese_draft_2026-12-02_0853.html`
**Escopo:** formatação, consistência e correção textual. Não houve reestimação de modelos, alteração de números nem reescrita de argumentos.
**Totais:** PDF com **129 páginas**; pré-textual **i–xi** mais capa sem número (12 páginas); corpo **1–117**.
**Referências do corpo (páginas):** 34, 74, 107 e 112.
**HTMLs avulsos:** resincronizados com `python scripts/sincronizar_artigos_tese.py`.

---

## Bloco A — Resíduos da troca automática de anglicismos

| Local | Antes | Depois | Motivo |
|---|---|---|---|
| Artigo 2, matriz de confusão | O revocação é de 50,12% | A revocação é de 50,12% | Concordância (feminino) |
| Artigo 2, limiar (2 ocorrências) | aumentam o revocação | aumentam a revocação | Concordância (feminino) |
| Produto, métricas v3.4 | calculadas no amostra de teste | calculadas na amostra de teste | Concordância (feminino) |
| Artigo 2, 4.4.1 | interpretar o lista de verificação | interpretar a lista de verificação | Concordância (feminino) |
| Produto, stack | simplifica o implantação | simplifica a implantação | Concordância (feminino) |
| Artigo 2, Figura 17 | recall de 8,9% | revocação de 8,9% | Anglicismo (tabela de 01/12) |
| Produto, Tabela 12 | Implantação não efetuado | Implantação não efetuada | Concordância do particípio |
| Produto, arquitetura | inicia no browser | inicia no navegador | Anglicismo evitável |
| Produto, dependências | introduzir breaking changes | introduzir mudanças incompatíveis | Anglicismo evitável |
| Produto, arquitetura (2×) | custom claim | declaração personalizada | Anglicismo (tabela de 01/12) |
| Produto, módulo de avaliação | (textarea ou upload) | (área de texto ou envio de arquivo) | Anglicismo evitável |
| Artigo 2, Figura 17 | o trade-off entre cobertura | a relação de compromisso entre cobertura | Anglicismo evitável |
| Produto, Tabela 1 | performance e implantação estático | desempenho e implantação estática | Anglicismo e concordância |

Varredura de concordância com a lista de `REVISAO_LINGUISTICA.md`: nenhuma outra ocorrência de artigo masculino antes dos termos femininos (lista de verificação, revocação, implantação, governança, responsabilização, situação, interface, amostra de teste, simulação) nem de artigo feminino antes dos masculinos (escore, fluxo, arcabouço, roteiro, servidor, modelo). A única duplicação de palavras (`Variáveis Variáveis`) é o título “5.2 Configuração e Variáveis” seguido do parágrafo “Variáveis de ambiente…”, sem erro.

---

## Bloco B — Pontuação, conectivos, adjetivação e afirmações

### Travessões e pontuação

| Local | Antes | Depois | Motivo |
|---|---|---|---|
| Artigo 1, 3.6 | no extrato — contratos maiores, … unidades —, não uma taxa | no extrato (contratos maiores, … unidades), não uma taxa | Remoção de travessão (norma de estilo) |

Nenhum travessão (—) permanece no documento. Os traços “–” de títulos (“Figura N – …”) e os intervalos (2021–2025, [1,127–1,988]) foram preservados. Não restou o padrão de dois-pontos em par.

### Conectivos repetidos (trabalho parágrafo a parágrafo)

| Local | Antes | Depois |
|---|---|---|
| Cap. 2, Estado Empreendedor | Nessa relação, essa visão alinha-se | Nesse sentido, essa visão alinha-se |
| Produto, arquitetura | Nessa relação, essa separação elimina | Assim, essa separação elimina |
| Produto, dependências | Nessa relação, essa matriz funciona | Na prática, essa matriz funciona |
| Artigo 2, SHAP | Nessa relação, esse resultado é consistente | Nesse sentido, esse resultado é consistente |
| Produto, variáveis de ambiente | Nessa relação, essa prática reduz | Com isso, essa prática reduz |
| Produto, RBAC | Nessa relação, essa simplicidade é intencional | Aqui, essa simplicidade é intencional |
| Artigo 2, contrafactuais | Nessa relação, esses modelos não são genéricos | De fato, esses modelos não são genéricos |
| Cap. 1, assimetria | A partir desse ponto, essa assimetria motiva | Diante disso, essa assimetria motiva |
| Artigo 2, Figura 5 | A partir desse ponto, isso é consistente | Nesse sentido, isso é consistente |
| Artigo 2, teste temporal | A partir desse ponto, isso reforça a necessidade | Esse resultado reforça a necessidade |
| Produto, expressões regulares | A partir desse ponto, esses padrões foram derivados | Na construção do artefato, esses padrões foram derivados |
| Produto, perfis | A partir desse ponto, essa estrutura evita | Com isso, essa estrutura evita |
| Artigo 1, aumentos de valor | Nesse contexto, houve 17 aumentos | Houve, ainda, 17 aumentos |
| Artigo 2, avaliação independente | Nesse contexto, os conjuntos foram separados | Na avaliação, os conjuntos foram separados |
| Artigo 2, waterfall | Ainda sobre esse aspecto, os valores das variáveis | Note-se que os valores das variáveis |
| Artigo 2, estágios | Ainda sobre esse aspecto, os estágios 3 e 4 | Nesse fluxo, os estágios 3 e 4 |
| Apêndice A | Ainda sobre esse aspecto, uma etapa | Além da utilidade percebida, uma etapa |
| Artigo 1, orçamento proxy | A esse respeito, os 10 maiores órgãos | Nessa distribuição, os 10 maiores órgãos |
| Artigo 2, abertura | A esse respeito, os experimentos retrospectivos usam | Os experimentos retrospectivos, por sua vez, usam |
| Artigo 2, limitação | A esse respeito, os exemplos disponíveis | Por isso, os exemplos disponíveis |
| Produto, alvo | A esse respeito, contratos com valorGlobal | Assim, contratos com valorGlobal |
| Artigo 1, Gini | Nesse ponto, os 10 maiores fornecedores | Nessa concentração, os 10 maiores fornecedores |

O parágrafo de “Verificação documental” (Artigo 2), que concentrava quatro conectivos mecânicos e o erro “o lista”, foi reescrito parágrafo a parágrafo: “Um termo… foi sinalizado. Já um edital… alcançou… Um texto sem marcadores, por sua vez, foi classificado… Por fim, esses testes verificam…”. Não há conectivo igual em três parágrafos seguidos. “Além disso” foi mantido nas cinco ocorrências em que expressa adição.

### Adjetivação e afirmações

| Local | Antes | Depois | Motivo |
|---|---|---|---|
| Artigo 1, Tabela 3 | indica desigualdade extrema | indica alta concentração do valor contratado | Troca de juízo por descrição do indicador |
| Artigo 1, Tabela 2 | A distância extrema entre mediana | A distância entre mediana | Remoção de adjetivo sem medida |
| Artigo 2, contrafactuais | O exemplo mais dramático é a vigência | Um exemplo é a vigência | Remoção de adjetivação |
| Artigo 2, contrafactuais | garantindo que o efeito simulado seja estatisticamente plausível | de modo que o efeito simulado reflita a variação prevista pelo modelo | Troca de garantia por associação ao modelo |
| Artigo 1, teste LR | O teste de razão de verossimilhança confirma que | O teste de razão de verossimilhança indica que | Atenuação de “confirma” |
| Artigo 1, 4.6 | confirmando que a marcação permanece associada | indicando que a marcação permanece associada | Atenuação de “confirma” |
| Artigo 2, conclusões | A ferramenta demonstra viabilidade técnica | A ferramenta evidencia viabilidade técnica | Atenuação de “demonstra” |
| Quadro 1 (cap. 2) | garantindo rastreabilidade dos construtos | permitindo rastrear os construtos | Troca de garantia por possibilidade |

Mantiveram-se termos com medida que os sustenta (por exemplo, “alta concentração” com Gini 0,982 e top 10 em 65,5%) e a garantia técnica da regra do Firestore, que não é afirmação empírica.

---

## Bloco C — Formatação Fucape e elementos editoriais

### Imagens sem `alt`

As 11 imagens que estavam sem `alt` (Artigo 2) receberam descrição curta baseada na legenda: Figura 2 (acurácia e F1), Figura 3 (definições de desfecho), Figura 5 (probabilidade por anomalia, vigência e valor), Figura 6 (importância Gini e SHAP), Figura 7 (ROC), Figura 8 (matriz de confusão), Figura 9 (precisão e revocação), Figura 10 (distribuição SHAP), Figura 11 (atribuições SHAP), Figura 12 (escore por valor e vigência) e Figura 13 (calibração). Todas as 25 imagens passam a ter `alt`.

### Legendas, fontes e numeração

- Todas as 32 tabelas/quadros e as 36 legendas de figura têm título numerado acima e “Fonte:” abaixo. Nenhuma nota ficou fora do bloco de fonte ou de nota (`.visual-source` e `.visual-note`).
- Sequências conferidas por artigo, sem saltos nem duplicatas: Artigo 1 (Figuras 1–7; Tabelas 1, A1, 2–8), Artigo 2 (Figuras 1–17; Tabelas 1, 2, 3a, 3b, 4–6), Artigo 3 (Figuras 1–12; Tabelas 1–12; Quadro 1), capítulos 1, 2 e 6 (Quadro 1 no cap. 2; Quadro 2 no cap. 6). A “Tabela A1” é apêndice do Artigo 1 e está identificada como tal.
- Citações no texto apontam para o elemento do mesmo artigo. Elementos que estavam sem qualquer citação no texto receberam chamada: Tabela A1 (“A Tabela A1 detalha o recorte por ano contratual”), Tabela 7 do Artigo 1 (“A Tabela 7 compara os registros com e sem marcação temática…”) e Figuras 14–16 do Artigo 2 (“As Figuras 14 a 16 apresentam o desempenho…”).
- Listas pré-textuais: os 68 `lista-item` coincidem exatamente com as legendas reais e os `href` apontam para os `id` existentes.

### Sumário e caixa dos títulos

Regra adotada: seção primária em MAIÚSCULAS; seções secundárias (h3/h4) em caixa de frase, preservando nomes próprios, siglas e conceitos nomeados (Design Science Research, Isolation Forest, Random Forest, SHAP, XAI, NLP, RBAC, Estado Empreendedor). Foram normalizados 44 títulos h3/h4 e 6 entradas do sumário (1.1–1.4 e 2.1–2.4). Exemplos: “2.1 Compras Complexas E O Estado Empreendedor” → “2.1 Compras complexas e o Estado Empreendedor”; “3.1 Delineamento E Dados” → “3.1 Delineamento e dados”; “5.1 PRINCÍPIOS DE DESIGN PARA XAI NO SETOR PÚBLICO” → “5.1 Princípios de design para XAI no setor público”; “6.3 Pesquisas Futuras” → “6.3 Pesquisas futuras”.

As linhas condensadas do sumário que resumem as seções internas dos artigos (“3.1 Introdução; 3.2 Referencial Teórico; …”) foram mantidas como resumo editorial, pois não correspondem a um h3 específico do corpo. Registra-se para decisão do autor se devem ser convertidas em caixa de frase.

### Palavras-chave em inglês (Artigo 1)

“Problema do comprador fraco” → “Weak buyer problem” na linha de `Keywords`.

### Citações (forma APA)

| Antes | Depois | Motivo |
|---|---|---|
| Jensen &amp; Meckling (1976) (2×) | Jensen e Meckling (1976) | Narrativa usa “e”; “&” é para parênteses |
| Liu, Ting &amp; Zhou (2008) | Liu et al. (2008) | Narrativa com 3+ autores usa et al. |
| (Liu, Ting &amp; Zhou, 2008) | (Liu et al., 2008) | Parentética com 3+ autores usa et al. |
| (Zuiderwijk, Chen &amp; Salem, 2021) | (Zuiderwijk et al., 2021) | Idem |

Não há “et al” sem ponto, nem “Autor e Autor” dentro de parênteses. A ordem dos autores nas citações múltiplas foi conferida por amostragem e não foi alterada.

### Referências

- Itálico do volume aplicado no padrão APA: 97 entradas no formato periódico, volume(fascículo); 23 no formato volume, páginas; 15 no formato volume. O nome do periódico já estava em itálico.
- Todos os DOIs presentes usam `https://doi.org/…`; não há prefixo “doi:”. Entradas encerradas por DOI dispensam ponto final, conforme APA 7.
- Verificação de união: a lista geral (79 entradas) contém as obras das três listas e dos capítulos 1, 2 e 6. Não há citação do corpo sem referência correspondente; os únicos itens sem entrada bibliográfica são o PNCP (2026), usado como fonte de dados, e as leis e a documentação do Firebase, citadas por número/nome.

---

## Bloco D — Paginação e PDF

- `scripts/recalcular_paginas_sumario.py` foi copiado da pasta temporária para `scripts/`.
- Ciclo executado duas vezes até estabilizar. Resultado: **129 páginas**, corpo começando na página 13 do PDF, referências do corpo em 34, 74, 107 e 112, zero itens de sumário/lista sem mapeamento.
- Conferência visual por renderização: capa sem número; folha de rosto em “i”; sumário em “xi”; corpo em arábicos a partir de “1 INTRODUÇÃO GERAL”; Figura 6 (p. 30 do corpo), Figura 17 (p. 69), arquitetura do produto (p. 79–80), referências e apêndices (p. 117) com legenda, fonte e nota no lugar e figuras legíveis.
- A re-medição de espaços livres (>120 pt) está em `AUDITORIA_PAGINACAO.md`; todos os vazios correspondem a elementos preservados ou a quebras de seção.

---

## Pendentes resolvidos em 02/12/2026

| Item | Resolução |
|---|---|
| Figuras do Artigo 3 (1–3 e 8–12), Figura 17 do Artigo 2 e Tabelas 1, 2 e 7 do Artigo 3 eram citadas depois do elemento | O elemento foi movido para imediatamente depois do parágrafo que o cita, de modo que a chamada antecede a figura/tabela. Os `id` e as listas pré-textuais foram preservados. |
| Figuras 4–7 do Artigo 3 não tinham chamada no texto | Inserida a chamada “As Figuras 4 a 7 apresentam as curvas ROC, a matriz de confusão, a distribuição SHAP e a calibração do modelo na amostra de teste.” antes da Figura 4. |
| Tabela 6 do Artigo 2 não tinha chamada no texto | Acrescentada a frase “A Tabela 6 resume esse desempenho sob a capacidade de 50 alertas por mil registros.” ao parágrafo anterior. |
| Referências do Artigo 3 sem citação: Breiman, Liu et al., Lundberg e Lee, Hevner et al., Peffers et al., Barredo Arrieta et al., Wachter et al. | Citadas na primeira menção do método/DSR/XAI/contrafactual no corpo do Artigo 3. |
| Referências do Artigo 3 sem âncora: Akerlof, Jensen e Meckling, Simon, Williamson | Removidas da lista do Artigo 3 (permanecem na lista geral e nos artigos 1 e 2). |
| Artigo 2: Davis e Venkatesh sem citação; Mazzucato (2013) sem citação | Davis (1989) e Venkatesh et al. (2003) citados na menção à avaliação TAM; Mazzucato (2013) removido da lista do Artigo 2 e da lista geral (o capítulo 2 cita 2014 e 2018). |
| Duplicatas entre listas com formatação divergente (Akerlof, Edler, Flynn, Hevner, Liu, Mazzucato 2018) | Harmonizadas para a versão com DOI e aspas consistentes; não restou grupo com variantes. |
| Linhas condensadas do sumário dos artigos | Convertidas para caixa de frase: “Referencial teórico”, “Resultados e discussão”, “Conclusões tecnológicas”, “Visão executiva”, “Limitações e roteiro”. |

### Decisões editoriais mantidas

| Item | Motivo |
|---|---|
| “Stack tecnológico”, “Forest plot”, “SPA”, “waterfall” | Termos técnicos consagrados ou nomes de gráfico/produto; mantidos e justificados. |
| Tabela A1 inserida no meio do Artigo 1 | Rótulo de apêndice preservado; a posição é escolha do autor. |
| Entradas de referência que se dividem entre páginas | Quebra natural de lista; preservada. |

Nenhuma divergência numérica foi encontrada na conferência pontual contra `dados_canonicos.json` (69.404; OR 1,497 [1,127; 1,988]; Gini 0,982; AUC 95,59%; F1 48,59%). Nenhum número foi alterado.

---

## Comandos executados

```powershell
# edições textuais: scripts temporários com contagem exata por substituição
# (backup em Tese/_backups/tese_draft_2026-12-02_0853.html)

python scripts\sincronizar_artigos_tese.py

& "C:\Program Files\Google\Chrome\Application\chrome.exe" `
  --headless=new --disable-gpu --no-sandbox --no-pdf-header-footer `
  --print-to-pdf="D:\Dev\Doutorado\Tese\tese_draft.pdf" `
  "file:///D:/Dev/Doutorado/Tese/tese_draft.html"

python scripts\numerar_pdf.py
python scripts\recalcular_paginas_sumario.py
# repetido até estabilizar (2 ciclos); geração final + numerar após o último recálculo
```

---

## Resumo para o autor

- Corrigidos os resíduos de concordância e os anglicismos residuais (revocação, implantação, lista de verificação, browser, custom claim, upload, trade-off, breaking changes, performance).
- Travessão eliminado; adjetivação (“extrema”, “dramático”) e verbos de garantia (“confirma”, “garante”, “demonstra”) atenuados; conectivos mecânicos redistribuídos e o parágrafo da verificação documental reescrito.
- 11 imagens receberam `alt`; legendas e fontes conferidas; numeração sem saltos; listas pré-textuais idênticas às legendas.
- Títulos secundários padronizados em caixa de frase (44 títulos e 6 entradas do sumário); “Weak buyer problem” no Artigo 1.
- Citações ajustadas à APA; itálico do volume aplicado em 135 entradas; DOIs no formato `https://doi.org/…`.
- Chamadas de figura/tabela antecipadas para antes do elemento; Figuras 4–7 do Artigo 3 e Tabela 6 do Artigo 2 receberam chamada própria; referências sem citação foram citadas ou removidas; duplicatas harmonizadas; lista geral com 79 entradas.
- PDF final: **129 páginas** (corpo 1–117), sumário e listas recalculados.
