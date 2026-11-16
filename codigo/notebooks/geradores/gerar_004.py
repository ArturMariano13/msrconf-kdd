"""Gera codigo/notebooks/004_contextos_areas_reuso.ipynb (rodada 004, RQ1–RQ4).

Uso: python gerar_004.py e depois
  python -m jupyter nbconvert --to notebook --execute --inplace codigo/notebooks/004_contextos_areas_reuso.ipynb
Regerar SOBRESCREVE as saídas do notebook.
"""
from pathlib import Path

import nbformat as nbf

C = []
md = lambda s: C.append(nbf.v4.new_markdown_cell(s.strip()))
code = lambda s: C.append(nbf.v4.new_code_cell(s.strip()))

md(r"""
# Rodada 004 — Contextos, áreas do SWEBOK, concentração do reuso e texto × reuso

- Plano: `docs/02-mineracao/004-plano.md` (escrito antes desta execução). Decisões: 012 (escopo simples), 013 (1 por dono por sorteio), 014 (critério de relação), **017** (dicionário SWEBOK), **018** (contexto de origem e concentração), **019** (atributos da descrição e menção a agentes).
- Entradas: `populacao_principal.parquet`, `conteudos_texto.parquet`, `001_atribuicoes.parquet` (partição K-Means k = 8; nada é reagrupado), `docs/01-dados/dicionario-areas-swebok.csv` (versão 1, congelada antes da contagem).
- Base: população principal ∩ `rec_ingles` = 9.657 conteúdos distintos (`file_sha`).
- Nomes dos grupos: definitivos da ficha `docs/02-mineracao/nomeacao-grupos.md` (dupla, 2026-10-31). A coluna "Área de ES" é a da ficha; esta rodada não reclassifica grupos.
- R9: nenhuma análise usa `location_class` do representante.
- Fora de escopo: desafios temporais, autoria por agentes, genealogia (histórico de commits só em 23% dos conteúdos, enviesado para `canonical`).
""")

code(r"""
import sys, re, warnings, numpy as np, pandas as pd
warnings.filterwarnings("ignore", category=FutureWarning); warnings.filterwarnings("ignore", message=".*keyword-only.*")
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
import texto_areas as ta

SEED = mc.SEED            # 42
N_SORTEIOS = 200          # 1 conteúdo por dono (dec. 013)
LIMIAR, ROBUSTO = 0.10, 0.80   # dec. 014
pd.set_option("display.width", 220); pd.set_option("display.max_columns", 40); pd.set_option("display.max_colwidth", 120)

NOME = {"A00": "Negócio, produto e pesquisa", "A01": "Fluxo de trabalho do agente",
        "A02": "Boas práticas, segurança e operação", "A03": "Construção de código e testes",
        "A04": "Ferramentas, APIs, CLI", "A05": "Versionamento (git, PR, release)",
        "A06": "UI e design visual", "A07": "Ciência de dados e domínios científicos"}
AREA_ES_FICHA = {"A00": "Fora de ES", "A01": "N/A (operação do agente)",
                 "A02": "Prática profissional + Segurança", "A03": "Construção, Testes e Qualidade",
                 "A04": "Fora de ES (ferramentas)", "A05": "Gerência de configuração",
                 "A06": "Design de software", "A07": "Fora de ES (domínio científico)"}
GRUPOS = sorted(NOME)

def sorteios(owners, n=N_SORTEIOS, seed=SEED):
    # 1 conteúdo por dono: permutação, primeiro de cada dono (mesmo mecanismo da 003)
    oc = pd.Series(owners).astype("category").cat.codes.values
    rng = np.random.default_rng(seed); N = len(oc); out = []
    for _ in range(n):
        perm = rng.permutation(N)
        _, prim = np.unique(oc[perm], return_index=True)
        out.append(np.sort(perm[prim]))
    return out

def cramer(t):
    t = np.asarray(t, float)
    t = t[t.sum(axis=1) > 0][:, t.sum(axis=0) > 0]
    chi2, p, gl, esp = stats.chi2_contingency(t, correction=False)
    n = t.sum(); k = min(t.shape) - 1
    return dict(chi2=chi2, gl=gl, p=p, V=np.sqrt(chi2 / (n * k)) if k > 0 else np.nan, n=int(n), menor_esperado=esp.min())

def residuos(t):
    t = np.asarray(t, float); n = t.sum(); r = t.sum(1, keepdims=True); c = t.sum(0, keepdims=True)
    e = r @ c / n
    return (t - e) / np.sqrt(e * (1 - r / n) * (1 - c / n))

def holm(p):
    p = np.asarray(p, float); m = len(p); o = np.argsort(p)
    adj = np.empty(m); run = 0
    for i, j in enumerate(o):
        run = max(run, (m - i) * p[j]); adj[j] = min(1, run)
    return adj

def ic(x):
    x = np.asarray(x, float)
    return np.nanmean(x), np.nanpercentile(x, 2.5), np.nanpercentile(x, 97.5)
""")

md(r"""
## 1. Base

Junção 1:1 por `file_sha`. Contexto de origem (dec. 018), categorias disjuntas no nível do conteúdo:
`catalogo` = `faixa_reuso == so_catalogo`; `gerador` = `rep_repo_gerador_massivo` e não catálogo; `projeto_1dono` / `projeto_2mais` = demais, por `n_donos_fora_catalogo`.
""")

