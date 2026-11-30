"""Identificacao da fase do ciclo de contratacao (Lei 14.133/2021).

Classifica o documento (DFD, ETP, TR, edital, contrato, aditivo...) por
regras deterministicas, deduz a fase do ciclo e verifica o checklist legal
exigido para aquele tipo de documento. Roda localmente: nenhum texto sai
da funcao.
"""
import re
import unicodedata

FASES = {
    "planejamento": {"ordem": 1, "nome": "Planejamento (fase preparatoria)"},
    "selecao": {"ordem": 2, "nome": "Selecao do fornecedor"},
    "contratacao": {"ordem": 3, "nome": "Formalizacao da contratacao"},
    "execucao": {"ordem": 4, "nome": "Gestao e execucao contratual"},
}

# codigo -> (nome, fase, regex do titulo/cabecalho)
TIPOS_DOCUMENTO = {
    "dfd": ("Documento de Formalizacao da Demanda (DFD)", "planejamento",
            r"documento de formalizacao d[ae] demanda|\bdfd\b"),
    "etp": ("Estudo Tecnico Preliminar (ETP)", "planejamento",
            r"estudo tecnico preliminar|\betp\b"),
    "tr": ("Termo de Referencia / Projeto Basico", "planejamento",
           r"termo de referencia|projeto basico"),
    "edital": ("Edital de licitacao", "selecao",
               r"edital d[eo] (pregao|concorrencia|licitacao|leilao|concurso|credenciamento)|aviso de licitacao|\bedital n"),
    "aviso_direta": ("Aviso de contratacao direta", "selecao",
                     r"aviso de (dispensa|contratacao direta|inexigibilidade)"),
    "arp": ("Ata de Registro de Precos", "contratacao",
            r"ata de registro de precos"),
    "contrato": ("Contrato administrativo", "contratacao",
                 r"(termo de )?contrato (administrativo )?n|clausula primeira|instrumento de contrato"),
    "aditivo": ("Termo aditivo / apostilamento", "execucao",
                r"termo aditivo|apostilamento|termo de aditamento"),
    "fiscalizacao": ("Relatorio de fiscalizacao / recebimento", "execucao",
                     r"relatorio de fiscalizacao|termo de recebimento (provisorio|definitivo)|relatorio circunstanciado|atestado de execucao"),
}

MODALIDADES = [
    ("inexigibilidade", "Inexigibilidade (art. 74)", r"inexigibilidade|art\.? ?74\b"),
    ("dispensa", "Dispensa de licitacao (art. 75)", r"dispensa de licitacao|dispensa eletronica|art\.? ?75\b"),
    ("pregao", "Pregao", r"\bpregao\b"),
    ("concorrencia", "Concorrencia", r"\bconcorrencia\b"),
    ("dialogo", "Dialogo competitivo", r"dialogo competitivo"),
    ("leilao", "Leilao", r"\bleilao\b"),
    ("concurso", "Concurso", r"\bconcurso\b"),
]

_VALOR = r"valor estimado|custo estimado|estimativa d[eo] (valor|preco|custo|despesa)|r\$ ?\d"
_ORCAMENTO = r"adequacao orcamentaria|dotacao orcamentaria|unidade orcamentaria|credito(s)? orcamentario|elemento de despesa|categoria de despesa|recursos orcamentarios"

