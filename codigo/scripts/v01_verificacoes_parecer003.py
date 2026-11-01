"""Verificações de documentação pedidas no parecer 003 (ponto 7). Não altera tabelas.

(a) Regra de escolha do representante pelo coletor: a classe de localização
    do representante (dedup_primary = 1) é a de maior prioridade entre as
    ocorrências do conteúdo (canonical > skills-dir > other)? Agregação em SQL.
(b) Defeito de n_titulos: quantas linhas contadas como título estão dentro
    de blocos de código cercados (``` ou ~~~). Lê os Parquet existentes.

Saídas (data/intermediario/):
  v01_regra_representante.csv
  v01_n_titulos_em_codigo.csv
Uso: python codigo/scripts/v01_verificacoes_parecer003.py [--db CAMINHO]
"""
from __future__ import annotations

import re

import pandas as pd

import config as C

SQL_REGRA = """
WITH g AS (
  SELECT file_sha,
         COUNT(*) AS n,
         MAX(location_class = 'canonical')  AS tem_can,
         MAX(location_class = 'skills-dir') AS tem_sd,
         MAX(location_class = 'other')      AS tem_ot,
         MAX(CASE WHEN dedup_primary = 1 THEN location_class END) AS rep
  FROM artifacts GROUP BY file_sha
), m AS (
  SELECT *, CASE WHEN tem_can THEN 'canonical' WHEN tem_sd THEN 'skills-dir'
                 ELSE 'other' END AS melhor
  FROM g WHERE n > 1
)
SELECT 'multiplas_ocorrencias' AS conjunto, COUNT(*) AS conteudos,
       SUM(rep = melhor) AS rep_na_melhor_classe FROM m
UNION ALL
SELECT 'com_canonical', COUNT(*), SUM(rep = 'canonical') FROM m WHERE tem_can
UNION ALL
SELECT 'sem_canonical_com_skillsdir_e_other', COUNT(*), SUM(rep = 'skills-dir')
FROM m WHERE NOT tem_can AND tem_sd AND tem_ot
"""

RE_TITULO = re.compile(r"\s{0,3}#{1,6}\s")
RE_CERCA = re.compile(r"\s{0,3}(```|~~~)")


def titulos_fora_de_codigo(corpo: str) -> int:
    n, dentro = 0, False
    for linha in corpo.splitlines():
        if RE_CERCA.match(linha):
            dentro = not dentro
            continue
        if not dentro and RE_TITULO.match(linha):
            n += 1
    return n


def main() -> None:
    args = C.argumentos(__doc__)
    con = C.conectar(args.db)
    regra = pd.read_sql(SQL_REGRA, con)
    regra["pct"] = (100 * regra.rep_na_melhor_classe / regra.conteudos).round(2)
    regra.to_csv(C.DIR_INTER / "v01_regra_representante.csv", index=False)
    print(regra.to_string(index=False))

    txt = pd.read_parquet(C.DIR_ANALITICO / "conteudos_texto.parquet", columns=["file_sha", "corpo"])
    cont = pd.read_parquet(C.DIR_ANALITICO / "conteudos.parquet",
                           columns=["file_sha", "n_titulos", "pop_principal"])
    m = cont.merge(txt, on="file_sha")
    m["fora"] = m.corpo.fillna("").map(titulos_fora_de_codigo)
    m["em_codigo"] = m.n_titulos - m.fora
    linhas = []
    for nome, s in (("todos", m), ("pop_principal", m[m.pop_principal])):
        linhas.append(dict(
            universo=nome, conteudos=len(s),
            conteudos_afetados=int((s.em_codigo > 0).sum()),
            pct_afetados=round(100 * (s.em_codigo > 0).mean(), 1),
            titulos_contados=int(s.n_titulos.sum()),
            titulos_em_codigo=int(s.em_codigo.sum()),
            pct_titulos_em_codigo=round(100 * s.em_codigo.sum() / s.n_titulos.sum(), 1),
            max_em_codigo=int(s.em_codigo.max()),
            mediana_n_titulos=float(s.n_titulos.median()),
            mediana_fora_de_codigo=float(s.fora.median()),
        ))
    out = pd.DataFrame(linhas)
    out.to_csv(C.DIR_INTER / "v01_n_titulos_em_codigo.csv", index=False)
    print(out.to_string(index=False))


if __name__ == "__main__":
    main()
