# Contexto do Projeto - Tese de Doutorado

**Última atualização:** 02 de Dezembro de 2026 — **v3.4 do modelo, tese integrada com os três artigos completos, curva de capacidade e pré-anotação dos 400 casos**.

---

## Ambiente e Localização do Repositório

| Item | Valor |
|---|---|
| Raiz do repositório | `D:\Dev\Doutorado` |
| Módulo de caminhos | `repo_paths.py` (raiz) |
| Datasets PNCP processados | `D:\Dev\PNCP\data\derivados\doutorado` |
| Banco PNCP (fonte) | `D:\Dev\PNCP\data\pncp.duckdb` |
| Ambiente de treino (ML) | `PubliCopilot\functions\train_venv` (Python 3.11) |

### Pipeline de dados e modelos

```powershell
python scripts\construir_datasets_pncp.py
cd PubliCopilot\functions
.\train_venv\Scripts\python.exe models\train_models.py
.\train_venv\Scripts\python.exe models\gerar_manifest.py
```

### Reanálise do Artigo 1 (base v3.4)

```powershell
python scripts\reanalise_artigo01_v35.py
python scripts\gerar_figuras_artigo1_v35.py
```

---

## Visão Geral

**Tema:** Copiloto Algorítmico para Compras Públicas Complexas: Um Artefato de Apoio à Decisão para Redução de Assimetrias na Contratação de Inovação e Sustentabilidade.

**Pesquisador:** Renato de Oliveira Rosa
**Orientador:** Prof. Dr. Olavo Venturim Caldas
**Programa:** Fucape Business School - Doutorado em Contabilidade
**Metodologia:** Design Science Research (DSR)

---

## Modelo Fucape de 3 Entregáveis

| # | Entregável | Estado (30/11/2026) |
|---|---|---|
| 1 | **Artigo 1 — Diagnóstico Empírico** (PNCP) | Reanalisado na base 614.281; OR 1,497; IPTW +1,50 pp |
| 2 | **Artigo 2 — Artigo Tecnológico** (Copiloto) | v3.4: AUC 95,59%; F1 48,59%; Brier 0,0148 |
| 3 | **Produto — PubliCopilot v3.4** | Em produção; 32 features; documentação atualizada |
| 4 | **Tese Completa** (`Tese/tese_draft.html`) | 3 artigos completos; 80 referências consolidadas |

---

## Números Canônicos (v3.4)

| Métrica | Valor |
|---|---|
| Contratos na base | **614.281** |
| Compras complexas (NLP) | **8.059** (1,31%) |
| Fornecedores / órgãos complexos | 4.354 / 2.968 |
| Amostra | 100.000 (2.146 positivos; 2,15%) |
| Amostra inferencial (vigência ≥ 30) | 69.404 (1.071 marcações; 1.957 eventos); 73.354 como sensibilidade |
| OR de is_complexa (Modelo 1) | **1,497** [1,127; 1,988] |
| OR vigência / valor | 1,452 / 1,320 |
| Interação is_complexa × alto orçamento | **0,519** (p = 0,025) |
| IPTW ATT | **+1,50 pp** [0,14; 3,08] |
| Gini de fornecedores | **0,982** |
| Features do modelo | 32 |
| AUC-ROC / F1 / PR-AUC | 95,59% / 48,59% / 46,25% |
| Validação temporal | AUC 87,12%; F1 22,04% |

---

## Artigo 1: Marcação Temática e Alterações Contratuais

**Arquivo:** `Tese/artigos_tese/01-Artigo-Cientifico-Diagnostico/artigo_01_diagnostico.html`
**Base:** 614.281 contratos PNCP (2021-2025); 8.059 compras complexas (1,31%).
**Resultados principais:** OR de marcação temática = 1,497; vigência 1,452; valor 1,320; interação com orçamento 0,519; IPTW +1,50 pp; Gini 0,982.
**Método:** logística sequencial, erros-padrão clusterizados por órgão e IPTW. O modelo de Cox foi removido porque a vigência planejada não é tempo-até-evento observado.
**Referências:** 39 no Artigo 1; 80 consolidadas na tese, com auditoria Crossref de 50 DOIs (2024-2026 incluídas).

## Artigo 2: Copiloto Algorítmico com XAI

**Arquivo:** `Tese/artigos_tese/02-Artigo-Tecnologico-Copiloto/artigo_02_tecnologico.html`
**Modelo v3.4:** 32 features; Random Forest (120 árvores, profundidade 20); calibração isotônica; limiar 19,5%.
**Métricas:** AUC-ROC 95,59%; PR-AUC 46,25%; F1 48,59%; precisão 47,15%; recall 50,12%; Brier 0,0148.
**Avaliação:** métricas computacionais e protocolo de avaliação com especialistas (Delphi enxuto, 5-6 participantes), previsto no cronograma de qualificação.

## Produto: PubliCopilot v3.4

**Arquivo:** `Tese/artigos_tese/03-Produto-Copiloto/produto_tecnologico.html`
**URL:** https://publicopiloto.firebaseapp.com
**Stack:** Firebase Hosting + Cloud Functions (Python 3.11) + Firestore + Auth.
**Módulos:** avaliação de minutas (16 regex + ML + SHAP), geração de editais (DeepSeek/NVIDIA/templates) e dashboard.

## Tese Completa

**Arquivo:** `Tese/tese_draft.html` · **PDF:** `Tese/tese_draft.pdf` (129 páginas)
**Estrutura:** pré-textual + Cap. 1 (Introdução) + Cap. 2 (Fundamentação) + Cap. 3 (Artigo 1 completo) + Cap. 4 (Artigo 2 completo) + Cap. 5 (Produto completo) + Cap. 6 (Considerações finais) + Referências (91) + Apêndices A e B.
**Paginação:** romana (i–xi) na pré-textual; arábica (1–117) no corpo.

---

## Arquivos-Chave

| Arquivo | Função |
|---|---|
| `Tese/tese_draft.html` / `.pdf` | Tese integradora |
| `Tese/dados_canonicos.json` | Fonte única dos números |
| `Tese/PENDENCIAS_TESE.md` | Checklist de finalização |
| `Tese/REGISTRO_SESSAO_2026-12-02.md` | Registro detalhado da sessão de 02/12/2026 |
| `Tese/artigos_tese/01-.../dados/resultados_reais.json` | Regressão canônica |
| `Tese/artigos_tese/03-Produto-Copiloto/` | Produto e documentação |
| `PubliCopilot/STATUS.md` e `HANDOFF.md` | Estado do produto |
| `scripts/reanalise_artigo01_v35.py` | Reanálise do Artigo 1 |
| `scripts/gerar_figuras_artigo1_v35.py` | Figuras do Artigo 1 |

---

## Pendências

1. CEP da Fucape + envio do Protocolo de Avaliação à SESP/MT; execução do Delphi enxuto.
2. Rotação das chaves NVIDIA/DeepSeek e das senhas de teste.
3. Commit do trabalho (feito em 30/11/2026).
4. CTDG-SI 2027: pacote de submissão criado em `CTDG_SI_2027/` e **abandonado por decisão do autor em 30/11/2026** (mantido como rascunho).

---

*Renato de Oliveira Rosa — Fucape Business School*
