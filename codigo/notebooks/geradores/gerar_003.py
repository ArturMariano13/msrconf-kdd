"""Gera codigo/notebooks/003_relacoes_atributos.ipynb (rodada 003, objetivo 4).

Uso: python gerar_003.py e depois jupyter nbconvert --to notebook --execute --inplace.
Regerar SOBRESCREVE as saídas do notebook.
"""
from pathlib import Path

import nbformat as nbf

C = []
md = lambda s: C.append(nbf.v4.new_markdown_cell(s.strip()))
code = lambda s: C.append(nbf.v4.new_code_cell(s.strip()))

md(r"""
# Rodada 003 — Relações entre as características das skills (objetivo 4)

- Plano: `docs/02-mineracao/003-plano.md` (escrito antes desta execução). Decisões: 012 (escopo simples), 013 (1 por dono por sorteio), 014 (atributos e medidas par a par), 015 (regras de associação), 016 (medidas corrigidas na iteração 2).
- Entrada: partição K-Means k = 8 da rodada 001 (`001_atribuicoes.parquet`) e a população principal. **Nada é reagrupado aqui.**
- Base: população principal ∩ `rec_ingles`, sem os 10 conteúdos sem composição de pasta = 9.647 conteúdos distintos (`file_sha`).
- **Rótulos dos grupos provisórios** (um leitor, rodada 001). A01, A04 e A00 podem ser grupos de forma do texto, não de assunto (parecer 001, R2).
- Duas abordagens: (1) associação par a par entre 10 atributos (V de Cramér + ρ de Spearman, Holm); (2) regras de associação sobre itens binarizados, com estabilidade por dono.

**Iteração 2 (parecer 003, REVISAR).** Mudanças em relação à iteração 1, restritas aos pontos 1–5 do parecer:
1. `dens_titulos` passa a contar só títulos **fora** de blocos de código (antes era diagnóstico do §2.4); o atributo original fica como errata no §2.4.
2. H4d (§2.3) é julgada com a classe de **uma ocorrência sorteada** fora de catálogo (200 sorteios), porque o representante é escolhido pelo coletor por prioridade `canonical` > `skills-dir` > `other`; a versão "representante" fica ao lado como demonstração do artefato.
3. Pares com `localizacao` são repetidos na base de conteúdos com **uma única ocorrência** (onde a regra do representante não age), por conteúdo e 1 por dono (§2.5).
4. Pares parcialmente robustos (0 < % sorteios < 80%) são listados (§2.1).
""")

code(r"""
import sys, numpy as np, pandas as pd
from pathlib import Path
from itertools import combinations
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

SEED = mc.SEED            # 42
N_SORTEIOS = 200          # 1 conteúdo por dono (dec. 013)
LIMIAR = 0.10             # V ou |rho| mínimo para "relação" (dec. 014)
FORTE = 0.30
ROBUSTO = 0.80            # fração de sorteios para "robusto"/"estável"
SUP_MIN, LIFT_MIN = 0.01, 1.5      # regras (dec. 015)
SUP_GRADE, LIFT_GRADE = [0.005, 0.01, 0.02], [1.3, 1.5, 2.0]
pd.set_option("display.width", 200); pd.set_option("display.max_columns", 30)

ROT = {"A00": "Negócio, produto e pesquisa", "A01": "Fluxo de trabalho do agente",
       "A02": "Boas práticas, segurança e operação", "A03": "Construção de código e testes",
       "A04": "Ferramentas, APIs, CLI", "A05": "Versionamento (git, PR, release)",
       "A06": "UI e design visual", "A07": "Ciência de dados e domínios científicos"}
""")

md(r"""
## 1. Base e atributos

Os 10 atributos do plano (dec. 014). `fm_estendido` = o front matter tem alguma chave além de `name` e `description` (de `fm_chaves`). `dens_titulos` = títulos Markdown **fora de blocos de código** por 100 palavras do corpo (fora de código), recontados de `conteudos_texto.corpo` com a mesma regex de `s04_atributos_texto.py` (iteração 2; `n_titulos` da base conta também comentários `# ` dentro de código, ver §2.4). `reuso` tem 4 níveis (inclui `so_catalogo`); para o ρ usa-se `n_donos_fora_catalogo` sem os `so_catalogo`.
""")

code(r"""
atr = pd.read_parquet(mc.DIR_MINER / "001_atribuicoes.parquet", columns=["file_sha", "grupo_A"])
cols = ["file_sha", "owner", "rec_ingles", "rec_estrito_spec", "n_palavras_corpo", "frac_chars_codigo", "n_titulos",
        "has_scripts", "has_references", "fm_chaves", "location_class", "faixa_reuso", "n_donos_fora_catalogo",
        "rep_repo_gerador_massivo", "n_ocorrencias"]
pop = pd.read_parquet(mc.DIR_ANALITICO / "populacao_principal.parquet", columns=cols)
df = atr.merge(pop, on="file_sha", how="inner", validate="1:1")
en = df[df.rec_ingles]
assert len(en) == 9_657 and en.grupo_A.notna().all()
sem_comp = en.has_scripts.isna()
print("sem composição de pasta (excluídos):", int(sem_comp.sum()))
en = en[~sem_comp].sort_values("file_sha").reset_index(drop=True)

# títulos fora de blocos de código (iteração 2; mesma regex de s04_atributos_texto.py)
import re
RE_COD = re.compile(r"```.*?```", re.S)
RE_TIT = re.compile(r"\s{0,3}#{1,6}\s")
txt = pd.read_parquet(mc.DIR_ANALITICO / "conteudos_texto.parquet", columns=["file_sha", "corpo"])
txt = txt.set_index("file_sha").loc[en.file_sha, "corpo"].fillna("")
n_tit_md = txt.map(lambda c: sum(1 for l in RE_COD.sub("\n", c).splitlines() if RE_TIT.match(l))).values
n_tit_tot = en.n_titulos.values

def fm_ext(s):
    ch = set(x for x in (s or "").split(",") if x)
    return len(ch - {"name", "description"}) > 0

A = pd.DataFrame({
    "file_sha": en.file_sha, "owner": en.owner, "rec_estrito_spec": en.rec_estrito_spec.astype(bool),
    "grupo": en.grupo_A,
    "tamanho": en.n_palavras_corpo.astype(float),
    "codigo": en.frac_chars_codigo.astype(float),
    "dens_titulos": 100 * n_tit_md / en.n_palavras_corpo,
    "dens_titulos_original": 100 * en.n_titulos / en.n_palavras_corpo,   # errata (§2.4), fora da análise
    "scripts": en.has_scripts.astype(int), "referencias": en.has_references.astype(int),
    "fm_estendido": en.fm_chaves.map(fm_ext).astype(int),
    "localizacao": en.location_class, "reuso": en.faixa_reuso,
    "reuso_ord": en.n_donos_fora_catalogo.where(en.faixa_reuso != "so_catalogo").astype(float),
    "gerador": en.rep_repo_gerador_massivo.astype(int),
    "n_ocorrencias": en.n_ocorrencias.astype(int),   # só para a base de 1 ocorrência (§2.5)
})
N = len(A)
print("base:", N, "conteúdos |", A.owner.nunique(), "donos |", int(A.rec_estrito_spec.sum()), "no recorte estrito")
A.describe(include="all").T[["count", "unique", "top", "freq", "mean", "50%"]]
""")

