"""Passo 9 — Comparação com o trabalho anterior ao protocolo (dados_derivados/).

Só lê dados_derivados/ (não altera). Saída: data/intermediario/09_comparacao_anterior.json
e 09_divergencias_populacao.csv (file_sha que entram em uma população e não na outra, com motivo).
Uso: python codigo/scripts/s09_comparacao_anterior.py
"""
import re

import pandas as pd

import config as C

ANT = C.RAIZ / "dados_derivados"


def main():
    df = pd.read_parquet(C.DIR_ANALITICO / "conteudos.parquet")
    txt = pd.read_parquet(C.DIR_ANALITICO / "conteudos_texto.parquet", columns=["file_sha", "content"])
    ant_pop = pd.read_parquet(ANT / "tabela_analitica.parquet")
    ant_cc = pd.read_parquet(ANT / "copy_counts.parquet")
    ant_id = pd.read_parquet(ANT / "idioma_por_conteudo.parquet")
    ant_am = pd.read_csv(ANT / "amostra_anotacao.csv")
    out = {}

    # 1. Contagens de cópias
    m = df.merge(ant_cc, on="file_sha", how="outer", indicator=True)
    out["copias_conteudos_em_ambos"] = int((m._merge == "both").sum())
    out["copias_copy_count_diverge"] = int((m.n_ocorrencias != m.copy_count).sum())
    out["copias_repos_distintos_diverge"] = int((m.n_repos != m.repos_distintos).sum())
    m2 = df.merge(ant_pop[["file_sha", "donos_distintos"]], on="file_sha")
    out["donos_distintos_diverge_na_pop_anterior"] = int((m2.n_donos != m2.donos_distintos).sum())

    # 2. Idioma
    mi = df[["file_sha", "idioma"]].merge(ant_id, on="file_sha", suffixes=("", "_ant"))
    mi["idioma_ant"] = mi["idioma_ant"].replace({"zh-cn": "zh", "zh-tw": "zh"})
    out["idioma_concordancia"] = round(float((mi.idioma == mi.idioma_ant).mean()), 4)
    out["idioma_ant_en_agora_nao_en"] = int(((mi.idioma_ant == "en") & (mi.idioma != "en")).sum())
    out["idioma_ant_nao_en_agora_en"] = int(((mi.idioma_ant != "en") & (mi.idioma == "en")).sum())
    out["idioma_ant_en_agora_nao_en_por_idioma"] = (
        mi.loc[(mi.idioma_ant == "en") & (mi.idioma != "en"), "idioma"].value_counts().head(10).to_dict())

    # 3. Symlinks: heurística anterior (< 300 chars, uma linha) vs atual
    t = txt.merge(df[["file_sha", "eh_symlink", "frontmatter_valid"]], on="file_sha")
    s = t["content"].fillna("")
    t["symlink_ant"] = (s.str.len() < 300) & ~s.str.strip().str.contains("\n")
    out["symlink_ant"] = int(t.symlink_ant.sum())
    out["symlink_atual"] = int(t.eh_symlink.sum())
    out["symlink_ant_e_nao_atual"] = int((t.symlink_ant & ~t.eh_symlink).sum())
    out["symlink_atual_e_nao_ant"] = int((~t.symlink_ant & t.eh_symlink).sum())

    # 4. População
    A = set(ant_pop.file_sha)
    P = set(df.loc[df.pop_principal, "file_sha"])
    E = set(df.loc[df.rec_ingles, "file_sha"])
    out["pop_anterior"] = len(A)
    out["pop_principal_atual"] = len(P)
    out["rec_ingles_atual"] = len(E)
    out["anterior_e_principal"] = len(A & P)
    out["anterior_menos_principal"] = len(A - P)
    out["principal_menos_anterior"] = len(P - A)
    out["anterior_menos_rec_ingles"] = len(A - E)
    out["rec_ingles_menos_anterior"] = len(E - A)
    d = df.set_index("file_sha")
    linhas = []
    for sha in sorted(A ^ P):
        r = d.loc[sha]
        if sha in A:
            motivo = ("corpo < %d palavras" % C.MIN_PALAVRAS_CORPO if r.n_palavras_corpo < C.MIN_PALAVRAS_CORPO
                      else "outro")
        else:
            motivo = (f"idioma {r.idioma} (anterior exigia en)" if r.idioma != "en"
                      else "texto < 30 palavras no critério anterior" if r.n_palavras_texto < 30
                      else "outro")
        linhas.append(dict(file_sha=sha, em="anterior" if sha in A else "atual", motivo=motivo,
                           idioma=r.idioma, n_palavras_corpo=r.n_palavras_corpo))
    div = pd.DataFrame(linhas)
    div.to_csv(C.DIR_INTER / "09_divergencias_populacao.csv", index=False)
    out["divergencias_por_motivo"] = div.groupby(["em", "motivo"]).size().reset_index(name="n").to_dict("records")

    # 5. Amostra de anotação anterior
    am = ant_am.merge(df[["file_sha", "faixa_reuso", "idioma", "pop_principal"]], on="file_sha", how="left")
    out["amostra_ant_n"] = len(ant_am)
    out["amostra_ant_faixa_reuso"] = am.faixa_reuso.value_counts().to_dict()
    out["amostra_ant_fora_do_principal"] = int((~am.pop_principal.astype(bool)).sum())
    out["amostra_ant_idioma_atual_nao_en"] = int((am.idioma != "en").sum())
    atual = pd.read_parquet(C.DIR_ANALITICO / "amostra_anotacao.parquet")
    out["amostra_intersecao_com_anterior"] = int(atual.loc[atual.selecionada, "file_sha"].isin(ant_am.file_sha).sum())

    C.salvar_json(out, C.DIR_INTER / "09_comparacao_anterior.json")
    for k, v in out.items():
        print(k, "=", v)


if __name__ == "__main__":
    main()