code(r"""
cols = ["file_sha", "owner", "name", "description", "rec_ingles", "rec_estrito_spec", "faixa_reuso", "n_donos_fora_catalogo",
        "n_donos", "n_ocorrencias", "n_catalogos", "rep_repo_catalogo_nomeado", "rep_repo_replicador_massivo",
        "rep_repo_gerador_massivo", "has_scripts", "has_references", "n_palavras_corpo", "desc_n_palavras", "repo_full_name"]
pop = pd.read_parquet(mc.DIR_ANALITICO / "populacao_principal.parquet")
pop_all = pop[cols + ["idioma"]].copy()
atr = pd.read_parquet(mc.DIR_MINER / "001_atribuicoes.parquet", columns=["file_sha", "grupo_A", "topico_B", "peso_topico_B"])
txt = pd.read_parquet(mc.DIR_ANALITICO / "conteudos_texto.parquet", columns=["file_sha", "corpo"])
df = pop[cols][pop.rec_ingles].merge(atr, on="file_sha", how="left", validate="1:1") \
        .merge(txt, on="file_sha", how="left", validate="1:1").sort_values("file_sha").reset_index(drop=True)
assert len(df) == 9_657 and df.grupo_A.notna().all()
df["grupo"] = df.grupo_A
df["reuso2"] = np.where(df.faixa_reuso == "so_catalogo", np.nan, (df.n_donos_fora_catalogo >= 2).astype(float))

ctx = np.where(df.faixa_reuso == "so_catalogo", "catalogo",
      np.where(df.rep_repo_gerador_massivo, "gerador",
      np.where(df.n_donos_fora_catalogo >= 2, "projeto_2mais", "projeto_1dono")))
df["contexto"] = pd.Categorical(ctx, categories=["projeto_1dono", "projeto_2mais", "gerador", "catalogo"])
df["catalogo_tipo"] = np.where(df.contexto != "catalogo", "",
                      np.where(df.rep_repo_catalogo_nomeado, "catalogo_nomeado", "catalogo_volume"))
print("conteúdos:", len(df), "| donos:", df.owner.nunique())
print(pd.crosstab(df.contexto, df.catalogo_tipo, margins=True))
print("gerador com 2+ donos fora de catálogo:", int(((df.contexto == "gerador") & (df.n_donos_fora_catalogo >= 2)).sum()))
print("donos por contexto:", df.groupby("contexto", observed=True).owner.nunique().to_dict())
""")

md(r"""
## 2. RQ1 — Grupo k = 8 × contexto de origem

Composição de cada contexto (% por coluna) por conteúdo e com 1 por dono (média de 200 sorteios, semente 42); χ² 8 × 4, V, resíduos ajustados (corte Bonferroni sobre 32 células). Família de Holm: base e estrito (2 testes).
""")

code(r"""
def tab_gc(d):
    return pd.crosstab(pd.Categorical(d.grupo, categories=GRUPOS), d.contexto, dropna=False).reindex(columns=df.contexto.cat.categories, fill_value=0)

T = tab_gc(df)
comp = 100 * T / T.sum(axis=0)
S1 = sorteios(df.owner.values)
comp_s, V_s, p_s, n_ctx_s = [], [], [], []
for idx in S1:
    t = tab_gc(df.iloc[idx]); comp_s.append((100 * t / t.sum(axis=0)).values)
    r = cramer(t.values); V_s.append(r["V"]); p_s.append(r["p"]); n_ctx_s.append(t.sum(axis=0).values)
comp_s = np.stack(comp_s)
base = cramer(T.values)
est = df[df.rec_estrito_spec]; Te = tab_gc(est); base_e = cramer(Te.values)
padj = holm([base["p"], base_e["p"]])
passa_s = np.mean([(v >= LIMIAR) and (p * 2 < 0.05) for v, p in zip(V_s, p_s)])
print(f"base: chi2 {base['chi2']:.1f}, gl {base['gl']}, p {base['p']:.2e} (Holm {padj[0]:.2e}), V {base['V']:.3f}, menor esperado {base['menor_esperado']:.1f}")
print(f"1 por dono: V mediana {np.median(V_s):.3f} [{np.percentile(V_s,2.5):.3f}; {np.percentile(V_s,97.5):.3f}]; passa em {passa_s:.0%} dos sorteios; n por contexto (média) {np.mean(n_ctx_s,0).round(0)}")
print(f"estrito: n {base_e['n']}, V {base_e['V']:.3f}, p {base_e['p']:.2e}")
R = residuos(T.values); corte = stats.norm.ppf(1 - 0.05 / (2 * R.size))
saida = []
for i, g in enumerate(GRUPOS):
    for j, c in enumerate(T.columns):
        m, lo, hi = ic(comp_s[:, i, j])
        saida.append(dict(grupo=g, nome=NOME[g], contexto=c, n=int(T.iloc[i, j]), pct_coluna=comp.iloc[i, j],
                          pct_coluna_1dono=m, pct_coluna_1dono_p025=lo, pct_coluna_1dono_p975=hi,
                          pct_coluna_estrito=100 * Te.iloc[i, j] / Te.iloc[:, j].sum(),
                          residuo=R[i, j], passa_corte=abs(R[i, j]) > corte))
rq1 = pd.DataFrame(saida)
rq1.to_csv(mc.DIR_MINER / "004_rq1_grupo_contexto.csv", index=False)
pd.DataFrame([dict(recorte="rec_ingles", **base, p_holm=padj[0], V_1dono_mediana=np.median(V_s), V_1dono_p025=np.percentile(V_s, 2.5),
                   V_1dono_p975=np.percentile(V_s, 97.5), frac_sorteios_passa=passa_s),
              dict(recorte="rec_ingles ∩ rec_estrito_spec", **base_e, p_holm=padj[1])]).to_csv(mc.DIR_MINER / "004_rq1_testes.csv", index=False)
faixa = rq1.assign(faixa=lambda x: x.pct_coluna.round(1).astype(str) + " ↔ " + x.pct_coluna_1dono.round(1).astype(str)
                   + np.where(x.passa_corte, " (r " + x.residuo.round(1).astype(str) + ")", "")) \
           .pivot(index="grupo", columns="contexto", values="faixa")[list(T.columns)]
faixa.insert(0, "nome", [NOME[g] for g in faixa.index]); faixa.insert(1, "área ES (ficha)", [AREA_ES_FICHA[g] for g in faixa.index])
faixa.loc["n"] = ["", ""] + [f"{T[c].sum()} ↔ {np.mean(n_ctx_s,0)[j]:.0f}" for j, c in enumerate(T.columns)]
faixa
""")