md(r"""
### 1.1 Discretização (para o V de Cramér e para os itens das regras)

`tamanho` e `dens_titulos` em quantis (q = 4 no principal; 3 e 5 como sensibilidade). `codigo`: nível "0" para os 25% sem código e q − 1 quantis dos positivos. Os cortes são calculados na base inteira e reaplicados nos subconjuntos.
""")

code(r"""
NOMES = ["grupo", "tamanho", "codigo", "dens_titulos", "scripts", "referencias", "fm_estendido", "localizacao", "reuso", "gerador"]
BIN = ["scripts", "referencias", "fm_estendido", "gerador"]
ORDEM_REUSO = ["so_catalogo", "1_dono", "2a4_donos", "5+_donos"]

def discretizar(A, q=4):
    D = pd.DataFrame(index=A.index)
    D["grupo"] = pd.Categorical(A.grupo, categories=sorted(A.grupo.unique()))
    for c in ["tamanho", "dens_titulos"]:
        D[c] = pd.qcut(A[c], q, labels=[f"Q{i+1}" for i in range(q)])
    pos = A.codigo > 0
    cortes = A.codigo[pos].quantile(np.linspace(0, 1, q)).to_numpy().copy()
    cortes[0], cortes[-1] = 0, np.inf
    rot = ["baixo", "medio", "alto"] if q == 4 else [f"P{i+1}" for i in range(q - 1)]
    cod = pd.cut(A.codigo, bins=np.r_[-np.inf, cortes], labels=["zero"] + rot, right=True)
    D["codigo"] = cod
    for c in BIN:
        D[c] = pd.Categorical(np.where(A[c] == 1, "sim", "nao"), categories=["nao", "sim"])
    D["localizacao"] = pd.Categorical(A.localizacao, categories=["canonical", "skills-dir", "other"])
    D["reuso"] = pd.Categorical(A.reuso, categories=ORDEM_REUSO)
    assert D.notna().all().all()
    return D

D = discretizar(A, 4)
for c in ["tamanho", "codigo", "dens_titulos"]:
    print(c, A.groupby(D[c], observed=True)[c].agg(["count", "min", "max"]).round(3).to_dict("index"))
A.join(D.add_suffix("_nivel")).to_parquet(mc.DIR_MINER / "003_atributos.parquet", index=False)
""")

md(r"""
## 2. Abordagem 1 — associação par a par

- V de Cramér nos 45 pares (χ² de independência sem correção de continuidade).
- ρ de Spearman nos 28 pares com ordem (atributos numéricos, binários e `reuso_ord`; pares com `reuso_ord` excluem `so_catalogo`).
- Holm sobre os 73 testes. "Relação" = V ≥ 0,10 ou |ρ| ≥ 0,10, com Holm < 0,05; "forte" ≥ 0,30.
""")

code(r"""
PARES = list(combinations(NOMES, 2))
ORD = ["tamanho", "codigo", "dens_titulos", "scripts", "referencias", "fm_estendido", "reuso_ord", "gerador"]
PARES_RHO = list(combinations(ORD, 2))
nome_ord = lambda c: "reuso" if c == "reuso_ord" else c

def codigos(D):
    return {c: (D[c].cat.codes.values.astype(int), len(D[c].cat.categories)) for c in D.columns}

def tabela(cod, a, b, idx=None):
    ca, ka = cod[a]; cb, kb = cod[b]
    if idx is not None:
        ca, cb = ca[idx], cb[idx]
    t = np.bincount(ca * kb + cb, minlength=ka * kb).reshape(ka, kb)
    return t[t.sum(1) > 0][:, t.sum(0) > 0]

def cramer(t):
    if min(t.shape) < 2:
        return np.nan, np.nan, np.nan, 0, np.nan
    chi2, p, gl, esp = stats.chi2_contingency(t, correction=False)
    v = np.sqrt(chi2 / (t.sum() * (min(t.shape) - 1)))
    return v, p, chi2, gl, esp.min()

def holm(p):
    p = np.asarray(p, float); m = len(p); o = np.argsort(p)
    adj = np.empty(m); adj[o] = np.minimum(1, np.maximum.accumulate((m - np.arange(m)) * p[o]))
    return adj

def spearman(A, a, b, idx=None):
    x, y = A[a].values, A[b].values
    if idx is not None:
        x, y = x[idx], y[idx]
    ok = ~(np.isnan(x) | np.isnan(y))
    if np.ptp(x[ok]) == 0 or np.ptp(y[ok]) == 0:
        return np.nan, np.nan, int(ok.sum())
    r, p = stats.spearmanr(x[ok], y[ok])
    return r, p, int(ok.sum())

def associacoes(A, D, idx=None):
    cod = codigos(D)
    linhas = []
    for a, b in PARES:
        t = tabela(cod, a, b, idx)
        v, p, chi2, gl, me = cramer(t)
        linhas.append(dict(a=a, b=b, n_v=int(t.sum()), V=v, chi2=chi2, gl=gl, p_V=p, menor_esperado=me))
    out = pd.DataFrame(linhas).set_index(["a", "b"])
    out["rho"] = np.nan; out["p_rho"] = np.nan; out["n_rho"] = np.nan
    for a, b in PARES_RHO:
        r, p, n = spearman(A, a, b, idx)
        ka, kb = nome_ord(a), nome_ord(b)
        key = (ka, kb) if (ka, kb) in out.index else (kb, ka)
        out.loc[key, ["rho", "p_rho", "n_rho"]] = [r, p, n]
    ps = np.r_[out.p_V.values, out.p_rho.dropna().values]
    adj = holm(np.nan_to_num(ps, nan=1.0))   # p nulo (atributo constante num subconjunto) conta como 1
    out["holm_V"] = adj[:len(out)]
    out["holm_rho"] = np.nan
    out.loc[out.p_rho.notna(), "holm_rho"] = adj[len(out):]
    passa_v = (out.V >= LIMIAR) & (out.holm_V < 0.05)
    passa_r = (out.rho.abs() >= LIMIAR) & (out.holm_rho < 0.05)
    out["passa"] = passa_v | passa_r.fillna(False)
    efeito = np.fmax(out.V, out.rho.abs().fillna(0))
    out["classe"] = np.where(~out.passa, "desprezível", np.where(efeito >= FORTE, "forte", "relação"))
    return out

pares = associacoes(A, D)
print("testes:", len(PARES), "χ² +", len(PARES_RHO), "ρ =", len(PARES) + len(PARES_RHO))
print(pares.classe.value_counts().to_dict())
print("menor contagem esperada entre os 45 pares:", round(pares.menor_esperado.min(), 1))
pares.sort_values("V", ascending=False).round(4)
""")

md(r"""
### 2.1 Sensibilidades: 1 conteúdo por dono (200 sorteios), recorte estrito e discretização

O mesmo laço de sorteios alimenta o perfil dos grupos (§3) e a estabilidade das regras (§4). Em cada sorteio: um conteúdo por dono (permutação com semente 42, primeiro de cada dono), 73 testes com Holm dentro do sorteio.
""")

