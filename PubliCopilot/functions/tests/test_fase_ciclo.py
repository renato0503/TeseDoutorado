"""Testes do classificador de fase do ciclo de contratacao.

Rodar:  .\\train_venv\\Scripts\\python.exe -m pytest tests -q
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from models.fase_ciclo import anonimizar, extrair_trecho, identificar_fase  # noqa: E402

TR_INEXIGIBILIDADE = """TERMO DE REFERÊNCIA – Lei n. 14.133/2021
INEXIGIBILIDADE – Art. 74, inciso III, alínea ‘f’
Processo Administrativo n. SESP-PRO-2026/00001
1. CONDIÇÕES GERAIS DA CONTRATAÇÃO
1.1. Contratação de empresa especializada em capacitação, na modalidade in company.
1.3. O custo estimado total da contratação é de R$ 239.000,00.
1.6. A categoria de despesa do objeto enquadra-se em Despesa de Custeio.
1.9. DISPENSA DO ESTUDO TÉCNICO PRELIMINAR
2. VIGÊNCIA DA CONTRATAÇÃO
3. FUNDAMENTAÇÃO E DESCRIÇÃO DA NECESSIDADE DA CONTRATAÇÃO
4. DESCRIÇÃO GLOBAL DA SOLUÇÃO
5. FUNDAMENTAÇÃO DA CONTRATAÇÃO - inviável a competição; serviço de natureza predominantemente intelectual
5.2. RAZÃO DA ESCOLHA DA CONTRATADA - notória especialização
6. REQUISITOS DA CONTRATAÇÃO - Sustentabilidade
7. MODELO DE EXECUÇÃO DO OBJETO - Forma e prazo de execução
9. FISCALIZAÇÃO CONTRATUAL - gestor do contrato e fiscal do contrato
10. CRITÉRIOS PARA RECEBIMENTO DOS SERVIÇOS
13. PAGAMENTO - O pagamento será efetuado em até 30 dias.
14. SANÇÕES ADMINISTRATIVAS - multa
"""

EDITAL_PREGAO = """EDITAL DE PREGÃO ELETRÔNICO Nº 045/2026
1. DO OBJETO: aquisição de viaturas, conforme Termo de Referência (Anexo I).
2. DAS CONDIÇÕES DE PARTICIPAÇÃO
3. DO CRITÉRIO DE JULGAMENTO: menor preço por item.
4. DA HABILITAÇÃO
5. DA IMPUGNAÇÃO E DOS RECURSOS
6. DAS SANÇÕES: multa de até 10%.
7. DO PAGAMENTO: até 30 dias. Reajuste anual pelo IPCA.
8. DA FISCALIZAÇÃO do contrato.
9. DO PRAZO DE ENTREGA: 60 dias.
"""

CONTRATO = """CONTRATO ADMINISTRATIVO Nº 124/2026/SESP
CLÁUSULA PRIMEIRA – DO OBJETO: prestação de serviços de manutenção, vinculado ao Edital e à proposta.
CLÁUSULA SEGUNDA – Regime de execução: empreitada por preço unitário. Lei 14.133/2021.
CLÁUSULA TERCEIRA – DO PAGAMENTO e reajuste pelo IPCA.
CLÁUSULA QUARTA – DO PRAZO de vigência.
CLÁUSULA QUINTA – Dotação orçamentária.
CLÁUSULA SEXTA – Das sanções e multa.
CLÁUSULA SÉTIMA – Manter as condições de habilitação.
CLÁUSULA OITAVA – Da extinção.
CLÁUSULA NONA – Do foro de Cuiabá.
"""

ADITIVO = """PRIMEIRO TERMO ADITIVO AO CONTRATO Nº 124/2026/SESP
Justificativa: prorrogação da vigência por 12 meses, nos termos do art. 107 da Lei 14.133/2021.
Parecer jurídico favorável. Dotação orçamentária: 19.101.
As demais cláusulas permanecem inalteradas e ratificadas.
"""

ETP = """ESTUDO TÉCNICO PRELIMINAR Nº 12/2026
1. Descrição da necessidade
2. Estimativa das quantidades com memória de cálculo
3. Levantamento de mercado e alternativas
4. Estimativa do valor da contratação: R$ 500.000,00
5. Justificativa para o parcelamento
6. Posicionamento conclusivo sobre a viabilidade
"""

DFD = """DOCUMENTO DE FORMALIZAÇÃO DA DEMANDA
Área requisitante: Coordenadoria de Compras.
Justificativa da necessidade: reposição de equipamentos.
Quantidade estimada: 40 unidades. Previsto no Plano de Contratações Anual 2027.
"""


@pytest.mark.parametrize("texto, documento, fase", [
    (TR_INEXIGIBILIDADE, "tr", "planejamento"),
    (EDITAL_PREGAO, "edital", "selecao"),
    (CONTRATO, "contrato", "contratacao"),
    (ADITIVO, "aditivo", "execucao"),
    (ETP, "etp", "planejamento"),
    (DFD, "dfd", "planejamento"),
])
def test_identifica_documento_e_fase(texto, documento, fase):
    r = identificar_fase(texto)
    assert r["documento"]["codigo"] == documento
    assert r["fase"]["codigo"] == fase
    assert r["confianca"] in ("alta", "media")


def test_tr_inexigibilidade_inclui_checklist_contratacao_direta():
    r = identificar_fase(TR_INEXIGIBILIDADE)
    assert r["modalidade"]["codigo"] == "inexigibilidade"
    itens = {c["item"]: c["atendido"] for c in r["checklist"]}
    assert itens["Notoria especializacao comprovada"] is True
    assert itens["Razao da escolha do contratado (VI)"] is True
    # O texto nao traz parecer juridico: deve ser apontado como pendente.
    assert itens["Parecer juridico/tecnico (III)"] is False
    assert 0 < r["cobertura_obrigatorios"] < 100


def test_edital_pregao_modalidade_e_cobertura_total():
    r = identificar_fase(EDITAL_PREGAO)
    assert r["modalidade"]["codigo"] == "pregao"
    assert r["cobertura_obrigatorios"] == 100


def test_texto_sem_marcadores_cai_em_edital_com_confianca_baixa():
    r = identificar_fase("Texto qualquer sem titulo de documento.")
    assert r["documento"]["codigo"] == "edital"
    assert r["confianca"] == "baixa"


def test_anonimizar_mascara_dados_pessoais():
    t = ("Fiscal: Fulana, matrícula 248834, CPF n. 864.312.421-49, "
         "e-mail fulana@sesp.mt.gov.br e telefone: (65) 3613-5527")
    a = anonimizar(t)
    for vazado in ("248834", "864.312.421-49", "fulana@sesp.mt.gov.br", "3613-5527"):
        assert vazado not in a
    assert "[CPF]" in a and "[EMAIL]" in a and "[TELEFONE]" in a and "[MATRICULA]" in a


def test_anonimizar_preserva_cnpj_e_valores():
    a = anonimizar("CNPJ 10.498.974/0001-09, valor R$ 239.000,00, Lei 14.133/2021")
    assert "10.498.974/0001-09" in a
    assert "239.000,00" in a
    assert "14.133/2021" in a


def test_extrair_trecho_inclui_titulos_alem_do_limite():
    texto = "A" * 100 + "\n" + "x\n" * 50 + "13. PAGAMENTO E CONDIÇÕES\n"
    trecho = extrair_trecho(texto, limite=50)
    assert "13. PAGAMENTO E CONDIÇÕES" in trecho