code(r"""
# subdivisão do catálogo pelo representante (descritivo) e % por linha (de onde vem cada grupo)
cat = df[df.contexto == "catalogo"]
sub = 100 * pd.crosstab(cat.grupo, cat.catalogo_tipo, normalize="columns")
print("composição dos catálogos por tipo (% coluna):"); print(sub.round(1))
linha = 100 * pd.crosstab(df.grupo, df.contexto, normalize="index")
linha_s = np.mean([100 * pd.crosstab(pd.Categorical(df.grupo.iloc[i], categories=GRUPOS), df.contexto.iloc[i], dropna=False, normalize="index")
                   .reindex(columns=T.columns, fill_value=0).values for i in S1], axis=0)
print("\n% por linha (contexto de origem de cada grupo), por conteúdo:"); print(linha.round(1))
print("\n% por linha, 1 por dono:"); print(pd.DataFrame(linha_s, index=GRUPOS, columns=T.columns).round(1))
""")

md(r"""
## 3. RQ2 — Áreas do SWEBOK v4

Dicionário versão 1 (`docs/01-dados/dicionario-areas-swebok.csv`, dec. 017). Texto normalizado por `texto_areas.normalizar` (sem blocos de código cercados, URLs e tags; código em linha mantido). Três textos por skill: **completo** (`name` + `description` + corpo; abordagem 1), **descrição** (`name` + `description`; abordagem 2) e **corpo** (só para a concordância por skill).

Medidas: **menção** = ≥ 1 termo específico; **foco** = ≥ 3 ocorrências de ≥ 2 termos específicos distintos; **teto** = ≥ 1 termo específico ou ambíguo.
""")

code(r"""
dic = ta.carregar_dicionario(); RX = ta.compilar(dic)
AREAS = list(dict.fromkeys(dic.area_cod))            # ordem do arquivo
NOME_AREA = dic.drop_duplicates("area_cod").set_index("area_cod").area.to_dict()
NOME_AREA["DES_UI"] = "Design: subárea interface (UI/UX/acessibilidade)"
SWEBOK = [a for a in AREAS if a not in ("AGT", "NEG")]
print("termos (padrões) por área e tipo:"); print(dic.groupby(["area_cod", "tipo"]).size().unstack().loc[AREAS])

df["t_desc"] = [ta.normalizar(f"{n or ''}. {d or ''}") for n, d in zip(df.name, df.description)]
df["t_corpo"] = df.corpo.fillna("").map(ta.normalizar)
df["t_full"] = df.t_desc + df.t_corpo
ach_full = ta.achados(df.t_full, RX)
cnt_full = ta.contar(df.t_full, RX, ach_full); cnt_desc = ta.contar(df.t_desc, RX); cnt_corpo = ta.contar(df.t_corpo, RX)

TODAS = AREAS + ["DES_UI"]
def flags(cnt):
    out = {}
    for a in TODAS:
        e_n, e_d = cnt[f"{a}_esp_n"], cnt[f"{a}_esp_dist"]
        out[f"{a}_mencao"] = e_n >= 1
        out[f"{a}_foco"] = (e_n >= 3) & (e_d >= 2)
        amb = cnt[f"{a}_amb_n"] if f"{a}_amb_n" in cnt else 0
        out[f"{a}_teto"] = (e_n + amb) >= 1
    return pd.DataFrame(out)
F, Fd, Fc = flags(cnt_full), flags(cnt_desc), flags(cnt_corpo)
areas_skill = pd.concat([df[["file_sha", "grupo"]], cnt_full.add_prefix("full_"), cnt_desc.add_prefix("desc_"),
                         F.add_prefix("full_"), Fd[[f"{a}_mencao" for a in TODAS]].add_prefix("desc_"),
                         Fc[[f"{a}_mencao" for a in TODAS]].add_prefix("corpo_")], axis=1)
areas_skill.to_parquet(mc.DIR_MINER / "004_areas_por_skill.parquet", index=False)
print("palavras por texto (mediana): completo", int(df.t_full.str.split().map(len).median()), "| descrição", int(df.t_desc.str.split().map(len).median()))
""")

code(r"""
S_en = S1   # sorteios sobre a mesma base de 9.657
mask_sc = (df.faixa_reuso != "so_catalogo").values
mask_es = df.rec_estrito_spec.values.astype(bool)
q_tam = pd.qcut(df.n_palavras_corpo, 4, labels=["Q1", "Q2", "Q3", "Q4"])
linhas = []
for a in TODAS:
    row = dict(area=a, nome=NOME_AREA[a])
    for med, M in [("mencao", F), ("foco", F), ("teto", F), ("desc_mencao", Fd)]:
        col = f"{a}_{med.replace('desc_', '')}"
        x = M[col].values
        row[med] = 100 * x.mean()
        m, lo, hi = ic([100 * x[i].mean() for i in S_en])
        row[f"{med}_1dono"], row[f"{med}_1dono_p025"], row[f"{med}_1dono_p975"] = m, lo, hi
    row["mencao_sem_catalogo"] = 100 * F[f"{a}_mencao"].values[mask_sc].mean()
    row["mencao_estrito"] = 100 * F[f"{a}_mencao"].values[mask_es].mean()
    row["desc_mencao_estrito"] = 100 * Fd[f"{a}_mencao"].values[mask_es].mean()
    for q in ["Q1", "Q4"]:
        row[f"mencao_tamanho_{q}"] = 100 * F[f"{a}_mencao"].values[(q_tam == q).values].mean()
    # concordância por skill: corpo vs descrição
    c_, d_ = Fc[f"{a}_mencao"].values, Fd[f"{a}_mencao"].values
    po = (c_ == d_).mean(); pe = c_.mean() * d_.mean() + (1 - c_.mean()) * (1 - d_.mean())
    row["kappa_corpo_desc"] = (po - pe) / (1 - pe) if pe < 1 else np.nan
    row["p_corpo_dado_desc"] = c_[d_].mean() if d_.any() else np.nan
    linhas.append(row)
cob = pd.DataFrame(linhas)
sw = cob.area.isin(SWEBOK)
cob["rank_mencao"] = np.where(sw, cob.mencao.where(sw).rank(ascending=False), np.nan)
cob["rank_desc"] = np.where(sw, cob.desc_mencao.where(sw).rank(ascending=False), np.nan)
# critério de ausência declarado no plano
cob["pouco_representada"] = sw & (cob.mencao < 10) & (cob.mencao_1dono < 10) & (cob.rank_desc >= 11)
cob["quase_ausente"] = cob.pouco_representada & (cob.teto < 10) & (cob.desc_mencao < 1)
cob.to_csv(mc.DIR_MINER / "004_rq2_cobertura.csv", index=False)
mostra = cob[["area", "nome", "mencao", "mencao_1dono", "foco", "foco_1dono", "teto", "desc_mencao", "desc_mencao_1dono",
              "mencao_sem_catalogo", "mencao_estrito", "mencao_tamanho_Q1", "mencao_tamanho_Q4", "kappa_corpo_desc",
              "rank_mencao", "rank_desc", "pouco_representada", "quase_ausente"]]
mostra.sort_values("mencao", ascending=False).round(2)
""")

