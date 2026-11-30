# Roteiro para Screencast de Defesa

**Duracao:** 2-3 minutos
**Formato:** Gravacao de tela com narracao (OBS Studio / Loom)

---

## Cena 1: Abertura (20 seg)

**[Tela: Home do Copiloto Algoritmico - app.py]**

"Este e o Copiloto Algoritmico, o produto da minha tese de doutorado na Fucape Business School. 
E uma ferramenta de IA Explicavel que ajuda pregoeiros e gestores publicos a estruturar 
Compras Complexas - contratacoes de tecnologia, inovacao e sustentabilidade."

**[Mouse destaca os numeros na Home]**
- 614.281 contratos PNCP
- 8.059 compras complexas
- 99.13% acuracia (Random Forest)
- Modelos ML carregados: ON

"A ferramenta e treinada em dados reais do Portal Nacional de Contratacoes Publicas 
e utiliza tres motores de inteligencia artificial."

**[Mouse desce para secao 'Como funciona (XAI)']**
"TF-IDF + Isolation Forest para detectar anomalias, Random Forest para prever riscos, 
e SHAP Values para explicar cada decisao - garantindo transparencia e accountability."

---

## Cena 2: Modulo de Avaliacao (60 seg)

**[Navega para Modulo de Avaliacao]**

"Aqui o gestor cola o texto da minuta do edital. Vou usar um exemplo de edital de TI."

**[Clica em 'Carregar exemplo > Edital de TI']**

"O texto e processado em tempo real. O sistema identifica:"
- **[Mouse aponta]** Clausulas encontradas (objeto, fundamentacao, criterio, vigencia, etc.)
- **[Mouse aponta]** Lacunas detectadas - garantia, confidencialidade, SLA, propriedade intelectual
- **[Mouse aponta]** Score de conformidade: X%
- **[Mouse aponta]** Predicao Random Forest: risco ALTO/MEDIO/BAIXO
- **[Mouse aponta]** Anomalia Isolation Forest: SIM/NAO

"O diferencial e o grafico SHAP, que mostra exatamente quais caracteristicas do texto 
mais contribuiram para o score de risco. Nao e uma caixa preta."

**[Mouse destaca o grafico de barras SHAP]**

"O sistema tambem gera recomendacoes especificas com fundamento juridico e academico. 
Cada lacuna tem uma sugestao de correcao baseada na Lei 14.133/2021, na LGPD 
e na teoria economica dos custos de transacao."

---

## Cena 3: Modulo de Geracao (45 seg)

**[Navega para Modulo de Geracao]**

"O segundo modulo ajuda a criar editais do zero. O gestor preenche:"
- Orgao licitante, UASG, modalidade
- Tipo de contratacao (TI, Inovacao, Sustentabilidade)
- Valor, vigencia, objeto

**[Clica em 'Gerar Edital']**

"O sistema gera uma minuta completa com todas as clausulas necessarias, 
cada uma com justificativa XAI explicando o porque daquela clausula existir, 
baseada em teoria economica e na legislacao vigente."

**[Mouse destaca justificativas XAI]**

"A minuta pode ser baixada como arquivo .txt."

---

## Cena 4: Uso institucional e limites (30 seg)

**[Volta para Home, mouse destaca o aviso de uso responsável]**

"O Copiloto é um apoio à decisão: ele não substitui o parecer jurídico nem a autoridade do gestor. O uso é institucional, com autenticação, trilha de auditoria e revisão humana obrigatória."

**[Mouse destaca a documentação técnica]**

"A documentação, o código-fonte e o protocolo de avaliação com especialistas estão disponíveis no repositório."

## Cena 5: Encerramento (15 seg)

**[Volta para Home]**

"Copiloto Algoritmico. Design Science Research aplicada a Compras Publicas Complexas. 
Doutorado em Administração e Contabilidade - Fucape Business School. Orientador: Prof. Dr. Olavo Venturim Caldas."

**[Tela final com URL do GitHub e link do Streamlit]**
