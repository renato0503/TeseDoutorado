# Roteiro para montar o questionário no Google Forms

**Formulário:** Questionário de avaliação do PubliCopilot — fase de testes 2026
**Arquivo base:** `questionario_usabilidade_2026.md` / `.docx`
**Público:** SESP-MT, Politec-MT, TJPR e TJRN

---

## 1. Configurações iniciais

1. Abra o Google Forms e crie um formulário em branco.
2. Título: `Questionário de avaliação do PubliCopilot — fase de testes 2026`.
3. Descrição:

```text
Este questionário avalia a utilidade, a usabilidade, a confiança, a explicabilidade e a intenção de uso do PubliCopilot. Não há respostas certas ou erradas. A escala vai de 1 (discordo totalmente) a 5 (concordo totalmente). Os dados serão tratados de forma agregada e anonimizada, conforme a LGPD. A participação é voluntária.
```

4. Em **Configurações**:
   - Coletar endereços de e-mail: **desativado** (a identificação é opcional).
   - Limitar a 1 resposta: **ativado**.
   - Mostrar barra de progresso: **ativado**.
   - Embaralhar perguntas: **desativado** (manter a ordem das seções).
   - Mensagem de confirmação: `Obrigado. Suas respostas foram registradas e serão usadas de forma agregada na pesquisa.`

---

## 2. Seção 1 — Consentimento

**Pergunta 1** — tipo **Múltipla escolha**, obrigatória.
Texto: `Declaro que li as instruções e concordo em participar voluntariamente.`
Opções:
- `Sim`
- `Não`

**Pergunta 2** — tipo **Múltipla escolha**, obrigatória.
Texto: `Autorizo o uso agregado das respostas para fins de pesquisa acadêmica e melhoria do produto.`
Opções:
- `Sim`
- `Não`

**Pergunta 3** — tipo **Resposta curta**, opcional.
Texto: `Identificação (opcional): nome ou código de participante.`

**Pergunta 4** — tipo **Resposta curta**, opcional.
Texto: `E-mail para retorno (opcional).`

Adicione uma **quebra de seção** após a pergunta 4.

---

## 3. Seção 2 — Perfil do respondente

**Pergunta 5** — **Múltipla escolha**, obrigatória.
Texto: `Órgão`
Opções: `SESP-MT`, `Politec-MT`, `TJPR`, `TJRN`, `Outro` (ativar “Outro”).

**Pergunta 6** — **Múltipla escolha**, obrigatória.
Texto: `Função`
Opções: `Pregoeiro(a)`, `Agente de contratação / agente de compras`, `Gestor(a)`, `Assessor(a) jurídico(a)`, `Autoridade competente`, `Servidor(a) de apoio administrativo`, `Outra` (ativar “Outro”).

**Pergunta 7** — **Múltipla escolha**, obrigatória.
Texto: `Tempo de atuação em compras públicas`
Opções: `Menos de 1 ano`, `1 a 5 anos`, `6 a 10 anos`, `Mais de 10 anos`.

**Pergunta 8** — **Múltipla escolha**, obrigatória.
Texto: `Frequência de uso de ferramentas de inteligência artificial no trabalho`
Opções: `Nunca`, `Raramente`, `Às vezes`, `Frequentemente`, `Diariamente`.

**Pergunta 9** — **Múltipla escolha**, obrigatória.
Texto: `Quantas vezes você usou o PubliCopilot?`
Opções: `Nenhuma vez`, `1 vez`, `2 a 5 vezes`, `6 a 10 vezes`, `Mais de 10 vezes`.

**Pergunta 10** — **Múltipla escolha**, obrigatória.
Texto: `Qual módulo você utilizou?`
Opções: `Avaliação de minutas`, `Geração de editais`, `Os dois`, `Apenas a demonstração`.

Adicione uma **quebra de seção** após a pergunta 10.

---

## 4. Seção 3 — Utilidade percebida (PU)

Use **Grade de múltipla escolha** (uma pergunta por dimensão).

**Pergunta 11** — **Grade de múltipla escolha**, obrigatória.
Texto: `Utilidade percebida`
Linhas:
1. `O PubliCopilot ajuda a identificar lacunas e riscos em minutas de editais.`
2. `O sistema reduz o tempo necessário para analisar um documento.`
3. `As recomendações do sistema são aplicáveis à rotina do meu órgão.`
4. `O PubliCopilot contribui para a qualidade técnica dos documentos que produzo.`

Colunas: `1`, `2`, `3`, `4`, `5`.

Adicione uma **quebra de seção** após a pergunta 11.

---

## 5. Seção 4 — Facilidade de uso percebida (PEOU)

**Pergunta 12** — **Grade de múltipla escolha**, obrigatória.
Texto: `Facilidade de uso percebida`
Linhas:
1. `A interface é clara e fácil de navegar.`
2. `O fluxo de avaliação ou de geração é compreensível sem treinamento extenso.`
3. `Os campos e botões estão organizados de forma lógica.`
4. `Consegui concluir a tarefa sem ajuda externa.`

Colunas: `1`, `2`, `3`, `4`, `5`.

Adicione uma **quebra de seção** após a pergunta 12.

---

## 6. Seção 5 — Confiança

**Pergunta 13** — **Grade de múltipla escolha**, obrigatória.
Texto: `Confiança`
Linhas:
1. `Confio no score de risco apresentado pelo sistema.`
2. `As explicações do sistema aumentam minha confiança no resultado.`
3. `O sistema deixa claro quando não há informação suficiente para concluir.`
4. `A política de anonimização e proteção de dados foi comunicada de forma clara.`

Colunas: `1`, `2`, `3`, `4`, `5`.

