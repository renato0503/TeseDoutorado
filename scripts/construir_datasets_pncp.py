"""
CONSTRUCAO CANONICA DOS DATASETS PNCP PARA O COPILOTO.

Substitui o pipeline disperso (scripts/construir_target_real.py +
scripts/identificar_compras_complexas.py, que liam CSVs brutos com paths
absolutos) por uma unica fonte de verdade: o banco DuckDB do projeto PNCP
(D:\\Dev\\PNCP\\data\\pncp.duckdb), que consolida os mesmos arquivos brutos
de contratos ja ingeridos.

Saidas (em DATA_DIR = D:\\Dev\\PNCP\\data\\derivados\\doutorado):

  pncp_contratos_full.csv     todos os contratos deduplicados + flags do target
  pncp_target_real.csv        amostra de 100.000 contratos para treino do RF
  pncp_compras_complexas.csv  subconjunto de compras complexas (NLP/regex)
  target_distribution.json    distribuicao e contribuicao de cada criterio

O target observavel (target_real) reproduz a definicao de
scripts/construir_target_real.py:

  target_real = 1 se QUALQUER destes ocorrer:
    - aditivo_valor          : valorGlobal > 0 e valorAcumulado > valorGlobal * 1.10
    - multiplas_retificacoes : numeroRetificacao >= 2
    - vigencia_curta         : 0 < vigencia_dias < 30
    - adesao_ata             : frutoAdesao = true
    - houve_remanejamento    : temRemanejamento = true

  A condicao valorGlobal > 0 evita que contratos com valor ausente/zero e
  valorAcumulado > 0 sejam classificados como aditivo. Na base de 611.896
  contratos, 2.129 casos (93,9% dos aditivos) vinham desse defeito e
  contaminavam o alvo do modelo e o perfil historico dos orgaos.

Uso:
    python scripts/construir_datasets_pncp.py
"""

import json
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(next(p for p in Path(__file__).resolve().parents if (p / "repo_paths.py").is_file())))
from repo_paths import DATA_DIR

try:
    import duckdb
except ImportError:  # pragma: no cover
    raise SystemExit("duckdb nao instalado. Use: pip install duckdb")

DUCKDB_PATH = Path(r"D:\Dev\PNCP\data\pncp.duckdb")
RANDOM_SEED = 42
SAMPLE_SIZE = 100_000

# Palavras-chave de innovatecaao/sustentabilidade (mesma lista de
# scripts/identificar_compras_complexas.py).
KW_INOVACAO = [
    "tecnologia", "software", "nuvem", "inteligência artificial",
    "inovação", "inovacao", "p&d", "pesquisa e desenvolvimento", "startup",
]
KW_SUSTENTABILIDADE = [
    "sustentável", "sustentavel", "energia limpa", "eficiência energética",
    "reciclagem", "logística reversa", "logistica reversa", "esg",
]
KW_PATTERN = "|".join(
    r"\b%s\b" % kw for kw in (KW_INOVACAO + KW_SUSTENTABILIDADE)
)
# literal seguro para embutir na SQL (o padrao e uma constante do proprio script)
SQL_PATTERN_LITERAL = "'" + KW_PATTERN.replace("'", "''") + "'"

