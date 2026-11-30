# HANDOFF — PubliCopilot (17/11/2026)

> **Leia este arquivo primeiro.** Ele registra o que foi feito nesta sessão e o que falta para a próxima IA (ou pessoa) continuar. O plano completo de sprints está em [`docs/SPRINTS.md`](docs/SPRINTS.md); o status detalhado em [`STATUS.md`](STATUS.md).

## 0. Estado em uma frase

O **S1 foi concluído e publicado** (dados corrigidos + modelo v3.4 + UI + deploy + smoke 35/35). O **S2 está em andamento**: as figuras e o Artigo 2 já foram atualizados, mas faltam a tese completa, o Artigo 1, o material suplementar, a verificação visual e o deploy do Hosting com o Artigo 2 novo.

- **App:** https://publicopiloto.firebaseapp.com
- **API:** https://us-central1-publicopiloto.cloudfunctions.net/analisar_minuta
- **Função em produção:** `analisar-minuta-00019-pos` (Gen2, Python 3.11, 512 MB, 420 s)
- **`.web.app`:** apresenta `ERR_CONNECTION_RESET` nesta rede (outro `*.web.app` também falha). Use `.firebaseapp.com` ou configure domínio próprio.

## 1. O que foi feito nesta sessão

### 1.1 Dados (S1)
- Backup dos CSVs antigos em `D:\Dev\PNCP\data\derivados\doutorado\_backup_20261117_S1`.
- `scripts/construir_datasets_pncp.py` corrigido: `aditivo_valor` agora exige `valorGlobal > 0`.
- Base regenerada: **614.281 contratos** (antes 611.896); **8.059 compras complexas** (1,31%); fornecedores complexos 4.354; órgãos complexos 2.968.
- Alvo estrito: **13.281** na base (2,162%); amostra de 100.000 com **2.146** (2,146%).
- `aditivo_valor=1` com `valorGlobal<=0`: **0** (antes 2.129).
- Deduplicação ganhou desempate determinístico; a amostra é reprodutível entre execuções.
- `target_distribution.json` agora tem `alvo_estrito`, `qualidade` e os campos da amostra.
- Guarda no pipeline: falha se aparecer aditivo com valor zero.
- `Tese/artigos_tese/01-Artigo-Cientifico-Diagnostico/dados/stats_compras_complexas.json` atualizado (614.281 / 8.059 / 1,31% / 4.354 / 2.968). Esse arquivo é **ignorado pelo git** (`.gitignore` → `dados/`).

### 1.2 Modelo v3.4
- **32 features**: contrato (7), objeto/texto (17), anomalia/IF (4) e perfil do órgão (4, somente contratos anteriores via `merge_asof`).
- Risco textual: TF-IDF 4.000 + regressão logística, probabilidade **out-of-fold** no treino.
- Isolation Forest: TF-IDF 500, 100 árvores, `contamination=0.1`.
- Random Forest: 120 árvores, profundidade 20, `class_weight=balanced_subsample`.
- Calibração isotônica; limiar operacional **19,5%** (F1 out-of-fold); limiar alto 39,5%; limiar baixo 9,75%.
- **Métricas no holdout (20.000):** AUC **95,59%**, PR-AUC **46,25%**, F1 **48,59%**, precisão **47,15%**, recall **50,12%**, acurácia **97,72%**, Brier **0,0148** (bruto 0,0241).
- **Temporal (treino até 2023, teste 2024–2026):** AUC **87,12%**, PR-AUC **17,79%**, F1 **22,04%**, precisão **26,64%**, recall **18,80%**.
- **Matriz de confusão (limiar 19,5%):** VN 19.330 · FP 241 · FN 214 · VP 215 (429 positivos).
- **Baselines:** RF 11 var. AUC 90,99% / F1 34,15%; logística 32 var. AUC 93,95% / F1 39,23%; Dummy AUC 50% / acurácia 97,86%.
- **SHAP:** `orgao_eventos_prior` 22,39% · `risco_textual` 18,85% · `tipo_encoded` 8,80% · `interacao_if_vigencia` 5,40% · `pct_numeros` 4,83% · `vigencia_log` 4,76%. Blocos: órgão 30,19% · objeto/texto 33,14% · contrato 25,74% · anomalia 10,93%.
- `shap_explainer.pkl` foi aposentado (o `TreeExplainer` é construído no runtime); pacote de modelos ~18 MB.
- `manifest.json` regenerado e checksums conferidos.