code(r"""
# regras são definidas antes do laço (precisam existir para medir estabilidade); ver §4
ITENS, ATTR_ITEM = [], []
for c in NOMES:
    niveis = ["sim"] if c in BIN else list(D[c].cat.categories)
    for nv in niveis:
        ITENS.append(f"{c}={nv}"); ATTR_ITEM.append(c)
ATTR_ITEM = np.array(ATTR_ITEM)
def matriz_itens(D):
    return np.column_stack([(D[it.split("=")[0]].astype(str) == it.split("=", 1)[1]).values for it in ITENS])
X = matriz_itens(D)
print("itens:", X.shape[1])

def gerar_regras(X, sup_min, lift_min):
    n = len(X); Xf = X.astype(np.float32)
    s1 = X.mean(0); s2 = (Xf.T @ Xf) / n
    m = len(s1)
    lift1 = s2 / np.outer(s1, s1)
    regras = []
    for a in range(m):
        for c in range(m):
            if ATTR_ITEM[a] == ATTR_ITEM[c] or s2[a, c] < sup_min or lift1[a, c] < lift_min:
                continue
            regras.append((a, -1, c, s2[a, c], s2[a, c] / s1[a], lift1[a, c]))
    for a, b in combinations(range(m), 2):
        if ATTR_ITEM[a] == ATTR_ITEM[b] or s2[a, b] < sup_min:
            continue
        ab = X[:, a] & X[:, b]
        s3 = (ab.astype(np.float32) @ Xf) / n
        for c in range(m):
            if ATTR_ITEM[c] in (ATTR_ITEM[a], ATTR_ITEM[b]) or s3[c] < sup_min:
                continue
            lift = s3[c] / (s2[a, b] * s1[c])
            if lift < lift_min or lift < 1.1 * max(lift1[a, c], lift1[b, c]):
                continue
            regras.append((a, b, c, s3[c], s3[c] / s2[a, b], lift))
    R = pd.DataFrame(regras, columns=["ia", "ib", "ic", "suporte", "confianca", "lift"])
    R["antecedente"] = [ITENS[a] + ("" if b < 0 else " & " + ITENS[b]) for a, b in zip(R.ia, R.ib)]
    R["consequente"] = [ITENS[c] for c in R.ic]
    R["tamanho_regra"] = np.where(R.ib < 0, 2, 3)
    return R

# regras no corte mais frouxo da grade; os cortes mais rígidos são subconjuntos
R_all = gerar_regras(X, min(SUP_GRADE), min(LIFT_GRADE))
print("regras candidatas no corte mais frouxo (sup 0,5%, lift 1,3):", len(R_all))

def sup_lift_regras(Xd, R):
    n = len(Xd)
    a, b, c = R.ia.values, R.ib.values, R.ic.values
    ant = Xd[:, a].copy()
    dois = b >= 0
    ant[:, dois] &= Xd[:, b[dois]]
    s_ant = ant.mean(0); s_c = Xd[:, c].mean(0)
    s_abc = (ant & Xd[:, c]).mean(0)
    with np.errstate(divide="ignore", invalid="ignore"):
        lift = s_abc / (s_ant * s_c)
    return s_abc, np.nan_to_num(lift)
""")

code(r"""
oc = A.owner.astype("category").cat.codes.values
rng = np.random.default_rng(SEED)
VAL_NUM = ["tamanho", "codigo", "dens_titulos"]
def perfil(A, D, idx=None):
    a = A if idx is None else A.iloc[idx]
    d = D if idx is None else D.iloc[idx]
    g = a.grupo
    out = pd.DataFrame({f"med_{c}": a[c].groupby(g).median() for c in VAL_NUM})
    for c in BIN:
        out[f"pct_{c}"] = 100 * a[c].groupby(g).mean()
    for c in ["localizacao", "reuso"]:
        ct = pd.crosstab(g, d[c], normalize="index") * 100
        for nv in d[c].cat.categories:
            out[f"pct_{c}_{nv}"] = ct[nv] if nv in ct else 0.0
    tot = {f"med_{c}": a[c].median() for c in VAL_NUM}
    tot.update({f"pct_{c}": 100 * a[c].mean() for c in BIN})
    for c in ["localizacao", "reuso"]:
        vc = d[c].value_counts(normalize=True) * 100
        tot.update({f"pct_{c}_{nv}": vc.get(nv, 0.0) for nv in d[c].cat.categories})
    out.loc["Todos"] = tot
    return out

V_s, rho_s, passa_s, perf_s, sup_s, lift_s, n_s = [], [], [], [], [], [], []
for _ in range(N_SORTEIOS):
    perm = rng.permutation(N)
    _, primeiro = np.unique(oc[perm], return_index=True)
    idx = np.sort(perm[primeiro])
    p = associacoes(A, D, idx)
    V_s.append(p.V); rho_s.append(p.rho); passa_s.append(p.passa)
    perf_s.append(perfil(A, D, idx))
    s, l = sup_lift_regras(X[idx], R_all); sup_s.append(s); lift_s.append(l)
    n_s.append(len(idx))
V_s, rho_s, passa_s = pd.concat(V_s, axis=1), pd.concat(rho_s, axis=1), pd.concat(passa_s, axis=1)
sup_s, lift_s = np.vstack(sup_s), np.vstack(lift_s)
print("conteúdos por sorteio (= donos):", set(n_s))
""")

code(r"""
estr = np.flatnonzero(A.rec_estrito_spec.values)
p_estr = associacoes(A, D, estr)
p_q3 = associacoes(A, discretizar(A, 3)); p_q5 = associacoes(A, discretizar(A, 5))

sens = pd.DataFrame({
    "V": pares.V, "rho": pares.rho, "classe": pares.classe,
    "V_1pordono_mediana": V_s.median(axis=1), "rho_1pordono_mediana": rho_s.median(axis=1),
    "frac_passa_1pordono": passa_s.mean(axis=1),
    "V_estrito": p_estr.V, "rho_estrito": p_estr.rho, "passa_estrito": p_estr.passa,
    "V_q3": p_q3.V, "V_q5": p_q5.V, "passa_q3": p_q3.passa, "passa_q5": p_q5.passa,
})
sens["robusto_1pordono"] = sens.frac_passa_1pordono >= ROBUSTO
print("estrito: n =", len(estr))
pares.to_csv(mc.DIR_MINER / "003_pares.csv")
sens.to_csv(mc.DIR_MINER / "003_pares_sensibilidade.csv")
sens[(sens.classe != "desprezível") | sens.passa_estrito | (sens.frac_passa_1pordono > 0) | sens.passa_q3 | sens.passa_q5] \
    .sort_values("V", ascending=False).round(3)
""")

md(r"""
Pares que **não** aparecem na tabela acima: desprezíveis na base, no recorte estrito, em 0 sorteios de 1 por dono e com tercis e quintis.
""")

code(r"""
desp = sens.drop(sens[(sens.classe != "desprezível") | sens.passa_estrito | (sens.frac_passa_1pordono > 0) | sens.passa_q3 | sens.passa_q5].index)
print(len(desp), "pares desprezíveis em todas as versões:")
desp[["V", "rho", "V_1pordono_mediana", "V_estrito"]].round(3)
""")

md(r"""
Pares **parcialmente robustos** (iteração 2, ponto 5 do parecer): passam o critério em alguns sorteios de 1 por dono, mas em menos de 80%. Não são relação robusta nem desprezíveis em todas as versões.
""")

