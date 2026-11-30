"""
Cloud Function (Python 3.11) para o Copiloto Algoritmico.

Backend de ML real servido no Firebase (plano Blaze). Carrega os modelos
treinados (.pkl) uma unica vez no cold start e expoe um endpoint HTTP que
reproduz o pipeline do modulo de Avaliacao do Streamlit:

    texto -> clausulas (regex 16 padroes)
          -> lacunas contratuais
          -> score heuristico (0-100)
          -> Isolation Forest (TF-IDF) como feature adicional
          -> Random Forest (10 features, 100k contratos PNCP)
          -> SHAP TreeExplainer (explicabilidade + contrafactuais)

Autenticacao: requer token Firebase Auth valido (Authorization: Bearer <token>).

Deploy: firebase deploy --only functions
Entry point: funcao analisar_minuta (functions-framework, --target analisar_minuta)
"""

import json
import logging
import os
import sys
from pathlib import Path

logger = logging.getLogger(__name__)

# Garante que o diretorio 'models' seja importavel.
BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

# Validacao opcional de Firebase Auth (desabilitada em dev local com SKIP_AUTH=1)
SKIP_AUTH = os.environ.get("SKIP_AUTH", "0") == "1"
FIREBASE_PROJECT_ID = os.environ.get("FIREBASE_PROJECT_ID", "publicopiloto")
ALLOWED_ORIGINS = os.environ.get(
    "ALLOWED_ORIGINS",
    "https://publicopiloto.web.app,https://publicopiloto.firebaseapp.com"
).split(",")

# Domínio principal para o cabeçalho CORS (backward compat).
PRIMARY_ORIGIN = ALLOWED_ORIGINS[0].strip() if ALLOWED_ORIGINS else "https://publicopilot.web.app"

# Rate limit por UID. Padrao 1000/min (alto, sem restricao pratica para testes
# com SESP/Politec/TJPR/TJRN). Para desligar: export MAX_REQ_PER_MIN=0.
MAX_REQ_PER_MIN = int(os.environ.get("MAX_REQ_PER_MIN", "1000"))

# Acesso provisorio por codigo (fase de testes, ate a nova tela de login).
# Requisicoes sem token Firebase sao aceitas se o header X-Codigo-Acesso
# bater com este hash SHA-256. Para desligar: CODIGO_ACESSO_SHA256="".
CODIGO_ACESSO_SHA256 = os.environ.get(
    "CODIGO_ACESSO_SHA256",
    "023f5351b94db0bdcde8dd21da240ac75adc1fc82371c516543b25485cb900de",
).strip().lower()

# Habilita/desabilita gravacao de audit logs no Firestore. Padrao ligado.
# Em testes pesados, pode desligar para evitar custo de escrita.
ENABLE_AUDIT_LOG = os.environ.get("ENABLE_AUDIT_LOG", "1") == "1"

import functions_framework  # noqa: E402

from models.risk_engine import analisar_risco_contratual, gerar_recomendacoes  # noqa: E402
from models.xai_explainer import gerar_explicacoes_clausulas  # noqa: E402
from models.nvidia_client import gerar_minuta as nvidia_gerar_minuta, gerar_sugestao_reescrita as nvidia_gerar_sugestao  # noqa: E402
from models.deepseek_client import gerar_resumo_leigo, gerar_edital as gerar_edital_deepseek  # noqa: E402
from models.fase_ciclo import identificar_fase, extrair_trecho  # noqa: E402


logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")

# Termos de Referencia reais passam facilmente de 50 mil caracteres.
MAX_TAMANHO_TEXTO = int(os.environ.get("MAX_TAMANHO_TEXTO", "300000"))

def _extrair_dados(request):
    if request.content_type and "application/json" in request.content_type:
        data = request.get_json(silent=True) or {}
    else:
        data = request.form.to_dict()
    return data