# (item, base legal, regex, obrigatorio)
CHECKLISTS = {
    "dfd": [
        ("Justificativa da necessidade", "Lei 14.133, art. 12, VII; art. 18", r"justificativa|necessidade", True),
        ("Quantidade/estimativa preliminar", "Lei 14.133, art. 18", r"quantidade|quantitativ|estimativa", True),
        ("Previsao no Plano de Contratacoes Anual", "Lei 14.133, art. 12, VII", r"plano de contratacoes anual|\bpca\b", True),
        ("Data pretendida / prazo", "Lei 14.133, art. 18", r"data pretendida|prazo|cronograma", False),
        ("Area requisitante e responsavel", "Lei 14.133, art. 18", r"requisitante|demandante|responsavel", True),
    ],
    "etp": [
        ("Descricao da necessidade (I)", "Lei 14.133, art. 18, par. 1, I", r"necessidade", True),
        ("Alinhamento ao PCA (II)", "Lei 14.133, art. 18, par. 1, II", r"plano de contratacoes anual|\bpca\b|planejamento", False),
        ("Requisitos da contratacao (III)", "Lei 14.133, art. 18, par. 1, III", r"requisitos", False),
        ("Estimativa das quantidades (IV)", "Lei 14.133, art. 18, par. 1, IV", r"quantidade|quantitativ|memoria de calculo", True),
        ("Levantamento de mercado / alternativas (V)", "Lei 14.133, art. 18, par. 1, V", r"levantamento de mercado|alternativas|solucoes (disponiveis|de mercado)", False),
        ("Estimativa do valor (VI)", "Lei 14.133, art. 18, par. 1, VI", _VALOR, True),
        ("Descricao da solucao como um todo (VII)", "Lei 14.133, art. 18, par. 1, VII", r"descricao da solucao|solucao como um todo", False),
        ("Justificativa do parcelamento (VIII)", "Lei 14.133, art. 18, par. 1, VIII", r"parcelamento", True),
        ("Resultados pretendidos (IX)", "Lei 14.133, art. 18, par. 1, IX", r"resultados pretendidos|beneficios", False),
        ("Impactos ambientais (XII)", "Lei 14.133, art. 18, par. 1, XII", r"impactos ambientais|sustentab", False),
        ("Posicionamento conclusivo (XIII)", "Lei 14.133, art. 18, par. 1, XIII", r"posicionamento conclusivo|viabilidade|conclusao", True),
    ],
    "tr": [
        ("Objeto, quantitativos e vigencia (a)", "Lei 14.133, art. 6, XXIII, a", r"objeto", True),
        ("Fundamentacao da contratacao (b)", "Lei 14.133, art. 6, XXIII, b", r"fundamentacao|justificativa|necessidade da contratacao", True),
        ("Descricao da solucao como um todo (c)", "Lei 14.133, art. 6, XXIII, c", r"descricao (global )?da solucao|solucao como um todo", True),
        ("Requisitos da contratacao (d)", "Lei 14.133, art. 6, XXIII, d", r"requisitos", True),
        ("Modelo de execucao do objeto (e)", "Lei 14.133, art. 6, XXIII, e", r"modelo de execucao|forma e prazo de execucao|local de execucao", True),
        ("Modelo de gestao do contrato (f)", "Lei 14.133, art. 6, XXIII, f", r"modelo de gestao|fiscalizacao|gestor do contrato|fiscal do contrato", True),
        ("Criterios de medicao e pagamento (g)", "Lei 14.133, art. 6, XXIII, g", r"medicao|pagamento", True),
        ("Forma e criterios de selecao do fornecedor (h)", "Lei 14.133, art. 6, XXIII, h", r"selecao do fornecedor|forma de contratacao|criterio de julgamento|razao da escolha|inexigibilidade|dispensa", True),
        ("Estimativa do valor (i)", "Lei 14.133, art. 6, XXIII, i", _VALOR, True),
        ("Adequacao orcamentaria (j)", "Lei 14.133, art. 6, XXIII, j", _ORCAMENTO, True),
        ("Sancoes / penalidades", "Lei 14.133, arts. 155-163", r"sanc|penalidad|multa", False),
        ("Matriz de riscos / gestao de riscos", "Lei 14.133, art. 22", r"matriz de riscos|mapa de riscos|analise de riscos", False),
        ("Criterios de sustentabilidade", "Lei 14.133, art. 5 e art. 11, IV", r"sustentab", False),
    ],
    "edital": [
        ("Objeto da licitacao", "Lei 14.133, art. 25", r"objeto", True),
        ("Regras de participacao/convocacao", "Lei 14.133, art. 25", r"participacao|condicoes de participacao|credenciamento", True),
        ("Criterio de julgamento", "Lei 14.133, art. 33", r"criterio de julgamento|menor preco|maior desconto|tecnica e preco|melhor tecnica", True),
        ("Habilitacao", "Lei 14.133, arts. 62-70", r"habilitacao", True),
        ("Impugnacao e recursos", "Lei 14.133, arts. 164-165", r"impugna|recurso", True),
        ("Sancoes", "Lei 14.133, arts. 155-163", r"sanc|penalidad|multa", True),
        ("Fiscalizacao e gestao do contrato", "Lei 14.133, art. 25 e art. 117", r"fiscaliza|gestao do contrato", True),
        ("Condicoes de pagamento", "Lei 14.133, art. 25", r"pagamento", True),
        ("Indice de reajuste", "Lei 14.133, art. 25, par. 7", r"reajust", True),
        ("Matriz de riscos", "Lei 14.133, art. 22", r"matriz de riscos", False),
        ("Prazo de entrega/execucao", "Lei 14.133, art. 25", r"prazo de (entrega|execucao)|entrega do objeto", True),
    ],
    "aviso_direta": [
        ("Objeto", "Lei 14.133, art. 75, par. 3", r"objeto", True),
        ("Prazo para propostas", "Lei 14.133, art. 75, par. 3", r"prazo|propostas", True),
        ("Fundamento da contratacao direta", "Lei 14.133, arts. 74-75", r"art\.? ?7[45]|dispensa|inexigibilidade", True),
        ("Valor estimado", "Lei 14.133, art. 72, II", _VALOR, True),
    ],
    "contrato": [
        ("Objeto e seus elementos (I)", "Lei 14.133, art. 92, I", r"objeto", True),
        ("Vinculacao ao edital/proposta (II)", "Lei 14.133, art. 92, II", r"vincula|proposta|edital|termo de referencia", True),
        ("Legislacao aplicavel (III)", "Lei 14.133, art. 92, III", r"14\.133|legislacao aplicavel", True),
        ("Regime de execucao (IV)", "Lei 14.133, art. 92, IV", r"regime de execucao|empreitada|execucao indireta", True),
        ("Preco, pagamento e reajuste (V)", "Lei 14.133, art. 92, V", r"pagamento", True),
        ("Indice de reajuste (V)", "Lei 14.133, art. 92, V e par. 3", r"reajust|ipca|igp", True),
        ("Prazos de execucao e recebimento (VII)", "Lei 14.133, art. 92, VII", r"prazo", True),
        ("Credito orcamentario (VIII)", "Lei 14.133, art. 92, VIII", _ORCAMENTO + r"|dotacao", True),
        ("Matriz de riscos (IX)", "Lei 14.133, art. 92, IX", r"matriz de riscos", False),
        ("Prazo para resposta a reequilibrio (X/XI)", "Lei 14.133, art. 92, X e XI", r"reequilibrio|repactuacao", False),
        ("Garantias (XII)", "Lei 14.133, art. 92, XII; art. 96", r"garantia", False),
        ("Penalidades (XIV)", "Lei 14.133, art. 92, XIV", r"sanc|penalidad|multa", True),
        ("Manutencao da habilitacao (XVI)", "Lei 14.133, art. 92, XVI", r"habilitacao|condicoes de habilitacao", True),
        ("Casos de extincao (XIX)", "Lei 14.133, art. 92, XIX; arts. 137-139", r"extincao|rescisao", True),
        ("Foro (par. 1)", "Lei 14.133, art. 92, par. 1", r"\bforo\b", True),
    ],
    "arp": [
        ("Objeto e precos registrados", "Lei 14.133, art. 82", r"preco|objeto", True),
        ("Validade da ata", "Lei 14.133, art. 84", r"validade|vigencia", True),
        ("Quantidades maximas", "Lei 14.133, art. 82, IV", r"quantidade", True),
        ("Adesao de nao participantes (carona)", "Lei 14.133, art. 86", r"adesao|nao participante|carona", False),
        ("Cancelamento do registro", "Lei 14.133, art. 82, VIII", r"cancelamento", True),
    ],
    "aditivo": [
        ("Justificativa da alteracao", "Lei 14.133, art. 124", r"justificativa|motivo", True),
        ("Fundamento legal da alteracao", "Lei 14.133, arts. 107, 124, 125, 134", r"art\.? ?(107|124|125|134)", True),
        ("Respeito aos limites de 25%/50%", "Lei 14.133, art. 125", r"25 ?%|vinte e cinco por cento|50 ?%|limite", False),
        ("Parecer juridico", "Lei 14.133, art. 53, par. 4", r"parecer juridico|analise juridica", True),
        ("Dotacao orcamentaria", "Lei 14.133, art. 92, VIII", _ORCAMENTO + r"|dotacao", True),
        ("Ratificacao das demais clausulas", "Pratica administrativa", r"ratific|permanecem inalterad|demais clausulas", True),
    ],
    "fiscalizacao": [
        ("Registro das ocorrencias", "Lei 14.133, art. 117, par. 1", r"ocorrencia|registro", True),
        ("Conformidade com o contratado", "Lei 14.133, art. 140", r"conformidade|especificac", True),
        ("Recebimento provisorio/definitivo", "Lei 14.133, art. 140", r"recebimento", True),
        ("Indicacao de glosas/sancoes", "Lei 14.133, arts. 155-163", r"glosa|sanc|penalidad", False),
    ],
}