code(r"""
# concordância entre abordagens (ranking das coberturas)
for nome_, sel in [("16 categorias", cob.area.isin(AREAS)), ("14 áreas SWEBOK", sw)]:
    r1 = stats.spearmanr(cob.mencao[sel], cob.desc_mencao[sel])
    r2 = stats.spearmanr(cob.mencao_1dono[sel], cob.desc_mencao_1dono[sel])
    r3 = stats.spearmanr(cob.mencao[sel], cob.foco[sel])
    print(f"{nome_}: rho(completo, descrição) {r1.statistic:.2f} (p {r1.pvalue:.3f}); 1 por dono {r2.statistic:.2f}; rho(menção, foco) {r3.statistic:.2f}")
# quantas áreas SWEBOK por skill
nA = F[[f"{a}_mencao" for a in SWEBOK]].sum(axis=1); nAf = F[[f"{a}_foco" for a in SWEBOK]].sum(axis=1)
nA_s = [nA.values[i] for i in S_en]
print(f"áreas SWEBOK mencionadas por skill: mediana {nA.median():.0f}, média {nA.mean():.2f}; nenhuma {100*(nA==0).mean():.1f}% (1 por dono {np.mean([100*(x==0).mean() for x in nA_s]):.1f}%)")
print(f"áreas SWEBOK em foco por skill: nenhuma {100*(nAf==0).mean():.1f}%; 1 {100*(nAf==1).mean():.1f}%; 2+ {100*(nAf>=2).mean():.1f}%")
print(f"sem menção a SWEBOK, por grupo (%):", (100 * (nA == 0).groupby(df.grupo).mean()).round(1).to_dict())
""")

md(r"""
### 3.1 Área × grupo

Cobertura (menção, texto completo) por grupo e lift = cobertura no grupo / cobertura geral. V de Cramér 2 × 8 por categoria; família de Holm de 17 testes (16 categorias + subárea interface); robustez = ≥ 80% dos 200 sorteios de 1 por dono com V ≥ 0,10 e p < 0,05 / 17.
""")

code(r"""
G = df.grupo.values
cg = pd.DataFrame({a: 100 * F[f"{a}_mencao"].groupby(G).mean() for a in TODAS}).T
lift = cg.div(cob.set_index("area").mencao, axis=0)
testes = []
for a in TODAS:
    x = F[f"{a}_mencao"].values
    r = cramer(pd.crosstab(G, x).values)
    vs = []; ok = []
    for i in S_en:
        rr = cramer(pd.crosstab(G[i], x[i]).values); vs.append(rr["V"]); ok.append(rr["V"] >= LIMIAR and rr["p"] * len(TODAS) < 0.05)
    testes.append(dict(area=a, V=r["V"], p=r["p"], V_1dono=np.median(vs), frac_sorteios=np.mean(ok),
                       grupo_max_lift=lift.loc[a].idxmax(), max_lift=lift.loc[a].max()))
tg = pd.DataFrame(testes); tg["p_holm"] = holm(tg.p)
tg["relacao"] = (tg.V >= LIMIAR) & (tg.p_holm < 0.05); tg["robusta"] = tg.relacao & (tg.frac_sorteios >= ROBUSTO)
out = cg.round(1).add_prefix("pct_").join(lift.round(2).add_prefix("lift_")).reset_index().rename(columns={"index": "area"}).merge(tg, on="area")
out.to_csv(mc.DIR_MINER / "004_rq2_area_grupo.csv", index=False)
print(tg.round(3).to_string())
cg.round(1)
""")

code(r"""
# H2a: o grupo mapeado pela dupla tem o maior lift da área?
esperado = {"SCM": "A05", "SEG": "A02", "TST": "A03", "CON": "A03", "DES_UI": "A06", "AGT": "A01", "NEG": "A00"}
h2a = pd.DataFrame([dict(area=a, grupo_esperado=g, grupo_max_lift=lift.loc[a].idxmax(), lift_esperado=lift.loc[a, g],
                         ordem_do_esperado=int((lift.loc[a] > lift.loc[a, g]).sum()) + 1) for a, g in esperado.items()])
h2a["confere"] = h2a.grupo_esperado == h2a.grupo_max_lift
print(h2a.round(2).to_string())
fig, ax = plt.subplots(figsize=(9, 7))
L = np.log2(lift.clip(lower=1/8))
im = ax.imshow(L.values, cmap="RdBu_r", vmin=-3, vmax=3, aspect="auto")
ax.set_xticks(range(8)); ax.set_xticklabels([f"{g}\n{NOME[g][:18]}" for g in lift.columns], fontsize=7, rotation=45, ha="right")
ax.set_yticks(range(len(TODAS))); ax.set_yticklabels([f"{a} ({cob.set_index('area').mencao[a]:.0f}%)" for a in TODAS], fontsize=8)
for i in range(L.shape[0]):
    for j in range(L.shape[1]):
        ax.text(j, i, f"{cg.values[i, j]:.0f}", ha="center", va="center", fontsize=6.5)
ax.set_title("Menção por área × grupo (% do grupo; cor = log2 lift)", fontsize=10)
fig.colorbar(im, ax=ax, shrink=0.6, label="log2(lift)"); fig.tight_layout()
fig.savefig(mc.DIR_FIG / "004_area_grupo.png", dpi=150); plt.close(fig)
display(Image(str(mc.DIR_FIG / "004_area_grupo.png")))
""")

