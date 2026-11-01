"""Gera codigo/notebooks/002_frequencia_e_reuso.ipynb (rodada 002, objetivos 2 e 3).

Uso: python gerar_002.py e depois jupyter nbconvert --to notebook --execute --inplace.
Regerar SOBRESCREVE as saídas do notebook.
"""
from pathlib import Path

import nbformat as nbf

C = []
md = lambda s: C.append(nbf.v4.new_markdown_cell(s.strip()))
code = lambda s: C.append(nbf.v4.new_code_cell(s.strip()))

md(r"""
# Rodada 002 — Frequência dos grupos (objetivo 2) e reuso como "geral vs. específico" (objetivo 3)

- Plano: `docs/02-mineracao/002-plano.md` (escrito antes desta execução). Decisões: 012 (escopo simples) e 013 (operacionalização).
- Entrada: a partição K-Means k = 8 da rodada 001 (`data/intermediario/mineracao/001_atribuicoes.parquet`). **Nada é reagrupado aqui.**
- Base: população principal ∩ `rec_ingles` = 9.657 conteúdos distintos (`file_sha`).
- **Os rótulos dos grupos são provisórios** (leitura do Minerador na rodada 001, sem validação da dupla). A partição A não foi escolhida pelo critério pré-registrado da 001 (ressalva R1), e A01, A04 e A00 têm coerência temática próxima de partições aleatórias (R2): podem ser grupos de forma do texto, não de assunto.
""")

code(r"""
import sys, numpy as np, pandas as pd
from pathlib import Path
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from IPython.display import Image, display

RAIZ = Path.cwd().resolve()
while not (RAIZ / "codigo" / "scripts").exists():
    RAIZ = RAIZ.parent
sys.path.insert(0, str(RAIZ / "codigo" / "scripts"))
import mineracao_comum as mc

SEED = mc.SEED          # 42
N_SORTEIOS = 200        # sorteios de 1 conteúdo por dono (dec. 013)
Z_BONF = stats.norm.ppf(1 - 0.05 / (2 * 8))  # corte dos resíduos, Bonferroni sobre 8 grupos
print(f"semente {SEED}, sorteios {N_SORTEIOS}, corte |r| > {Z_BONF:.3f}")

# Rótulos curtos provisórios (sem julgamento "em ES / fora de ES", ressalva R3)
ROT = {"A00": "Negócio, produto e pesquisa", "A01": "Fluxo de trabalho do agente",
       "A02": "Boas práticas, segurança e operação", "A03": "Construção de código e testes",
       "A04": "Ferramentas, APIs, CLI", "A05": "Versionamento (git, PR, release)",
       "A06": "UI e design visual", "A07": "Ciência de dados e domínios científicos"}
""")

md(r"""
## 1. Dados

Junção 1:1 por `file_sha` entre as atribuições da 001 e a população principal. Conferências: 9.657 conteúdos em inglês, todos com grupo; nenhum não inglês com grupo.
""")

code(r"""
atr = pd.read_parquet(mc.DIR_MINER / "001_atribuicoes.parquet")
pop = pd.read_parquet(mc.DIR_ANALITICO / "populacao_principal.parquet",
                      columns=["file_sha", "owner", "faixa_reuso", "rec_ingles", "rec_estrito_spec"])
df = atr.merge(pop, on="file_sha", how="inner", validate="1:1")
assert len(df) == 11_098
en = df[df.rec_ingles].sort_values("file_sha").reset_index(drop=True)
assert len(en) == 9_657 and en.grupo_A.notna().all()
assert df[~df.rec_ingles].grupo_A.isna().all()
assert set(en.conjunto) == {"treino", "avaliacao"}
GRUPOS = sorted(en.grupo_A.unique())
print("conteúdos em inglês:", len(en), "| donos:", en.owner.nunique())
print(en.faixa_reuso.value_counts().to_dict())
""")