# Contratacao direta: art. 72 aplica-se a qualquer documento do processo
CHECKLIST_CONTRATACAO_DIRETA = [
    ("Documento de formalizacao/ETP/TR (I)", "Lei 14.133, art. 72, I", r"formalizacao d[ae] demanda|estudo tecnico preliminar|termo de referencia|projeto basico", True),
    ("Estimativa de despesa (II)", "Lei 14.133, art. 72, II", _VALOR, True),
    ("Parecer juridico/tecnico (III)", "Lei 14.133, art. 72, III", r"parecer juridico|parecer tecnico|analise juridica", True),
    ("Demonstracao de recursos orcamentarios (IV)", "Lei 14.133, art. 72, IV", _ORCAMENTO, True),
    ("Habilitacao do contratado (V)", "Lei 14.133, art. 72, V", r"habilitacao|regularidade fiscal|certid", True),
    ("Razao da escolha do contratado (VI)", "Lei 14.133, art. 72, VI", r"razao da escolha|escolha d[ao] (contratad|empresa|fornecedor)", True),
    ("Justificativa de preco (VII)", "Lei 14.133, art. 72, VII; art. 23, par. 4", r"justificativa d[eo] preco|compatibilidade d[eo]s? preco|precos praticados|notas fiscais emitidas|pesquisa de preco", True),
    ("Autorizacao da autoridade competente (VIII)", "Lei 14.133, art. 72, VIII", r"autorizacao da autoridade|autoridade competente", True),
]
CHECKLIST_INEXIGIBILIDADE = [
    ("Inviabilidade de competicao demonstrada", "Lei 14.133, art. 74, caput", r"inviabilidade de competicao|inviavel a competicao", True),
    ("Notoria especializacao comprovada", "Lei 14.133, art. 74, III e par. 3", r"notoria especializacao", True),
    ("Natureza predominantemente intelectual", "Lei 14.133, art. 74, III", r"natureza (predominantemente )?intelectual", True),
]


