"""
Utilitarios de features compartilhados entre treino e inferencia.

Tudo o que o modelo ve em producao precisa ser calculado aqui tambem no
treinamento. Manter duas implementacoes (uma em train_models.py e outra em
risk_engine.py) foi a causa de desvios silenciosos no passado — por exemplo,
features de texto calculadas sobre a minuta inteira no runtime e sobre o
objeto no treino.

Principais funcoes:
    normalizar(texto)        -> minusculas e sem acentos, preservando o tamanho
    extrair_objeto(texto)    -> trecho do objeto dentro da minuta
    features_texto(texto)    -> estatisticas lexicais + lexico juridico/tecnico
    is_complexa(texto)       -> mesmo criterio do construtor de datasets (PNCP)
    score_tecnico(texto)     -> contagem de termos de tecnologia/inovacao
"""

import re
import unicodedata

# ---------------------------------------------------------------------------
# Normalizacao
# ---------------------------------------------------------------------------

def _sem_acento_char(caractere):
    """Devolve a forma sem acento de um caractere, preservando 1:1.

    Remove apenas marcas combinantes (NFKD + filtro). Assim o texto
    normalizado tem o mesmo comprimento do original e os indices de um
    match em `normalizar(texto)` podem ser usados para fatiar o original.
    """
    decomposto = unicodedata.normalize("NFKD", caractere)
    base = "".join(ch for ch in decomposto if not unicodedata.combining(ch))
    return base[:1] if base else caractere


def normalizar(texto):
    """Minusculas, sem acentos, com o mesmo comprimento do original."""
    if not texto:
        return ""
    return "".join(_sem_acento_char(c) for c in str(texto)).lower()


def chave_orgao(nome):
    """Chave de comparacao para o nome do orgao (sem acento, espacos unicos)."""
    return re.sub(r"\s+", " ", normalizar(nome)).strip()


# ---------------------------------------------------------------------------
# Objeto
# ---------------------------------------------------------------------------

# O treino usa o campo `objeto` do PNCP (15-30 palavras). A minuta enviada
# pelo usuario e um documento inteiro. Extrair o objeto antes de calcular
# features textuais mantem treino e inferencia no mesmo dominio.
_PADRAO_OBJETO = re.compile(
    r"(?:do\s+objeto|objeto\s*:|objeto\s+da|objeto\s+do|1\.\s*do\s+objeto)"
    r"(.*?)"
    r"(?:da\s+fundamenta|do\s+prazo|da\s+vigencia|da\s+vigência|da\s+habilitacao|"
    r"da\s+habilitação|dos\s+criterios|dos\s+critérios|das\s+condicoes|"
    r"das\s+condições|da\s+justificativa|do\s+valor|$)",
    re.DOTALL,
)


def extrair_objeto(texto):
    """Extrai a secao do objeto da minuta.

    Retorna o trecho original (com acentos) correspondente ao objeto. Se nao
    encontrar o marcador, devolve as primeiras 500 palavras do texto.
    """
    if not texto:
        return ""
    texto = str(texto)
    normalizado = normalizar(texto)
    match = _PADRAO_OBJETO.search(normalizado)
    if match and match.group(1):
        trecho = texto[match.start(1):match.end(1)].strip()
        if len(trecho.split()) >= 3:
            return trecho[:3000]
    palavras = texto.split()
    return " ".join(palavras[:500]) if len(palavras) > 500 else texto


# ---------------------------------------------------------------------------
# Lexico
# ---------------------------------------------------------------------------

LEXICO = {
    "juridico": [
        "lei", "artigo", "contrato", "clausula", "edital", "licitacao",
        "administracao", "publica", "rescisao", "penalidade", "garantia",
        "vigencia", "sanção", "sancao", "inciso", "paragrafo",
    ],
    "tecnico": [
        "tecnologia", "software", "sistema", "plataforma", "aplicativo",
        "digital", "dados", "api", "servidor", "nuvem", "algoritmo",
        "inteligencia", "automacao", "suporte", "manutencao",
    ],
    "inovacao": [
        "inovacao", "pesquisa", "desenvolvimento", "p&d", "startup",
        "govtech", "prototipo", "experimental",
    ],
    "sustentavel": [
        "sustentavel", "ambiental", "esg", "reciclagem", "logistica",
        "reversa", "energia", "eficiencia", "carbono",
    ],
    "urgencia": [
        "urgencia", "emergencia", "imediato", "prazo curto",
        "carater emergencial",
    ],
    "dispensa": [
        "dispensa", "inexigibilidade", "credenciamento", "adesao",
        "ata de registro",
    ],
    "risco": [
        "multa", "penalidade", "rescisao", "suspensao", "inadimplemento",
        "atraso", "glosa", "retencao",
    ],
}

# Lista do construtor de datasets (scripts/construir_datasets_pncp.py):
# e o criterio de "compra complexa" do PNCP.
KW_COMPLEXA = [
    "tecnologia", "software", "nuvem", "inteligencia artificial",
    "inovacao", "p&d", "pesquisa e desenvolvimento", "startup",
    "sustentavel", "energia limpa", "eficiencia energetica", "reciclagem",
    "logistica reversa", "esg",
]

