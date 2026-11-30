# Checklist de Seguranca — PubliCopilot

**Ultima atualizacao:** 26/10/2026 (revisão pós-recuperação do ambiente)

---

## Antes do Deploy (toda vez)

- [ ] `ADMIN_SETUP_SECRET` configurado como env var no Firebase Console
- [ ] `key.json` ou qualquer service account key **NÃO** versionada no git
- [ ] `.gitignore` contem `key.json`, `credentials.json`, `__pycache__/`
- [ ] CORS restrito a whitelist em `main.py` (sem `*`)
- [ ] `SKIP_AUTH=0` (nunca deployar com `SKIP_AUTH=1`)
- [ ] `firebase-admin` listado em `requirements.txt`
- [ ] Nenhum UID, email ou senha hardcoded em arquivos publicos (`public/js/`)
- [ ] `NVIDIA_API_KEY` **rotacionada** e presente apenas no `--env-vars-file`
      (nunca no git, nem em `metricas.json`, nem em `.md`)
- [ ] Nenhum arquivo `*.pkl` do modelo versionado por engano (`.gitignore` da
      raiz ignora `*.pkl`; se precisar versionar, use Git LFS)
- [ ] `functions/.gcloudignore` mantém a exceção `!models/saved/*.pkl`
      (sem ela os modelos não sobem no deploy e a função roda só heurística)
- [ ] `functions/requirements.txt` com versões **fixadas** no mesmo stack do
      ambiente de treino (pickles não carregam sob versões diferentes)

---

## No Primeiro Deploy da Cloud Function

- [ ] Rodar `firebase deploy --only functions` e confirmar saida sem erros
- [ ] Rodar `firebase functions:list` e confirmar que `analisar_minuta` aparece como `READY`
- [ ] Testar endpoint sem token: `curl -X POST https://publicopiloto.web.app/api/analisar` deve retornar **401**
- [ ] Testar endpoint com token valido: deve retornar **200** com `score` e `rf_proba`
- [ ] Verificar logs da function no Firebase Console (sem erros de import/pickle)
- [ ] Confirmar que `modelo_treinado: true` aparece na resposta — se for
      `false`, os `.pkl` não subiram no upload

---

## Nos Primeiros 5 Minutos Apos Deploy Bem-Sucedido

- [ ] **Remover `ADMIN_SETUP_SECRET`** das variaveis de ambiente no Firebase Console
- [ ] **Deletar `key.json`** do disco local (service account key)
- [ ] Limpar versoes antigas do Artifact Registry:
  ```bash
  gcloud artifacts docker images list us-central1-docker.pkg.dev/publicopiloto/cloud-run-source-deploy/
  gcloud artifacts docker images delete IMAGEM_ANTIGA --delete-tags --quiet
  ```
- [ ] Verificar Firestore Rules com simulacao:
  ```bash
  # No Firebase Console > Firestore > Rules, usar botao "Simulate"
  # Testar leitura nao-autenticada em /usuarios/{uid}
  ```

---

## Validação End-to-End (modelo de ML real)

Roteiro reproducible — em caso de dúvida sobre o estado do modelo em produção:

```python
import json, urllib.request

# 1) Login no Firebase Auth
r = urllib.request.Request(
    "https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key=<API_KEY_WEB>",
    data=json.dumps({"email": "<user>", "password": "<senha>",
                     "returnSecureToken": True}).encode(), method="POST")
token = json.loads(urllib.request.urlopen(r).read())["idToken"]

# 2) Avaliacao com metadados do contrato
req = urllib.request.Request(
    "https://us-central1-publicopiloto.cloudfunctions.net/analisar_minuta",
    data=json.dumps({"texto": "<minuta>", "modo": "avaliacao",
                     "valor": "1.500.000,00", "vigencia_dias": 1095,
                     "uf": "MT", "tipo": "Contrato (termo inicial)"}).encode(),
    method="POST")
req.add_header("Authorization", f"Bearer {token}")
req.add_header("Origin", "https://publicopiloto.web.app")
d = json.loads(urllib.request.urlopen(req).read())
assert d["modelo_treinado"] is True
assert d["rf_proba"] is not None
assert len(d["features_shap"]) == 11
```

Verificar também o Módulo de Geração: a resposta deve trazer `"fonte": "nvidia"`.
Se vier `"fonte": "template"`, a NVIDIA API falhou — checar o modelo em
`NVIDIA_MODEL` (modelos são descontinuados periodicamente) e o timeout da
função.

---

## Rotina Semanal

- [ ] Revisar logs de acesso no Firebase Console (Authentication > Usuarios)
- [ ] Verificar custos no GCP Billing: https://console.cloud.google.com/billing
  - **Esperado:** $0.00 se dentro do free tier
- [ ] `ADMIN_SETUP_SECRET` se ainda ativo, rotacionar (alterar valor)
- [ ] Conferir se a NVIDIA key continua válida (uma chamada de baixo custo)

---

## Emergencia (Vazamento Detectado)

| Acao | Prioridade | Como Fazer |
|------|-----------|------------|
| Rotacionar NVIDIA API key | Imediata | <https://build.nvidia.com/settings/api-keys> — deletar a key exposta e criar outra; depois `--update-env-vars NVIDIA_API_KEY=<NOVA>` |
| Rotacionar apiKey Firebase | Imediata | Firebase Console > Project Settings > General > Web API Key > Regenerate |
| Revogar service account | Imediata | GCP Console > IAM > Service Accounts > Deletar chave comprometida |
| Revisar Firestore | Urgente | Firestore > Data > Procurar documentos criados sem autorizacao |
| Deletar e recriar Cloud Function | Urgente | `firebase functions:delete analisar_minuta` e redeployar |
| Notificar usuarios | Se houver | Recolher tokens comprometidos, forcar logout geral |

> ⚠️ **Histórico git é uma via de exposição.** Remover um segredo dos arquivos
> **não** o remove do histórico. Se o repositório é público, a rotação da
> credencial é a única ação que invalida a exposição. A limpeza do histórico
> (`git filter-repo` + force-push) é complementar e exige autorização
> explícita, pois reescreve todos os commits.

---

## Checklist Git (Antes de Commitar)

```bash
# Segredos no staging area
git diff --cached --name-only | grep -E 'key\.json|credentials\.json|\.env|\.pem$|service-account'

# Segredos literais no conteudo staged
git diff --cached | grep -nE 'nvapi-[A-Za-z0-9]{20,}|BEGIN PRIVATE KEY|AIzaSy[A-Za-z0-9_-]{30,}'

# Se qualquer um dos dois retornar algo, NAO COMMITAR
```

**Arquivos que NUNCA devem ser commitados:**
- `**/key.json`
- `**/credentials.json`
- `**/*service-account*.json`
- `**/.env`, `**/.env.local`
- `**/*.pem`, `**/*.key`
- `**/__pycache__/`
- `**/*.pyc`

> A `apiKey` do Firebase Web em `public/js/firebase-init.js` **é pública por
> design** (distribuída a todo navegador) e não configura vazamento. A proteção
> real está nas `firestore.rules`. Nunca use a `apiKey` do Firebase como
> credencial de servidor.

---

## Referencias

- https://firebase.google.com/docs/projects/iam/overview
- https://cloud.google.com/functions/docs/securing
- https://cloud.google.com/artifact-registry/docs/clean-up
- https://build.nvidia.com/settings/api-keys
- Detalhe da revisão de 26/10/2026: `docs/regeneracao_2026-10-26.md`
