"""Passo 3 — Tabela base por conteúdo distinto (sem texto).

Junta a agregação de cópias (SQL) aos campos do representante (SQL) e
normaliza tipos e datas. Saída: data/intermediario/03_conteudos_base.parquet
(uma linha por file_sha).
Uso: python codigo/scripts/s03_conteudos.py [--db CAMINHO]
"""
import pandas as pd

import config as C

COLS_DATA = ["discovered_at", "first_commit_at", "last_commit_at", "repo_created_at",
             "repo_pushed_at", "primeira_descoberta", "ultima_descoberta"]
COLS_INT_NULAVEL = ["frontmatter_valid", "body_chars", "content_sha_ok", "composition_fetched",
                    "composition_truncated", "sibling_count", "sibling_bytes", "has_scripts",
                    "has_references", "history_fetched", "commit_count", "stars", "forks"]


def main():
    args = C.argumentos(__doc__)
    con = C.conectar(args.db)
    copias = C.q(con, C.ler_sql("03_copias_por_conteudo.sql"))
    rep = C.q(con, C.ler_sql("03_representantes.sql"))
    assert rep.file_sha.is_unique and copias.file_sha.is_unique
    base = rep.merge(copias, on="file_sha", how="outer", validate="1:1", indicator=True)
    sem_par = (base["_merge"] != "both").sum()
    assert sem_par == 0, f"{sem_par} conteúdos sem representante ou sem cópias"
    base = base.drop(columns="_merge")

    # Datas: texto ISO 8601 -> timestamp UTC (dois formatos coexistem: '...Z' e '+00:00').
    for c in COLS_DATA:
        base[c] = pd.to_datetime(base[c], utc=True, errors="coerce", format="ISO8601")
    for c in COLS_INT_NULAVEL:
        base[c] = base[c].astype("Int64")
    # Strings vazias de metadados de repositório viram nulo explícito.
    for c in ["repo_language", "repo_license", "repo_description", "first_commit_author_type",
              "last_commit_author_type", "name", "description"]:
        base[c] = base[c].replace("", pd.NA)

    base["filename_exato"] = base["filename"] == "SKILL.md"
    base["reuso_por_terceiros"] = base["n_donos"] >= 2
    base.to_parquet(C.DIR_INTER / "03_conteudos_base.parquet", index=False)
    print(base.shape)
    print(base[["n_ocorrencias", "n_repos", "n_donos"]].describe().T)


if __name__ == "__main__":
    main()