Adicione uma **quebra de seção** após a pergunta 13.

---

## 7. Seção 6 — Explicabilidade

**Pergunta 14** — **Grade de múltipla escolha**, obrigatória.
Texto: `Explicabilidade`
Linhas:
1. `As explicações são compreensíveis para um servidor não técnico.`
2. `Consigo identificar quais fatores mais influenciaram o resultado.`
3. `As recomendações vêm acompanhadas de base legal ou normativa.`
4. `O sistema diferencia o que é sugestão do que é decisão final do gestor.`

Colunas: `1`, `2`, `3`, `4`, `5`.

Adicione uma **quebra de seção** após a pergunta 14.

---

## 8. Seção 7 — Intenção de uso

**Pergunta 15** — **Grade de múltipla escolha**, obrigatória.
Texto: `Intenção de uso`
Linhas:
1. `Pretendo usar o PubliCopilot na minha rotina de trabalho.`
2. `Recomendaria o sistema a colegas do meu órgão.`
3. `O sistema deveria ser incorporado ao fluxo oficial de contratações.`
4. `Usaria o sistema mesmo sem apoio da equipe de tecnologia da informação.`

Colunas: `1`, `2`, `3`, `4`, `5`.

Adicione uma **quebra de seção** após a pergunta 15.

---

## 9. Seção 8 — Avaliação específica do produto

**Pergunta 16** — **Grade de múltipla escolha**, obrigatória.
Texto: `Avaliação específica do PubliCopilot`
Linhas:
1. `A identificação da fase do ciclo de contratação (planejamento, seleção, contratação ou execução) está correta.`
2. `O checklist legal apresentado é adequado à fase do documento analisado.`
3. `A análise muda de forma útil conforme a fase do documento.`
4. `A distinção entre DFD, ETP, termo de referência, edital e contrato é feita de forma correta.`
5. `As sugestões de reescrita de cláusulas são úteis.`
6. `O resumo em linguagem simples ajuda a interpretar o resultado.`
7. `O sistema responde em tempo aceitável para a rotina do órgão.`
8. `O sistema funciona bem com documentos longos, como termos de referência e editais completos.`

Colunas: `1`, `2`, `3`, `4`, `5`.

Adicione uma **quebra de seção** após a pergunta 16.

---

## 10. Seção 9 — SUS (opcional)

**Pergunta 17** — **Grade de múltipla escolha**, opcional.
Texto: `Escala de usabilidade do sistema (SUS)`
Linhas:
1. `Eu gostaria de usar este sistema com frequência.`
2. `Achei o sistema desnecessariamente complexo.`
3. `Achei o sistema fácil de usar.`
4. `Acho que precisaria de apoio técnico para usar o sistema.`
5. `Achei as funções do sistema bem integradas.`
6. `Achei que havia muita inconsistência no sistema.`
7. `Imagino que a maioria das pessoas aprenderia a usar o sistema rapidamente.`
8. `Achei o sistema muito complicado de usar.`
9. `Senti-me confiante ao usar o sistema.`
10. `Precisei aprender muitas coisas antes de conseguir usar o sistema.`

Colunas: `1`, `2`, `3`, `4`, `5`.

Adicione uma **quebra de seção** após a pergunta 17.

---

## 11. Seção 10 — Perguntas abertas

Todas do tipo **Parágrafo**, opcionais.

**Pergunta 18:** `O que mais ajudou na sua experiência com o PubliCopilot?`
**Pergunta 19:** `O que mais dificultou ou gerou dúvida?`
**Pergunta 20:** `Em qual etapa do processo de contratação o sistema é mais útil?`
**Pergunta 21:** `Que funcionalidade ou informação falta no sistema?`
**Pergunta 22:** `Que ajuste tornaria o sistema mais adequado ao trabalho do seu órgão?`
**Pergunta 23:** `Comentários adicionais:`

---

## 12. Planilha de respostas e cálculo

1. Na aba **Respostas**, clique em **Vincular ao Planilhas**.
2. Crie as colunas de cálculo:
   - **PU:** média das 4 respostas da pergunta 11.
   - **PEOU:** média das 4 respostas da pergunta 12.
   - **Confiança:** média das 4 respostas da pergunta 13.
   - **Explicabilidade:** média das 4 respostas da pergunta 14.
   - **Intenção de uso:** média das 4 respostas da pergunta 15.
   - **Produto:** média das 8 respostas da pergunta 16.
3. Fórmulas de referência (ajuste os intervalos conforme a planilha):
   - Média de uma dimensão: `=AVERAGE(B2:E2)`
   - Percentual de concordância (4 e 5): `=COUNTIF(B2:E2,">=4")/4`
   - Média geral: `=AVERAGE(F2:J2)`
4. **SUS:** inverta os itens pares (2, 4, 6, 8 e 10) com `6 - resposta`; some os 10 itens e multiplique por 2,5:
   `=((B2+C2+D2+E2+F2+G2+H2+I2+J2+K2)-5)*2.5`
   (após inverter os itens pares em colunas auxiliares).
5. Para comparar órgãos, use tabela dinâmica com **Órgão** nas linhas e as médias nos valores.

---

## 13. Checklist de publicação do formulário

- [ ] Título e descrição conferidos.
- [ ] Seções na ordem do roteiro.
- [ ] Perguntas obrigatórias marcadas.
- [ ] Escalas de 1 a 5 em todas as grades.
- [ ] Consentimento e LGPD no início.
- [ ] Teste em modo de visualização.
- [ ] Limite de 1 resposta ativado.
- [ ] Planilha vinculada.
- [ ] Link curto gerado para envio aos órgãos.
