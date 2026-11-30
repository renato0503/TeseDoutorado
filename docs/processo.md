# Processo de Desenvolvimento - Doutorado

---

## Fases do Doutorado

### Fase 1: Pesquisa e Revisão de Literatura
- Coleta de referências via APIs acadêmicas
- Revisão sistemática (PRISMA)
- Mapeamento bibliométrico (VOSviewer)
- Scoping Review

### Fase 2: Desenvolvimento do Artefato
- Extração de editais via API PNCP
- Construção da biblioteca de dados
- Desenvolvimento do copiloto algorítmico
- Implementação de módulos (avaliação + geração)

### Fase 3: Validação Técnica
- Métricas de NLP (legibilidade, similaridade)
- Testes de detecção de anomalias
- Avaliação de explicabilidade (SHAP)

### Fase 4: Pesquisa Empirical (Delphi)
- Seleção do painel (10 gestores)
- Construção do roteiro
- Rodadas de entrevista
- Análise de consenso

### Fase 5: Escrita e Publicação
- Redação dos artigos
- Formatação APA
- Submissão aos periódicos

### Fase 6: Regeneração do Ambiente e Reprodutibilidade (26/10/2026)
- Recuperação dos modelos de ML perdidos na migração do Firebase
- Reconstrução dos datasets PNCP a partir do DuckDB do projeto PNCP
- Migração de todos os caminhos absolutos para relativos ao repositório
- Blindagem do pipeline de treino (versões fixadas, manifesto de checksums)
- Saneamento de segurança e correção de bugs de produção
- **Detalhe:** `docs/regeneracao_2026-10-26.md` · `CHANGELOG.md`

---

## Regras de Reprodutibilidade (definidas em 26/10/2026)

1. **Nunca usar caminho absoluto para pasta interna do repositório.**
   Use `from repo_paths import ROOT, DATA_DIR` — o módulo na raiz do repo.
2. **Ambiente de treino idêntico ao runtime.** Os pickles de
   scikit-learn/shap exigem a mesma versão de biblioteca. `functions/requirements.txt`
   fixa as versões exatas; recrie com `uv venv --python 3.11 train_venv`.
3. **`.pkl` fora do git, mas dentro do deploy.** O `.gitignore` da raiz ignora
   `*.pkl`; o `.gcloudignore` da função tem exceção explícita para
   `models/saved/*.pkl`. Ao remover a exceção, os modelos deixam de subir.
4. **Um único pipeline de datasets.** `scripts/construir_datasets_pncp.py` é a
   fonte da verdade. Não reexecutar scripts legados que sobrescrevam
   `pncp_target_real.csv` com outra amostragem.
5. **Registrar os artefatos.** `models/gerar_manifest.py` grava o SHA-256 de
   cada artefato em `manifest.json` (versionado).
6. **Um único modelo NVIDIA ativo.** `meta/llama-3.3-70b-instruct` foi
   descontinuado em 26/08/2026. O modelo é configurável por `NVIDIA_MODEL`;
   verificar a disponibilidade antes de confiar na Geração por IA.

---

## Stack Tecnológico

### Coleta de Dados
- Python (requests, BeautifulSoup)
- APIs: PNCP, Portal Transparência, TCU
- DuckDB (`D:\Dev\PNCP\data\pncp.duckdb`) — fonte canônica dos contratos
- Jupyter Notebook para análises

### Processamento
- spaCy / NLTK (NLP)
- scikit-learn 1.9.1 (ML)
- shap 0.49.1 (explicabilidade)
- NetworkX (grafos)
- lifelines (análise sobrevivência)

### Ambiente e Reprodutibilidade
- `uv` — criação de ambientes Python isolados (3.11 para o runtime da Cloud Function)
- `repo_paths.py` — âncora de caminhos do repositório
- Git — versionamento do código; `.pkl` e `.csv` ficam fora por peso

### Análise Qualitativa
- IRaMuTeQ (análise textual)
- Python (análise discurso)

### Escrita
- Markdown → HTML (formatação APA)
- GitHub Pages (visualização)

### Geração de IA (produto)
- NVIDIA AI Foundation API — modelo `nvidia/nemotron-3.5-bolt-e4b` (env `NVIDIA_MODEL`)
- Fallback automático para templates estáticos quando a API falha

---

## Git e Controle de Versão

### Estrutura de Branches

```
main        → Versão estável dos artigos
develop     → Desenvolvimento dos artigos
artigo-XX   → Branch específica por artigo
```

### Comandos

```bash
# Criar branch para artigo específico
git checkout -b artigo-01-opacidade

# Commit com mensagem descritiva
git commit -m "Adiciona seção metodologia artigo 1"

# Merge para develop
git merge develop

# Push para origin
git push origin main
```

---

## Padrões de Código

### Python para Coleta

```python
import requests
from typing import List, Dict

class PNCPClient:
    BASE_URL = "https://pncp.gov.br/api/v1"
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.headers = {"Authorization": f"Bearer {api_key}"}
    
    def buscar_editais(self, palavra_chave: str, data_inicial: str) -> List[Dict]:
        url = f"{self.BASE_URL}/contratacoes"
        params = {"palavraChave": palavra_chave, "dataInicial": data_inicial}
        response = requests.get(url, headers=self.headers, params=params)
        return response.json()
```

### Análise de Legibilidade

```python
import spacy
from textstat import flesch_kincaid_grade

def calcular_complexidade(texto: str) -> dict:
    nlp = spacy.load("pt_core_news_lg")
    doc = nlp(texto)
    
    return {
        "flesch_kincaid": flesch_kincaid_grade(texto),
        "num_tokens": len(doc),
        "num_sentencas": len(list(doc.sents)),
        "palavras_complexas": sum(1 for token in doc if len(token.text) > 10)
    }
```

---

## Checklists

### Coleta de Dados
- [ ] Registar credenciais APIs
- [ ] Testar endpoint de cada API
- [ ] Documentar estrutura de resposta
- [ ] Criar scripts de extração
- [ ] Validar dados coletados

### Análise Quantitativa
- [ ] Limpar dados (missing, outliers)
- [ ] Executar análise descritiva
- [ ] Aplicar método estatístico
- [ ] Interpretar resultados
- [ ] Criar visualizações

### Escrita
- [ ] Revisar conforme escrita.md
- [ ] Verificar citações APA
- [ ] Validar estrutura do artigo
- [ ] Testar render HTML
- [ ] Revisão ortográfica

---

## Repositório

**URL:** https://github.com/renato0503/TeseDoutorado

**Organização:**
- `Tese/` - Arquivos da tese
- `Artigos/` - 18 artigos em desenvolvimento
- `scripts/` - Scripts Python de análise
- `dados/` - Dados brutos e processados

---

## Referências

- Consultar `pesquisa.md` para APIs disponíveis
- Consultar `escrita.md` para normas de formatação
- Consultar `estrategia_paper.md` para estratégia de publicação