md(r"""
## 2. Objetivo 2 — proporção de cada grupo

- **Por conteúdo:** proporção sobre os 9.657, com IC de Wilson 95% (erro amostral apenas).
- **1 por dono (sorteio):** 200 sorteios de um conteúdo por dono (semente 42); média e intervalo 2,5–97,5%.
- **1 por dono (001):** primeiro `file_sha` de cada dono, como no §5.1 da rodada 001 (conferência).
- **Donos novos (R4):** conjunto separado da 001 restrito a donos que não têm nenhum conteúdo no treino.
- **Faixa:** [mín, máx] entre "por conteúdo" e a média "1 por dono".
""")

code(r"""
def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z**2 / n
    c = (p + z**2 / (2 * n)) / d; h = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / d
    return c - h, c + h

n = len(en)
cont = en.grupo_A.value_counts().reindex(GRUPOS)
freq = pd.DataFrame({"rotulo_provisorio": [ROT[g] for g in GRUPOS], "n": cont.values}, index=GRUPOS)
freq["pct_conteudo"] = 100 * cont / n
lo, hi = wilson(cont.values, n)
freq["ic95_lo"], freq["ic95_hi"] = 100 * lo, 100 * hi

rng = np.random.default_rng(SEED)
props = []
for _ in range(N_SORTEIOS):
    um = en.sample(frac=1, random_state=rng.integers(0, 2**31 - 1)).drop_duplicates("owner")
    props.append(um.grupo_A.value_counts(normalize=True).reindex(GRUPOS, fill_value=0))
props = 100 * pd.DataFrame(props)
freq["pct_1pordono_media"] = props.mean().values
freq["pct_1pordono_p025"] = props.quantile(0.025).values
freq["pct_1pordono_p975"] = props.quantile(0.975).values
freq["pct_1pordono_001"] = 100 * en.drop_duplicates("owner").grupo_A.value_counts(normalize=True).reindex(GRUPOS).values
freq["faixa_min"] = freq[["pct_conteudo", "pct_1pordono_media"]].min(axis=1)
freq["faixa_max"] = freq[["pct_conteudo", "pct_1pordono_media"]].max(axis=1)
freq["largura_faixa"] = freq.faixa_max - freq.faixa_min

donos_treino = set(en.loc[en.conjunto == "treino", "owner"])
novos = en[(en.conjunto == "avaliacao") & ~en.owner.isin(donos_treino)]
freq["pct_aval_donos_novos"] = 100 * novos.grupo_A.value_counts(normalize=True).reindex(GRUPOS, fill_value=0).values
freq = freq.sort_values("pct_conteudo", ascending=False)
freq.to_csv(mc.DIR_MINER / "002_frequencia_grupos.csv", index_label="grupo_A")
print("n donos (1 por dono):", en.owner.nunique(), "| donos novos no conjunto separado:", len(novos), "conteúdos,", novos.owner.nunique(), "donos")
freq.round(1)
""")

code(r"""
fig, ax = plt.subplots(figsize=(8, 4.6))
y = np.arange(len(freq))[::-1]
ax.hlines(y, freq.faixa_min, freq.faixa_max, color="0.6", lw=6, alpha=0.5, label="faixa (conteúdo ↔ 1 por dono)")
ax.errorbar(freq.pct_conteudo, y, xerr=[freq.pct_conteudo - freq.ic95_lo, freq.ic95_hi - freq.pct_conteudo],
            fmt="o", color="C0", capsize=3, label="por conteúdo (IC 95%)")
ax.errorbar(freq.pct_1pordono_media, y, xerr=[freq.pct_1pordono_media - freq.pct_1pordono_p025,
            freq.pct_1pordono_p975 - freq.pct_1pordono_media], fmt="s", color="C1", capsize=3,
            label="1 por dono (média, 2,5–97,5% de 200 sorteios)")
ax.plot(freq.pct_aval_donos_novos, y, "x", color="C3", label=f"donos novos no conjunto separado (n={len(novos)})")
ax.set_yticks(y, [f"{g} {r}" for g, r in zip(freq.index, freq.rotulo_provisorio)])
ax.set_xlabel("% dos conteúdos em inglês"); ax.set_title("Proporção dos 8 grupos (rótulos provisórios)")
ax.legend(fontsize=7, loc="lower right"); ax.grid(axis="x", alpha=0.3); fig.tight_layout()
fig.savefig(mc.DIR_FIG / "002_frequencia_grupos.png", dpi=150); plt.close(fig)
display(Image(str(mc.DIR_FIG / "002_frequencia_grupos.png")))
""")

