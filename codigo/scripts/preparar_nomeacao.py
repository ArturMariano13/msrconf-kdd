"""Material de leitura para a dupla nomear os 8 grupos (dec. 012).

Gera, a partir das saídas da rodada 001/002:
  - data/intermediario/mineracao/nomeacao_leitura.csv: 25 skills por grupo,
    no máximo 1 por dono (5 mais próximas do centroide + 20 sorteadas);
  - docs/02-mineracao/nomeacao-grupos.md: ficha de preenchimento, uma linha
    por grupo. Só é criada se ainda não existir, para não apagar o que a dupla
    já preencheu (use --sobrescrever-ficha para forçar).

Uso (da raiz):
  PYTHONIOENCODING=utf-8 python codigo/scripts/preparar_nomeacao.py
"""
from __future__ import annotations

import argparse
import re

import numpy as np
import pandas as pd

from mineracao_comum import DIR_ANALITICO, DIR_MINER, RAIZ, SEED

N_TIPICOS = 5    # mais próximas do centroide: mostram o "núcleo" do grupo
N_SORTEADOS = 20  # sorteio simples: mostram a variedade dentro do grupo
N_CHARS_TRECHO = 700

FICHA = RAIZ / "docs" / "02-mineracao" / "nomeacao-grupos.md"
SAIDA_CSV = DIR_MINER / "nomeacao_leitura.csv"


def trecho(texto: str) -> str:
    """Início do corpo em uma linha, para caber numa célula de planilha."""
    t = re.sub(r"\s+", " ", texto or "").strip()
    return t[:N_CHARS_TRECHO] + ("…" if len(t) > N_CHARS_TRECHO else "")


def montar_leitura() -> pd.DataFrame:
    atr = pd.read_parquet(DIR_MINER / "001_atribuicoes.parquet")
    atr = atr[atr["grupo_A"].notna()]
    pop = pd.read_parquet(
        DIR_ANALITICO / "populacao_principal.parquet",
        columns=["file_sha", "owner", "repo_full_name", "name", "description",
                 "n_palavras_corpo", "faixa_reuso", "has_scripts", "has_references"],
    )
    txt = pd.read_parquet(DIR_ANALITICO / "conteudos_texto.parquet",
                          columns=["file_sha", "corpo"])
    df = atr.merge(pop, on="file_sha").merge(txt, on="file_sha")

    rng = np.random.default_rng(SEED)
    partes = []
    for grupo, g in df.groupby("grupo_A", sort=True):
        # 1 por dono: fica a skill do dono mais próxima do centroide
        g = g.sort_values("dist_centroide_A").drop_duplicates("owner")
        tipicos = g.head(N_TIPICOS).assign(tipo="típico")
        resto = g.iloc[N_TIPICOS:]
        idx = rng.choice(len(resto), size=min(N_SORTEADOS, len(resto)), replace=False)
        sorteados = resto.iloc[np.sort(idx)].assign(tipo="sorteado")
        partes += [tipicos, sorteados]

    out = pd.concat(partes, ignore_index=True)
    out["ordem"] = out.groupby("grupo_A").cumcount() + 1
    out["inicio_corpo"] = out["corpo"].map(trecho)
    out["rotulo_provisorio"] = out["rotulo_A"].str.replace(" (fora de ES)", "", regex=False)
    cols = ["grupo_A", "rotulo_provisorio", "ordem", "tipo", "name", "description",
            "inicio_corpo", "owner", "repo_full_name", "n_palavras_corpo",
            "faixa_reuso", "has_scripts", "has_references", "file_sha"]
    return out[cols]


def montar_ficha() -> str:
    perfil = pd.read_csv(DIR_MINER / "001_perfil_grupos_A.csv").set_index("grupo")
    freq = pd.read_csv(DIR_MINER / "002_frequencia_grupos.csv").set_index("grupo_A")
    linhas = []
    for grupo in sorted(perfil.index):
        p, f = perfil.loc[grupo], freq.loc[grupo]
        numeros = (f"{f['faixa_min']:.1f}–{f['faixa_max']:.1f} | {p['npmi']:.2f} | "
                   f"{100 * p['frac_gerador_massivo']:.0f}%").replace(".", ",")
        linhas.append(
            f"| {grupo} | {f['rotulo_provisorio']} | {p['termos']} | {numeros} |  |  |  |"
        )
    tabela = "\n".join(linhas)
    return f"""# Nomeação dos grupos (dupla)

- **Status:** aberta — a preencher pela dupla
- **Base:** partição K-Means k = 8 da rodada 001, só inglês (dec. 012)
- **Material de leitura:** `data/intermediario/mineracao/nomeacao_leitura.csv`
  (25 skills por grupo, no máximo 1 por dono: 5 "típicas", mais próximas do
  centroide, e 20 sorteadas, semente {SEED}). Gerado por
  `codigo/scripts/preparar_nomeacao.py`.

## Como preencher

1. Para cada grupo, leia os termos abaixo e as 25 linhas do CSV (filtrar por
   `grupo_A`). As 5 típicas mostram o núcleo; as sorteadas, a variedade.
2. **Nome definitivo:** curto e descritivo. Pode repetir o provisório.
3. **Área de ES:** uma área do SWEBOK (ex.: construção, testes, gerência de
   configuração, design, segurança, requisitos, manutenção) **ou** uma
   categoria fora dele (ex.: operação do agente, uso de ferramentas, fora de
   ES). Se o grupo mistura assuntos, diga isso: "misto: X + Y".
4. **Justificativa:** uma frase; cite exemplos (`ordem` no CSV) que decidiram.
5. Façam a leitura separadamente e depois conciliem; registrem divergências
   relevantes na seção ao fim (não há medida formal de concordância — dec. 012).

Colunas de apoio: **Faixa %** = proporção do grupo entre "por conteúdo" e
"1 por dono" (rodada 002). **Coerência** = NPMI dos termos; valores perto de
0,15 ficam pouco acima de grupos aleatórios (≈0,14) e sugerem grupo de *forma*
(procedimento) e não de assunto (parecer 001, R2). **Gerador** = fração de
skills vindas de repositórios que geram skills em lote.

## Ficha

| Grupo | Rótulo provisório | Termos característicos | Faixa % | Coerência | Gerador | **Nome definitivo** | **Área de ES** | **Justificativa** |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
{tabela}

## Divergências e observações da dupla

-

## Depois de preencher

Mudar o status para "concluída" e acionar o `minerador` para aplicar os nomes
nas tabelas e relatórios; o `avaliador` atualiza a síntese final.
"""


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sobrescrever-ficha", action="store_true")
    a = ap.parse_args()

    leitura = montar_leitura()
    # utf-8-sig para o Excel abrir os acentos corretamente
    leitura.to_csv(SAIDA_CSV, index=False, encoding="utf-8-sig")
    print(f"{SAIDA_CSV.relative_to(RAIZ)}: {len(leitura)} linhas")
    print(leitura.groupby("grupo_A")["tipo"].value_counts().unstack().to_string())

    if FICHA.exists() and not a.sobrescrever_ficha:
        print(f"{FICHA.relative_to(RAIZ)} já existe; mantida")
    else:
        FICHA.write_text(montar_ficha(), encoding="utf-8")
        print(f"{FICHA.relative_to(RAIZ)}: criada")


if __name__ == "__main__":
    main()
