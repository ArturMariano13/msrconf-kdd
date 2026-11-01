"""Passo 6 — Delimitação da população, recortes alternativos e tabela principal.

Entradas: 03_conteudos_base, 04_atributos_texto, 05_copias_sem_catalogo,
05_repos_metricas (data/intermediario/).

Saídas:
  data/intermediario/06_funil_principal.csv     filtros em sequência (conteúdos mantidos/descartados)
  data/intermediario/06_filtros_isolados.csv    efeito de cada filtro aplicado sozinho
  data/intermediario/06_sensibilidade_min_palavras.csv
  data/intermediario/06_recortes.csv            tamanho de cada recorte e interseções com o principal
  data/intermediario/06_descartes.parquet       file_sha descartados do principal e o 1º motivo
  data/analitico/conteudos.parquet              TODOS os 13.000 conteúdos, com indicadores e recortes
  data/analitico/populacao_principal.parquet    só o recorte principal (mesmas colunas)
Uso: python codigo/scripts/s06_populacao.py
"""
import pandas as pd

import config as C


def carregar() -> pd.DataFrame:
    base = pd.read_parquet(C.DIR_INTER / "03_conteudos_base.parquet")
    txt = pd.read_parquet(C.DIR_INTER / "04_atributos_texto.parquet")
    cop = pd.read_parquet(C.DIR_INTER / "05_copias_sem_catalogo.parquet")
    repos = pd.read_parquet(C.DIR_INTER / "05_repos_metricas.parquet")
    flags_repo = repos[["repo_full_name", "n_conteudos", "n_conteudos_estimado", "frac_compartilhado",
                        "repo_massivo", "repo_catalogo", "repo_catalogo_nomeado",
                        "repo_replicador_massivo", "repo_gerador_massivo"]].rename(columns={
        "n_conteudos": "rep_repo_n_conteudos", "n_conteudos_estimado": "rep_repo_n_conteudos_estimado",
        "frac_compartilhado": "rep_repo_frac_compartilhado", "repo_massivo": "rep_repo_massivo",
        "repo_catalogo": "rep_repo_catalogo", "repo_catalogo_nomeado": "rep_repo_catalogo_nomeado",
        "repo_replicador_massivo": "rep_repo_replicador_massivo",
        "repo_gerador_massivo": "rep_repo_gerador_massivo"})
    df = (base.merge(txt, on="file_sha", how="left", validate="1:1")
              .merge(cop, on="file_sha", how="left", validate="1:1")
              .merge(flags_repo, on="repo_full_name", how="left", validate="m:1"))
    assert len(df) == len(base) and df["fm_motivo"].notna().all() and df["n_ocorr_fora_catalogo"].notna().all()
    return df


def derivar(df: pd.DataFrame) -> pd.DataFrame:
    df["frontmatter_valido"] = df["frontmatter_valid"] == 1
    df["fm_recuperavel"] = (~df["frontmatter_valido"]) & df["fm_regex_name"] & df["fm_regex_description"]
    df["so_em_catalogo"] = df["n_ocorr_fora_catalogo"] == 0
    df["so_em_catalogo_ou_massivo"] = df["n_ocorr_fora_catalogo_e_massivo"] == 0
    df["reuso_por_terceiros_fora_catalogo"] = df["n_donos_fora_catalogo"] >= 2
    ant = (df["first_commit_at"] < pd.Timestamp(C.DATA_ESPECIFICACAO, tz="UTC")).astype("boolean")
    ant[df["first_commit_at"].isna()] = pd.NA     # sem histórico: desconhecido, não "falso"
    df["anterior_especificacao"] = ant
    df["idioma_confiavel"] = (df["idioma_metodo"] == "escrita") | (
        (df["idioma_metodo"] == "langdetect") & (df["idioma_prob"] >= 0.9) & (df["n_palavras_texto"] >= 20))
    df["desc_n_palavras"] = df["description"].fillna("").str.split().str.len()
    df["faixa_reuso"] = pd.cut(df["n_donos_fora_catalogo"], [-1, 0, 1, 4, 10**9],
                               labels=["so_catalogo", "1_dono", "2a4_donos", "5+_donos"]).astype(str)
    return df


FILTROS_PRINCIPAL = [
    ("arquivo skill.md (qualquer caixa)", lambda d: d["filename"].str.lower() == "skill.md"),
    ("front matter válido (frontmatter_valid = 1)", lambda d: d["frontmatter_valido"]),
    ("não é symlink/caminho", lambda d: ~d["eh_symlink"]),
    (f"corpo com >= {C.MIN_PALAVRAS_CORPO} palavras", lambda d: d["n_palavras_corpo"] >= C.MIN_PALAVRAS_CORPO),
]