# Base deduplicada: um registro por numeroControlePNCP (ultima atualizacao).
BASE_SQL = """
with base as (
    select
        numeroControlePNCP                                        as id_pncp,
        coalesce(
            try_cast(anoContrato as integer),
            try_cast(regexp_extract(numeroControlePNCP, '/(\\d{4})$', 1) as integer),
            extract(year from try_cast(dataAssinatura as date))
        )                                                         as ano,
        coalesce(objetoContrato, '')                              as objeto,
        try_cast(replace(valorInicial, ',', '.') as double)       as valor_inicial,
        try_cast(replace(valorGlobal, ',', '.') as double)        as valor_global,
        try_cast(replace(valorAcumulado, ',', '.') as double)     as valor_acumulado,
        try_cast(dataVigenciaInicio as date)                      as vigencia_inicio,
        try_cast(dataVigenciaFim as date)                         as vigencia_fim,
        coalesce(try_cast(numeroRetificacao as integer), 0)       as numero_retificacao,
        lower(coalesce(frutoAdesao, 'false')) = 'true'            as adesao_ata,
        lower(coalesce(temRemanejamento, 'false')) = 'true'       as houve_remanejamento,
        coalesce(niFornecedor, '')                                as fornecedor_cnpj,
        coalesce(nomeRazaoSocialFornecedor, '')                   as fornecedor_nome,
        coalesce("unidadeOrgao.nomeUnidade", '')                  as orgao,
        coalesce("unidadeOrgao.ufSigla", '')                     as uf,
        coalesce("tipoContrato.nome", '')                        as tipo_contrato,
        try_cast(dataAssinatura as date)                          as data_assinatura
    from contratos
    qualify row_number() over (
        partition by numeroControlePNCP
        order by
            dataAtualizacao desc nulls last,
            dataAssinatura desc nulls last,
            try_cast(replace(valorGlobal, ',', '.') as double) desc nulls last,
            objetoContrato
    ) = 1
),
flags as (
    select
        base.*,
        date_diff('day', vigencia_inicio, vigencia_fim)           as vigencia_dias,
        case
            when coalesce(valor_global, 0) > 0
             and coalesce(valor_acumulado, 0) > valor_global * 1.10
        then 1 else 0 end                                          as aditivo_valor,
        case when numero_retificacao >= 2 then 1 else 0 end        as multiplas_retificacoes,
        case
            when vigencia_inicio is not null and vigencia_fim is not null
             and date_diff('day', vigencia_inicio, vigencia_fim) between 1 and 29
        then 1 else 0 end                                          as vigencia_curta,
        case when adesao_ata then 1 else 0 end                     as adesao_ata,
        case when houve_remanejamento then 1 else 0 end            as houve_remanejamento,
        case
            when regexp_matches(objeto, $pattern, 'i') then 1 else 0 end as is_complexa
    from base
)
select
    fornecedor_nome, fornecedor_cnpj, valor_global, orgao, uf, objeto,
    tipo_contrato, ano,
    cast(data_assinatura as varchar)    as dataAssinatura,
    cast(vigencia_inicio as varchar)    as dataVigenciaInicio,
    cast(vigencia_fim as varchar)       as dataVigenciaFim,
    vigencia_dias, aditivo_valor, multiplas_retificacoes, vigencia_curta,
    adesao_ata, houve_remanejamento, is_complexa,
    case when aditivo_valor = 1 or multiplas_retificacoes = 1
              or vigencia_curta = 1 or adesao_ata = 1
              or houve_remanejamento = 1
         then 1 else 0 end               as target_real
from flags
"""

OUT_COLS = [
    "fornecedor_nome", "fornecedor_cnpj", "valor_global", "orgao", "uf",
    "objeto", "tipo_contrato", "ano", "dataAssinatura", "dataVigenciaInicio",
    "dataVigenciaFim", "vigencia_dias", "aditivo_valor",
    "multiplas_retificacoes", "vigencia_curta", "adesao_ata",
    "houve_remanejamento", "is_complexa", "target_real",
]