code(r"""
fig, ax = plt.subplots(figsize=(9, 6))
o = cob.sort_values("mencao")
y = np.arange(len(o))
ax.barh(y - 0.2, o.mencao, 0.4, label="menção, texto completo (abordagem 1)", color="#4c72b0")
ax.errorbar(o.mencao_1dono, y - 0.2, xerr=[o.mencao_1dono - o.mencao_1dono_p025, o.mencao_1dono_p975 - o.mencao_1dono], fmt="k|", ms=8, lw=0.8, label="1 por dono (IC 95%)")
ax.barh(y + 0.2, o.desc_mencao, 0.4, label="menção, só nome + descrição (abordagem 2)", color="#dd8452")
ax.scatter(o.teto, y - 0.2, marker="x", color="gray", s=18, label="teto (com ambíguos)")
ax.scatter(o.foco, y - 0.2, marker="o", facecolors="none", edgecolors="k", s=18, label="foco")
ax.set_yticks(y); ax.set_yticklabels([f"{a} {NOME_AREA[a][:32]}" for a in o.area], fontsize=7.5)
ax.axvline(10, ls=":", c="gray"); ax.set_xlabel("% das skills"); ax.legend(fontsize=7, loc="lower right")
ax.set_title("Cobertura das áreas (rec_ingles, 9.657)", fontsize=10); fig.tight_layout()
fig.savefig(mc.DIR_FIG / "004_cobertura_areas.png", dpi=150); plt.close(fig)
display(Image(str(mc.DIR_FIG / "004_cobertura_areas.png")))
""")

md(r"""
### 3.2 Trechos para checagem da precisão

8 trechos por categoria, de skills com menção (termo específico), no máximo 1 por dono (semente 42); ocorrência sorteada dentro da skill. Lidos pela mineração (um leitor, sem validação).
""")

code(r"""
rng = np.random.default_rng(SEED)
tre = []
for a in TODAS:
    rx = RX[(a, "especifico")]
    cand = df[F[f"{a}_mencao"].values].sample(frac=1, random_state=SEED).drop_duplicates("owner").head(8)
    for _, r in cand.iterrows():
        ms = list(rx.finditer(r.t_full)); m = ms[rng.integers(len(ms))]
        ini, fim = max(0, m.start() - 80), min(len(r.t_full), m.end() + 80)
        tre.append(dict(area=a, file_sha=r.file_sha, grupo=r.grupo, name=r["name"], termo=m.group(0).strip(),
                        trecho=r.t_full[ini:m.start()] + "[[" + m.group(0).strip() + "]]" + r.t_full[m.end():fim]))
tre = pd.DataFrame(tre)
tre.to_csv(mc.DIR_MINER / "004_rq2_trechos_precisao.csv", index=False)
for a, sub in tre.groupby("area", sort=False):
    print(f"\n=== {a} {NOME_AREA[a]}")
    for k, r in enumerate(sub.itertuples(), 1):
        print(f"  {k}. [{r.grupo}] {r.name[:40]!s} | {r.termo} | {r.trecho}")
""")

code(r"""
# termos que mais contribuem para a menção de cada área (para ler junto com os trechos)
cont = []
for a in TODAS:
    rx = RX[(a, "especifico")]
    # nº de skills em que cada termo aparece
    sk = pd.Series([x for t in df.t_full[F[f"{a}_mencao"].values] for x in {m.group(0).strip() for m in rx.finditer(t)}]).value_counts()
    tot = F[f"{a}_mencao"].sum()
    for termo, n in sk.head(8).items():
        cont.append(dict(area=a, termo=termo, n_skills=int(n), pct_das_skills_com_mencao=100 * n / tot))
cont = pd.DataFrame(cont); cont.to_csv(mc.DIR_MINER / "004_rq2_termos_principais.csv", index=False)
for a, s in cont.groupby("area", sort=False):
    print(a, "; ".join(f"{t} {p:.0f}%" for t, p in zip(s.termo, s.pct_das_skills_com_mencao)))
""")

md(r"""
### 3.3 Precisão estimada e dicionário versão 2 (sensibilidade pós-hoc)

Julgamentos da mineração sobre os 8 trechos de cada categoria em `004_rq2_precisao_julgamento.csv` (1 = o termo se refere à área). Precisão com IC de Wilson. **Versão 2** (regra declarada no plano, aplicada mecanicamente): todo termo casado que aparece num trecho julgado errado **e** responde por ≥ 10% das skills com menção da área é rebaixado a ambíguo. A versão 1 continua sendo a principal.
""")

code(r"""
jul = pd.read_csv(mc.DIR_MINER / "004_rq2_precisao_julgamento.csv")
chk = tre[["area", "file_sha", "termo"]].reset_index(drop=True).equals(jul[["area", "file_sha", "termo"]])
print("julgamentos correspondem aos trechos desta execução:", chk); assert chk
prec = jul.groupby("area", sort=False).relevante.agg(["sum", "count"])
prec["precisao"] = 100 * prec["sum"] / prec["count"]
prec[["ic_lo", "ic_hi"]] = [tuple(100 * np.array(mc.wilson(k, n))) for k, n in zip(prec["sum"], prec["count"])]
errados = jul[jul.relevante == 0].groupby("area").termo.apply(set).to_dict()
EXCL = {}
for a in TODAS:
    s = cont[(cont.area == a) & (cont.pct_das_skills_com_mencao >= 10) & cont.termo.isin(errados.get(a, set()))]
    if len(s): EXCL[a] = set(s.termo)
print("rebaixados na versão 2:", {a: sorted(v) for a, v in EXCL.items()})
cnt_v2 = ta.contar(df.t_full, RX, ach_full, excluir=EXCL)
F2 = flags(cnt_v2)
cob["mencao_v2"] = [100 * F2[f"{a}_mencao"].mean() for a in cob.area]
cob["mencao_v2_1dono"] = [np.mean([100 * F2[f"{a}_mencao"].values[i].mean() for i in S_en]) for a in cob.area]
cob["foco_v2"] = [100 * F2[f"{a}_foco"].mean() for a in cob.area]
cob = cob.merge(prec[["precisao", "ic_lo", "ic_hi"]].rename(columns={"ic_lo": "precisao_ic_lo", "ic_hi": "precisao_ic_hi"}),
                left_on="area", right_index=True, how="left")
cob["rank_mencao_v2"] = np.where(sw, cob.mencao_v2.where(sw).rank(ascending=False), np.nan)
cob["pouco_representada_v2"] = sw & (cob.mencao_v2 < 10) & (cob.mencao_v2_1dono < 10) & (cob.rank_desc >= 11)
cob["sem_conclusao_precisao"] = cob.precisao < 50
cob.to_csv(mc.DIR_MINER / "004_rq2_cobertura.csv", index=False)
r = stats.spearmanr(cob.mencao[sw], cob.mencao_v2[sw]).statistic
print(f"rho(menção v1, menção v2) nas 14 áreas: {r:.2f}")
cob[["area", "nome", "precisao", "precisao_ic_lo", "precisao_ic_hi", "mencao", "mencao_v2", "mencao_v2_1dono", "foco", "foco_v2",
     "rank_mencao", "rank_mencao_v2", "pouco_representada", "pouco_representada_v2", "quase_ausente", "sem_conclusao_precisao"]] \
   .sort_values("mencao", ascending=False).round(1)
""")