def recortes(df: pd.DataFrame) -> pd.DataFrame:
    base_ok = (~df["eh_symlink"]) & (df["n_palavras_corpo"] >= C.MIN_PALAVRAS_CORPO)
    df["pop_principal"] = base_ok & df["frontmatter_valido"]
    df["rec_amplo"] = base_ok                                            # ignora o front matter
    df["rec_fm_recuperavel"] = base_ok & (df["frontmatter_valido"] | df["fm_recuperavel"])
    df["rec_estrito_spec"] = (df["pop_principal"] & df["filename_exato"]
                              & df["location_class"].isin(["canonical", "skills-dir"]))
    df["rec_sem_catalogo"] = df["pop_principal"] & ~df["so_em_catalogo"]
    df["rec_sem_catalogo_e_massivo"] = df["pop_principal"] & ~df["so_em_catalogo_ou_massivo"]
    df["rec_ingles"] = df["pop_principal"] & (df["idioma"] == "en")
    # Concentração por dono do representante, dentro do principal (p/ teto por dono adiante).
    dono_n = df.loc[df["pop_principal"]].groupby("owner").size()
    df["dono_n_conteudos_principal"] = df["owner"].map(dono_n).fillna(0).astype(int)
    return df


def funil(df: pd.DataFrame):
    mascara = pd.Series(True, index=df.index)
    linhas = [("todos os conteúdos distintos", len(df), 0)]
    motivo = pd.Series(pd.NA, index=df.index, dtype="object")
    for nome, f in FILTROS_PRINCIPAL:
        ok = f(df)
        cai = mascara & ~ok
        motivo[cai] = nome
        mascara &= ok
        linhas.append((nome, int(mascara.sum()), int(cai.sum())))
    fun = pd.DataFrame(linhas, columns=["passo", "conteudos_mantidos", "descartados_no_passo"])
    fun["pct_do_total"] = (100 * fun["conteudos_mantidos"] / len(df)).round(2)
    # mesmas contagens em ocorrências, para não confundir as unidades
    fun["ocorrencias_mantidas"] = [int(df["n_ocorrencias"].sum())] + [
        int(df.loc[pd.concat([f(df) for _, f in FILTROS_PRINCIPAL[:i + 1]], axis=1).all(axis=1),
                   "n_ocorrencias"].sum()) for i in range(len(FILTROS_PRINCIPAL))]
    isolados = pd.DataFrame([(nome, int(f(df).sum()), int((~f(df)).sum())) for nome, f in FILTROS_PRINCIPAL],
                            columns=["filtro", "mantidos_se_aplicado_sozinho", "descartados_se_aplicado_sozinho"])
    desc = df.loc[motivo.notna(), ["file_sha"]].assign(motivo=motivo[motivo.notna()].values)
    return fun, isolados, desc


def main():
    df = recortes(derivar(carregar()))
    fun, iso, desc = funil(df)
    assert fun["conteudos_mantidos"].iat[-1] == df["pop_principal"].sum()
    fun.to_csv(C.DIR_INTER / "06_funil_principal.csv", index=False)
    iso.to_csv(C.DIR_INTER / "06_filtros_isolados.csv", index=False)
    desc.to_parquet(C.DIR_INTER / "06_descartes.parquet", index=False)

    sens = []
    for k in [0, 5, 10, 20, 30, 50, 100]:
        m = df["frontmatter_valido"] & ~df["eh_symlink"] & (df["n_palavras_corpo"] >= k)
        sens.append((k, int(m.sum())))
    pd.DataFrame(sens, columns=["min_palavras_corpo", "conteudos_no_principal"]).to_csv(
        C.DIR_INTER / "06_sensibilidade_min_palavras.csv", index=False)

    cols_rec = [c for c in df.columns if c.startswith("rec_")] + ["pop_principal"]
    rec = pd.DataFrame([dict(recorte=c, conteudos=int(df[c].sum()),
                             ocorrencias=int(df.loc[df[c], "n_ocorrencias"].sum()),
                             no_principal=int((df[c] & df["pop_principal"]).sum()),
                             fora_do_principal=int((df[c] & ~df["pop_principal"]).sum()),
                             principal_fora_do_recorte=int((~df[c] & df["pop_principal"]).sum()))
                        for c in cols_rec])
    rec.to_csv(C.DIR_INTER / "06_recortes.csv", index=False)

    df.to_parquet(C.DIR_ANALITICO / "conteudos.parquet", index=False)
    df.loc[df["pop_principal"]].to_parquet(C.DIR_ANALITICO / "populacao_principal.parquet", index=False)
    print(fun.to_string(index=False)); print(iso.to_string(index=False)); print(rec.to_string(index=False))
    print(pd.read_csv(C.DIR_INTER / "06_sensibilidade_min_palavras.csv").to_string(index=False))
    print(df.shape)


if __name__ == "__main__":
    main()