def _normalizar(texto):
    sem_acento = unicodedata.normalize("NFKD", texto or "")
    sem_acento = "".join(c for c in sem_acento if not unicodedata.combining(c))
    return re.sub(r"[ \t]+", " ", sem_acento.lower())


def _verificar(itens, texto_norm):
    return [
        {"item": item, "base_legal": base, "atendido": bool(re.search(rx, texto_norm)), "obrigatorio": obrig}
        for item, base, rx, obrig in itens
    ]


def identificar_fase(texto):
    """Retorna dict com documento, fase, modalidade, confianca e checklist legal."""
    norm = _normalizar(texto)
    cabecalho = norm[:1500]

    # Posicao da primeira ocorrencia de cada tipo no inicio do texto (titulo).
    posicoes = {}
    for codigo, (_nome, _fase, rx) in TIPOS_DOCUMENTO.items():
        m = re.search(rx, norm[:300])
        if m:
            posicoes[codigo] = m.start()
    primeiro_no_titulo = min(posicoes, key=posicoes.get) if posicoes else None

    pontuacao = {}
    for codigo, (_nome, _fase, rx) in TIPOS_DOCUMENTO.items():
        no_cabecalho = len(re.findall(rx, cabecalho))
        no_corpo = len(re.findall(rx, norm))
        # O titulo pesa muito mais: um TR cita "edital" e "contrato" no corpo, e um
        # aditivo cita "contrato" no proprio titulo ("termo aditivo ao contrato n...").
        if codigo == primeiro_no_titulo:
            bonus_titulo = 10
        elif codigo in posicoes:
            bonus_titulo = 2
        else:
            bonus_titulo = 0
        pontuacao[codigo] = 5 * no_cabecalho + min(no_corpo, 5) + bonus_titulo

    ordenados = sorted(pontuacao.items(), key=lambda kv: kv[1], reverse=True)
    melhor, pontos = ordenados[0]
    segundo = ordenados[1][1] if len(ordenados) > 1 else 0

    if pontos == 0:
        # Sem marcadores: trata como minuta de edital (uso mais comum do modulo).
        melhor = "edital"
        confianca = "baixa"
    elif pontos >= 10 and pontos >= 2 * max(segundo, 1):
        confianca = "alta"
    elif pontos > segundo:
        confianca = "media"
    else:
        confianca = "baixa"

    nome_doc, fase, _ = TIPOS_DOCUMENTO[melhor]

    modalidade = None
    for codigo, nome, rx in MODALIDADES:
        if re.search(rx, cabecalho):
            modalidade = {"codigo": codigo, "nome": nome}
            break
    if modalidade is None:
        contagens = [(len(re.findall(rx, norm)), codigo, nome) for codigo, nome, rx in MODALIDADES]
        qtd, codigo, nome = max(contagens)
        if qtd:
            modalidade = {"codigo": codigo, "nome": nome}

    checklist = _verificar(CHECKLISTS.get(melhor, []), norm)
    if modalidade and modalidade["codigo"] in ("inexigibilidade", "dispensa"):
        checklist += _verificar(CHECKLIST_CONTRATACAO_DIRETA, norm)
        if modalidade["codigo"] == "inexigibilidade":
            checklist += _verificar(CHECKLIST_INEXIGIBILIDADE, norm)

    obrigatorios = [c for c in checklist if c["obrigatorio"]]
    atendidos = [c for c in obrigatorios if c["atendido"]]
    cobertura = round(100 * len(atendidos) / len(obrigatorios)) if obrigatorios else None

    return {
        "documento": {"codigo": melhor, "nome": nome_doc},
        "fase": {"codigo": fase, **FASES[fase]},
        "modalidade": modalidade,
        "confianca": confianca,
        "checklist": checklist,
        "cobertura_obrigatorios": cobertura,
    }