code(r"""
parcial = sens[(sens.frac_passa_1pordono > 0) & ~sens.robusto_1pordono]
parcial[["V", "rho", "classe", "V_1pordono_mediana", "rho_1pordono_mediana", "frac_passa_1pordono", "V_estrito"]] \
    .sort_values("frac_passa_1pordono", ascending=False).round(3)
""")

code(r"""
fig, axs = plt.subplots(1, 2, figsize=(14, 5.8))
M = pd.DataFrame(np.nan, index=NOMES, columns=NOMES)
for (a, b), v in pares.V.items():
    M.loc[a, b] = M.loc[b, a] = v
im = axs[0].imshow(M.values, cmap="Blues", vmin=0, vmax=0.5)
for i in range(len(NOMES)):
    for j in range(len(NOMES)):
        if i != j:
            a, b = (NOMES[i], NOMES[j]) if (NOMES[i], NOMES[j]) in sens.index else (NOMES[j], NOMES[i])
            mark = "*" if sens.loc[(a, b), "robusto_1pordono"] else ""
            axs[0].text(j, i, f"{M.iloc[i, j]:.2f}{mark}", ha="center", va="center", fontsize=7)
axs[0].set_xticks(range(len(NOMES)), NOMES, rotation=45, ha="right"); axs[0].set_yticks(range(len(NOMES)), NOMES)
axs[0].set_title("V de Cramér (quartis); * = relação em ≥80% dos sorteios 1 por dono", fontsize=9)
fig.colorbar(im, ax=axs[0], shrink=0.7)
O = [nome_ord(c) for c in ORD]
Mr = pd.DataFrame(np.nan, index=O, columns=O)
for (a, b), r in pares.rho.dropna().items():
    Mr.loc[a, b] = Mr.loc[b, a] = r
im2 = axs[1].imshow(Mr.values, cmap="RdBu_r", vmin=-0.5, vmax=0.5)
for i in range(len(O)):
    for j in range(len(O)):
        if i != j:
            axs[1].text(j, i, f"{Mr.iloc[i, j]:+.2f}", ha="center", va="center", fontsize=7)
axs[1].set_xticks(range(len(O)), O, rotation=45, ha="right"); axs[1].set_yticks(range(len(O)), O)
axs[1].set_title("ρ de Spearman (reuso = nº de donos fora de catálogo, sem so_catalogo)", fontsize=9)
fig.colorbar(im2, ax=axs[1], shrink=0.7); fig.tight_layout()
fig.savefig(mc.DIR_FIG / "003_matriz_associacao.png", dpi=150); plt.close(fig)
display(Image(str(mc.DIR_FIG / "003_matriz_associacao.png")))
""")

md(r"""
### 2.2 Resíduos padronizados ajustados

Para cada par, resíduo de Haberman por célula; corte de Bonferroni pelo número de células da tabela (α = 0,05 bilateral). Salvo para os 45 pares; abaixo, só as células que passam o corte nos pares com relação.
""")

code(r"""
cod = codigos(D)
res = []
for a, b in PARES:
    ca, ka = cod[a]; cb, kb = cod[b]
    t = np.bincount(ca * kb + cb, minlength=ka * kb).reshape(ka, kb).astype(float)
    n = t.sum(); r_ = t.sum(1, keepdims=True); c_ = t.sum(0, keepdims=True)
    esp = r_ @ c_ / n
    radj = (t - esp) / np.sqrt(esp * (1 - r_ / n) * (1 - c_ / n))
    corte = stats.norm.ppf(1 - 0.05 / (2 * t.size))
    for i, la in enumerate(D[a].cat.categories):
        for j, lb in enumerate(D[b].cat.categories):
            res.append(dict(a=a, nivel_a=la, b=b, nivel_b=lb, observado=int(t[i, j]), esperado=esp[i, j],
                            pct_linha=100 * t[i, j] / r_[i, 0], residuo=radj[i, j], corte=corte,
                            passa=abs(radj[i, j]) > corte))
res = pd.DataFrame(res)
res.to_csv(mc.DIR_MINER / "003_residuos.csv", index=False)
rel = set(sens.index[sens.classe != "desprezível"])
mostra = res[res.passa & res.apply(lambda r: (r.a, r.b) in rel, axis=1)]
print("células que passam o corte em pares com relação:", len(mostra))
mostra.sort_values("residuo", key=abs, ascending=False).head(60).round(2)
""")

md(r"""
### 2.3 Localização × reuso (H4d) — iteração 2: localização de uma ocorrência sorteada

**Por que mudou (parecer 003, ponto 1).** `localizacao` é a classe do representante (`dedup_primary = 1`), e o coletor escolhe o representante por prioridade `canonical` > `skills-dir` > `other`. Quanto mais cópias um conteúdo tem, maior a chance de alguma estar em `canonical`, e o representante vai para lá por construção. A célula abaixo verifica a regra; depois a tabela 3 × 2 é refeita com uma medida que não depende dela.

Medidas (todas na base de 9.647; a tabela 3 × 2 usa os 8.390 sem `so_catalogo`, 2+ = `2a4_donos` + `5+_donos`, como na dec. 013):
- **representante** (iteração 1; mantida só como demonstração do artefato);
- **sorteada fora de catálogo** (principal): para cada conteúdo, a classe de uma ocorrência sorteada entre as que estão fora de catálogo (para os `so_catalogo`, entre todas as suas ocorrências, que são todas de catálogo); 200 sorteios, semente 43 (gerador próprio, para não alterar a sequência dos sorteios de 1 por dono da semente 42);
- **sorteada entre todas as ocorrências** (sensibilidade: inclui ocorrências em catálogo);
- **sorteada fora de catálogo + 1 por dono** (no mesmo sorteio, um conteúdo por dono do representante);
- **fração de ocorrências** fora de catálogo em cada classe, média por conteúdo (sem sorteio).

Corte de Bonferroni sobre 3 linhas (|r| > 2,39). Critério do plano para H4d: V ≥ 0,10 **e** resíduo de `canonical` em 2+ donos > 0.
""")

code(r"""
LOCS = ["canonical", "skills-dir", "other"]
ocs = pd.read_parquet(mc.DIR_ANALITICO / "ocorrencias.parquet",
                      columns=["file_sha", "location_class", "dedup_primary", "repo_catalogo"])
ocs = ocs[ocs.file_sha.isin(A.file_sha)].copy()
pos_sha = pd.Series(np.arange(N), index=A.file_sha)
ocs["pos"] = pos_sha.loc[ocs.file_sha].values
ocs["lc"] = pd.Categorical(ocs.location_class, categories=LOCS).codes
assert (np.bincount(ocs.pos, minlength=N) == A.n_ocorrencias.values).all() and (ocs["lc"] >= 0).all()

# 1) a regra de escolha do representante
tem = ocs.groupby("pos")["location_class"].agg(lambda s: set(s))
rep = ocs[ocs.dedup_primary == 1].set_index("pos").location_class.reindex(range(N))
assert (rep.values == A.localizacao.values).all()
mult = A.n_ocorrencias.values > 1
c_tem = np.array(["canonical" in s for s in tem.reindex(range(N))])
sd_o = np.array([("canonical" not in s) and {"skills-dir", "other"} <= s for s in tem.reindex(range(N))])
print(f"conteúdos com >1 ocorrência: {mult.sum()}")
print(f"  com alguma ocorrência canonical: {(mult & c_tem).sum()}; representante canonical em "
      f"{100 * (rep.values[mult & c_tem] == 'canonical').mean():.1f}%")
print(f"  sem canonical, com skills-dir e other: {(mult & sd_o).sum()}; representante skills-dir em "
      f"{100 * (rep.values[mult & sd_o] == 'skills-dir').mean():.1f}%")
r2_all = np.where(A.reuso == "so_catalogo", "so_cat", np.where(A.reuso == "1_dono", "1_dono", "2+_donos"))
print("mediana de ocorrências: 1 dono", A.n_ocorrencias[r2_all == "1_dono"].median(),
      "| 2+ donos", A.n_ocorrencias[r2_all == "2+_donos"].median(),
      f"| 1 dono com uma só ocorrência: {100 * (A.n_ocorrencias[r2_all == '1_dono'] == 1).mean():.1f}%")
""")