md(r"""
**Leitura.** A faixa mostra quanto a proporção de um grupo depende de quem escreve muitas skills. Um grupo com faixa larga tem seu tamanho sustentado por poucos donos prolíficos ou por geradores em lote. A coluna "donos novos" é uma terceira visão (R4): ela mede a composição entre autores que o modelo não viu, mas tem n pequeno (~1.064), e por isso o IC é de ±2 a ±3 pontos.
""")

md(r"""
## 3. Objetivo 3 — grupo × faixa de reuso

- Geral = 2+ donos fora de catálogo (`2a4_donos` + `5+_donos`); específico = `1_dono`. `so_catalogo` fica fora do teste e aparece só como coluna descritiva (dec. 013).
- Hipótese **exploratória**, declarada no plano, formada depois da tabela §6 da 001 sobre os mesmos dados. H3a: há associação. H3b: A06 e A03 sobre-representados em 2+; A01 e A05 sub-representados.
- Um qui-quadrado de independência (8 × 2), V de Cramér, resíduos padronizados ajustados. Um grupo se associa à faixa se |r| > 2,73 (Bonferroni sobre 8 grupos).
""")

code(r"""
def faixa2(s):
    return s.map({"1_dono": "1_dono", "2a4_donos": "2+_donos", "5+_donos": "2+_donos", "so_catalogo": "so_catalogo"})

def teste_reuso(base, nome):
    b = base.assign(faixa=faixa2(base.faixa_reuso))
    tab_all = pd.crosstab(b.grupo_A, b.faixa).reindex(index=GRUPOS, columns=["1_dono", "2+_donos", "so_catalogo"], fill_value=0)
    t = tab_all[["1_dono", "2+_donos"]]
    chi2, p, gl, esp = stats.chi2_contingency(t.values, correction=False)
    N = t.values.sum()
    v = np.sqrt(chi2 / (N * (min(t.shape) - 1)))
    lin = t.sum(axis=1).values[:, None] / N; col = t.sum(axis=0).values[None, :] / N
    r_aj = (t.values - esp) / np.sqrt(esp * (1 - lin) * (1 - col))
    out = pd.DataFrame({"recorte": nome, "rotulo_provisorio": [ROT[g] for g in GRUPOS],
                        "n_1_dono": t["1_dono"].values, "n_2mais_donos": t["2+_donos"].values,
                        "n_so_catalogo": tab_all["so_catalogo"].values,
                        "pct_grupo_em_1_dono": 100 * t["1_dono"].values / t["1_dono"].sum(),
                        "pct_grupo_em_2mais": 100 * t["2+_donos"].values / t["2+_donos"].sum(),
                        "pct_grupo_em_so_catalogo": 100 * tab_all["so_catalogo"].values / tab_all["so_catalogo"].sum(),
                        "taxa_reuso_2mais_pct": 100 * t["2+_donos"].values / t.sum(axis=1).values,
                        "esperado_2mais": esp[:, 1], "residuo_ajustado_2mais": r_aj[:, 1]}, index=GRUPOS)
    out["associa"] = np.select([out.residuo_ajustado_2mais > Z_BONF, out.residuo_ajustado_2mais < -Z_BONF,
                                out.residuo_ajustado_2mais.abs() > 1.96],
                               ["sobre-repr. em 2+ (Bonferroni)", "sub-repr. em 2+ (Bonferroni)", "indício (|r|>1,96, sem correção)"], "não")
    teste = dict(recorte=nome, n=int(N), n_1_dono=int(t["1_dono"].sum()), n_2mais=int(t["2+_donos"].sum()),
                 chi2=chi2, gl=gl, p=p, v_cramer=v, menor_esperado=esp.min())
    return out, teste

princ, t_princ = teste_reuso(en, "rec_ingles")
estr, t_estr = teste_reuso(en[en.rec_estrito_spec], "rec_ingles ∩ rec_estrito_spec")
testes = pd.DataFrame([t_princ, t_estr])
testes.to_csv(mc.DIR_MINER / "002_testes.csv", index=False)
pd.concat([princ, estr]).to_csv(mc.DIR_MINER / "002_reuso_contingencia.csv", index_label="grupo_A")
testes.round(4)
""")