_PADROES_PII = [
    (re.compile(r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b"), "[CPF]"),
    (re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+"), "[EMAIL]"),
    (re.compile(r"\(?\b\d{2}\)?\s?9?\d{4}-?\d{4}\b"), "[TELEFONE]"),
    (re.compile(r"(?i)(matr[ií]cula\s*(n[ºo.]*\s*)?)\d+"), r"\1[MATRICULA]"),
]


def anonimizar(texto):
    """Mascara CPF, e-mail, telefone e matricula antes de enviar a terceiros."""
    for padrao, subst in _PADROES_PII:
        texto = padrao.sub(subst, texto)
    return texto


def extrair_trecho(texto, limite=7000):
    """Inicio do documento + titulos de secao, anonimizados, para contexto do LLM."""
    texto = texto or ""
    inicio = texto[:limite]
    titulos = []
    for linha in texto[limite:].splitlines():
        linha = linha.strip()
        if re.match(r"^\d+(\.\d+)*\.?\s+[A-ZÁÉÍÓÚÂÊÔÃÕÇ][A-ZÁÉÍÓÚÂÊÔÃÕÇ \-–/]{4,}", linha):
            titulos.append(linha[:120])
    trecho = inicio
    if titulos:
        trecho += "\n\n[Demais titulos de secao do documento]\n" + "\n".join(titulos[:60])
    return anonimizar(trecho)