def _tratar_corpo(data):
    texto = (data.get("texto") or data.get("minuta") or "").strip()
    if len(texto) > MAX_TAMANHO_TEXTO:
        raise ValueError(f"Texto excede o limite de {MAX_TAMANHO_TEXTO} caracteres.")
    valor = _normalizar_valor(data.get("valor"))
    try:
        vigencia_dias = int(data.get("vigencia_dias") or 0) or None
    except (TypeError, ValueError):
        vigencia_dias = None
    metadados = {}
    if valor is not None:
        metadados["valor"] = valor
    if vigencia_dias is not None:
        metadados["vigencia_dias"] = vigencia_dias
    uf = str(data.get("uf") or "").strip().upper()[:2]
    if uf:
        metadados["uf"] = uf
    tipo = str(data.get("tipo") or "").strip()
    if tipo:
        metadados["tipo"] = tipo
    orgao = str(data.get("orgao") or "").strip()
    if orgao:
        metadados["orgao"] = orgao
    try:
        ano = int(data.get("ano") or 0) or None
    except (TypeError, ValueError):
        ano = None
    if ano:
        metadados["ano"] = ano
    return texto, metadados


def _validar_token_firebase(request):
    """Valida o token Firebase Auth (Authorization: Bearer <token>).

    Retorna (uid, email, None) se valido, ou (None, None, erro) se token invalido.
    """
    if SKIP_AUTH:
        return "dev-user", "dev@local", None

    auth_header = request.headers.get("Authorization", "")
    if not auth_header.startswith("Bearer "):
        return None, None, "Token de autenticacao ausente. Faca login primeiro."

    token = auth_header.split(" ", 1)[1].strip()
    if not token:
        return None, None, "Token vazio."

    # Validacao local sem chamar API (rapido e offline)
    try:
        import firebase_admin
        from firebase_admin import auth, credentials

        # Inicializacao lazy do SDK Admin
        if not firebase_admin._apps:
            try:
                # Tenta usar Application Default Credentials (funciona em Cloud Run/Functions)
                cred = credentials.ApplicationDefault()
            except Exception:
                cred = credentials.AnonymousProvider()
            firebase_admin.initialize_app(cred, {"projectId": FIREBASE_PROJECT_ID})

        decoded = auth.verify_id_token(token, check_revoked=False)
        return decoded.get("uid"), decoded.get("email"), None
    except ImportError:
        # firebase-admin nao instalado: faz validacao basica do JWT
        import base64
        import json as jsonlib
        try:
            parts = token.split(".")
            if len(parts) != 3:
                return None, None, "Token mal-formado."
            payload = parts[1]
            # Adiciona padding se necessario
            padding = 4 - (len(payload) % 4)
            if padding != 4:
                payload += "=" * padding
            decoded = jsonlib.loads(base64.urlsafe_b64decode(payload))
            if decoded.get("aud") == FIREBASE_PROJECT_ID and decoded.get("exp", 0) > 0:
                return decoded.get("user_id") or decoded.get("sub"), decoded.get("email"), None
            return None, None, "Token invalido (aud/exp)."
        except Exception as e:
            return None, None, f"Token invalido: {e}"
    except Exception as e:
        return None, None, f"Erro na verificacao do token: {e}"


_REQUISICOES_POR_UID = {}
_LIMITE_REQ_POR_MINUTO = MAX_REQ_PER_MIN


def _verificar_rate_limit(uid):
    import time
    if _LIMITE_REQ_POR_MINUTO <= 0:
        return True
    agora = time.time()
    historico = _REQUISICOES_POR_UID.get(uid, [])
    historico = [t for t in historico if agora - t < 60]
    if len(historico) >= _LIMITE_REQ_POR_MINUTO:
        return False
    historico.append(agora)
    _REQUISICOES_POR_UID[uid] = historico
    return True


def _extrair_claims_decoded(token):
    """Decodifica o JWT sem chamar API do Firebase para extrair claims basicos.
    Retorna dict com orgaoId/perfil/admin se presentes.
    """
    import base64
    try:
        parts = token.split(".")
        if len(parts) != 3:
            return {}
        payload = parts[1]
        padding = 4 - (len(payload) % 4)
        if padding != 4:
            payload += "=" * padding
        decoded = json.loads(base64.urlsafe_b64decode(payload))
        return decoded or {}
    except Exception:
        return {}


def _codigo_acesso_valido(request):
    """True se o header X-Codigo-Acesso corresponde ao codigo provisorio."""
    import hashlib
    import hmac
    codigo = request.headers.get("X-Codigo-Acesso", "").strip()
    if not CODIGO_ACESSO_SHA256 or not codigo:
        return False
    digest = hashlib.sha256(codigo.encode("utf-8")).hexdigest()
    return hmac.compare_digest(digest, CODIGO_ACESSO_SHA256)