code(r"""
in_b2 = r2_all != "so_cat"
r2_code = np.where(r2_all == "2+_donos", 1, 0)
reuso4 = D.reuso.cat.codes.values           # so_catalogo, 1_dono, 2a4, 5+
CORTE3 = stats.norm.ppf(1 - 0.05 / 6)

def h4d_tab(loc_code, idx):
    # tabela 3 × 2 (idx dentro da base 8.390), V, taxa e resíduo de 2+ por classe
    t = np.bincount(loc_code[idx] * 2 + r2_code[idx], minlength=6).reshape(3, 2).astype(float)
    chi2, p, gl, esp = stats.chi2_contingency(t, correction=False)
    n = t.sum(); lin = t.sum(1, keepdims=True) / n; col = t.sum(0, keepdims=True) / n
    radj = (t - esp) / np.sqrt(esp * (1 - lin) * (1 - col))
    return t, np.sqrt(chi2 / n), p, 100 * t[:, 1] / t.sum(1), radj[:, 1]

def v_par(codes_a, ka, codes_b, kb, idx=None):
    if idx is not None:
        codes_a, codes_b = codes_a[idx], codes_b[idx]
    t = np.bincount(codes_a * kb + codes_b, minlength=ka * kb).reshape(ka, kb)
    t = t[t.sum(1) > 0][:, t.sum(0) > 0]
    return cramer(t)[0]

def lift_5mais_canonical(loc_code, idx=None):
    l, r = (loc_code, reuso4) if idx is None else (loc_code[idx], reuso4[idx])
    return np.mean(l[r == 3] == 0) / np.mean(l == 0)

def sorteia_oc(rng, elegivel):
    # uma ocorrência elegível por conteúdo; devolve a classe por posição 0..N-1
    o = ocs[elegivel]
    key = rng.random(len(o))
    ordem = np.lexsort((key, o.pos.values))
    p_ = o.pos.values[ordem]
    prim = ordem[np.r_[True, p_[1:] != p_[:-1]]]
    assert len(prim) == N
    return o["lc"].values[prim]

eleg_fora = (~ocs.repo_catalogo.values) | (ocs.pos.map(lambda i: r2_all[i] == "so_cat").values)
eleg_todas = np.ones(len(ocs), bool)
idx_b2 = np.flatnonzero(in_b2)
loc_rep = D.localizacao.cat.codes.values
cod = codigos(D)
PARES_LOC_CONT = ["grupo", "tamanho", "codigo", "dens_titulos", "fm_estendido", "reuso"]   # atributos do conteúdo, não da pasta

rng_oc = np.random.default_rng(SEED + 1)
reg = {m: [] for m in ["sorteada_fora_catalogo", "sorteada_todas", "sorteada_fora_catalogo_1pordono"]}
v_cont, t4s = [], []
for _ in range(N_SORTEIOS):
    lf = sorteia_oc(rng_oc, eleg_fora)
    lt = sorteia_oc(rng_oc, eleg_todas)
    perm = rng_oc.permutation(N)
    _, primeiro = np.unique(oc[perm], return_index=True)
    idx1d = np.sort(perm[primeiro])
    for m, l, base in [("sorteada_fora_catalogo", lf, idx_b2), ("sorteada_todas", lt, idx_b2),
                       ("sorteada_fora_catalogo_1pordono", lf, np.intersect1d(idx_b2, idx1d))]:
        t, v, p, taxa, r = h4d_tab(l, base)
        base4 = None if m != "sorteada_fora_catalogo_1pordono" else idx1d
        v4 = v_par(l, 3, reuso4, 4, base4)
        reg[m].append(dict(t=t, V=v, V4=v4, p=p, taxa=taxa, res=r, lift=lift_5mais_canonical(l, base4)))
    v_cont.append({c: v_par(cod[c][0], cod[c][1], lf, 3) for c in PARES_LOC_CONT})
    t4s.append(np.bincount(reuso4 * 3 + lf, minlength=12).reshape(4, 3).astype(float))
v_cont = pd.DataFrame(v_cont)

linhas = []
def acrescenta(medida, t, V, V4, p, taxa, res, lift, V_lo=np.nan, V_hi=np.nan, res_lo=None, res_hi=None):
    for i, l in enumerate(LOCS):
        linhas.append(dict(medida=medida, localizacao=l, n_1dono=t[i, 0], n_2mais=t[i, 1], taxa_2mais_pct=taxa[i],
                           residuo_2mais=res[i], residuo_2mais_p025=np.nan if res_lo is None else res_lo[i],
                           residuo_2mais_p975=np.nan if res_hi is None else res_hi[i],
                           V_3x2=V, V_3x2_p025=V_lo, V_3x2_p975=V_hi, V_4niveis=V4, p_3x2=p,
                           lift_5mais_canonical=lift))
t, v, p, taxa, r = h4d_tab(loc_rep, idx_b2)
acrescenta("representante", t, v, v_par(loc_rep, 3, reuso4, 4), p, taxa, r, lift_5mais_canonical(loc_rep))
for m, L in reg.items():
    T = np.mean([x["t"] for x in L], axis=0); Vs = np.array([x["V"] for x in L]); Rs = np.array([x["res"] for x in L])
    acrescenta(m, T, np.median(Vs), np.median([x["V4"] for x in L]), np.median([x["p"] for x in L]),
               100 * T[:, 1] / T.sum(1), np.median(Rs, 0), np.median([x["lift"] for x in L]),
               np.quantile(Vs, 0.025), np.quantile(Vs, 0.975), np.quantile(Rs, 0.025, 0), np.quantile(Rs, 0.975, 0))
# fração das ocorrências fora de catálogo em cada classe (média por conteúdo; sem sorteio)
of = ocs[~ocs.repo_catalogo & ocs.pos.isin(idx_b2)]
fr = pd.crosstab(of.pos, of.location_class, normalize="index").reindex(columns=LOCS, fill_value=0)
fr["r2"] = r2_code[fr.index]
fmed = 100 * fr.groupby("r2")[LOCS].mean()
for i, l in enumerate(LOCS):
    linhas.append(dict(medida="fracao_media_ocorrencias_fora_catalogo", localizacao=l,
                       frac_media_1dono_pct=fmed.loc[0, l], frac_media_2mais_pct=fmed.loc[1, l]))
h4d = pd.DataFrame(linhas)
h4d.to_csv(mc.DIR_MINER / "003_h4d_localizacao_reuso.csv", index=False)
print(f"corte |r| > {CORTE3:.2f}; sorteios: {N_SORTEIOS}")
h4d.drop(columns=["p_3x2"]).round(3)
""")