md(r"""
## 4. RQ3 — Concentração do reuso

Base: `rec_ingles` sem `so_catalogo` (8.400). Medida: `n_donos_fora_catalogo`; cópias excedentes = donos além do primeiro. Sensibilidades: `n_ocorrencias` − 1 em `rec_ingles` inteira; população principal (todos os idiomas).
""")

code(r"""
def gini(x):
    x = np.sort(np.asarray(x, float)); n = len(x)
    if x.sum() == 0: return np.nan
    return (2 * np.sum(np.arange(1, n + 1) * x) / (n * x.sum())) - (n + 1) / n

def fatias(x):
    x = np.sort(np.asarray(x, float))[::-1]; n = len(x); s = x.sum()
    k1, k10 = int(np.ceil(0.01 * n)), int(np.ceil(0.10 * n))
    return dict(n=n, total=s, gini=gini(x), top1_pct=100 * x[:k1].sum() / s, top10_pct=100 * x[:k10].sum() / s,
                frac_conteudos_com_copia=100 * (x > 0).mean(), k_top1=k1, k_top10=k10)

b3 = df[df.faixa_reuso != "so_catalogo"]
pa = pop_all[pop_all.faixa_reuso != "so_catalogo"]
conc = pd.DataFrame([
    dict(medida="cópias excedentes (n_donos_fora_catalogo − 1)", base="rec_ingles sem so_catalogo", **fatias(b3.n_donos_fora_catalogo - 1)),
    dict(medida="n_donos_fora_catalogo", base="rec_ingles sem so_catalogo", **fatias(b3.n_donos_fora_catalogo)),
    dict(medida="ocorrências excedentes (n_ocorrencias − 1)", base="rec_ingles (inclui so_catalogo)", **fatias(df.n_ocorrencias - 1)),
    dict(medida="n_ocorrencias", base="rec_ingles (inclui so_catalogo)", **fatias(df.n_ocorrencias)),
    dict(medida="cópias excedentes (n_donos_fora_catalogo − 1)", base="pop_principal (todos os idiomas) sem so_catalogo", **fatias(pa.n_donos_fora_catalogo - 1)),
    dict(medida="cópias excedentes (n_donos − 1, com catálogos)", base="rec_ingles", **fatias(df.n_donos - 1)),
    dict(medida="cópias excedentes (pós-hoc: só entre os copiados)", base="rec_ingles, 2+ donos fora de catálogo", **fatias(b3.n_donos_fora_catalogo[b3.n_donos_fora_catalogo >= 2] - 1)),
])
def frac_para(x, alvo):
    x = np.sort(np.asarray(x, float))[::-1]; c = np.cumsum(x) / x.sum()
    return int(np.searchsorted(c, alvo) + 1)
exc = (b3.n_donos_fora_catalogo - 1).values
for alvo in (0.5, 0.8):
    k = frac_para(exc, alvo)
    print(f"{alvo:.0%} das cópias excedentes estão em {k} conteúdos ({100*k/len(exc):.2f}% da base de {len(exc)}; {100*k/(exc>0).sum():.1f}% dos copiados)")
conc.to_csv(mc.DIR_MINER / "004_rq3_concentracao.csv", index=False)
conc.round(3)
""")

code(r"""
fig, ax = plt.subplots(figsize=(5.5, 5))
for x, lab in [(b3.n_donos_fora_catalogo - 1, "cópias excedentes (donos fora de catálogo − 1)"),
               (b3.n_donos_fora_catalogo, "donos fora de catálogo"), (df.n_ocorrencias - 1, "ocorrências excedentes")]:
    s = np.sort(np.asarray(x, float)); cy = np.r_[0, np.cumsum(s) / s.sum()]; cx = np.linspace(0, 1, len(cy))
    ax.plot(cx, cy, label=f"{lab} (Gini {gini(s):.2f})")
ax.plot([0, 1], [0, 1], "k:", lw=0.8); ax.set_xlabel("fração acumulada dos conteúdos (ordem crescente)"); ax.set_ylabel("fração acumulada")
ax.legend(fontsize=7); ax.set_title("Curva de Lorenz do reuso (rec_ingles)", fontsize=10); fig.tight_layout()
fig.savefig(mc.DIR_FIG / "004_lorenz_reuso.png", dpi=150); plt.close(fig)
display(Image(str(mc.DIR_FIG / "004_lorenz_reuso.png")))
""")