def _obter_uid_email_claims(request):
    """Retorna (uid, email, claims_dict) extraidos do token Authorization.
    Faz cache interno por requisicao (request.headers nao muda dentro do handler)."""
    if not hasattr(request, "_publi_uid_cache"):
        uid, email, err = _validar_token_firebase(request)
        token = ""
        if uid and request.headers.get("Authorization", "").startswith("Bearer "):
            token = request.headers.get("Authorization", "").split(" ", 1)[1].strip()
        claims = _extrair_claims_decoded(token) if token else {}
        if err and _codigo_acesso_valido(request):
            ip = (request.headers.get("X-Forwarded-For") or request.remote_addr or "")
            ip = ip.split(",")[0].strip() or "desconhecido"
            uid, email, claims, err = f"acesso:{ip}", None, {"acessoPorCodigo": True}, None
        request._publi_uid_cache = (uid, email, claims, err)
    return request._publi_uid_cache


def _registrar_audit_log(tipo, request, *, uid=None, email=None, claims=None,
                         sucesso=True, status_code=None, duracao_ms=None,
                         extras=None):
    """Grava evento na colecao `logs/` do Firestore (best-effort).

    Nunca levanta excecao para o caller — log na colecao eh telemetria,
    nao pode quebrar a chamada principal.
    """
    if not ENABLE_AUDIT_LOG:
        return
    try:
        import firebase_admin
        from firebase_admin import firestore as fb_firestore

        if not firebase_admin._apps:
            try:
                from firebase_admin import credentials as fb_creds
                cred = fb_creds.ApplicationDefault()
                firebase_admin.initialize_app(cred, {"projectId": FIREBASE_PROJECT_ID})
            except Exception:
                return

        db = fb_firestore.client()
        ip = (request.headers.get("X-Forwarded-For") or
              request.headers.get("X-Real-IP") or
              request.remote_addr or "")
        ip = ip.split(",")[0].strip() if ip else ""

        ua = request.headers.get("User-Agent", "")
        origin = request.headers.get("Origin", "")
        referer = request.headers.get("Referer", "")

        claims_dict = claims or {}
        payload = {
            "tipo": tipo,
            "uid": uid,
            "email": email,
            "orgaoId": claims_dict.get("orgaoId"),
            "perfil": claims_dict.get("perfil"),
            "admin": bool(claims_dict.get("admin")),
            "sucesso": sucesso,
            "statusCode": status_code,
            "duracaoMs": int(duracao_ms) if duracao_ms is not None else None,
            "ip": ip,
            "userAgent": ua,
            "origin": origin,
            "referer": referer,
            "dataCriacao": fb_firestore.SERVER_TIMESTAMP,
        }
        if extras:
            payload.update(extras)
        # Mantem payload enxuto para nao estourar 1MB doc-limit
        serialized = json.dumps(payload, default=str)
        if len(serialized) > 900_000:
            payload.pop("userAgent", None)
            payload.pop("referer", None)
        db.collection("logs").add(payload)
    except Exception as exc:
        logger.warning("Falha ao registrar audit log (%s): %s", tipo, exc)


def _normalizar_valor(valor_raw):
    """Converte o valor informado pelo usuario para float.

    Aceita numero (2500000 ou 2500000.55) e string em formato brasileiro
    ("1.500.000,00"). Retorna None quando o valor nao e interpretavel.
    """
    if valor_raw is None or valor_raw == "":
        return None
    if isinstance(valor_raw, bool):
        return None
    if isinstance(valor_raw, (int, float)):
        return float(valor_raw)
    try:
        texto = str(valor_raw).strip().replace("R$", "").replace(" ", "")
        if not texto:
            return None
        if "," in texto:
            texto = texto.replace(".", "").replace(",", ".")
        return float(texto)
    except (TypeError, ValueError):
        return None