md(r"""
**Controle a número de ocorrências fixo (= 2):** se o sinal da versão "representante" vem da regra de escolha, ele deve sumir (ou inverter) quando todos os conteúdos têm o mesmo número de cópias.
""")

code(r"""
dois = in_b2 & (A.n_ocorrencias.values == 2)
for k, nome in [(0, "1 dono"), (1, "2+ donos")]:
    s = dois & (r2_code == k)
    print(f"n_ocorrencias = 2, {nome}: n = {s.sum()}, representante canonical {100 * (loc_rep[s] == 0).mean():.1f}%")
# tabela de 4 níveis com a ocorrência sorteada fora de catálogo: de onde vem o V de 4 níveis
def residuos(t):
    n = t.sum(); r_ = t.sum(1, keepdims=True); c_ = t.sum(0, keepdims=True); e = r_ @ c_ / n
    return (t - e) / np.sqrt(e * (1 - r_ / n) * (1 - c_ / n))
pct4 = np.median([100 * t / t.sum(1, keepdims=True) for t in t4s], axis=0)
res4 = np.median([residuos(t) for t in t4s], axis=0)
print(f"4 níveis, sorteada fora de catálogo (medianas de 200 sorteios; corte Bonferroni 12 células |r| > {stats.norm.ppf(1 - 0.05 / 24):.2f}):")
display(pd.concat({"pct_linha": pd.DataFrame(pct4, index=ORDEM_REUSO, columns=LOCS),
                   "residuo": pd.DataFrame(res4, index=ORDEM_REUSO, columns=LOCS)}, axis=1).round(2))
print("V de pares com localização: ocorrência sorteada fora de catálogo (mediana [2,5–97,5%]) vs representante:")
pd.DataFrame({"V_sorteada_mediana": v_cont.median(), "p025": v_cont.quantile(0.025), "p975": v_cont.quantile(0.975),
              "V_representante": [sens.loc[(c, "localizacao") if (c, "localizacao") in sens.index else ("localizacao", c), "V"]
                                  for c in v_cont.columns]}).round(3)
""")

md(r"""
### 2.4 Errata (iteração 1): `dens_titulos` original tinha artefato de medida

**Verificação pós-hoc da iteração 1 (não estava no plano).** Em `s04_atributos_texto.py`, `n_palavras_corpo` é contado **sem** blocos de código, mas `n_titulos` conta toda linha que começa com `#` **inclusive dentro de blocos de código** (comentários de shell/Python). Na iteração 2 o atributo da análise é a contagem fora de código (§1); aqui fica a comparação com o atributo original, só como errata.
""")

code(r"""
print("conteúdos com algum '# ' dentro de bloco de código:", int((n_tit_tot > n_tit_md).sum()),
      f"({100 * (n_tit_tot > n_tit_md).mean():.1f}%); títulos dentro de código / total: {100 * (n_tit_tot - n_tit_md).sum() / n_tit_tot.sum():.1f}%")
A_orig = A.assign(dens_titulos=A.dens_titulos_original)
p_orig = associacoes(A_orig, discretizar(A_orig, 4))
pos = [p for p in pares.index if "dens_titulos" in p]
art = pd.DataFrame({"V_original": p_orig.loc[pos, "V"], "rho_original": p_orig.loc[pos, "rho"], "classe_original": p_orig.loc[pos, "classe"],
                    "V_corrigido": pares.loc[pos, "V"], "rho_corrigido": pares.loc[pos, "rho"], "classe_corrigido": pares.loc[pos, "classe"],
                    "robusto_1pordono_corrigido": sens.loc[pos, "robusto_1pordono"]})
art.to_csv(mc.DIR_MINER / "003_artefato_dens_titulos.csv")
art.round(3)
""")

md(r"""
### 2.5 Pares com `localizacao` na base de conteúdos com uma única ocorrência (parecer 003, ponto 2)

Nos conteúdos com uma só ocorrência o representante é a própria ocorrência, e a regra de prioridade não age. A base muda de população (quase só `1_dono`, conteúdo não copiado), e isso é limitação do controle, não do par. Para os pares com atributos de conteúdo, a tabela anterior traz também o V com a ocorrência sorteada na base inteira. 1 por dono: 200 sorteios dentro da base de 1 ocorrência, semente 44.
""")

code(r"""
idx_1oc = np.flatnonzero(A.n_ocorrencias.values == 1)
p_1oc = associacoes(A, D, idx_1oc)
rng_1oc = np.random.default_rng(SEED + 2)
oc1 = oc[idx_1oc]
V1s, P1s = [], []
for _ in range(N_SORTEIOS):
    perm = rng_1oc.permutation(len(idx_1oc))
    _, primeiro = np.unique(oc1[perm], return_index=True)
    pp = associacoes(A, D, idx_1oc[np.sort(perm[primeiro])])
    V1s.append(pp.V); P1s.append(pp.passa)
V1s, P1s = pd.concat(V1s, axis=1), pd.concat(P1s, axis=1)
pl = [p for p in sens.index if "localizacao" in p]
ctrl = pd.DataFrame({"V": sens.loc[pl, "V"], "classe": sens.loc[pl, "classe"],
                     "V_1pordono_mediana": sens.loc[pl, "V_1pordono_mediana"], "frac_passa_1pordono": sens.loc[pl, "frac_passa_1pordono"],
                     "V_1ocorr": p_1oc.loc[pl, "V"], "passa_1ocorr": p_1oc.loc[pl, "passa"],
                     "V_1ocorr_1pordono_mediana": V1s.loc[pl].median(axis=1), "frac_passa_1ocorr_1pordono": P1s.loc[pl].mean(axis=1)})
ctrl["V_sorteada_mediana"] = [v_cont[a if b == "localizacao" else b].median() if (a if b == "localizacao" else b) in v_cont else np.nan
                              for a, b in ctrl.index]
ctrl.to_csv(mc.DIR_MINER / "003_localizacao_controle.csv")
print("base de 1 ocorrência:", len(idx_1oc), "conteúdos |", len(np.unique(oc1)), "donos |",
      A.reuso.iloc[idx_1oc].value_counts().to_dict())
ctrl.sort_values("V", ascending=False).round(3)
""")

code(r"""
# grupo × localização na base de 1 ocorrência: % canonical / other por grupo (A05 'mais canonical' do §3)
a1 = A.iloc[idx_1oc]
gl1 = pd.crosstab(a1.grupo, a1.localizacao, normalize="index").reindex(columns=LOCS) * 100
gl0 = pd.crosstab(A.grupo, A.localizacao, normalize="index").reindex(columns=LOCS) * 100
glc = pd.concat({"base_representante": gl0, "1_ocorrencia": gl1}, axis=1)
glc.loc["Todos"] = list(A.localizacao.value_counts(normalize=True).reindex(LOCS) * 100) + \
                   list(a1.localizacao.value_counts(normalize=True).reindex(LOCS) * 100)
glc["n_1_ocorrencia"] = a1.grupo.value_counts().reindex(glc.index).fillna(len(a1)).astype(int)
glc.columns = ["_".join(c) if isinstance(c, tuple) else c for c in glc.columns]
glc.to_csv(mc.DIR_MINER / "003_grupo_localizacao_1ocorr.csv")
glc.round(1)
""")