### 1.3 Produto/UI
- Landing, módulos e dashboard com navegação consistente; menu mobile; índice do parecer com scrollspy; cartões de resumo; medidor de risco; SHAP assinado; termos do objeto; perfil do órgão; autocomplete de 300 órgãos; copiar/imprimir/exportar JSON; baixar `.txt`; estilos de impressão.
- Corrigido `Identifier 'db' has already been declared` no dashboard.
- Telemetria anônima sem permissão agora gera apenas `console.warn` (não erro).
- Números da UI atualizados para 614.281 / 2,15% / 95,59% / 48,59% / 19,5%.

### 1.4 Deploy e smoke test
- Cloud Function revisão **`analisar-minuta-00019-pos`**.
- Hosting deployado com a UI v3.4.
- **Smoke test 35/35** em `https://publicopiloto.firebaseapp.com`. A primeira execução teve fallback NVIDIA na geração completa por lentidão do DeepSeek; a repetição passou.
- API em produção confirmada: 32 features, AUC 95,59%, F1 48,59%, limiar 19,5%, Brier 0,0148.
- Conta CLI usada: `gestor.renatorosa@gmail.com` (gcloud e Firebase).

### 1.5 Artigo 2 e figuras (S2 — parcial)
- Novo script **`PubliCopilot/scripts/gerar_figuras_artigo2.py`**:
  - reproduz o split e o modelo de holdout (80 mil), aplica o calibrador salvo e confere a matriz contra `metricas.json` (confere exatamente);
  - gera `fig1_arquitetura.png`, `fig2_roc.png`, `fig3_confusao.png`, `fig4_shap_beeswarm.png`, `fig5_shap_force.png` (waterfall), `fig8_scatter.png`, `fig9_gini_shap.png`, `fig10_precision_recall.png`, `fig11_interaction_heatmap.png` (dois painéis), `fig13_calibration.png`, `fig14_before_after.png`, `fig15_threshold.png`;
  - grava `docs/figuras/metricas_figuras.json`;
  - copia as figuras para `docs/figuras/`, `PubliCopilot/public/artigos_congressos/BTCongress/Artigo-Tecnologico-Copiloto/figuras/` e `Tese/artigos_tese/02-Artigo-Tecnologico-Copiloto/figuras/`.
- `Tese/artigos_tese/02-Artigo-Tecnologico-Copiloto/artigo_02_tecnologico.html` atualizado:
  - resumo PT/EN; Tabela 1; Tabela 2 (I4 corrigido + I5 v3.4);
  - Seção 3.3/3.4 com 32 features, Tabela 3a (blocos) e 3b (top 10), Figura 6;
  - Tabela 4 (stack Firebase/420 s/calibração); Tabela 5 (novos baselines); Figuras 7/8/9/10/11/12/13;
  - Seção 4.4.1 substituída por “Demonstração de uso e limitação da validação empírica” (o estudo de caso fabricado E01–E05 foi removido);
  - TAM, conclusões, apêndice C2/C3 atualizados;
  - validação temporal inserida na Seção 4.3;
  - HTML conferido: 13 `<figure>`/13 `</figure>`, 13 tabelas balanceadas, sem IDs duplicados.
- **Cópia pública** do Artigo 2 sincronizada em `PubliCopilot/public/artigos_congressos/BTCongress/Artigo-Tecnologico-Copiloto/artigo_02_tecnologico.html`, com o caminho das figuras trocado de `../../../docs/figuras/` para `figuras/`.
- **Atenção:** essa cópia pública ainda **não foi deployada** no Hosting.

## 2. O que falta fazer (prioridade)

