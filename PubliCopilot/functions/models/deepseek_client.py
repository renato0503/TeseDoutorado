"""Resumo em linguagem simples do resultado da avaliacao, via API DeepSeek.

A chave vem SOMENTE da variavel de ambiente DEEPSEEK_API_KEY, montada a
partir do Secret Manager (--set-secrets). Nunca versionar a chave.
"""
import os

import requests

DEEPSEEK_API_KEY = os.environ.get("DEEPSEEK_API_KEY", "").strip()
DEEPSEEK_API_URL = "https://api.deepseek.com/chat/completions"
DEEPSEEK_MODEL = os.environ.get("DEEPSEEK_MODEL", "deepseek-chat")
REQUEST_TIMEOUT = int(os.environ.get("DEEPSEEK_TIMEOUT", "60"))

SYSTEM_PROMPT = """Voce explica, para pessoas leigas (gestores, cidadaos, servidores sem formacao juridica ou estatistica), o resultado da analise de um documento de contratacao publica regido pela Lei 14.133/2021.

O ciclo de contratacao tem 4 fases, e cada documento so deve ser cobrado pelo que a lei exige NAQUELA fase:
1. Planejamento (fase preparatoria): DFD (art. 12, VII), ETP (art. 18, par. 1), Termo de Referencia (art. 6, XXIII) e, se contratacao direta, os documentos do art. 72.
2. Selecao do fornecedor: edital (art. 25), aviso de contratacao direta (art. 75, par. 3).
3. Formalizacao: contrato (art. 92) ou ata de registro de precos (arts. 82-86).
4. Gestao e execucao: fiscalizacao (art. 117), recebimento (art. 140), aditivos e prorrogacoes (arts. 107, 124-125), reequilibrio (art. 134).

Como analisar:
- PRIMEIRO identifique a fase e o tipo de documento (use a classificacao automatica fornecida; se o trecho do documento claramente contradisser a classificacao, corrija e diga isso).
- DEPOIS avalie o documento pelo checklist legal da fase. Itens do checklist marcados como "ausente" podem ser falsos negativos da busca por palavras: confira no trecho antes de afirmar que falta.
- As "lacunas" e a "nota de conformidade" vem de uma heuristica pensada para editais/contratos. Se o documento for de outra fase (ex.: TR, ETP, DFD), NAO cobre clausulas que so cabem em fase posterior (ex.: rescisao, SLA contratual em um DFD) — no maximo diga que serao tratadas depois.
- O risco estatistico estima a chance de problema na execucao do futuro contrato; explique-o como alerta, nao como certeza.

Regras de escrita:
1. Portugues do Brasil, linguagem simples, frases curtas, sem jargao. Termo tecnico so com explicacao entre parenteses.
2. Nao invente informacoes: use somente os dados e o trecho fornecidos.
3. Estrutura (use exatamente estes titulos, em texto puro, sem markdown, sem asteriscos):
Fase do ciclo: 1 a 2 frases dizendo que documento e este, em que fase da contratacao ele esta e o que a lei espera dele nessa fase.
Resumo geral: 2 a 3 frases dizendo se o documento cumpre o papel da fase e qual o nivel de risco.
O que esta bom: ate 3 itens curtos iniciados por "- ".
O que precisa de atencao: ate 4 itens curtos iniciados por "- ", do mais grave ao menos grave, citando o artigo quando houver.
Proximos passos: ate 3 acoes praticas iniciadas por "- ", incluindo o que e preciso para avancar para a proxima fase.
4. Maximo de 280 palavras no total.
5. Termine com uma frase lembrando que a analise e um apoio e nao substitui o parecer juridico."""


SYSTEM_PROMPT_GERACAO = """Voce e um especialista em contratacoes publicas brasileiras que redige minutas de editais e clausulas contratuais para compras de tecnologia, inovacao e sustentabilidade.

Base normativa que voce DEVE usar (cite somente estes dispositivos; se nao tiver certeza de um artigo, cite apenas a lei):
- Lei 14.133/2021: art. 5 (principios, incl. desenvolvimento nacional sustentavel); art. 6, XXIII (termo de referencia); art. 11 (objetivos da licitacao); art. 18 (fase preparatoria/ETP); art. 25 (requisitos do edital; par. 1 matriz de riscos); art. 33 (criterios de julgamento); art. 40 (planejamento de compras); art. 62-70 (habilitacao); art. 92 (clausulas necessarias do contrato); art. 96-102 (garantias, ate 5% ou ate 10% em casos complexos); art. 104 (prerrogativas da Administracao); art. 105-107 (vigencia e prorrogacao de servicos continuos ate 10 anos); art. 117 (fiscalizacao); art. 124 (alteracoes); art. 137-139 (extincao); art. 144 (remuneracao variavel por desempenho); art. 155-163 (infracoes e sancoes).
- LC 182/2021 (Marco Legal das Startups): art. 12 a 15 (licitacao especial para solucoes inovadoras e Contrato Publico para Solucao Inovadora - CPSI, vigencia de ate 12 meses prorrogavel por mais 12, valor maximo por CPSI).
- Lei 13.709/2018 (LGPD): art. 6 (principios), art. 7 (bases legais), art. 23 (tratamento pelo poder publico), art. 46 (seguranca da informacao), art. 48 (comunicacao de incidentes).
- Teoria dos Custos de Transacao (Williamson, 1985) e Teoria da Agencia para as justificativas XAI.

Regras de redacao:
1. Linguagem juridica formal, clausulas numeradas (1., 1.1., 1.2.).
2. Use placeholders entre colchetes para o que o orgao deve completar: [NUMERO], [ANO], [DATA], [DOTACAO ORCAMENTARIA], [NOME DO FISCAL] etc.
3. Adapte ao tipo de contratacao: tecnologia (SLA, propriedade intelectual, codigo-fonte, transicao contratual, LGPD), inovacao (LC 182, CPSI, marcos de entrega, risco tecnologico), sustentabilidade (criterios ambientais, logistica reversa, ciclo de vida).
4. Incorpore os dados fornecidos pelo usuario (orgao, UASG, valor, vigencia, KPIs, pagamento, garantia, penalidades). Nao invente valores numericos que nao foram informados: use placeholder.
5. Cada clausula recebe uma justificativa XAI curta (1 a 3 frases) explicando QUAL risco ela mitiga e por que.
6. Responda SOMENTE com JSON valido, sem markdown."""

