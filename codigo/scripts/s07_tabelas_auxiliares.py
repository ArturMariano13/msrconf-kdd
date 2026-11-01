"""Passo 7 — Tabelas auxiliares em data/analitico/.

  ocorrencias.parquet           granularidade: ocorrência (repo + caminho)
  repositorios.parquet          granularidade: repositório (métricas e sinais de catálogo)
  arquivos_empacotados.parquet  granularidade: entrada da pasta da skill do representante
Uso: python codigo/scripts/s07_tabelas_auxiliares.py [--db CAMINHO]
"""
import pandas as pd

import config as C

EXT_SCRIPT = {".py", ".sh", ".bash", ".js", ".mjs", ".cjs", ".ts", ".ps1", ".rb", ".go", ".rs", ".pl", ".php"}


def main():
    args = C.argumentos(__doc__)
    con = C.conectar(args.db)
    repos = pd.read_parquet(C.DIR_INTER / "05_repos_metricas.parquet")
    for c in ["created_at", "pushed_at"]:
        repos[c] = pd.to_datetime(repos[c], utc=True, errors="coerce", format="ISO8601")
    repos["language"] = repos["language"].replace("", pd.NA)
    repos["license"] = repos["license"].replace("", pd.NA)
    repos.to_parquet(C.DIR_ANALITICO / "repositorios.parquet", index=False)

    oc = C.q(con, C.ler_sql("07_ocorrencias.sql"))
    oc["discovered_at"] = pd.to_datetime(oc["discovered_at"], utc=True, format="ISO8601")
    oc = oc.merge(repos[["repo_full_name", "repo_catalogo", "repo_massivo", "repo_gerador_massivo"]],
                  on="repo_full_name", how="left", validate="m:1")
    assert oc["repo_catalogo"].notna().all()
    oc.to_parquet(C.DIR_ANALITICO / "ocorrencias.parquet", index=False)

    sib = C.q(con, C.ler_sql("07_arquivos_empacotados.sql"))
    nome = sib["entry_name"]
    sib["profundidade"] = nome.str.count("/")
    sib["pasta_topo"] = nome.where(nome.str.contains("/"), "").str.split("/").str[0].replace("", pd.NA)
    base = nome.str.split("/").str[-1]
    sib["extensao"] = base.str.extract(r"(\.[^./]+)$", expand=False).str.lower()
    sib["eh_script"] = (sib["entry_type"] == "file") & sib["extensao"].isin(EXT_SCRIPT)
    sib["tem_texto"] = sib["tem_texto"].astype(bool)
    sib.to_parquet(C.DIR_ANALITICO / "arquivos_empacotados.parquet", index=False)

    print("repositorios", repos.shape, "| ocorrencias", oc.shape, "| arquivos_empacotados", sib.shape)
    print(sib["pasta_topo"].value_counts().head(10))
    print(sib.loc[sib.entry_type == "file", "extensao"].value_counts().head(12))


if __name__ == "__main__":
    main()