def _executar_geracao(data, headers, uid):
    import time
    start = time.time()

    tipo_contrato = (data.get("tipo_contrato") or data.get("tipo_contratacao") or "").strip()
    descricao = (data.get("descricao") or data.get("objeto") or "").strip()
    orgao = (data.get("orgao") or "").strip()
    modalidade = (data.get("modalidade") or "").strip()
    contexto = data.get("contexto_extra") or data.get("justificativa") or ""
    valor = _normalizar_valor(data.get("valor"))

    try:
        vigencia_dias = int(data.get("vigencia_dias") or data.get("vigencia") or 0) or None
    except (TypeError, ValueError):
        vigencia_dias = None

    if not tipo_contrato:
        tipo_contrato = "tecnologia"
    if not descricao:
        descricao = f"Contratacao de solucao de {tipo_contrato} para administracao publica"

    contexto_extra = f"Orgao: {orgao}. Modalidade: {modalidade}." if orgao or modalidade else ""
    if contexto:
        contexto_extra += f" Contexto: {contexto}"

    logger.info("Geracao iniciada: tipo=%s, uid=%s", tipo_contrato, uid)

    escopo = "clausulas" if (data.get("escopo") or "").strip().lower() == "clausulas" else "completo"

    # 1) DeepSeek (principal)  2) NVIDIA  3) templates
    fonte = "deepseek"
    resultado_ia = gerar_edital_deepseek({
        "tipo_contrato": tipo_contrato,
        "descricao": descricao,
        "orgao": orgao,
        "uasg": (data.get("uasg") or "").strip(),
        "modalidade": modalidade,
        "criterio": data.get("criterio"),
        "valor": data.get("valor"),
        "vigencia": data.get("vigencia"),
        "justificativa": data.get("justificativa"),
        "contexto_extra": data.get("contexto_extra"),
    }, escopo=escopo)
    if not resultado_ia:
        logger.warning("DeepSeek indisponivel, tentando NVIDIA para uid=%s", uid)
        fonte = "nvidia"
        resultado_ia = nvidia_gerar_minuta(
            tipo_contrato, descricao, valor, vigencia_dias, contexto_extra
        )

    if resultado_ia:
        logger.info("Geracao via %s concluida em %.2fs para uid=%s", fonte, time.time() - start, uid)
        clausulas = _normalizar_clausulas(resultado_ia.get("clausulas", []))
        payload = {
            "modo": "geracao",
            "fonte": fonte,
            "escopo": escopo,
            "minuta": resultado_ia.get("minuta", ""),
            "clausulas": clausulas,
            "pontos_atencao": resultado_ia.get("pontos_atencao", []),
            "metadados": {
                "tipo": tipo_contrato,
                "descricao": descricao,
                "total_clausulas": len(clausulas),
            },
            "usuario_id": uid,
        }
        return (json.dumps(payload, ensure_ascii=False), 200, headers)

    logger.warning("DeepSeek e NVIDIA indisponiveis, usando fallback para uid=%s", uid)
    return _gerar_fallback(data, headers, uid)


def _normalizar_clausulas(clausulas):
    """Unifica o formato das clausulas vindas dos LLMs com o que a interface espera
    (titulo, texto, xai, explicacao, fundamento_legal, obrigatoria)."""
    normalizadas = []
    for c in clausulas or []:
        if not isinstance(c, dict):
            continue
        explicacao = c.get("explicacao") or c.get("explicacao_xai") or ""
        normalizadas.append({
            "titulo": c.get("titulo") or c.get("tipo") or "",
            "texto": c.get("texto") or "",
            "fundamento_legal": c.get("fundamento_legal") or c.get("fundamentacao") or "",
            "xai": bool(explicacao),
            "explicacao": explicacao,
            "obrigatoria": c.get("obrigatoria", True) is not False,
        })
    return normalizadas