### 2.1 Fechar o S2 (imediato)
- [ ] **Atualizar `Tese/tese_draft.html`** (capítulos 3, 4 e 5) com os números novos: 614.281 / 8.059 / 2,15% / 95,59% / 48,59% / 47,15% / 50,12% / 0,0148 / 19,5% / temporal 87,12%–22,04%. Procurar 92,62 / 93,10 / 31,27 / 2,48 / 22,47 / 22,15 / 14,36.
- [ ] **Atualizar o Artigo 1** (`Tese/artigos_tese/01-Artigo-Cientifico-Diagnostico/artigo_01_diagnostico.html`) com 614.281 / 8.059 / 1,31% / 4.354 / 2.968. A regressão do Artigo 1 **não foi re-executada**; se for usada, rodar o pipeline e atualizar `dados/resultados_reais.json` e as tabelas.
- [ ] **Atualizar `material_suplementar.md`** e, se citarem métricas, `declaracao_usO_IA.md`, `revisao_literatura.md`, `Tese/artigos_tese/03-Produto-Copiloto/produto_tecnologico.html` e a cópia pública do produto.
- [x] **Verificar o Artigo 2 no navegador**: 13 figuras carregadas, 0 imagens quebradas, 13 tabelas e 0 erros de JS (Playwright, 17/11/2026).
- [ ] **Regenerar `Tese/tese_draft.pdf`** se o PDF for entregue; ele está defasado.
- [ ] **Deploy do Hosting** para publicar o Artigo 2 novo; depois rodar o smoke test novamente. A função já está com o modelo v3.4, mas o Hosting não tem o Artigo 2 atualizado.
- [ ] Atualizar `STATUS.md` e `docs/SPRINTS.md` marcando o S2 como concluído (ou o que restar).

### 2.2 Segurança (crítico, independente do S2)
- [ ] Rotacionar a **NVIDIA API key** (exposta no env da função e no histórico público do git).
- [ ] Rotacionar a **DeepSeek key** (foi compartilhada em chat).
- [ ] Trocar as **senhas dos usuários de teste** (publicadas no histórico).
- [ ] Trocar o código de acesso compartilhado (`public/js/acesso.js` + `CODIGO_ACESSO_SHA256`) por login real e remover `acesso.js`.
- [ ] Configurar domínio próprio (ex.: `publi.cerrado.tech`) para contornar o bloqueio de `*.web.app`.

### 2.3 Próximos sprints (S3–S9)
- **S3:** model card (`docs/MODEL_CARD.md`), ablações (sem órgão, sem risco textual, sem IF) e challenger HistGradientBoosting.
- **S4:** upload PDF/DOCX/OCR + extração de metadados.
- **S5:** destaque de lacunas no texto + glossário SHAP + visão agrupada.
- **S6:** histórico/comparação/export DOCX-PDF + slider de limiar + calibração por UF/órgão + PNCP + multi-documento.
- **S7:** conformal prediction, drift, feedback útil/não útil, testes e CI/staging.
- **S8:** RAG da Lei 14.133/LC 182 + verificação de citações + checklist semântico.
- **S9:** banco de cláusulas do PNCP + guardrails + links Planalto/PNCP.

O detalhamento de cada sprint está em [`docs/SPRINTS.md`](docs/SPRINTS.md).

## 3. Comandos úteis

```powershell
# Figuras do Artigo 2 (reproduz o holdout e confere contra metricas.json)
cd D:\Dev\Doutorado\PubliCopilot\functions
.\train_venv\Scripts\python.exe ..\scripts\gerar_figuras_artigo2.py

# Retreinar (só se os dados mudarem de novo)
cd D:\Dev\Doutorado
python scripts\construir_datasets_pncp.py
cd PubliCopilot\functions
.\train_venv\Scripts\python.exe models\train_models.py
.\train_venv\Scripts\python.exe models\gerar_manifest.py

# Testes locais
cd D:\Dev\Doutorado\PubliCopilot\functions
.\train_venv\Scripts\python.exe -m pytest tests -q

# Deploy (Hosting + Function)
cd D:\Dev\Doutorado\PubliCopilot
firebase deploy --only hosting --project publicopiloto
gcloud functions deploy analisar_minuta --gen2 --region=us-central1 `
  --project=publicopiloto --source=functions --entry-point=analisar_minuta `
  --trigger-http --allow-unauthenticated --runtime=python311 `
  --memory=512MiB --timeout=420s --max-instances=10 --min-instances=0 `
  --concurrency=1 --ingress-settings=all `
  --service-account=1054968391009-compute@developer.gserviceaccount.com `
  --set-secrets=DEEPSEEK_API_KEY=DEEPSEEK_API_KEY:latest

# Smoke test (exige PUBLI_CODIGO_ACESSO; peça o código ao Renato)
cd D:\Dev\Doutorado
$env:PUBLI_CODIGO_ACESSO = "<codigo>"
python PubliCopilot\scripts\smoke_test.py --url https://publicopiloto.firebaseapp.com
```