md(r"""
## 3. Perfil dos grupos nos atributos

Mediana dos numéricos e proporção dos binários e dos níveis de localização e reuso, por grupo. "Por conteúdo" (base inteira) e "1 por dono" (média de 200 sorteios, com 2,5–97,5%); faixa = [mín, máx] entre as duas.
""")

code(r"""
perf = perfil(A, D)
P = pd.concat(perf_s, keys=range(N_SORTEIOS))
media, lo, hi = P.groupby(level=1).mean(), P.groupby(level=1).quantile(0.025), P.groupby(level=1).quantile(0.975)
longo = []
for g in perf.index:
    for ind in perf.columns:
        a, b = perf.loc[g, ind], media.loc[g, ind]
        longo.append(dict(grupo=g, rotulo_provisorio=ROT.get(g, "todos os grupos"), indicador=ind, por_conteudo=a,
                          um_por_dono_media=b, um_por_dono_p025=lo.loc[g, ind], um_por_dono_p975=hi.loc[g, ind],
                          faixa_min=min(a, b), faixa_max=max(a, b)))
longo = pd.DataFrame(longo)
longo.to_csv(mc.DIR_MINER / "003_perfil_grupos.csv", index=False)
print("Por conteúdo:")
display(perf.round(2))
print("1 por dono (média de 200 sorteios):")
media.round(2)
""")

code(r"""
ind_fig = ["med_tamanho", "med_codigo", "med_dens_titulos", "pct_scripts", "pct_referencias", "pct_fm_estendido",
           "pct_gerador", "pct_localizacao_canonical", "pct_localizacao_other", "pct_reuso_so_catalogo",
           "pct_reuso_2a4_donos", "pct_reuso_5+_donos"]
gs = [g for g in perf.index if g != "Todos"]
fig, axs = plt.subplots(1, 2, figsize=(15, 4.6), sharey=True)
for ax, tab, tit in [(axs[0], perf, "por conteúdo"), (axs[1], media, "1 por dono (média de 200 sorteios)")]:
    T = tab.loc[gs, ind_fig]
    Z = (T - perf.loc[gs, ind_fig].mean()) / perf.loc[gs, ind_fig].std()
    ax.imshow(Z.values, cmap="RdBu_r", vmin=-2, vmax=2, aspect="auto")
    for i in range(T.shape[0]):
        for j in range(T.shape[1]):
            v = T.iloc[i, j]
            ax.text(j, i, f"{v:.2f}" if ind_fig[j] == "med_codigo" else f"{v:.0f}", ha="center", va="center", fontsize=7)
    ax.set_xticks(range(len(ind_fig)), [s.replace("pct_", "%").replace("med_", "med ") for s in ind_fig], rotation=50, ha="right", fontsize=7)
    ax.set_title(tit, fontsize=9)
axs[0].set_yticks(range(len(gs)), [f"{g} {ROT[g]}" for g in gs], fontsize=7)
fig.suptitle("Perfil dos grupos (cor = desvio em relação à média dos grupos por conteúdo; rótulos provisórios)", fontsize=9)
fig.tight_layout(); fig.savefig(mc.DIR_FIG / "003_perfil_grupos.png", dpi=150); plt.close(fig)
display(Image(str(mc.DIR_FIG / "003_perfil_grupos.png")))
""")

md(r"""
## 4. Abordagem 2 — regras de associação

Itens: um por nível dos atributos nominais/discretizados e só a presença dos binários (31 itens). Regras X → y, |X| ≤ 2, sem dois itens do mesmo atributo; regra de 2 itens só se o lift supera em ≥ 10% o das regras de 1 item com o mesmo consequente (dec. 015). Estabilidade = fração dos 200 sorteios de 1 por dono em que a regra mantém suporte e lift acima do corte.
""")

code(r"""
def estabilidade(R_idx, sup_min, lift_min):
    return ((sup_s[:, R_idx] >= sup_min) & (lift_s[:, R_idx] >= lift_min)).mean(0)

grade = []
for sm in SUP_GRADE:
    for lm in LIFT_GRADE:
        sel = np.flatnonzero((R_all.suporte >= sm) & (R_all.lift >= lm))
        est = estabilidade(sel, sm, lm)
        conj = R_all.iloc[sel]
        grade.append(dict(suporte_min=sm, lift_min=lm, n_regras=len(sel),
                          n_regras_1item=int((conj.tamanho_regra == 2).sum()), n_regras_2itens=int((conj.tamanho_regra == 3).sum()),
                          n_estaveis=int((est >= ROBUSTO).sum()),
                          n_estaveis_1item=int(((est >= ROBUSTO) & (conj.tamanho_regra.values == 2)).sum())))
grade = pd.DataFrame(grade)
grade.to_csv(mc.DIR_MINER / "003_regras_sensibilidade.csv", index=False)
grade
""")

code(r"""
sel = np.flatnonzero((R_all.suporte >= SUP_MIN) & (R_all.lift >= LIFT_MIN))
R = R_all.iloc[sel].copy()
R["estabilidade_1pordono"] = estabilidade(sel, SUP_MIN, LIFT_MIN)
R["lift_1pordono_mediana"] = np.median(lift_s[:, sel], axis=0)
R["suporte_n"] = (R.suporte * N).round().astype(int)
R["estavel"] = R.estabilidade_1pordono >= ROBUSTO
# atributos envolvidos e classificação dos pares na abordagem 1
def pares_da_regra(r):
    ants = [ATTR_ITEM[r.ia]] + ([] if r.ib < 0 else [ATTR_ITEM[r.ib]])
    return [tuple(x for x in NOMES if x in (a, ATTR_ITEM[r.ic])) for a in ants]
R["pares_attr"] = R.apply(pares_da_regra, axis=1)
R["classe_pares_abord1"] = R.pares_attr.map(lambda ps: ",".join(sens.loc[p, "classe"] for p in ps))
R["todos_pares_com_relacao"] = R.pares_attr.map(lambda ps: all(sens.loc[p, "classe"] != "desprezível" for p in ps))
cols_out = ["antecedente", "consequente", "tamanho_regra", "suporte", "suporte_n", "confianca", "lift",
            "lift_1pordono_mediana", "estabilidade_1pordono", "estavel", "classe_pares_abord1", "todos_pares_com_relacao"]
R = R.sort_values(["estavel", "lift"], ascending=[False, False])
R[cols_out].to_csv(mc.DIR_MINER / "003_regras.csv", index=False)
print(f"regras (sup ≥ {SUP_MIN:.0%}, lift ≥ {LIFT_MIN}):", len(R), "| estáveis:", int(R.estavel.sum()),
      "| estáveis de 1 item:", int((R.estavel & (R.tamanho_regra == 2)).sum()))
""")

md(r"""
### 4.1 Regras estáveis de 1 item (cada par de itens aparece nas duas direções; mostra-se a de maior confiança)
""")

code(r"""
r1 = R[R.estavel & (R.tamanho_regra == 2)].copy()
r1["chave"] = r1.apply(lambda r: tuple(sorted([r.antecedente, r.consequente])), axis=1)
r1u = r1.sort_values("confianca", ascending=False).drop_duplicates("chave")
print("conjuntos de 2 itens distintos entre as regras estáveis:", len(r1u))
r1u.sort_values("lift", ascending=False)[cols_out[:10]].round(3)
""")