def _gerar_fallback(data, headers, uid):
    tipo = (data.get("tipo_contrato") or data.get("tipo_contratacao") or "tecnologia").strip().lower()
    descricao = (data.get("descricao") or data.get("objeto") or "Objeto da contratacao").strip()
    orgao = (data.get("orgao") or "Orgao Publico").strip()
    modalidade = data.get("modalidade", "pregao")
    valor = data.get("valor", "0")
    vigencia = data.get("vigencia", "12 meses")

    criterios_map = {"menor_preco": "MENOR PRECO", "melhor_tecnica": "MELHOR TECNICA", "tecnica_preco": "TECNICA E PRECO", "maior_desconto": "MAIOR DESCONTO"}
    modalidades_map = {"pregao": "PREGAO ELETRONICO", "concorrencia": "CONCORRENCIA", "tomada_preco": "TOMADA DE PRECOS", "inexigibilidade": "INEXIGIBILIDADE", "dispensa": "DISPENSA DE LICITACAO"}
    criterio_nome = criterios_map.get(data.get("criterio"), "MENOR PRECO")
    modalidade_nome = modalidades_map.get(modalidade, modalidade.upper())

    tipos_clausulas = {
        "tecnologia": [
            {"titulo": "DO OBJETO", "texto": f"Contratacao de solucao de tecnologia: {descricao}", "xai": True, "explicacao": "Descricao detalhada reduz assimetrias informacionais (Williamson, 1985)."},
            {"titulo": "DA FUNDAMENTACAO LEGAL", "texto": "Lei 14.133/2021", "xai": False},
            {"titulo": "DOS NIVEIS DE SERVICO", "texto": "Disponibilidade 99,5%, tempo de resposta < 2s", "xai": True, "explicacao": "KPIs reduzem custo de monitoramento ex-post."},
            {"titulo": "DA PROPRIEDADE INTELECTUAL", "texto": "Codigo-fonte pertencente a Administracao", "xai": True, "explicacao": "Evita lock-in tecnologico."},
        ],
        "inovacao": [
            {"titulo": "DO OBJETO", "texto": f"Contratacao de solucao inovadora: {descricao}", "xai": True, "explicacao": "Inovacao requer especificacao por problemas, nao por solucoes."},
            {"titulo": "DA FUNDAMENTACAO LEGAL", "texto": "LC 182/2021 (Marco Legal das Startups)", "xai": False},
            {"titulo": "DA GARANTIA", "texto": "Garantia de 5% do valor do contrato", "xai": True, "explicacao": "Protege o erario contra hold-up (Williamson, 1985)."},
        ],
        "sustentavel": [
            {"titulo": "DO OBJETO", "texto": f"Contratacao sustentavel: {descricao}", "xai": True},
            {"titulo": "DOS CRITERIOS DE SUSTENTABILIDADE", "texto": "ISO 14001, embalagens reciclaveis", "xai": True, "explicacao": "ODS 12 - Agenda 2030 ONU."},
        ],
    }

    clausulas = tipos_clausulas.get(tipo, tipos_clausulas["tecnologia"])

    minuta = f"""{modalidade_nome}

========================================================================
                             PREAMBULO
========================================================================

{orgao} torna publico que realizara {modalidade_nome}, do tipo {criterio_nome}.

========================================================================
                             DO OBJETO
========================================================================

{descricao}

========================================================================
                       DA FUNDAMENTACAO LEGAL
========================================================================

Lei 14.133/2021 e legislacao correlata.

========================================================================
                        DO VALOR ESTIMADO
========================================================================

R$ {valor}

========================================================================
                      DO PRAZO DE VIGENCIA
========================================================================

{vigencia}
"""

    return (json.dumps({
        "modo": "geracao",
        "fonte": "template",
        "minuta": minuta,
        "clausulas": clausulas,
        "metadados": {"tipo": tipo, "descricao": descricao, "total_clausulas": len(clausulas)},
        "usuario_id": uid,
    }, ensure_ascii=False), 200, headers)