code(r"""
TEMPLATE_B = {"B02", "B06", "B07", "B08", "B09", "B11"}   # tópicos-template da rodada 001 (maior dono ≥ 30% ou ≥ 50% gerador)
top = b3.sort_values(["n_donos_fora_catalogo", "file_sha"], ascending=[False, True]).head(20).copy()
top["nome_grupo"] = top.grupo.map(NOME); top["topico_template"] = top.topico_B.isin(TEMPLATE_B)
top["desc"] = top.description.str.slice(0, 110)
top[["name", "owner", "grupo", "n_donos_fora_catalogo", "n_donos", "n_ocorrencias", "n_catalogos", "has_scripts",
     "rep_repo_gerador_massivo", "topico_B", "topico_template", "desc"]].to_csv(mc.DIR_MINER / "004_rq3_top20.csv", index=False)
# composição de grupo no top 1% e top 10% vs base
k1, k10 = int(np.ceil(0.01 * len(b3))), int(np.ceil(0.10 * len(b3)))
ordem = b3.sort_values(["n_donos_fora_catalogo", "file_sha"], ascending=[False, True])
print(f"top 1% = {k1} conteúdos com ≥ {ordem.n_donos_fora_catalogo.iloc[k1-1]} donos; top 10% = {k10} com ≥ {ordem.n_donos_fora_catalogo.iloc[k10-1]} donos (empates resolvidos por file_sha)")
gcomp = pd.DataFrame({"base": b3.grupo.value_counts(normalize=True), "2+ donos": b3[b3.n_donos_fora_catalogo >= 2].grupo.value_counts(normalize=True),
                      "top 1%": ordem.head(k1).grupo.value_counts(normalize=True)}).fillna(0).mul(100).round(1)
gcomp["nome"] = gcomp.index.map(NOME); print(gcomp)
print("top 20 com tópico-template:", int(top.topico_template.sum()), "| gerador:", int(top.rep_repo_gerador_massivo.sum()),
      "| em algum catálogo:", int((top.n_catalogos > 0).sum()), "| com scripts:", int(top.has_scripts.sum()))
top[["name", "owner", "grupo", "n_donos_fora_catalogo", "n_ocorrencias", "n_catalogos", "has_scripts", "topico_B", "desc"]]
""")

md(r"""
## 5. RQ4 — Características do texto × reuso

Base: `rec_ingles` sem os 10 sem composição de pasta (9.647). Reuso binário 1 vs 2+ donos, sem `so_catalogo` (8.390). Atributos (dec. 019): `desc_palavras`, `gatilho`, `forma_inicio`, `ferramenta_desc`, `agente_corpo` (corpo **com** código), `agente_desc`. Família de Holm de 12 testes (6 × reuso, 6 × grupo). Robustez: ≥ 80% de 200 sorteios de 1 por dono.
""")

code(r"""
b4 = df[df.has_scripts.notna()].reset_index(drop=True)
assert len(b4) == 9_647
b4["desc_palavras"] = b4.description.fillna("").str.split().map(len)
b4["gatilho"] = b4.description.fillna("").map(lambda s: bool(ta.RE_GATILHO.search(s)))
b4["forma_inicio"] = b4.description.map(ta.forma_inicio)
b4["ferramenta_desc"] = b4.t_desc.map(ta.menciona_ferramenta)
ag_c = b4.corpo.fillna("").map(ta.agentes_mencionados); ag_d = b4.description.fillna("").map(ta.agentes_mencionados)
b4["agente_corpo"] = ag_c.map(len) > 0; b4["agente_desc"] = ag_d.map(len) > 0
b4["n_agentes_corpo"] = ag_c.map(len)
for a in ta.AGENTES:
    b4[f"ag_{a}"] = ag_c.map(lambda l, a=a: a in l) | ag_d.map(lambda l, a=a: a in l)
b4["scripts"] = b4.has_scripts.astype(int)
ATR4 = ["desc_palavras", "gatilho", "forma_inicio", "ferramenta_desc", "agente_corpo", "agente_desc"]
S4 = sorteios(b4.owner.values)
freq = []
for c in ["gatilho", "ferramenta_desc", "agente_corpo", "agente_desc", "scripts"] + [f"ag_{a}" for a in ta.AGENTES]:
    x = b4[c].values.astype(float); m, lo, hi = ic([100 * x[i].mean() for i in S4])
    freq.append(dict(atributo=c, pct=100 * x.mean(), pct_1dono=m, p025=lo, p975=hi))
for nv in ["imperativo", "terceira_pessoa", "outro"]:
    x = (b4.forma_inicio == nv).values.astype(float); m, lo, hi = ic([100 * x[i].mean() for i in S4])
    freq.append(dict(atributo=f"forma_inicio={nv}", pct=100 * x.mean(), pct_1dono=m, p025=lo, p975=hi))
x = (b4.n_agentes_corpo >= 2).values.astype(float); m, lo, hi = ic([100 * x[i].mean() for i in S4])
freq.append(dict(atributo="2+ agentes no corpo", pct=100 * x.mean(), pct_1dono=m, p025=lo, p975=hi))
freq = pd.DataFrame(freq); freq.to_csv(mc.DIR_MINER / "004_rq4_frequencias.csv", index=False)
print("desc_palavras: mediana", b4.desc_palavras.median(), "quartis", b4.desc_palavras.quantile([.25, .75]).tolist(),
      "| 1 por dono: mediana (média dos sorteios)", np.mean([np.median(b4.desc_palavras.values[i]) for i in S4]).round(1))
print("gatilho entre forma_inicio=imperativo com 'use' na 1ª palavra:", int((b4.description.fillna('').str.match(r'(?i)\s*use\b')).sum()))
freq.round(1)
""")

code(r"""
def niveis(c, d):
    if c == "desc_palavras":
        return pd.qcut(b4.desc_palavras, 4, labels=False, duplicates="drop").values[d]
    return b4[c].astype(str).values[d]

rb = b4.reuso2.notna().values
y = b4.reuso2.values; nd = b4.n_donos_fora_catalogo.values.astype(float)
def testes4(idx):
    idx = np.asarray(idx); out = []
    ir = idx[rb[idx]]
    for c in ATR4:
        if c == "desc_palavras":
            r = stats.spearmanr(b4.desc_palavras.values[ir], nd[ir]); ef, p = abs(r.statistic), r.pvalue
            out.append(dict(teste=f"reuso × {c} (ρ)", efeito=ef, sinal=np.sign(r.statistic), p=p))
        else:
            r = cramer(pd.crosstab(niveis(c, ir), y[ir]).values)
            out.append(dict(teste=f"reuso × {c}", efeito=r["V"], sinal=np.nan, p=r["p"]))
    for c in ATR4:
        r = cramer(pd.crosstab(b4.grupo.values[idx], niveis(c, idx)).values)
        out.append(dict(teste=f"grupo × {c}", efeito=r["V"], sinal=np.nan, p=r["p"]))
    o = pd.DataFrame(out); o["p_holm"] = holm(o.p); o["passa"] = (o.efeito >= LIMIAR) & (o.p_holm < 0.05)
    return o

T4 = testes4(np.arange(len(b4)))
sorte = [testes4(i) for i in S4]
T4["efeito_1dono_mediana"] = np.median(np.column_stack([s.efeito for s in sorte]), 1)
T4["frac_sorteios"] = np.mean(np.column_stack([s.passa for s in sorte]), 1)
T4["robusta"] = T4.passa & (T4.frac_sorteios >= ROBUSTO)
est4 = np.flatnonzero(b4.rec_estrito_spec.values.astype(bool)); T4["efeito_estrito"] = testes4(est4).efeito.values
T4.to_csv(mc.DIR_MINER / "004_rq4_testes.csv", index=False)
T4.round(4)
""")

