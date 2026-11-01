"""Passo 8 — Amostra estratificada para anotação manual (dec. 008).

Quadro amostral: população principal com idioma em IDIOMAS_ANOTACAO.
Estratos: faixa de reuso medida em donos distintos FORA de catálogos
(so_catalogo, 1_dono, 2a4_donos, 5+_donos). Em cada estrato: embaralha com
semente fixa, mantém no máximo MAX_POR_DONO_NO_ESTRATO conteúdo por dono do
representante, e gera uma lista ORDENADA com FATOR_RESERVA x o tamanho alocado.
Os primeiros n_h de cada estrato formam a amostra; os seguintes são reserva,
para a dupla aumentar o tamanho sem novo sorteio. O lote "piloto" são os
primeiros ~TAMANHO_PILOTO/TAMANHO_AMOSTRA de cada estrato.

Saídas:
  data/analitico/amostra_anotacao.parquet   lista ordenada (amostra + reserva), com atributos
  data/analitico/amostra_anotacao.csv       planilha para os anotadores (só a amostra)
  data/intermediario/08_alocacao.csv        N_h, n_h, peso por estrato
  data/intermediario/08_comparacao.csv      amostra x quadro x população, por atributo
Uso: python codigo/scripts/s08_amostra_anotacao.py [--n 200]
"""
import argparse
import math

import numpy as np
import pandas as pd

import config as C

# Fração do tamanho total alocada a cada estrato (soma 1). Justificativa em dec. 008:
# sobre-representa reuso alto (raro na população) e mantém um estrato pequeno de
# conteúdos que só existem em catálogos.
ALOCACAO = {"1_dono": 0.45, "2a4_donos": 0.225, "5+_donos": 0.225, "so_catalogo": 0.10}

LIMITE_CSV = 30_000  # caracteres do corpo na planilha (limite de célula do Excel é 32.767)