@functions_framework.http
def analisar_minuta(request):
    """Endpoint HTTP: POST com {texto, valor?, vigencia_dias?} (modo default = avaliacao)
    ou {modo: geracao, ...} para geracao de minutas.

    Requer token Firebase Auth (Authorization: Bearer <token>).
    Retorna JSON com score, lacunas, clausulas, explicacoes XAI,
    predicao do Random Forest e SHAP (modo avaliacao) ou
    minuta + clausulas geradas (modo geracao).

    Cada requisicao gera um registro na colecao `logs/` do Firestore
    com uid, email, orgaoId, modo, duracao, sucesso/erro.
    """
    import time
    start_ts = time.time()

    # Habilita CORS para origens autorizadas (whitelist).
    # Antes estava "*" (permissivo) — corrigido em 19/07/2026 para reduzir superficie de ataque.
    origin = request.headers.get("Origin", "").strip()
    if origin in [o.strip() for o in ALLOWED_ORIGINS]:
        cors_origin = origin
    else:
        cors_origin = PRIMARY_ORIGIN

    if request.method == "OPTIONS":
        headers = {
            "Access-Control-Allow-Origin": cors_origin,
            "Vary": "Origin",
            "Access-Control-Allow-Methods": "POST, OPTIONS",
            "Access-Control-Allow-Headers": "Content-Type, Authorization, X-Codigo-Acesso",
            "Access-Control-Max-Age": "3600",
        }
        return ("", 204, headers)

    headers = {
        "Access-Control-Allow-Origin": cors_origin,
        "Vary": "Origin",
    }

    uid, email, claims, erro_auth = (None, None, {}, None)

    def _finalizar(status_code, body_str, *, modo="avaliacao", extras=None):
        duracao_ms = (time.time() - start_ts) * 1000.0
        sucesso = 200 <= status_code < 400
        _registrar_audit_log(
            "api_analisar",
            request,
            uid=uid,
            email=email,
            claims=claims,
            sucesso=sucesso,
            status_code=status_code,
            duracao_ms=duracao_ms,
            extras={"modo": modo, **(extras or {})},
        )
        return (body_str, status_code, headers)

    # === Validacao de autenticacao ===
    uid, email, claims, erro_auth = _obter_uid_email_claims(request)
    if erro_auth:
        return _finalizar(
            401,
            json.dumps({"erro": erro_auth, "code": "unauthorized"}),
            extras={"subtipo": "auth"},
        )

    # === Rate limiting (configuravel via MAX_REQ_PER_MIN; 0 = desativado) ===
    if not _verificar_rate_limit(uid):
        logger.warning("Rate limit excedido para uid=%s (limite=%s)", uid, _LIMITE_REQ_POR_MINUTO)
        return _finalizar(
            429,
            json.dumps({
                "erro": f"Limite de requisicoes excedido ({_LIMITE_REQ_POR_MINUTO}/min). Aguarde e tente novamente.",
                "code": "rate_limit",
            }),
            extras={"subtipo": "rate_limit"},
        )

    # === Processamento do corpo ===
    try:
        data = _extrair_dados(request)
    except Exception as exc:
        return _finalizar(
            400,
            json.dumps({"erro": f"Corpo da requisicao invalido: {exc}"}),
            extras={"subtipo": "body_parse"},
        )

    modo = (data.get("modo") or "avaliacao").strip().lower()

    # Resumo em linguagem simples (DeepSeek) de um resultado de avaliacao ja calculado.
    if modo == "resumo":
        resultado = data.get("resultado")
        if not isinstance(resultado, dict):
            return _finalizar(
                400,
                json.dumps({"erro": "Informe o campo 'resultado' com o JSON da avaliacao."}),
                modo="resumo",
                extras={"subtipo": "sem_resultado"},
            )
        texto_original = str(data.get("texto") or "")[:MAX_TAMANHO_TEXTO]
        if texto_original and not resultado.get("fase_ciclo"):
            resultado["fase_ciclo"] = identificar_fase(texto_original)
        # So um trecho anonimizado (sem CPF/e-mail/telefone/matricula) sai para a API externa.
        trecho = extrair_trecho(texto_original) if texto_original else ""
        texto, erro = gerar_resumo_leigo(resultado, trecho)
        if not texto:
            return _finalizar(
                503,
                json.dumps({"erro": "Resumo automatico indisponivel no momento.", "detalhe": erro}),
                modo="resumo",
                extras={"subtipo": "deepseek_falha"},
            )
        return _finalizar(
            200,
            json.dumps({"resumo": texto, "fonte": "deepseek"}, ensure_ascii=False),
            modo="resumo",
        )

    if modo == "geracao":
        try:
            body, status, hdrs = _executar_geracao(data, headers, uid)
            # Chama audit log manualmente aqui pois _executar_geracao ja retorna
            # tuple pronto; substituimos por _finalizar com os mesmos parametros.
            duracao_ms = (time.time() - start_ts) * 1000.0
            _registrar_audit_log(
                "api_analisar",
                request,
                uid=uid,
                email=email,
                claims=claims,
                sucesso=(200 <= status < 400),
                status_code=status,
                duracao_ms=duracao_ms,
                extras={
                    "modo": "geracao",
                    "fonte": "geracao_inline",
                },
            )
            return (body, status, hdrs)
        except Exception as exc:
            return _finalizar(
                500,
                json.dumps({"erro": f"Falha na geracao: {exc}"}),
                modo="geracao",
                extras={"subtipo": "geracao_exception"},
            )

    try:
        texto, metadados = _tratar_corpo(data)
    except ValueError as exc:
        return _finalizar(
            400,
            json.dumps({"erro": str(exc)}),
            extras={"subtipo": "tratar_corpo"},
        )

    if not texto:
        return _finalizar(
            400,
            json.dumps({"erro": "Informe o texto da minuta (campo 'texto')."}),
            extras={"subtipo": "sem_texto"},
        )

    # === Execucao do pipeline ML ===
    try:
        resultado = analisar_risco_contratual(texto, metadados)
        recomendacoes = gerar_recomendacoes(
            resultado.get("lacunas", []),
            resultado.get("clausulas_encontradas", []),
            resultado.get("features_shap"),
        )
        explicacoes_clausulas = gerar_explicacoes_clausulas(
            resultado.get("clausulas_encontradas", [])
        )

        payload = {
            "score": resultado.get("score"),
            "classificacao": resultado.get("classificacao"),
            "clausulas_encontradas": resultado.get("clausulas_encontradas", []),
            "explicacoes_clausulas": explicacoes_clausulas,
            "lacunas": resultado.get("lacunas", []),
            "recomendacoes": recomendacoes,
            "rf_proba": resultado.get("rf_proba"),
            "rf_proba_bruto": resultado.get("rf_proba_bruto"),
            "rf_score": resultado.get("rf_score"),
            "risco_ml": resultado.get("risco_ml"),
            "limiares": resultado.get("limiares", {}),
            "features_shap": resultado.get("features_shap", []),
            "termos_risco": resultado.get("termos_risco", []),
            "contrafactuais": resultado.get("contrafactuais", []),
            "orgao_perfil": resultado.get("orgao_perfil", {}),
            "target_definicao": resultado.get("target_definicao"),
            "modelo_treinado": resultado.get("modelo_treinado", False),
            "metricas_treino": resultado.get("metricas_treino", {}),
            "fase_ciclo": identificar_fase(texto),
            "usuario_id": uid,
        }
        return _finalizar(
            200,
            json.dumps(payload, ensure_ascii=False),
            modo="avaliacao",
            extras={
                "score": payload["score"],
                "risco_ml": payload["risco_ml"],
                "rf_proba": payload["rf_proba"],
                "clausulasQtd": len(payload["clausulas_encontradas"]),
                "lacunasQtd": len(payload["lacunas"]),
            },
        )
    except Exception as exc:  # Erro de inferencia
        return _finalizar(
            500,
            json.dumps({"erro": f"Falha ao analisar minuta: {exc}"}),
            modo="avaliacao",
            extras={"subtipo": "ml_exception"},
        )