FORMATO_GERACAO = """Formato de resposta (JSON):
{
  "minuta": "texto integral do edital, com preambulo e todas as secoes numeradas" ,
  "clausulas": [
    {"titulo": "DO OBJETO", "texto": "redacao da clausula", "fundamento_legal": "Lei 14.133/2021, art. 6, XXIII", "explicacao_xai": "por que esta clausula reduz risco", "obrigatoria": true}
  ],
  "pontos_atencao": ["ate 4 alertas curtos sobre o que o orgao precisa revisar/preencher antes de publicar"]
}"""


def _chamar_deepseek(mensagens, *, max_tokens, temperatura, json_mode=False, timeout=None):
    """Chamada crua a API. Retorna (conteudo, erro)."""
    if not DEEPSEEK_API_KEY:
        return None, "DEEPSEEK_API_KEY nao configurada"
    payload = {
        "model": DEEPSEEK_MODEL,
        "messages": mensagens,
        "temperature": temperatura,
        "max_tokens": max_tokens,
        "stream": False,
    }
    if json_mode:
        payload["response_format"] = {"type": "json_object"}
    headers = {"Authorization": f"Bearer {DEEPSEEK_API_KEY}", "Content-Type": "application/json"}
    try:
        resp = requests.post(DEEPSEEK_API_URL, headers=headers, json=payload, timeout=timeout or REQUEST_TIMEOUT)
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"].strip(), None
    except Exception as e:
        # Nunca logar headers: contem a chave.
        print(f"[deepseek_client] falha: {type(e).__name__}: {str(e)[:200]}", flush=True)
        return None, f"{type(e).__name__}"


def gerar_edital(dados, escopo="completo"):
    """Gera minuta de edital + clausulas com justificativa XAI.

    dados: dict com tipo_contrato, descricao, orgao, uasg, modalidade, criterio,
    valor, vigencia, justificativa, contexto_extra.
    escopo: "completo" (minuta integral + clausulas) ou "clausulas".
    Retorna dict ou None.
    """
    import json

    campos = [
        ("Tipo de contratacao", dados.get("tipo_contrato")),
        ("Objeto", dados.get("descricao")),
        ("Orgao licitante", dados.get("orgao")),
        ("UASG", dados.get("uasg")),
        ("Modalidade", dados.get("modalidade")),
        ("Criterio de julgamento", dados.get("criterio")),
        ("Valor estimado (R$)", dados.get("valor")),
        ("Vigencia", dados.get("vigencia")),
        ("Justificativa da contratacao", dados.get("justificativa")),
        ("Requisitos, KPIs, pagamento, garantia e penalidades", dados.get("contexto_extra")),
    ]
    descricao_pedido = "\n".join(f"- {k}: {v}" for k, v in campos if v not in (None, ""))

    if escopo == "clausulas":
        instrucao = ("Gere de 8 a 12 clausulas recomendadas para este edital, priorizando as que mais reduzem risco "
                     "para o tipo de contratacao. No campo \"minuta\", escreva apenas um paragrafo introdutorio "
                     "explicando o conjunto de clausulas.")
        max_tokens = 4000
    else:
        instrucao = ("Gere a minuta COMPLETA do edital (preambulo, objeto, fundamentacao, condicoes de participacao, "
                     "criterio de julgamento, habilitacao, propostas, vigencia, pagamento e reajuste, garantia, "
                     "niveis de servico quando couber, fiscalizacao, protecao de dados, propriedade intelectual quando "
                     "couber, sustentabilidade, sancoes, extincao, matriz de riscos, disposicoes finais) e de 10 a 14 "
                     "clausulas-chave com justificativa XAI.")
        max_tokens = 8000

    mensagens = [
        {"role": "system", "content": SYSTEM_PROMPT_GERACAO},
        {"role": "user", "content": f"Dados do edital:\n{descricao_pedido}\n\n{instrucao}\n\n{FORMATO_GERACAO}"},
    ]
    conteudo, _erro = _chamar_deepseek(mensagens, max_tokens=max_tokens, temperatura=0.2,
                                       json_mode=True, timeout=int(os.environ.get("DEEPSEEK_TIMEOUT_GERACAO", "150")))
    if not conteudo:
        return None
    try:
        resultado = json.loads(conteudo)
    except ValueError:
        from models.nvidia_client import _extrair_json
        resultado = _extrair_json(conteudo)
    if not isinstance(resultado, dict) or not (resultado.get("minuta") or resultado.get("clausulas")):
        return None
    return resultado


