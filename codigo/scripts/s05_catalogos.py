"""Passo 5 — Sinalização de repositórios-catálogo e reuso descontado.

Granularidade das saídas:
  data/intermediario/05_repos_metricas.parquet   uma linha por repositório
  data/intermediario/05_copias_sem_catalogo.parquet  uma linha por file_sha

Critérios (dec. 004), todos com volume expresso em tamanho ESTIMADO no
conjunto completo (n na base / fração amostral), para valer igual nos 41 GB:
  repo_massivo   : volume estimado >= LIMIAR_VOLUME_ESTIMADO
  repo_nome_catalogo : nome/descrição casa RE_PALAVRA_CATALOGO
  repo_catalogo  : frac. de conteúdos também presentes em outro dono >= LIMIAR_REPLICACAO_FRAC
                   E (repo_massivo OU (repo_nome_catalogo E volume estimado >= LIMIAR_KW_ESTIMADO))
Uso: python codigo/scripts/s05_catalogos.py [--db CAMINHO]
"""
import math
import warnings

import pandas as pd

import config as C

warnings.filterwarnings("ignore", message="This pattern is interpreted as a regular expression")


def main():
    args = C.argumentos(__doc__)
    con = C.conectar(args.db, permitir_temp=True)
    fr = C.fracao_amostral(con)
    lim_massivo = math.ceil(C.LIMIAR_VOLUME_ESTIMADO * fr)
    lim_kw = math.ceil(C.LIMIAR_KW_ESTIMADO * fr)

    r = C.q(con, C.ler_sql("05_metricas_repos.sql"))
    r["n_conteudos_estimado"] = (r["n_conteudos"] / fr).round(0).astype(int)
    r["frac_compartilhado"] = (r["n_conteudos_compartilhados"] / r["n_conteudos"]).round(4)
    nome = r["repo_full_name"].str.split("/").str[1].fillna("") + " " + r["description"].fillna("")
    r["repo_nome_catalogo"] = nome.str.contains(C.RE_PALAVRA_CATALOGO)
    r["repo_massivo"] = r["n_conteudos"] >= lim_massivo
    replica = r["frac_compartilhado"] >= C.LIMIAR_REPLICACAO_FRAC
    # Catálogo nomeado: se apresenta como coleção/registro e replica conteúdo de terceiros.
    r["repo_catalogo_nomeado"] = replica & r["repo_nome_catalogo"] & (r["n_conteudos"] >= lim_kw)
    # Replicador massivo: volume massivo e maioria do conteúdo também existe em outro dono
    # (inclui projetos que "vendorizam" pacotes inteiros de skills).
    r["repo_replicador_massivo"] = replica & r["repo_massivo"]
    r["repo_catalogo"] = r["repo_catalogo_nomeado"] | r["repo_replicador_massivo"]
    # Gerador massivo: volume massivo de conteúdo que não aparece em outros donos
    # (gerado em lote/template). Não distorce cópias, distorce a distribuição temática.
    r["repo_gerador_massivo"] = r["repo_massivo"] & ~replica
    # Por dono: soma dos conteúdos distintos (aprox.: um conteúdo em dois repos do mesmo dono conta 2x)
    r["dono_n_repos"] = r.groupby("owner")["repo_full_name"].transform("size")
    r.to_parquet(C.DIR_INTER / "05_repos_metricas.parquet", index=False)

    con.execute("CREATE TEMP TABLE repos_sinalizados "
                "(repo_full_name TEXT PRIMARY KEY, catalogo INTEGER, massivo INTEGER)")
    sinal = r.loc[r["repo_catalogo"] | r["repo_massivo"]]
    con.executemany("INSERT INTO temp.repos_sinalizados VALUES (?, ?, ?)",
                    zip(sinal["repo_full_name"], sinal["repo_catalogo"].astype(int),
                        sinal["repo_massivo"].astype(int)))
    cop = C.q(con, C.ler_sql("05_copias_sem_catalogo.sql"))
    cop.to_parquet(C.DIR_INTER / "05_copias_sem_catalogo.parquet", index=False)

    resumo = dict(
        fracao_amostral=fr, limiar_massivo_na_base=lim_massivo, limiar_kw_na_base=lim_kw,
        repos=len(r), repos_massivos=int(r.repo_massivo.sum()),
        repos_nome_catalogo=int(r.repo_nome_catalogo.sum()), repos_catalogo=int(r.repo_catalogo.sum()),
        repos_catalogo_nomeado=int(r.repo_catalogo_nomeado.sum()),
        repos_replicador_massivo=int(r.repo_replicador_massivo.sum()),
        repos_gerador_massivo=int(r.repo_gerador_massivo.sum()),
        ocorrencias_em_catalogo=int(cop.n_ocorr_em_catalogo.sum()),
        conteudos_so_em_catalogo=int((cop.n_ocorr_fora_catalogo == 0).sum()),
        conteudos_com_alguma_ocorr_em_catalogo=int((cop.n_ocorr_em_catalogo > 0).sum()),
    )
    C.salvar_json(resumo, C.DIR_INTER / "05_catalogos_resumo.json")
    print(resumo)
    print(r.loc[r.repo_catalogo].sort_values("n_conteudos", ascending=False)
          [["repo_full_name", "n_conteudos", "frac_compartilhado", "repo_massivo", "repo_nome_catalogo"]]
          .head(20).to_string(index=False))
    print(r.loc[r.repo_gerador_massivo].sort_values("n_conteudos", ascending=False)
          [["repo_full_name", "n_conteudos", "frac_compartilhado"]].head(20).to_string(index=False))


if __name__ == "__main__":
    main()
