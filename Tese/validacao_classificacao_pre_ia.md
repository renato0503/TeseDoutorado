# Validação da classificação temática — pré-anotação assistida

**Amostra:** 400 objetos (200 marcados e 200 não marcados).
**Anotação:** pré-anotação assistida por IA, com rubrica temática e de complexidade. Não substitui a anotação humana independente.

## Métricas do dicionário contra a pré-anotação de tema (ponderadas pela população)

O dicionário é o teste; a pré-anotação é a referência. A ponderação reconstrói a população estratificada (200 casos marcados e 200 não marcados).

- População: 7,359 marcados e 573,859 não marcados.
- Contagens amostrais: TP=148, FP=52, FN=12, TN=188.
- Matriz ponderada: TP=5445.66, FP=1913.34, FN=34431.54, TN=539427.46.
- Precisão: **74.00%**; revocação: **13.66%**; F1: **23.06%**; acurácia: 93.75%.
- Casos usados: 400; indeterminados: 0.

## Complexidade versus marcação temática (ponderada)

- Contagens amostrais: TP=124, FP=76, FN=10, TN=190.
- Precisão: 62.00%; revocação: 13.72%; F1: 22.47%.

## Exemplos de discordância

### Marcados pelo dicionário, sem tema na pré-anotação
- Caso 5: PRESTAÇÃO DE SERVIÇOS TÉCNICOS ESPECIALIZADOS DE PESQUISA E ACONSELHAMENTO IMPARCIAL EM TECNOLOGIA DA INFORMAÇÃO, NA FORMA DE ASSINATURAS PARA ACESSO A BASES DE CONHECIMENTO, BEM C — Tema: sem termos de inovação/tecnologia/sustentabilidade. Complexidade: indícios: pesquisa.
- Caso 19: 1.1.O objeto da presente licitação é a CONTRATAÇÃO DE EMPRESA ESPECIALIZADA NA PRESTAÇÃO DE SERVIÇO SISTEMATIZADO DE PAGAMENTO DE BENEFÍCIOS SOCIAIS, MEDIANTE ADMINISTRAÇÃO, GERENC — Tema: sem termos de inovação/tecnologia/sustentabilidade. Complexidade: sem indícios de solução sob medida, integração ou incerteza técnica.
- Caso 21: Contratação de empresa para fornecimento de vassouras de material reciclável,
polietileno tereftalato, ou pet, número de 05, para atender a demanda da Secretaria Municipal de
Meio  — Tema: sem termos de inovação/tecnologia/sustentabilidade. Complexidade: indícios: desenvolvimento.
- Caso 25: Contratação da empresa INCLUTOPIA, devidamente registrada sob o CNPJ nº 32.337.256/0001-85, para a realização de uma palestra sobre Educação Especial, com o tema “Estratégias e prá — Tema: sem termos de inovação/tecnologia/sustentabilidade. Complexidade: sem indícios de solução sob medida, integração ou incerteza técnica.
- Caso 34: CONTRATAÇÃO DE SERVIÇOS DE ALMOXARIFADO VIRTUAL, A FIM DE ATENDER ÀS NECESSIDADES DO INSTITUTO FEDERAL DE EDUCAÇÃO, CIÊNCIA E TECNOLOGIA DE SÃO PAULO - IFSP — Tema: sem termos de inovação/tecnologia/sustentabilidade. Complexidade: sem indícios de solução sob medida, integração ou incerteza técnica.

### Não marcados pelo dicionário, com tema na pré-anotação
- Caso 12: PRESTAÇÃO DE SERVIÇOS NO SUPORTE TECNICO NA INSTRUMENTALIZAÇÃO DOS RECURSOS DA LEI PAULO GUSTAVO EM MANUTENÇÃO AOS TRABALHOS DA SECRETARIA DE EDUCAÇÃO E CULTURA DESTE MUNICIPIO DE  — Tema: termos: suporte tecnico. Complexidade: indícios: manutencao, suporte.
- Caso 67: Aquisição de medicamentos pertencentes ao Elenco Básico da Secretaria da Saúde e do Hospital Municipal São José, para atendimento dos usuários do Sistema Único de Saúde do Municípi — Tema: termos: sistema. Complexidade: sem indícios de solução sob medida, integração ou incerteza técnica.
- Caso 70: CONTRATAÇÃO DE EMPRESA COM O OBJETIVO DE FORNECER TELEFONIA FIXA  TEL F678-4522  DO ESF-III, CONF. COMPROVANTE ANEXO. — Tema: termos: telefonia. Complexidade: sem indícios de solução sob medida, integração ou incerteza técnica.
- Caso 82: A Secretaria de Obras e Servicos Publicos informa que o caminhao IJQ 1480 esta trabalhando no auxilio para desobstrucao e recuperacao de vias  vias estas que foram interrompidas po — Tema: termos: rede. Complexidade: sem indícios de solução sob medida, integração ou incerteza técnica.
- Caso 100: AQUISIÇÃO DE LICENÇAS DE UTILIZAÇÃO DE PLATAFORMA DE REUNIÕES CORPARATIVAS (VIDEOCONFERÊNCIA) E TROCA DE MENSAGENS (TEXTO, ÁUDIO E IMAGENS), ESTINADAS AO USO DAS DIVERSAS DIVISÕES  — Tema: termos: plataforma. Complexidade: sem indícios de solução sob medida, integração ou incerteza técnica.

## Limitação

A pré-anotação usa a mesma família de termos que orienta o dicionário e, por isso, tende a favorecer a concordância. Os números servem para triagem e revisão, não como validação humana definitiva. A ficha cega original permanece disponível para anotação independente.