def alocar(n_total: int, tamanhos: pd.Series) -> dict:
    n = {h: int(round(n_total * p)) for h, p in ALOCACAO.items()}
    n["1_dono"] += n_total - sum(n.values())
    return {h: min(v, int(tamanhos.get(h, 0))) for h, v in n.items()}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--n", type=int, default=C.TAMANHO_AMOSTRA_PADRAO)
    n_total = p.parse_args().n

    df = pd.read_parquet(C.DIR_ANALITICO / "conteudos.parquet")
    txt = pd.read_parquet(C.DIR_ANALITICO / "conteudos_texto.parquet", columns=["file_sha", "corpo"])
    pop = df[df["pop_principal"]].copy()
    quadro = pop[pop["idioma"].isin(C.IDIOMAS_ANOTACAO)].copy()
    N_h = quadro["faixa_reuso"].value_counts()
    n_h = alocar(n_total, N_h)
    rng = np.random.default_rng(C.SEED)

    partes = []
    for h in ALOCACAO:
        g = quadro[quadro["faixa_reuso"] == h]
        g = g.iloc[rng.permutation(len(g))]                       # ordem aleatória reprodutível
        g = g.groupby("owner", sort=False).head(C.MAX_POR_DONO_NO_ESTRATO)  # teto por dono
        g = g.head(n_h[h] * C.FATOR_RESERVA).copy()
        g["estrato"] = h
        g["ordem_no_estrato"] = np.arange(1, len(g) + 1)
        n_piloto = math.ceil(n_h[h] * C.TAMANHO_PILOTO / n_total)
        g["lote"] = np.where(g["ordem_no_estrato"] <= n_piloto, "piloto",
                             np.where(g["ordem_no_estrato"] <= n_h[h], "principal", "reserva"))
        partes.append(g)
    am = pd.concat(partes, ignore_index=True)
    am["selecionada"] = am["lote"] != "reserva"
    am["N_estrato"] = am["estrato"].map(N_h)
    am["n_estrato"] = am["estrato"].map(n_h)
    am["peso_amostral"] = (am["N_estrato"] / am["n_estrato"]).round(4)
    am.to_parquet(C.DIR_ANALITICO / "amostra_anotacao.parquet", index=False)

    aloc = pd.DataFrame({"N_quadro": N_h, "n_alocado": pd.Series(n_h),
                         "donos_distintos_no_estrato": quadro.groupby("faixa_reuso")["owner"].nunique(),
                         "selecionaveis_com_reserva": am.groupby("estrato").size()})
    aloc["N_populacao_principal"] = pop["faixa_reuso"].value_counts()
    aloc["fracao_amostral"] = (aloc["n_alocado"] / aloc["N_quadro"]).round(4)
    aloc["peso"] = (aloc["N_quadro"] / aloc["n_alocado"]).round(2)
    aloc.to_csv(C.DIR_INTER / "08_alocacao.csv")

    # Planilha para anotação
    sel = am[am["selecionada"]].merge(txt, on="file_sha", how="left")
    sel = sel.sort_values(["lote", "estrato", "ordem_no_estrato"], ascending=[False, True, True])
    planilha = pd.DataFrame({
        "id": np.arange(1, len(sel) + 1), "file_sha": sel["file_sha"], "lote": sel["lote"],
        "estrato": sel["estrato"], "repo_full_name": sel["repo_full_name"], "path": sel["path"],
        "url": "https://github.com/" + sel["repo_full_name"] + "/blob/HEAD/" + sel["path"],
        "idioma": sel["idioma"], "name": sel["name"], "description": sel["description"],
        "n_palavras_corpo": sel["n_palavras_corpo"],
        "corpo_truncado": sel["corpo"].str.len() > LIMITE_CSV,
        "corpo": sel["corpo"].str.slice(0, LIMITE_CSV),
    })
    for a in ("A1", "A2"):
        planilha[f"{a}_codigo"] = ""
        planilha[f"{a}_geral_ou_especifico"] = ""
        planilha[f"{a}_observacao"] = ""
    planilha.to_csv(C.DIR_ANALITICO / "amostra_anotacao.csv", index=False, encoding="utf-8-sig")

    # Comparação amostra x quadro x população principal
    linhas = []
    s = am[am["selecionada"]]

    def prop(d, col, val, w=None):
        m = (d[col] == val).fillna(False).astype(bool)
        return round(100 * (np.average(m, weights=w) if w is not None else m.mean()), 1)

    categoricos = {"location_class": ["canonical", "skills-dir", "other"],
                   "idioma": ["en", "pt"],
                   "faixa_reuso": list(ALOCACAO),
                   "rep_repo_catalogo": [True], "rep_repo_massivo": [True], "rep_repo_gerador_massivo": [True],
                   "has_scripts": [1], "has_references": [1], "history_fetched": [1],
                   "filename_exato": [True], "eh_fixture_teste": [True]}
    for col, vals in categoricos.items():
        for v in vals:
            linhas.append(dict(atributo=f"{col} = {v}", unidade="%",
                               populacao_principal=prop(pop, col, v), quadro=prop(quadro, col, v),
                               amostra=prop(s, col, v), amostra_ponderada=prop(s, col, v, s["peso_amostral"])))
    for col in ["n_palavras_corpo", "n_blocos_codigo", "desc_n_palavras", "n_donos", "n_donos_fora_catalogo",
                "sibling_count", "stars"]:
        linhas.append(dict(atributo=f"mediana {col}", unidade="valor",
                           populacao_principal=float(pop[col].median()), quadro=float(quadro[col].median()),
                           amostra=float(s[col].median()), amostra_ponderada=np.nan))
    linhas.append(dict(atributo="conteúdos", unidade="n", populacao_principal=len(pop), quadro=len(quadro),
                       amostra=len(s), amostra_ponderada=round(s["peso_amostral"].sum())))
    linhas.append(dict(atributo="donos distintos", unidade="n", populacao_principal=pop.owner.nunique(),
                       quadro=quadro.owner.nunique(), amostra=s.owner.nunique(), amostra_ponderada=np.nan))
    comp = pd.DataFrame(linhas)
    comp.to_csv(C.DIR_INTER / "08_comparacao.csv", index=False)
    print(aloc.to_string()); print(am["lote"].value_counts().to_string()); print(comp.to_string(index=False))


if __name__ == "__main__":
    main()