md(r"""
### 4.2 Regras estáveis de 2 itens no antecedente (as 40 de maior lift)
""")

code(r"""
R[R.estavel & (R.tamanho_regra == 3)].sort_values("lift", ascending=False).head(40)[cols_out].round(3)
""")

md(r"""
### 4.3 Regras que não resistem a 1 por dono (as 25 de maior suporte)
""")

code(r"""
R[~R.estavel].sort_values("suporte", ascending=False).head(25)[cols_out[:10]].round(3)
""")

md(r"""
### 4.4 Comparação com a abordagem 1

Para cada regra estável: os pares de atributos que ela envolve foram classificados como relação (ou forte) na abordagem 1? Regras estáveis sobre pares desprezíveis indicam relação localizada num nível, que o V médio dilui.
""")

code(r"""
est = R[R.estavel]
print("regras estáveis:", len(est), "| com todos os pares 'relação/forte' na abordagem 1:", int(est.todos_pares_com_relacao.sum()),
      "| com algum par desprezível:", int((~est.todos_pares_com_relacao).sum()))
pares_cobertos = sorted({p for ps in est.pares_attr for p in ps})
print("pares de atributos cobertos por regras estáveis:", len(pares_cobertos))
cmp = sens.loc[[p for p in sens.index], ["V", "rho", "classe", "robusto_1pordono"]].copy()
cmp["n_regras_estaveis"] = [sum(p in ps for ps in est.pares_attr) for p in cmp.index]
cmp[(cmp.classe != "desprezível") | (cmp.n_regras_estaveis > 0)].sort_values("V", ascending=False).round(3)
""")

md(r"""
## 5. Hipóteses do plano contra o observado

H4a–H4d são prévias; H4e–H4h exploratórias (vêm de 001/002, mesmos dados).
""")

code(r"""
def linha(par):
    a, b = par if par in sens.index else par[::-1]
    return sens.loc[(a, b)]
med_t = perf.loc[gs, "med_tamanho"]; med_c = perf.loc[gs, "med_codigo"]
r_cell = lambda a, la, b, lb: res[(res.a == a) & (res.nivel_a == la) & (res.b == b) & (res.nivel_b == lb)].iloc[0]
hip = []
s = linha(("scripts", "referencias"))
hip.append(("H4a", "prévia", "ρ(scripts, referências) ≥ 0,10, robusto", f"ρ = {s.rho:+.3f}; robusto {s.frac_passa_1pordono:.0%}",
            s.rho >= LIMIAR and s.robusto_1pordono))
s = linha(("tamanho", "reuso"))
hip.append(("H4b", "prévia", "ρ(tamanho, reuso) ≥ +0,10", f"ρ = {s.rho:+.3f}; 1 por dono mediana {s.rho_1pordono_mediana:+.3f}", s.rho >= LIMIAR))
s1, s2 = linha(("scripts", "reuso")), linha(("referencias", "reuso"))
hip.append(("H4c", "prévia", "ρ(reuso, scripts) ou ρ(reuso, referências) ≥ +0,10",
            f"ρ = {s1.rho:+.3f} e {s2.rho:+.3f}", max(s1.rho, s2.rho) >= LIMIAR))
hs = h4d[(h4d.medida == "sorteada_fora_catalogo") & (h4d.localizacao == "canonical")].iloc[0]
hr = h4d[(h4d.medida == "representante") & (h4d.localizacao == "canonical")].iloc[0]
hip.append(("H4d", "prévia", "V(localização, reuso) ≥ 0,10 e resíduo de canonical em 2+ > 0 (localização de ocorrência sorteada)",
            f"sorteada: V 4 níveis {hs.V_4niveis:.3f}, V 3×2 {hs.V_3x2:.3f}, resíduo canonical {hs.residuo_2mais:+.2f} "
            f"[{hs.residuo_2mais_p025:+.2f}; {hs.residuo_2mais_p975:+.2f}] | representante (artefato): V {hr.V_4niveis:.3f}, resíduo {hr.residuo_2mais:+.2f}",
            hs.V_4niveis >= LIMIAR and hs.residuo_2mais > 0))
s = linha(("grupo", "localizacao"))
hip.append(("H4e", "exploratória", "V(grupo, localização) ≈ 0,15", f"V = {s.V:.3f}", s.V >= LIMIAR))
s = linha(("grupo", "tamanho"))
top3 = list(med_t.sort_values(ascending=False).index[:3])
hip.append(("H4f", "exploratória", "V ≥ 0,10; A02 o mais curto; A00 e A06 entre os 3 mais longos",
            f"V = {s.V:.3f}; mais curto {med_t.idxmin()}; 3 mais longos {top3}",
            s.V >= LIMIAR and med_t.idxmin() == "A02" and {"A00", "A06"} <= set(top3)))
s = linha(("grupo", "gerador")); rr = r_cell("grupo", "A02", "gerador", "sim")
hip.append(("H4g", "exploratória", "V ≥ 0,10; resíduo A02 × gerador > corte",
            f"V = {s.V:.3f}; resíduo A02 {rr.residuo:+.2f} (corte {rr.corte:.2f})", s.V >= LIMIAR and rr.residuo > rr.corte))
s = linha(("grupo", "codigo"))
ok = min(med_c["A03"], med_c["A04"]) > max(med_c["A00"], med_c["A01"], med_c["A02"])
hip.append(("H4h", "exploratória", "V ≥ 0,10; mediana de código A03, A04 > A00, A01, A02",
            f"V = {s.V:.3f}; medianas " + ", ".join(f"{g} {med_c[g]:.2f}" for g in ["A03", "A04", "A00", "A01", "A02"]),
            s.V >= LIMIAR and ok))
hip = pd.DataFrame(hip, columns=["hipotese", "tipo", "previsto", "observado", "sustentada"])
pd.set_option("display.max_colwidth", 200)
hip
""")

md(r"""
## 6. Limitações (ficam junto dos resultados no relatório)

- Rótulos de grupo provisórios; relações com `grupo` herdam R2 (grupo de forma ↔ atributo de forma pode ser circular).
- Atributos de repositório e de localização são do representante (dec. 001), escolhido por prioridade `canonical` > `skills-dir` > `other`; por isso todo par com `localizacao` foi conferido com ocorrência sorteada (§2.3) e na base de 1 ocorrência (§2.5). Regras com itens de `localizacao` herdam o viés. `has_scripts`/`has_references` usam o critério do coletor.
- Com n ≈ 9.600, p é pouco informativo; o critério é o tamanho de efeito (0,10) e a robustez a 1 por dono.
- V de Cramér depende da discretização (testada com tercis e quintis) e do número de categorias.
- Regras não têm teste por regra; a estabilidade por dono é o filtro. Só regras positivas.
- Só inglês; amostra de 0,69% (proporções por conteúdo generalizam; por dono não).
""")

nb = nbf.v4.new_notebook()
nb.cells = C
nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3 (ipykernel)", "language": "python"}
nb.metadata["language_info"] = {"name": "python"}
destino = Path(__file__).resolve().parents[1] / "003_relacoes_atributos.ipynb"
nbf.write(nb, destino)
print("escrito:", destino)