code(r"""
princ.sort_values("residuo_ajustado_2mais", ascending=False).round(2)
""")

md(r"""
### 3.1 Previsão de H3b contra o observado
""")

code(r"""
prev = {"A06": "+", "A03": "+", "A01": "-", "A05": "-"}
chk = pd.DataFrame({"previsto": pd.Series(prev),
                    "r_principal": princ.residuo_ajustado_2mais.reindex(list(prev)),
                    "r_estrito": estr.residuo_ajustado_2mais.reindex(list(prev))})
chk["sinal_ok"] = np.where(chk.previsto == "+", chk.r_principal > 0, chk.r_principal < 0)
chk["passa_Bonferroni"] = chk.r_principal.abs() > Z_BONF
chk["estrito_mesmo_sinal"] = np.sign(chk.r_principal) == np.sign(chk.r_estrito)
chk.round(2)
""")

md(r"""
### 3.2 Sensibilidade: `rec_estrito_spec` (P4)

Mesmo teste restrito ao recorte estrito à especificação (`SKILL.md` exato em pasta canônica). Critério do plano: os grupos com |r| > 2,73 no principal mantêm o sinal.
""")

code(r"""
cmp = pd.DataFrame({"r_principal": princ.residuo_ajustado_2mais, "r_estrito": estr.residuo_ajustado_2mais,
                    "taxa_princ_pct": princ.taxa_reuso_2mais_pct, "taxa_estrito_pct": estr.taxa_reuso_2mais_pct,
                    "associa_princ": princ.associa, "associa_estrito": estr.associa})
cmp.round(2)
""")

code(r"""
fig, ax = plt.subplots(figsize=(9, 4.6))
o = princ.sort_values("residuo_ajustado_2mais").index
y = np.arange(len(o))
ax.barh(y - 0.2, princ.loc[o, "residuo_ajustado_2mais"], height=0.4, color="C0", label=f"rec_ingles (n={t_princ['n']})")
ax.barh(y + 0.2, estr.loc[o, "residuo_ajustado_2mais"], height=0.4, color="C2", label=f"∩ rec_estrito_spec (n={t_estr['n']})")
for x in (-Z_BONF, Z_BONF):
    ax.axvline(x, color="k", ls="--", lw=0.8)
ax.axvline(0, color="k", lw=0.5)
ax.set_yticks(y, [f"{g} {ROT[g]}" for g in o])
ax.set_xlabel("resíduo padronizado ajustado (coluna 2+ donos)\ntracejado = ±2,73 (Bonferroni, 8 grupos)")
ax.set_title("Grupo × reuso fora de catálogo (rótulos provisórios)")
ax.legend(fontsize=7); fig.tight_layout()
fig.savefig(mc.DIR_FIG / "002_residuos_reuso.png", dpi=150); plt.close(fig)
display(Image(str(mc.DIR_FIG / "002_residuos_reuso.png")))
""")

md(r"""
## 4. Limitações (ficam junto dos resultados no relatório)

- Grupos e rótulos são da rodada 001, provisórios, de um único leitor; A01, A04 e A00 têm coerência próxima do acaso (R2).
- Reuso fora de catálogo é raro (690 de 8.400 na base do teste): poucos templates copiados movem a taxa de um grupo pequeno.
- Sem controle de popularidade (`max_stars_entre_repos`) nem de dono: "2+ donos" pode medir visibilidade do repositório de origem, e "1 dono" inclui megadonos.
- Não há dado novo em relação à 001: a hipótese é exploratória.
- Metadados de dono e reuso são do representante (dec. 001).
""")

nb = nbf.v4.new_notebook()
nb.cells = C
nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3 (ipykernel)", "language": "python"}
nb.metadata["language_info"] = {"name": "python"}
destino = Path(__file__).resolve().parents[1] / "002_frequencia_e_reuso.ipynb"
nbf.write(nb, destino)
print("escrito:", destino)