# Lista do modelo de producao para "especificidade tecnica".
KW_TECNICO_SCORE = [
    "tecnologia", "software", "nuvem", "inteligencia artificial",
    "inovacao", "p&d", "pesquisa e desenvolvimento", "startup",
    "sustentavel", "energia limpa", "eficiencia energetica", "reciclagem",
    "logistica reversa", "esg",
]

_PADRAO_TOKENS = re.compile(r"[a-z0-9]+")


def _termo_presente(termo, texto_normalizado, tokens):
    """Presenca de um termo, com fronteira de palavra quando for 1 token."""
    termo = normalizar(termo)
    if " " in termo:
        return termo in texto_normalizado
    return termo in tokens


def features_texto(texto):
    """Estatisticas lexicais e lexico tematico do trecho de objeto.

    Retorna um dicionario com as mesmas chaves usadas no treinamento:
        objeto_palavras, objeto_palavras_unicas, complexidade_lexica,
        n_sentencas, palavras_por_sentenca, pct_palavras_longas,
        pct_numeros, score_tecnico, kw_juridico ... kw_risco, is_complexa
    """
    texto = str(texto or "")
    normalizado = normalizar(texto)
    tokens = _PADRAO_TOKENS.findall(normalizado)
    n = len(tokens)
    unicas = len(set(tokens))
    sentencas = max(1, len(re.split(r"[.;:!?]", texto)))
    longas = sum(1 for t in tokens if len(t) >= 9)
    com_digito = sum(1 for t in tokens if any(ch.isdigit() for ch in t))
    conjunto = set(tokens)

    features = {
        "objeto_palavras": n,
        "objeto_palavras_unicas": unicas,
        "complexidade_lexica": unicas / max(1, n),
        "n_sentencas": sentencas,
        "palavras_por_sentenca": n / sentencas,
        "pct_palavras_longas": longas / max(1, n),
        "pct_numeros": com_digito / max(1, n),
        "score_tecnico": sum(
            1 for termo in KW_TECNICO_SCORE
            if _termo_presente(termo, normalizado, conjunto)
        ),
        "is_complexa": int(any(
            _termo_presente(termo, normalizado, conjunto) for termo in KW_COMPLEXA
        )),
    }
    for categoria, termos in LEXICO.items():
        features["kw_" + categoria] = sum(
            1 for termo in termos
            if _termo_presente(termo, normalizado, conjunto)
        )
    return features


def is_complexa(texto):
    """1 se o objeto casa com o criterio de compra complexa do PNCP."""
    normalizado = normalizar(texto or "")
    tokens = set(_PADRAO_TOKENS.findall(normalizado))
    return int(any(
        _termo_presente(termo, normalizado, tokens) for termo in KW_COMPLEXA
    ))


def score_tecnico(texto):
    """Contagem de termos de tecnologia/inovacao/sustentabilidade."""
    normalizado = normalizar(texto or "")
    tokens = set(_PADRAO_TOKENS.findall(normalizado))
    return sum(
        1 for termo in KW_TECNICO_SCORE
        if _termo_presente(termo, normalizado, tokens)
    )


def rotulo_feature(nome):
    """Rotulo legivel para a interface e para o parecer."""
    return ROTULOS_FEATURES.get(nome, nome)


ROTULOS_FEATURES = {
    "objeto_palavras": "Extensão do objeto",
    "objeto_palavras_unicas": "Vocabulário do objeto",
    "complexidade_lexica": "Diversidade lexical do objeto",
    "n_sentencas": "Número de frases do objeto",
    "palavras_por_sentenca": "Palavras por frase",
    "pct_palavras_longas": "Densidade de palavras longas",
    "pct_numeros": "Densidade de números",
    "score_tecnico": "Menções a tecnologia e inovação",
    "is_complexa": "Objeto classificado como compra complexa",
    "valor_log": "Valor estimado",
    "valor_por_dia_log": "Valor por dia de vigência",
    "valor_por_palavra_log": "Valor por palavra do objeto",
    "valor_vs_orgao_log": "Valor frente à média do órgão",
    "vigencia_log": "Vigência do contrato",
    "uf_encoded": "Unidade federativa",
    "tipo_encoded": "Instrumento contratual",
    "ano": "Ano do contrato",
    "if_anomaly_score": "Atipicidade textual (Isolation Forest)",
    "if_is_anomaly": "Padrão textual atípico",
    "interacao_if_valor": "Atipicidade × valor",
    "interacao_if_vigencia": "Atipicidade × vigência",
    "risco_textual": "Risco textual do objeto (TF-IDF + regressão)",
    "orgao_n_log": "Volume histórico do órgão",
    "orgao_eventos_prior": "Taxa histórica de eventos do órgão",
    "orgao_valor_medio_prior": "Valor médio histórico do órgão",
    "kw_juridico": "Termos jurídicos",
    "kw_tecnico": "Termos técnicos",
    "kw_inovacao": "Termos de inovação",
    "kw_sustentavel": "Termos de sustentabilidade",
    "kw_urgencia": "Termos de urgência",
    "kw_dispensa": "Termos de dispensa/inexigibilidade",
    "kw_risco": "Termos de risco contratual",
}