def main():
    print("=" * 64)
    print("CONSTRUCAO CANONICA DOS DATASETS PNCP (fonte: DuckDB)")
    print("=" * 64)

    if not DUCKDB_PATH.exists():
        raise SystemExit(f"Banco nao encontrado: {DUCKDB_PATH}")

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(DUCKDB_PATH), read_only=True)

    print(f"\n[1/5] Lendo contratos deduplicados de {DUCKDB_PATH} ...")
    view = "doutorado_contratos"
    con.execute(
        f"create or replace temp view {view} as " + BASE_SQL.replace("$pattern", SQL_PATTERN_LITERAL),
    )
    n_total = con.execute(f"select count(*) from {view}").fetchone()[0]
    print(f"  Contratos deduplicados: {n_total:,}")

    # Guarda de qualidade: aditivo com valorGlobal ausente/zero era um defeito
    # que contaminava o alvo e o perfil dos orgaos. O pipeline nao deve gerar
    # nenhum caso assim.
    aditivo_zero = con.execute(
        f"""
        select count(*) from {view}
        where aditivo_valor = 1 and coalesce(valor_global, 0) <= 0
        """
    ).fetchone()[0]
    if aditivo_zero:
        raise SystemExit(
            f"ERRO: {aditivo_zero} contratos com aditivo_valor=1 e valorGlobal<=0. "
            "Corrija a regra de aditivo_valor antes de gerar os CSVs."
        )
    print("  Aditivo com valorGlobal<=0: 0 (ok)")

    print("\n[2/5] Escrevendo pncp_contratos_full.csv ...")
    out_full = DATA_DIR / "pncp_contratos_full.csv"
    con.execute(
        f"copy (select {', '.join(OUT_COLS)} from {view}) "
        f"to '{out_full.as_posix()}' (format csv, header true, delimiter ',')"
    )
    print(f"  {out_full}  ({out_full.stat().st_size / 1024 / 1024:.1f} MB)")

    print("\n[3/5] Amostrando pncp_target_real.csv ...")
    out_target = DATA_DIR / "pncp_target_real.csv"
    con.execute(
        f"copy (select {', '.join(OUT_COLS)} from {view} "
        f"using sample reservoir({SAMPLE_SIZE} rows) repeatable ({RANDOM_SEED})) "
        f"to '{out_target.as_posix()}' (format csv, header true, delimiter ',')"
    )
    print(f"  {out_target}  ({out_target.stat().st_size / 1024 / 1024:.1f} MB)")

    print("\n[4/5] Extraindo pncp_compras_complexas.csv ...")
    out_complex = DATA_DIR / "pncp_compras_complexas.csv"
    con.execute(
        f"copy (select {', '.join(OUT_COLS)} from {view} where is_complexa = 1) "
        f"to '{out_complex.as_posix()}' (format csv, header true, delimiter ',')"
    )
    print(f"  {out_complex}  ({out_complex.stat().st_size / 1024 / 1024:.1f} MB)")

    print("\n[5/5] Computando distribuicoes ...")
    stats = con.execute(
        f"""
        select
            count(*)                                             as n,
            sum(target_real)                                    as positivos,
            sum(aditivo_valor)                                  as aditivo,
            sum(multiplas_retificacoes)                         as multiplas_ret,
            sum(vigencia_curta)                                 as vig_curta,
            sum(adesao_ata)                                     as ata,
            sum(houve_remanejamento)                            as remanejamento,
            sum(is_complexa)                                    as complexas,
            sum(case when coalesce(valor_global, 0) <= 0 then 1 else 0 end) as valor_zero,
            sum(case when aditivo_valor = 1 and coalesce(valor_global, 0) <= 0
                     then 1 else 0 end)                         as aditivo_zero,
            sum(case when (aditivo_valor = 1 and coalesce(valor_global, 0) > 0)
                       or multiplas_retificacoes = 1
                     then 1 else 0 end)                         as alvo_estrito,
            count(distinct fornecedor_cnpj) filter (where is_complexa = 1) as forn_complexos,
            count(distinct orgao) filter (where is_complexa = 1)           as orgaos_complexos
        from {view}
        """
    ).fetchdf().iloc[0]

    sample_stats = con.execute(
        f"""
        select count(*) as n, sum(target_real) as positivos,
               sum(aditivo_valor) as aditivo,
               sum(multiplas_retificacoes) as multiplas_ret,
               sum(case when coalesce(valor_global, 0) <= 0 then 1 else 0 end) as valor_zero,
               sum(case when aditivo_valor = 1 and coalesce(valor_global, 0) <= 0
                        then 1 else 0 end) as aditivo_zero,
               sum(case when (aditivo_valor = 1 and coalesce(valor_global, 0) > 0)
                          or multiplas_retificacoes = 1
                        then 1 else 0 end) as alvo_estrito
        from (select * from {view}
              using sample reservoir({SAMPLE_SIZE} rows) repeatable ({RANDOM_SEED}))
        """
    ).fetchdf().iloc[0]

    n = int(stats["n"])
    payload = {
        "data_construcao": datetime.now().isoformat(),
        "fonte": str(DUCKDB_PATH),
        "registros_total": n,
        "registros_amostra": int(sample_stats["n"]),
        "pct_complexas": round(int(stats["complexas"]) / n * 100, 2),
        "total_compras_complexas": int(stats["complexas"]),
        "fornecedores_unicos_complexas": int(stats["forn_complexos"]),
        "orgaos_unicos_complexas": int(stats["orgaos_complexos"]),
        "target_distribuicao": {
            "nota": "alvo amplo do dataset (inclui vigencia_curta, adesao_ata e remanejamento)",
            "positivos": int(stats["positivos"]),
            "negativos": n - int(stats["positivos"]),
            "pct_positivos": round(int(stats["positivos"]) / n * 100, 2),
        },
        "alvo_estrito": {
            "nota": "alvo do modelo de risco: (aditivo_valor com valorGlobal>0) ou multiplas_retificacoes",
            "positivos": int(stats["alvo_estrito"]),
            "negativos": n - int(stats["alvo_estrito"]),
            "pct_positivos": round(int(stats["alvo_estrito"]) / n * 100, 3),
        },
        "qualidade": {
            "contratos_com_valor_zero": int(stats["valor_zero"]),
            "aditivo_com_valor_zero": int(stats["aditivo_zero"]),
        },
        "criterios": {
            "aditivo_valor_pct": round(int(stats["aditivo"]) / n * 100, 3),
            "multiplas_retificacoes_pct": round(int(stats["multiplas_ret"]) / n * 100, 3),
            "vigencia_curta_pct": round(int(stats["vig_curta"]) / n * 100, 3),
            "adesao_ata_pct": round(int(stats["ata"]) / n * 100, 3),
            "houve_remanejamento_pct": round(int(stats["remanejamento"]) / n * 100, 3),
        },
        "amostra_treino": {
            "registros": int(sample_stats["n"]),
            "positivos": int(sample_stats["positivos"]),
            "pct_positivos": round(int(sample_stats["positivos"]) / max(1, int(sample_stats["n"])) * 100, 2),
            "aditivo": int(sample_stats["aditivo"]),
            "multiplas_retificacoes": int(sample_stats["multiplas_ret"]),
            "valor_zero": int(sample_stats["valor_zero"]),
            "aditivo_zero": int(sample_stats["aditivo_zero"]),
            "alvo_estrito": int(sample_stats["alvo_estrito"]),
            "pct_alvo_estrito": round(int(sample_stats["alvo_estrito"]) / max(1, int(sample_stats["n"])) * 100, 3),
        },
    }

    with open(DATA_DIR / "target_distribution.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)

    stats_dir = (
        Path(__file__).resolve().parents[1]
        / "Tese" / "artigos_tese" / "01-Artigo-Cientifico-Diagnostico" / "dados"
    )
    stats_dir.mkdir(parents=True, exist_ok=True)
    with open(stats_dir / "stats_compras_complexas.json", "w", encoding="utf-8") as f:
        json.dump({
            "total_contratos_populacao": n,
            "total_compras_complexas": int(stats["complexas"]),
            "percentual_complexas": payload["pct_complexas"],
            "fornecedores_unicos_complexas": int(stats["forn_complexos"]),
            "orgaos_unicos_complexas": int(stats["orgaos_complexos"]),
        }, f, indent=4, ensure_ascii=False)

    print(f"  Populacao:      {n:,}")
    print(f"  Complexas:      {int(stats['complexas']):,} ({payload['pct_complexas']}%)")
    print(f"  Target amplo:   {int(stats['positivos']):,} ({payload['target_distribuicao']['pct_positivos']}%)")
    print(f"  Alvo estrito:   {int(stats['alvo_estrito']):,} ({payload['alvo_estrito']['pct_positivos']}%)")
    print(f"  Aditivo zero:   {int(stats['aditivo_zero'])} | valor zero: {int(stats['valor_zero']):,}")
    print(f"  Amostra treino: {int(sample_stats['n']):,} "
          f"({payload['amostra_treino']['pct_positivos']}% amplo · "
          f"{payload['amostra_treino']['pct_alvo_estrito']}% estrito)")
    print(f"\nMetricas salvas em: {DATA_DIR / 'target_distribution.json'}")
    print("CONCLUIDO.")


if __name__ == "__main__":
    main()