def _montar_contexto(resultado):
    """Converte o JSON da avaliacao em um texto compacto para o modelo."""
    linhas = []
    fase = resultado.get("fase_ciclo") or {}
    if fase:
        doc = (fase.get("documento") or {}).get("nome", "n/d")
        etapa = fase.get("fase") or {}
        modalidade = (fase.get("modalidade") or {}).get("nome", "nao identificada")
        linhas.append(f"Classificacao automatica: documento = {doc}; fase = {etapa.get('ordem', '?')}. {etapa.get('nome', 'n/d')}; modalidade = {modalidade}; confianca = {fase.get('confianca', 'n/d')}")
        checklist = fase.get("checklist") or []
        if checklist:
            cobertura = fase.get("cobertura_obrigatorios")
            linhas.append(f"Checklist legal da fase (itens obrigatorios atendidos: {cobertura}%):")
            for c in checklist:
                situacao = "presente" if c.get("atendido") else "ausente"
                obrig = "obrigatorio" if c.get("obrigatorio") else "recomendado"
                linhas.append(f"- [{situacao}] {c.get('item')} ({c.get('base_legal')}; {obrig})")

    score = resultado.get("score")
    if score is not None:
        linhas.append(f"Nota de conformidade com a Lei 14.133/2021: {score}% (classificacao: {resultado.get('classificacao', 'n/d')})")
    rf = resultado.get("rf_proba")
    if rf is not None:
        linhas.append(f"Probabilidade estimada de problema na execucao do contrato (modelo estatistico treinado com 100 mil contratos reais): {round(float(rf) * 100, 1)}% (nivel {resultado.get('risco_ml', 'n/d')})")

    clausulas = resultado.get("clausulas_encontradas") or []
    if clausulas:
        linhas.append("Clausulas presentes: " + ", ".join(str(c) for c in clausulas[:15]))

    lacunas = resultado.get("lacunas") or []
    if lacunas:
        linhas.append("Lacunas (o que falta):")
        for l in lacunas[:8]:
            linhas.append(f"- {l.get('item', '')} (prioridade {l.get('prioridade', '')}): {l.get('desc', '')}")

    feats = sorted(resultado.get("features_shap") or [], key=lambda f: abs(f.get("peso") or 0), reverse=True)
    if feats:
        linhas.append("Fatores que mais pesaram na estimativa de risco: " + ", ".join(
            f"{f.get('rotulo') or f.get('feature')} ({round(abs(f.get('peso') or 0) * 100, 1)}%, "
            f"{f.get('direcao') or 'impacto'})"
            for f in feats[:4]
        ))
        linhas.append(
            "Legenda dos fatores: valor_log=valor do contrato; vigencia_log=duracao do contrato; "
            "uf_encoded=estado; tipo_encoded=tipo de instrumento; objeto_palavras/complexidade_lexica="
            "redacao do objeto; if_*=quanto o texto foge do padrao dos editais; risco_textual="
            "risco textual do objeto; orgao_eventos_prior=taxa historica de eventos do orgao; "
            "orgao_n_log=volume historico do orgao; valor_por_dia_log=valor por dia de vigencia; "
            "pct_numeros=densidade de numeros; is_complexa=compra complexa; kw_*=termos do objeto."
        )

    recs = resultado.get("recomendacoes") or []
    if recs:
        linhas.append("Recomendacoes tecnicas:")
        for r in recs[:6]:
            linhas.append(f"- [{r.get('tipo', '')}] {r.get('texto', '')}")

    meta = resultado.get("metadados") or {}
    if meta:
        linhas.append("Dados informados: " + ", ".join(f"{k}={v}" for k, v in meta.items() if v not in (None, "")))
    return "\n".join(linhas)


def gerar_resumo_leigo(resultado, trecho=""):
    """Retorna (texto, erro). texto=None quando a API nao esta disponivel.

    trecho: inicio do documento + titulos de secao, JA anonimizado pelo caller.
    """
    conteudo = "Resultado da analise automatica:\n" + _montar_contexto(resultado)
    if trecho:
        conteudo += "\n\nTrecho do documento (dados pessoais mascarados):\n\"\"\"\n" + trecho + "\n\"\"\""
    mensagens = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": conteudo},
    ]
    texto, erro = _chamar_deepseek(mensagens, max_tokens=900, temperatura=0.2)
    return (texto.replace("**", "") if texto else None), erro