## 4. Armadilhas conhecidas

| Armadilha | Solução |
|---|---|
| `.web.app` reseta TLS nesta rede | usar `.firebaseapp.com`; domínio próprio resolve |
| `metricas.json` é do modelo de **holdout** (80 mil), mas `random_forest.pkl` é o modelo final (100 mil) | para figuras/métricas, retreinar o holdout no script de figuras (já implementado) |
| O alvo antigo incluía `aditivo_valor=1` com `valorGlobal=0` | o alvo atual exige `valorGlobal > 0`; não voltar atrás |
| `Tese/.../dados/` é ignorado pelo git | `stats_compras_complexas.json` e `resultados_reais.json` não são versionados |
| A cópia pública do Artigo 2 usa `figuras/`, a tese usa `../../../docs/figuras/` | manter os dois caminhos ao sincronizar |
| Rodar scripts em `C:\Users\Renato\AppData\Local\Temp\opencode` pode importar `grp.py` daquele diretório e quebrar o `pandas` | use a pasta `C:\Users\Renato\AppData\Local\Temp\s2valid` ou outro diretório limpo |
| O smoke test precisa do código de acesso | não versionar o código; pedir ao Renato ou derivar do hash em `public/js/acesso.js` |
| A chave NVIDIA aparece no env da função | rotacionar; não colar a chave em arquivo/log |
| A cópia pública do Artigo 2 foi sincronizada, mas o Hosting não foi redeployado | rodar `firebase deploy --only hosting` e smoke test |

## 5. Números canônicos (para não errar)

| Item | Valor |
|---|---|
| Contratos na base | 614.281 |
| Compras complexas | 8.059 (1,31%) |
| Positivos estritos na base | 13.281 (2,162%) |
| Positivos na amostra | 2.146 (2,146%) |
| Features | 32 |
| AUC-ROC holdout | 95,59% |
| PR-AUC holdout | 46,25% |
| F1 / precisão / recall | 48,59% / 47,15% / 50,12% |
| Acurácia no limiar | 97,72% |
| Brier calibrado | 0,0148 (bruto 0,0241) |
| Limiar operacional | 19,5% |
| Temporal | AUC 87,12% / F1 22,04% |
| Confusão | VN 19.330 · FP 241 · FN 214 · VP 215 |
| SHAP top | órgão 22,39% · risco textual 18,85% · tipo 8,80% |

## 6. Arquivos novos/alterados relevantes

- `PubliCopilot/scripts/gerar_figuras_artigo2.py` (novo)
- `PubliCopilot/functions/models/feature_utils.py` (novo)
- `PubliCopilot/functions/models/train_models.py` (v3.4)
- `PubliCopilot/functions/models/risk_engine.py` (v3.4)
- `PubliCopilot/functions/models/model_loader.py`
- `PubliCopilot/functions/models/saved/{metricas.json,feature_labels.json,orgao_profile.json,manifest.json}`
- `PubliCopilot/public/css/app.css`, `public/js/app-ui.js`, `public/data/orgaos.json`
- `PubliCopilot/public/index.html`, `public/modulo_avaliacao/index.html`, `public/modulo_geracao/index.html`, `public/dashboard/index.html`
- `PubliCopilot/public/js/firebase-init.js` (aviso de permissão da telemetria)
- `PubliCopilot/docs/SPRINTS.md`
- `PubliCopilot/STATUS.md`, `README.md`, `CHANGELOG.md`
- `scripts/construir_datasets_pncp.py`
- `docs/figuras/*.png` + `docs/figuras/metricas_figuras.json`
- `Tese/artigos_tese/02-Artigo-Tecnologico-Copiloto/artigo_02_tecnologico.html`
- `PubliCopilot/public/artigos_congressos/BTCongress/Artigo-Tecnologico-Copiloto/artigo_02_tecnologico.html`
- `Tese/artigos_tese/01-Artigo-Cientifico-Diagnostico/dados/stats_compras_complexas.json` (ignorado pelo git)