code(r"""
# taxas de reuso (2+ donos) por nível, razão de taxas, e 1 por dono
taxas = []
for c in ATR4 + ["scripts"]:
    nv = niveis(c, np.arange(len(b4))) if c != "scripts" else b4.scripts.astype(str).values
    for v in sorted(pd.unique(nv[rb]), key=str):
        sel = rb & (nv == v); k = int(y[sel].sum()); n = int(sel.sum())
        t1 = [np.nanmean(y[i][(nv[i] == v) & rb[i]]) * 100 for i in S4]
        lo, hi = mc.wilson(k, n)
        taxas.append(dict(atributo=c, nivel=str(v), n=n, n_2mais=k, taxa_2mais=100 * k / n, ic_lo=100 * lo, ic_hi=100 * hi,
                          taxa_2mais_1dono=np.nanmean(t1)))
taxas = pd.DataFrame(taxas); taxas.to_csv(mc.DIR_MINER / "004_rq4_taxas_reuso.csv", index=False)
taxas.round(2)
""")

code(r"""
# atributos por grupo (% por conteúdo / 1 por dono)
pg = []
for c in ["gatilho", "ferramenta_desc", "agente_corpo", "agente_desc", "ag_claude"]:
    base_ = 100 * b4.groupby("grupo")[c].mean()
    s_ = np.mean([100 * b4.iloc[i].groupby("grupo")[c].mean().reindex(GRUPOS).values for i in S4], 0)
    for g, v1, v2 in zip(GRUPOS, base_.reindex(GRUPOS).values, s_):
        pg.append(dict(grupo=g, nome=NOME[g], atributo=c, pct=v1, pct_1dono=v2))
for nv in ["imperativo", "terceira_pessoa"]:
    x = (b4.forma_inicio == nv)
    for g in GRUPOS:
        pg.append(dict(grupo=g, nome=NOME[g], atributo=f"forma={nv}", pct=100 * x[b4.grupo == g].mean(),
                       pct_1dono=np.mean([100 * x.iloc[i][b4.grupo.iloc[i] == g].mean() for i in S4])))
med = b4.groupby("grupo").desc_palavras.median()
for g in GRUPOS:
    pg.append(dict(grupo=g, nome=NOME[g], atributo="desc_palavras (mediana)", pct=med[g],
                   pct_1dono=np.mean([b4.iloc[i][b4.grupo.iloc[i] == g].desc_palavras.median() for i in S4])))
pg = pd.DataFrame(pg); pg.to_csv(mc.DIR_MINER / "004_rq4_por_grupo.csv", index=False)
pg.assign(v=lambda x: x.pct.round(1).astype(str) + " / " + x.pct_1dono.round(1).astype(str)).pivot(index="grupo", columns="atributo", values="v")
""")

code(r"""
# (c) scripts entre os mais copiados
def frac_scripts(d):
    d = d[d.faixa_reuso != "so_catalogo"].sort_values(["n_donos_fora_catalogo", "file_sha"], ascending=[False, True])
    n = len(d); k1, k10 = int(np.ceil(0.01 * n)), int(np.ceil(0.10 * n))
    return {"base (sem so_catalogo)": 100 * d.scripts.mean(), "1 dono": 100 * d[d.n_donos_fora_catalogo == 1].scripts.mean(),
            "2+ donos": 100 * d[d.n_donos_fora_catalogo >= 2].scripts.mean(), "5+ donos": 100 * d[d.n_donos_fora_catalogo >= 5].scripts.mean(),
            "top 10%": 100 * d.head(k10).scripts.mean(), "top 1%": 100 * d.head(k1).scripts.mean(),
            "n 5+": int((d.n_donos_fora_catalogo >= 5).sum()), "n top 1%": k1}
fs = pd.DataFrame({"por conteúdo": frac_scripts(b4), "1 por dono (média)": pd.DataFrame([frac_scripts(b4.iloc[i]) for i in S4]).mean(),
                   "1 por dono p2,5": pd.DataFrame([frac_scripts(b4.iloc[i]) for i in S4]).quantile(0.025),
                   "1 por dono p97,5": pd.DataFrame([frac_scripts(b4.iloc[i]) for i in S4]).quantile(0.975)})
fs.to_csv(mc.DIR_MINER / "004_rq4_scripts_top.csv")
print("ATENÇÃO: só ~8% dos conteúdos têm 2+ donos; o 'top 10%' inclui conteúdos de 1 dono escolhidos por file_sha (degenerado). Usar 2+, 5+ e top 1%.")
fs.round(1)
""")

code(r"""
cols_out = ["file_sha", "owner", "grupo", "contexto", "faixa_reuso", "n_donos_fora_catalogo", "desc_palavras", "gatilho", "forma_inicio",
            "ferramenta_desc", "agente_corpo", "agente_desc", "n_agentes_corpo"] + [f"ag_{a}" for a in ta.AGENTES] + ["scripts"]
b4[cols_out].to_parquet(mc.DIR_MINER / "004_rq4_atributos.parquet", index=False)
print("ok:", len(b4))
""")

nb = nbf.v4.new_notebook(); nb["cells"] = C
nb["metadata"]["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
destino = Path(__file__).resolve().parents[1] / "004_contextos_areas_reuso.ipynb"
nbf.write(nb, destino)
print("escrito:", destino)