@functions_framework.http
def set_admin_claim(request):
    """Endpoint HTTP: POST para definir custom claim 'admin' em um usuario.

    Body: { "uid": "...", "admin": true/false, "secret": "..." }

    A segurança é feita via SHARED_SECRET no env var. Apenas o proprietario
    do projeto pode definir custom claims atraves deste endpoint, usando
    o segredo que ele configurou.

    USO INICIAL (para criar o primeiro admin):
        1. Configure o env var ADMIN_SETUP_SECRET no Firebase Functions
        2. Faca POST com uid do admin e admin=true
        3. Apos a definicao, REMOVA o env var ADMIN_SETUP_SECRET por seguranca
    """
    # Habilita CORS
    if request.method == "OPTIONS":
        headers = {
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "POST, OPTIONS",
            "Access-Control-Allow-Headers": "Content-Type",
            "Access-Control-Max-Age": "3600",
        }
        return ("", 204, headers)

    headers = {"Access-Control-Allow-Origin": "*"}

    SHARED_SECRET = os.environ.get("ADMIN_SETUP_SECRET", "")
    if not SHARED_SECRET:
        return (json.dumps({"erro": "ADMIN_SETUP_SECRET nao configurado"}), 403, headers)

    try:
        data = request.get_json(silent=True) or {}
        if data.get("secret") != SHARED_SECRET:
            return (json.dumps({"erro": "Segredo invalido"}), 401, headers)

        uid = data.get("uid")
        admin = data.get("admin", True)

        if not uid:
            return (json.dumps({"erro": "uid obrigatorio"}), 400, headers)

        # Inicializar Firebase Admin SDK
        import firebase_admin
        from firebase_admin import auth, credentials

        if not firebase_admin._apps:
            cred = credentials.ApplicationDefault()
            firebase_admin.initialize_app(cred, {"projectId": FIREBASE_PROJECT_ID})

        # Definir custom claim
        user = auth.set_custom_user_claims(uid, {"admin": bool(admin)})
        return (json.dumps({
            "sucesso": True,
            "uid": uid,
            "admin": bool(admin),
            "mensagem": f"Custom claim 'admin={admin}' definida para {uid}. Usuario deve fazer logout/login para o token ser atualizado."
        }), 200, headers)
    except Exception as exc:
        return (json.dumps({"erro": f"Falha: {exc}"}), 500, headers)

