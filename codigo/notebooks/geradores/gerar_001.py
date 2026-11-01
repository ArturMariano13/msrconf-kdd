"""Gera codigo/notebooks/001_mineracao_agrupamento.ipynb (sem executar; textos de leitura em 001_interp.json, rótulos provisórios em 001_rotulos.json).

Uso: python gerar_001.py e depois jupyter nbconvert --to notebook --execute --inplace. Regerar SOBRESCREVE as saídas do notebook."""
import json
import sys
from pathlib import Path

import nbformat as nbf

RAIZ = Path(__file__).resolve().parents[3]
SAIDA = RAIZ / "codigo" / "notebooks" / "001_mineracao_agrupamento.ipynb"
INTERP = json.loads((Path(__file__).parent / "001_interp.json").read_text(encoding="utf-8")) \
    if (Path(__file__).parent / "001_interp.json").exists() else {}


def interp(chave):
    return INTERP.get(chave, "**Leitura:** (a preencher após a execução)")


C = []
md = lambda s: C.append(nbf.v4.new_markdown_cell(s.strip()))
code = lambda s: C.append(nbf.v4.new_code_cell(s.strip()))

md(r"""
# Rodada 001 — Agrupamento textual dos tipos de conhecimento de ES

- **Objetivos de mineração:** 1 (tipos de conhecimento de ES) e 5 (representação e agrupamento em escala); cruzamento leve com 3/4.
- **Iteração:** 1.
- **Plano (escrito antes da execução):** `docs/02-mineracao/001-plano.md`. **Relatório:** `docs/02-mineracao/001-resultados.md`.
- **Decisões:** `docs/decisoes/009` (representação e idioma), `010` (algoritmos e escolha de k), `011` (separação de avaliação e controles de dono).

**O que este notebook faz, em ordem:**

1. Carrega a população principal (uma linha por **conteúdo distinto**, `file_sha`) com o texto limpo.
2. Testa se uma representação TF-IDF sobre todos os idiomas separa a população por idioma em vez de por tema (justifica restringir a `rec_ingles`).
3. Separa 20% dos conteúdos em inglês como conjunto de avaliação, **antes** de qualquer ajuste.
4. Constrói a representação (TF-IDF → LSA) só no treino.
5. Compara duas abordagens em k ∈ {6, 8, 10, 12, 15, 20, 25}: **A = K-Means sobre LSA** e **B = NMF (tópicos) sobre TF-IDF**, com coerência NPMI, estabilidade, silhueta e concentração por dono.
6. Escolhe k pela regra fixada no plano, descreve os grupos (termos, exemplos, donos) e compara A × B.
7. Avalia no conjunto separado, testa a sensibilidade a donos, catálogos, representação curta e trabalho anterior.
8. Cruza os grupos com reuso fora de catálogo e classe de localização (exploratório).

**Os grupos são rótulos descritivos provisórios** — candidatos para a dupla construir o esquema de codificação, não taxonomia.
""")

code(r"""
import sys, time, warnings
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import chi2_contingency
from sklearn.cluster import KMeans
from sklearn.decomposition import NMF, TruncatedSVD
from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score, silhouette_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import normalize
from sklearn.exceptions import ConvergenceWarning

RAIZ = Path.cwd()
while not (RAIZ / "codigo" / "scripts").exists():
    RAIZ = RAIZ.parent
sys.path.insert(0, str(RAIZ / "codigo" / "scripts"))
import mineracao_comum as mc

SEED = mc.SEED                      # 42, a mesma do pipeline de dados
KS = [6, 8, 10, 12, 15, 20, 25]     # faixa de k fixada no plano
LIMIAR_DONO = 0.30                  # grupo "suspeito de estilo de dono" (H4)
LIMIAR_ESTAB = 0.60                 # estabilidade mínima na regra de escolha de k
mc.DIR_MINER.mkdir(parents=True, exist_ok=True); mc.DIR_FIG.mkdir(parents=True, exist_ok=True)
pd.set_option("display.max_colwidth", 120); pd.set_option("display.width", 200)
plt.rcParams.update({"figure.dpi": 110, "axes.spines.top": False, "axes.spines.right": False})
avisos_convergencia = []            # registra ajustes NMF que não convergiram
def nmf_fit(X, k, seed=SEED):
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always", ConvergenceWarning)
        m = mc.ajustar_nmf(X, k, seed)
    if any(issubclass(x.category, ConvergenceWarning) for x in w):
        avisos_convergencia.append((k, seed, X.shape[0]))
    return m
T0 = time.time()
print("sklearn", __import__("sklearn").__version__, "| pandas", pd.__version__, "| semente", SEED)
""")

md(r"""
## 1. Dados

Entrada: `populacao_principal.parquet` ⋈ `conteudos_texto.parquet` por `file_sha` (1:1, verificado na junção). A unidade é o conteúdo distinto; ocorrências e repositórios não entram na contagem dos grupos. O texto usado é `texto_limpo` (nome + descrição + corpo, sem blocos de código, URLs e HTML, minúsculas), produzido pela preparação dos dados.
""")

code(r"""
df = mc.carregar_populacao()
print(f"população principal: {len(df):,} conteúdos | donos: {df.owner.nunique():,}")
print(f"rec_ingles: {df.rec_ingles.sum():,} ({df.rec_ingles.mean():.1%})")
df.idioma.value_counts().head(10).rename("conteúdos").to_frame().T
""")

md(r"""
## 2. Idioma da representação: teste com a população inteira

TF-IDF separa palavras por espaço e pontuação. Chinês e japonês não têm espaço entre palavras, e o mesmo conceito em línguas diferentes vira termos sem relação. **Previsão do plano:** sobre a população inteira (11.098), aparecerão grupos definidos por idioma. **Critério:** se algum grupo tiver ≥ 80% de conteúdos não ingleses, a representação fica restrita a `rec_ingles`. Testado com k = 10 e k = 20 (fixados no plano).
""")

code(r"""
vec_all, X_all = mc.ajustar_tfidf(df.texto_limpo)
_, Z_all = mc.ajustar_lsa(X_all)
nao_en = (~df.rec_ingles).to_numpy()
linhas = []
for k in (10, 20):
    rot = mc.ajustar_kmeans(Z_all, k).labels_
    t = pd.DataFrame({"g": rot, "nao_en": nao_en}).groupby("g").agg(n=("nao_en", "size"), frac_nao_en=("nao_en", "mean"))
    for g, r in t.iterrows():
        linhas.append({"k": k, "grupo": g, "n": int(r.n), "frac_nao_en": r.frac_nao_en})
teste_idioma = pd.DataFrame(linhas)
teste_idioma.to_csv(mc.DIR_MINER / "001_teste_idioma.csv", index=False)
resumo_idioma = teste_idioma.assign(dominado=teste_idioma.frac_nao_en >= 0.8).groupby("k").apply(
    lambda t: pd.Series({"grupos": len(t), "grupos_>=80%_nao_en": int(t.dominado.sum()),
                         "nao_en_nesses_grupos": int((t.n * t.frac_nao_en)[t.dominado].sum()),
                         "nao_en_total": int(nao_en.sum())}), include_groups=False)
display(resumo_idioma)
teste_idioma.sort_values("frac_nao_en", ascending=False).head(8)
""")

md(interp("idioma"))

md(r"""
## 3. Separação do conjunto de avaliação (antes de qualquer ajuste)

Não há tarefa supervisionada, mas a pergunta do objetivo 5 é se a estrutura **generaliza** para conteúdos não vistos (como acontecerá ao aplicar o modelo nos 1,9 M conteúdos). Separamos 20% de `rec_ingles`, estratificado por `faixa_reuso` (semente 42). Vocabulário, LSA, K-Means, NMF e a escolha de k usam só o treino; o conjunto separado é usado uma vez, na seção 8.
""")

code(r"""
en = df[df.rec_ingles].reset_index(drop=True)
i_tr, i_te = train_test_split(np.arange(len(en)), test_size=0.2, random_state=SEED, stratify=en.faixa_reuso)
tr, te = en.iloc[np.sort(i_tr)].reset_index(drop=True), en.iloc[np.sort(i_te)].reset_index(drop=True)
pd.DataFrame({"file_sha": en.file_sha, "conjunto": np.where(en.index.isin(i_te), "avaliacao", "treino")}) \
  .to_parquet(mc.DIR_MINER / "001_particao.parquet", index=False)
print(f"treino {len(tr):,} | avaliação {len(te):,}")
pd.concat([tr.faixa_reuso.value_counts(normalize=True).rename("treino"),
           te.faixa_reuso.value_counts(normalize=True).rename("avaliação")], axis=1).round(3)
""")

md(r"""
## 4. Representação: TF-IDF e LSA (só no treino)

| Parâmetro | Valor | Por quê (dec. 009) |
| --- | --- | --- |
| `stop_words` | inglês (sklearn) | remove palavras funcionais |
| `ngram_range` | (1, 2) | termos compostos do domínio (`unit test`, `pull request`, `code review`) |
| `min_df` | 5 | descarta nomes próprios e erros raros, que não definem tipos |
| `max_df` | 0,5 | descarta termos presentes em mais da metade das skills (`skill`, `use`, `agent`), que não discriminam |
| `sublinear_tf` | True | 1 + log(tf): uma skill longa que repete "test" 80 vezes não domina |
| `max_features` | 40.000 | limite de memória para o conjunto completo; corte pelos mais frequentes |
| LSA | 100 componentes + L2 | K-Means usa distância euclidiana; em LSA normalizada ela equivale ao cosseno |
""")

code(r"""
vec, X_tr = mc.ajustar_tfidf(tr.texto_limpo)
X_te = vec.transform(te.texto_limpo)
vocab = vec.get_feature_names_out()
svd, Z_tr = mc.ajustar_lsa(X_tr)
Z_te = normalize(svd.transform(X_te))
print(f"vocabulário: {len(vocab):,} termos | X_tr {X_tr.shape} | densidade {X_tr.nnz / np.prod(X_tr.shape):.4f}")
print(f"variância explicada pela LSA-100: {svd.explained_variance_ratio_.sum():.1%}")
_df_doc = tr.texto_limpo.str.split().apply(set)
_cand = ["skill", "use", "when", "agent", "code", "file", "user", "test", "data", "api"]
print("fração de documentos com o termo (fora do vocabulário se > 0,5):",
      {t: round(_df_doc.apply(lambda s: t in s).mean(), 2) for t in _cand})
""")

md(r"""
## 5. Referência nula para a coerência (H1)

**Coerência NPMI**: para os 10 termos principais de um grupo, mede quanto cada par aparece junto nos mesmos documentos além do esperado pelo acaso (−1 nunca juntos, 0 independentes, 1 sempre juntos). É calculada da mesma forma para K-Means e NMF, o que permite comparar as abordagens. Pares em que um termo contém o outro (`unit` / `unit test`) são excluídos.

**Referência:** 200 conjuntos de 10 termos sorteados do vocabulário com probabilidade proporcional à frequência documental (semente 42). H1 é confirmada se a coerência média dos grupos superar o percentil 95 dessa referência.
""")

code(r"""
coer = mc.Coerencia(X_tr, vocab)
nula = coer.referencia_nula(vocab)
P95_NULA = np.percentile(nula, 95)
print(f"NPMI de conjuntos sorteados: média {nula.mean():.3f} | p95 {P95_NULA:.3f} | máx {nula.max():.3f}")
""")

md(r"""
## 6. Varredura de k nas duas abordagens

Para cada k e cada abordagem: coerência NPMI média (e mínima) dos grupos, silhueta (cosseno, no espaço LSA; para a NMF, do tópico dominante), estabilidade (ARI médio entre 5 ajustes em subamostras de 90% do treino, sementes 0–4) e número de grupos em que o maior dono tem ≥ 30% dos membros. Esta célula é a mais demorada (≈ 15–25 min, por causa da NMF).
""")

code(r"""
def metricas_grupos(rot, termos):
    coh = [coer.npmi(termos[g][:mc.N_TERMOS_COERENCIA]) for g in sorted(termos)]
    conc = mc.concentracao_por_dono(tr.assign(g=rot), "g")
    return {"npmi_medio": np.mean(coh), "npmi_min": np.min(coh),
            "n_grupos_dono30": int((conc.frac_maior_dono >= LIMIAR_DONO).sum()),
            "maior_grupo_frac": conc.n.max() / len(rot), "menor_grupo": int(conc.n.min())}

linhas, modelos_A, modelos_B = [], {}, {}
for k in KS:
    t = time.time()
    km = mc.ajustar_kmeans(Z_tr, k); modelos_A[k] = km
    rot = km.labels_
    estab = mc.estabilidade(lambda idx, s: KMeans(k, n_init=mc.KMEANS_N_INIT, random_state=s).fit(Z_tr[idx]).predict(Z_tr), len(tr))
    linhas.append({"abordagem": "A_kmeans", "k": k, "silhueta": silhouette_score(Z_tr, rot, metric="cosine"),
                   "estabilidade_ari": estab, **metricas_grupos(rot, mc.termos_por_grupo(X_tr, rot, vocab))})
    nmf = nmf_fit(X_tr, k); modelos_B[k] = nmf
    W = nmf.transform(X_tr); rotB = W.argmax(1)
    estabB = mc.estabilidade(lambda idx, s: nmf_fit(X_tr[idx], k, s).transform(X_tr).argmax(1), len(tr))
    linhas.append({"abordagem": "B_nmf", "k": k, "silhueta": silhouette_score(Z_tr, rotB, metric="cosine"),
                   "estabilidade_ari": estabB, **metricas_grupos(rotB, mc.termos_por_topico(nmf, vocab)),
                   "nmf_iter": nmf.n_iter_})
    print(f"k={k:>2}  {time.time() - t:5.0f}s")
metricas_k = pd.DataFrame(linhas)
metricas_k.to_csv(mc.DIR_MINER / "001_metricas_por_k.csv", index=False)
print("ajustes NMF sem convergência (k, semente, n_docs):", avisos_convergencia or "nenhum")
metricas_k.round(3)
""")

code(r"""
fig, ax = plt.subplots(1, 3, figsize=(13, 3.6))
for nome, sub in metricas_k.groupby("abordagem"):
    ax[0].plot(sub.k, sub.npmi_medio, "o-", label=nome)
    ax[1].plot(sub.k, sub.estabilidade_ari, "o-", label=nome)
    ax[2].plot(sub.k, sub.silhueta, "o-", label=nome)
ax[0].axhline(P95_NULA, ls="--", c="grey", lw=1, label="p95 referência nula")
ax[1].axhline(LIMIAR_ESTAB, ls="--", c="grey", lw=1)
for a, t in zip(ax, ["coerência NPMI média", "estabilidade (ARI entre subamostras)", "silhueta (cosseno, LSA)"]):
    a.set_title(t, fontsize=10); a.set_xlabel("k"); a.set_xticks(KS)
ax[0].legend(fontsize=8)
plt.tight_layout(); plt.savefig(mc.DIR_FIG / "001_metricas_por_k.png", bbox_inches="tight"); plt.show()
""")

md(r"""
### 6.1 Aplicação da regra de escolha de k (fixada no plano)

Entre os k com estabilidade ≥ 0,6, o de maior coerência NPMI média; empate (diferença < 0,01) → menor k. Se nenhum k atingir 0,6, o mais estável. A regra é aplicada separadamente em cada abordagem.
""")

code(r"""
def escolher_k(sub):
    ok = sub[sub.estabilidade_ari >= LIMIAR_ESTAB]
    if ok.empty:
        return int(sub.loc[sub.estabilidade_ari.idxmax(), "k"]), "nenhum k estável; escolhido o mais estável"
    melhor = ok.npmi_medio.max()
    return int(ok[ok.npmi_medio >= melhor - 0.01].k.min()), f"{len(ok)} k estáveis; maior NPMI {melhor:.3f}"
escolha = {ab: escolher_k(sub) for ab, sub in metricas_k.groupby("abordagem")}
K_A, K_B = escolha["A_kmeans"][0], escolha["B_nmf"][0]
for ab, (k, m) in escolha.items():
    print(f"{ab}: k = {k}  ({m})")
metricas_k[["abordagem", "k", "estabilidade_ari", "npmi_medio"]].assign(estavel=lambda t: t.estabilidade_ari >= LIMIAR_ESTAB).round(4)
""")

md(interp("varredura"))

md(r"""
## 7. Modelos finais e descrição dos grupos

Para cada grupo/tópico: tamanho no treino, 12 termos de maior peso, coerência NPMI, número de donos, participação do maior dono e número efetivo de donos (1/HHI; um grupo com 400 membros e 3 donos efetivos é um template, não um tema). Para a NMF, o "membro" é o conteúdo cujo tópico dominante é aquele; também medimos quanto os conteúdos são mistos (peso do tópico dominante / soma dos pesos).
""")

code(r"""
kmA = modelos_A[K_A]; rotA_tr = kmA.labels_
nmfB = modelos_B[K_B]; W_tr = nmfB.transform(X_tr); rotB_tr = W_tr.argmax(1)
termosA = mc.termos_por_grupo(X_tr, rotA_tr, vocab)
termosB = mc.termos_por_topico(nmfB, vocab)

def perfil(rot, termos, prefixo):
    conc = mc.concentracao_por_dono(tr.assign(g=rot), "g").set_index("g")
    extra = tr.assign(g=rot).groupby("g").agg(frac_catalogo=("rep_repo_catalogo", "mean"),
                                                frac_gerador_massivo=("rep_repo_gerador_massivo", "mean"))
    p = conc.join(extra)
    p["npmi"] = [coer.npmi(termos[g][:mc.N_TERMOS_COERENCIA]) for g in p.index]
    p["termos"] = [", ".join(termos[g]) for g in p.index]
    p.index = [f"{prefixo}{g:02d}" for g in p.index]
    return p.sort_values("n", ascending=False)

perfA = perfil(rotA_tr, termosA, "A"); perfB = perfil(rotB_tr, termosB, "B")
share = W_tr.max(1) / np.clip(W_tr.sum(1), 1e-12, None)
print(f"A: k={K_A} | B: k={K_B} | NMF: conteúdos com tópico dominante < 50% do peso: {(share < 0.5).mean():.1%}; sem peso algum: {(W_tr.sum(1) == 0).sum()}")
perfA.round(3)
""")

code(r"""
perfB.round(3)
""")

md(r"""
### 7.1 Comparação A × B

Se os temas são propriedade dos dados, as duas partições devem concordar bem acima do acaso (H2: NMI ≥ 0,4 e a maioria dos grupos de A com ≥ 50% dos membros num mesmo tópico de B). Comparamos no k escolhido para cada abordagem e também com ambos no mesmo k (K_A), para separar o efeito de "k diferente" do efeito de "algoritmo diferente".
""")

code(r"""
rotB_mesmo_k = modelos_B[K_A].transform(X_tr).argmax(1)
comp = pd.DataFrame([
    {"comparação": f"A(k={K_A}) × B(k={K_B})", "NMI": normalized_mutual_info_score(rotA_tr, rotB_tr), "ARI": adjusted_rand_score(rotA_tr, rotB_tr)},
    {"comparação": f"A(k={K_A}) × B(k={K_A})", "NMI": normalized_mutual_info_score(rotA_tr, rotB_mesmo_k), "ARI": adjusted_rand_score(rotA_tr, rotB_mesmo_k)},
])
display(comp.round(3))
ct = pd.crosstab(pd.Series([f"A{g:02d}" for g in rotA_tr], name="grupo_A"), pd.Series([f"B{g:02d}" for g in rotB_tr], name="topico_B"))
corresp = pd.DataFrame({"n": ct.sum(axis=1), "topico_B_principal": ct.idxmax(axis=1), "frac": (ct.max(axis=1) / ct.sum(axis=1))})
corresp["B_termos"] = corresp.topico_B_principal.map(perfB.termos.str.split(", ").str[:5].str.join(", "))
print(f"grupos de A com ≥ 50% num tópico de B: {(corresp.frac >= 0.5).sum()} de {len(corresp)}")
corresp.sort_values("n", ascending=False).round(2)
""")

md(r"""
### 7.1b Coerência sem os tópicos de template (pós-hoc, **exploratória**)

Hipótese surgida **depois** de ver a tabela da NMF: a vantagem de coerência da NMF vem de tópicos pequenos que capturam um único template (maior dono ≥ 30% ou ≥ 50% de conteúdos de geradores em lote): frases de boilerplate repetidas coocorrem quase sempre, o que eleva a NPMI sem indicar tema de ES. Recalculamos a coerência média excluindo esses grupos/tópicos nas duas abordagens. Não é confirmatório.
""")

code(r"""
def coer_sem_template(perf):
    tpl = (perf.frac_maior_dono >= LIMIAR_DONO) | (perf.frac_gerador_massivo >= 0.5)
    return pd.Series({"grupos": len(perf), "grupos_template": int(tpl.sum()),
                      "frac_conteudos_em_template": perf.n[tpl].sum() / perf.n.sum(),
                      "npmi_todos": perf.npmi.mean(), "npmi_sem_template": perf.npmi[~tpl].mean(),
                      "template": ", ".join(perf.index[tpl])})
pd.DataFrame({f"A (k={K_A})": coer_sem_template(perfA), f"B (k={K_B})": coer_sem_template(perfB)}).T
""")

md(interp("posthoc"))

md(r"""
### 7.2 Exemplos por grupo (abordagem A)

Para cada grupo, os 6 conteúdos mais próximos do centróide, **no máximo um por dono** (para não ler o mesmo template seis vezes), com `name` e o início da `description`. É a leitura que sustenta os rótulos provisórios da seção 7.3.
""")

code(r"""
dist = kmA.transform(Z_tr)
ex = []
for g in range(K_A):
    idx = np.where(rotA_tr == g)[0]
    ordem = idx[np.argsort(dist[idx, g])]
    vistos = set()
    for i in ordem:
        if tr.owner.iat[i] in vistos:
            continue
        vistos.add(tr.owner.iat[i])
        ex.append({"grupo": f"A{g:02d}", "name": tr.name.iat[i], "owner": tr.owner.iat[i],
                   "description": str(tr.description.iat[i])[:110], "file_sha": tr.file_sha.iat[i]})
        if len(vistos) == 6:
            break
exemplos = pd.DataFrame(ex)
exemplos.to_csv(mc.DIR_MINER / "001_exemplos_A.csv", index=False)
with pd.option_context("display.max_rows", 200):
    display(exemplos.drop(columns="file_sha"))
""")

md(r"""
### 7.3 Rótulos descritivos provisórios

Rótulos dados pela mineração a partir dos termos (7) e dos exemplos (7.2). **Não são categorias da taxonomia**; servem para a dupla discutir o esquema de codificação. Grupos com maior dono ≥ 30% recebem a marca `[dono]`.
""")

code(r"""
ROTULOS_A = __ROTULOS_A__
ROTULOS_B = __ROTULOS_B__
perfA["rotulo_provisorio"] = [ROTULOS_A.get(g, g) for g in perfA.index]
perfB["rotulo_provisorio"] = [ROTULOS_B.get(g, g) for g in perfB.index]
for p in (perfA, perfB):
    p["frac_treino"] = p.n / p.n.sum()
    p.loc[p.frac_maior_dono >= LIMIAR_DONO, "rotulo_provisorio"] += " [dono]"
perfA.to_csv(mc.DIR_MINER / "001_perfil_grupos_A.csv", index_label="grupo")
perfB.to_csv(mc.DIR_MINER / "001_perfil_topicos_B.csv", index_label="topico")
corresp.assign(rotulo_A=corresp.index.map(ROTULOS_A), rotulo_B=corresp.topico_B_principal.map(ROTULOS_B)) \
       .to_csv(mc.DIR_MINER / "001_correspondencia_A_B.csv", index_label="grupo_A")
fig, ax = plt.subplots(figsize=(8, 0.32 * K_A + 1))
s = perfA.sort_values("n")
ax.barh([f"{i} {r}" for i, r in zip(s.index, s.rotulo_provisorio)], s.frac_treino, color="#4c72b0")
ax.set_xlabel("fração dos conteúdos (treino, inglês)"); ax.set_title(f"Abordagem A, k={K_A}: tamanho dos grupos", fontsize=10)
plt.tight_layout(); plt.savefig(mc.DIR_FIG / "001_tamanho_grupos_A.png", bbox_inches="tight"); plt.show()
perfA[["rotulo_provisorio", "n", "frac_treino", "n_donos", "maior_dono", "frac_maior_dono", "donos_efetivos", "frac_catalogo", "frac_gerador_massivo", "npmi"]].round(3)
""")

md(interp("grupos"))

md(r"""
### 7.4 Visão fina (exploratória): abordagem A com k = 20

k = 8 é o que a regra do plano escolhe, mas é grosso para construir um esquema de codificação: áreas como testes, segurança e revisão de código ficam diluídas em grupos maiores. Mostramos a partição de K-Means com k = 20 (já ajustada na varredura) **como material de leitura para a dupla, não como resultado confirmatório**: sua estabilidade entre subamostras foi 0,54, abaixo do limiar 0,6, então as fronteiras entre grupos vizinhos mudam com os dados. Para cada grupo fino: termos, tamanho, concentração por dono, grupo de k = 8 que o contém e 4 exemplos (um por dono, mais próximos do centróide).
""")

code(r"""
ROTULOS_F = __ROTULOS_F__
kmF = modelos_A[20]; rotF = kmF.labels_; distF = kmF.transform(Z_tr)
termosF = mc.termos_por_grupo(X_tr, rotF, vocab, 10)
concF = mc.concentracao_por_dono(tr.assign(g=rotF), "g").set_index("g")
linhas = []
for g in concF.index:
    idx = np.where(rotF == g)[0]
    pai = pd.Series(rotA_tr[idx]).value_counts(normalize=True)
    ordem = tr.iloc[idx[np.argsort(distF[idx, g])]].drop_duplicates("owner")
    linhas.append({"grupo_fino": f"F{g:02d}", "rotulo_provisorio": ROTULOS_F.get(f"F{g:02d}", ""), "n": concF.n[g],
                   "frac_treino": concF.n[g] / len(tr), "frac_maior_dono": concF.frac_maior_dono[g],
                   "grupo_A_pai": f"A{pai.index[0]:02d} ({pai.iloc[0]:.0%})", "termos": ", ".join(termosF[g]),
                   "exemplos": "; ".join(ordem.name.astype(str).head(4))})
fina = pd.DataFrame(linhas).sort_values("n", ascending=False)
fina.to_csv(mc.DIR_MINER / "001_visao_fina_A20.csv", index=False)
with pd.option_context("display.max_colwidth", 90):
    display(fina.round(3))
""")

md(interp("fina"))

md(r"""
## 8. Avaliação no conjunto separado (uso único)

Os modelos ajustados no treino são aplicados aos 20% separados. Se a estrutura generaliza, a silhueta, a coerência (agora com coocorrências contadas só no conjunto separado) e as proporções dos grupos devem ficar próximas das do treino (plano: diferença ≤ 0,02 na silhueta e ≤ 0,03 na NPMI).
""")

code(r"""
rotA_te = kmA.predict(Z_te); rotB_te = nmfB.transform(X_te).argmax(1)
coer_te = mc.Coerencia(X_te, vocab)
aval = pd.DataFrame([
    {"abordagem": "A_kmeans", "conjunto": "treino", "silhueta": silhouette_score(Z_tr, rotA_tr, metric="cosine"),
     "npmi_medio": np.mean([coer.npmi(termosA[g][:10]) for g in termosA])},
    {"abordagem": "A_kmeans", "conjunto": "avaliação", "silhueta": silhouette_score(Z_te, rotA_te, metric="cosine"),
     "npmi_medio": np.nanmean([coer_te.npmi(termosA[g][:10]) for g in termosA])},
    {"abordagem": "B_nmf", "conjunto": "treino", "silhueta": silhouette_score(Z_tr, rotB_tr, metric="cosine"),
     "npmi_medio": np.mean([coer.npmi(termosB[g][:10]) for g in termosB])},
    {"abordagem": "B_nmf", "conjunto": "avaliação", "silhueta": silhouette_score(Z_te, rotB_te, metric="cosine"),
     "npmi_medio": np.nanmean([coer_te.npmi(termosB[g][:10]) for g in termosB])},
])
aval.to_csv(mc.DIR_MINER / "001_avaliacao_separada.csv", index=False)
display(aval.round(3))
prop = pd.DataFrame({"treino": pd.Series(rotA_tr).value_counts(normalize=True),
                     "avaliação": pd.Series(rotA_te).value_counts(normalize=True)}).fillna(0)
prop.index = [f"A{g:02d}" for g in prop.index]
print(f"A: maior diferença absoluta de proporção entre treino e avaliação: {(prop.treino - prop['avaliação']).abs().max():.3f}")
""")

md(interp("avaliacao"))

md(r"""
## 9. Sensibilidade e confundidores (abordagem A, k = K_A)

Cada linha reajusta parte do processo sob um recorte e compara a partição resultante com a principal pela ARI, **nos mesmos documentos do treino** (H5: ARI ≥ 0,3 sustenta; < 0,15 refuta). O vocabulário TF-IDF é mantido; LSA e K-Means são reajustados no recorte, e o modelo reajustado rotula todo o treino.

1. **Teto de 3 conteúdos por dono** (sorteio, semente 42): controla os megadonos.
2. **`rec_sem_catalogo_e_massivo`**: sem catálogos nem geradores em lote.
3. **Representação curta** (`name` + `description`, TF-IDF próprio): é mais barata no conjunto completo; muda o resultado?
4. **Mesmo pipeline, outra semente** (0): referência do quanto a ARI varia só pelo acaso.
5. **Trabalho anterior** (`dados_derivados/tabela_analitica.parquet`, K-Means k=20 sobre LSA-150): só como referência.
""")

code(r"""
def reajusta_A(mascara, seed=SEED):
    svd_r = TruncatedSVD(mc.N_COMP_LSA, random_state=seed).fit(X_tr[mascara])
    Zr = normalize(svd_r.transform(X_tr))
    return KMeans(K_A, n_init=mc.KMEANS_N_INIT, random_state=seed).fit(Zr[mascara]).predict(Zr)

rng_cap = tr.groupby("owner", group_keys=False).apply(lambda g: g.sample(min(len(g), 3), random_state=SEED), include_groups=False).index
m_cap = tr.index.isin(rng_cap)
m_semcat = tr.rec_sem_catalogo_e_massivo.to_numpy()
sens = []
for nome, m in [("teto 3 por dono", m_cap), ("rec_sem_catalogo_e_massivo", m_semcat)]:
    r = reajusta_A(m)
    sens.append({"variação": nome, "docs_no_ajuste": int(m.sum()), "ARI_vs_principal": adjusted_rand_score(rotA_tr, r),
                 "NMI_vs_principal": normalized_mutual_info_score(rotA_tr, r)})
r = reajusta_A(np.ones(len(tr), bool), seed=0)
sens.append({"variação": "outra semente (0), tudo igual", "docs_no_ajuste": len(tr), "ARI_vs_principal": adjusted_rand_score(rotA_tr, r),
             "NMI_vs_principal": normalized_mutual_info_score(rotA_tr, r)})
curto = (tr.name.fillna("") + ". " + tr.description.fillna("")).str.lower()
_, Xc = mc.ajustar_tfidf(curto)
_, Zc = mc.ajustar_lsa(Xc)
rc = mc.ajustar_kmeans(Zc, K_A).labels_
sens.append({"variação": "representação curta (name + description)", "docs_no_ajuste": len(tr),
             "ARI_vs_principal": adjusted_rand_score(rotA_tr, rc), "NMI_vs_principal": normalized_mutual_info_score(rotA_tr, rc)})
ant = pd.read_parquet(RAIZ / "dados_derivados" / "tabela_analitica.parquet", columns=["file_sha", "grupo"])
j = tr[["file_sha"]].assign(g=rotA_tr).merge(ant, on="file_sha")
sens.append({"variação": "trabalho anterior (k=20, LSA-150; documentos em comum)", "docs_no_ajuste": len(j),
             "ARI_vs_principal": adjusted_rand_score(j.g, j.grupo), "NMI_vs_principal": normalized_mutual_info_score(j.g, j.grupo)})
sens = pd.DataFrame(sens)
sens.to_csv(mc.DIR_MINER / "001_sensibilidade.csv", index=False)
sens.round(3)
""")

md(r"""
### 9.1 Composição dos grupos por recorte (sem reajuste)

A partição principal aplicada a todos os conteúdos em inglês (treino + avaliação): a proporção de cada grupo muda quando se removem catálogos e geradores, ou quando se fica só com o recorte estrito à especificação (`SKILL.md` exato em pasta canônica)? Uma diferença grande indica que o grupo depende de um tipo de repositório.
""")

code(r"""
en["grupo_A"] = [f"A{g:02d}" for g in kmA.predict(normalize(svd.transform(vec.transform(en.texto_limpo))))]
en["topico_B"] = [f"B{g:02d}" for g in nmfB.transform(vec.transform(en.texto_limpo)).argmax(1)]
rec = pd.DataFrame({
    "rec_ingles (todos)": en.grupo_A.value_counts(normalize=True),
    "rec_sem_catalogo": en[en.rec_sem_catalogo].grupo_A.value_counts(normalize=True),
    "rec_sem_catalogo_e_massivo": en[en.rec_sem_catalogo_e_massivo].grupo_A.value_counts(normalize=True),
    "rec_estrito_spec": en[en.rec_estrito_spec].grupo_A.value_counts(normalize=True),
    "teto 1 por dono": en.drop_duplicates("owner").grupo_A.value_counts(normalize=True),
}).fillna(0)
rec.insert(0, "rotulo", rec.index.map(ROTULOS_A))
rec["max_desvio"] = rec.iloc[:, 2:].sub(rec["rec_ingles (todos)"], axis=0).abs().max(axis=1)
rec.to_csv(mc.DIR_MINER / "001_grupos_por_recorte.csv", index_label="grupo_A")
print("n por recorte:", {c: int(n) for c, n in [("todos", len(en)), ("sem_catalogo", en.rec_sem_catalogo.sum()),
      ("sem_cat_massivo", en.rec_sem_catalogo_e_massivo.sum()), ("estrito", en.rec_estrito_spec.sum()), ("1/dono", en.owner.nunique())]})
rec.sort_values("rec_ingles (todos)", ascending=False).round(3)
""")

md(interp("sensibilidade"))

md(r"""
## 10. Cruzamento leve com reuso e localização (objetivos 3/4, exploratório)

- **Reuso por terceiros fora de catálogo** = `n_donos_fora_catalogo ≥ 2` (medida recomendada no handoff; o reuso bruto é inflado por catálogos). Taxa por grupo com IC de Wilson 95%.
- **Classe de localização** (`canonical`, `skills-dir`, `other`).
- Dois testes qui-quadrado globais, com Bonferroni (α = 0,025 cada). Sem hipótese direcional pré-registrada: qualquer leitura de "qual grupo é mais reutilizado" é **exploratória**.
- Base: todos os conteúdos em inglês (treino + avaliação), partição A.
""")

code(r"""
taxa = en.groupby("grupo_A").agg(n=("file_sha", "size"), reusados=("reuso_por_terceiros_fora_catalogo", "sum"),
                                  frac_canonical=("location_class", lambda s: (s == "canonical").mean()),
                                  frac_other=("location_class", lambda s: (s == "other").mean()),
                                  mediana_palavras=("n_palavras_corpo", "median"))
taxa["taxa_reuso"] = taxa.reusados / taxa.n
taxa[["ic_inf", "ic_sup"]] = [mc.wilson(int(r.reusados), int(r.n)) for r in taxa.itertuples()]
taxa.insert(0, "rotulo", taxa.index.map(ROTULOS_A))
chi_reuso = chi2_contingency(pd.crosstab(en.grupo_A, en.reuso_por_terceiros_fora_catalogo))
chi_loc = chi2_contingency(pd.crosstab(en.grupo_A, en.location_class))
testes = pd.DataFrame([
    {"teste": "grupo × reuso fora de catálogo", "chi2": chi_reuso[0], "gl": chi_reuso[2], "p": chi_reuso[1]},
    {"teste": "grupo × classe de localização", "chi2": chi_loc[0], "gl": chi_loc[2], "p": chi_loc[1]},
]).assign(significativo_bonferroni=lambda t: t.p < 0.025)
testes["p"] = testes.p.map("{:.2e}".format)
n_ = len(en)
testes["V_de_Cramer"] = [np.sqrt(chi_reuso[0] / (n_ * 1)), np.sqrt(chi_loc[0] / (n_ * 2))]
taxa.to_csv(mc.DIR_MINER / "001_reuso_localizacao_por_grupo.csv", index_label="grupo_A")
print(f"taxa global de reuso fora de catálogo (inglês): {en.reuso_por_terceiros_fora_catalogo.mean():.3f}")
display(testes.round(4))
taxa.sort_values("taxa_reuso", ascending=False).round(3)
""")

code(r"""
fig, ax = plt.subplots(figsize=(8, 0.32 * K_A + 1))
s = taxa.sort_values("taxa_reuso")
ax.errorbar(s.taxa_reuso, range(len(s)), xerr=[s.taxa_reuso - s.ic_inf, s.ic_sup - s.taxa_reuso], fmt="o", color="#4c72b0", capsize=2)
ax.set_yticks(range(len(s))); ax.set_yticklabels([f"{i} {r}" for i, r in zip(s.index, s.rotulo)], fontsize=8)
ax.axvline(en.reuso_por_terceiros_fora_catalogo.mean(), ls="--", c="grey", lw=1)
ax.set_xlabel("fração com ≥ 2 donos fora de catálogos (IC Wilson 95%)")
plt.tight_layout(); plt.savefig(mc.DIR_FIG / "001_reuso_por_grupo.png", bbox_inches="tight"); plt.show()
""")

md(interp("cruzamento"))

md(r"""
## 11. Fora da representação e ligação com a amostra de anotação

- Os conteúdos **não ingleses** não recebem grupo nesta rodada. Descrevemos quantos são, de que idiomas e quanto se concentram em poucos donos (opção (c) de P2, sem decidir P2).
- Mostramos onde caem os 200 itens principais da **amostra de anotação** (`amostra_anotacao.parquet`, `selecionada = True`: piloto + principal), para que a dupla possa depois comparar sua codificação com os grupos. A amostra é estratificada com pesos; as contagens abaixo não são proporções da população.
""")

code(r"""
fora = df[~df.rec_ingles]
cont_dono = fora.owner.value_counts()
print(f"não ingleses na população: {len(fora):,} | donos: {cont_dono.size:,} | 10 maiores donos somam {cont_dono.head(10).sum()} ({cont_dono.head(10).sum() / len(fora):.1%})")
display(fora.idioma.value_counts().head(10).rename("conteúdos").to_frame().T)
am = pd.read_parquet(RAIZ / "data" / "analitico" / "amostra_anotacao.parquet")
""")

code(r"""
am_p = am[am.selecionada]   # 200 selecionados (piloto + principal); a reserva fica de fora
am_g = am_p.merge(en[["file_sha", "grupo_A"]], on="file_sha", how="left")
print(f"itens considerados: {len(am_p)} | com grupo A (inglês): {am_g.grupo_A.notna().sum()}")
dist_am = am_g.grupo_A.value_counts().rename("itens_amostra").to_frame()
dist_am["rotulo"] = dist_am.index.map(ROTULOS_A)
dist_am["frac_populacao_en"] = dist_am.index.map(en.grupo_A.value_counts(normalize=True))
grupos_sem_item = sorted(set(ROTULOS_A) - set(dist_am.index))
print("grupos A sem nenhum item na amostra de anotação:", grupos_sem_item or "nenhum")
dist_am
""")

md(r"""
## 12. Saídas

`data/intermediario/mineracao/001_atribuicoes.parquet`: uma linha por conteúdo da população principal (11.098), com `conjunto` (treino / avaliação / fora: não inglês), `grupo_A`, `rotulo_A`, `topico_B`, `rotulo_B`, `peso_topico_B` (fração do peso no tópico dominante) e `dist_centroide_A`. Não inglês tem grupo nulo.
""")

code(r"""
Xe = vec.transform(en.texto_limpo); Ze = normalize(svd.transform(Xe)); We = nmfB.transform(Xe)
atr = en[["file_sha", "grupo_A", "topico_B"]].copy()
atr["conjunto"] = np.where(en.file_sha.isin(te.file_sha), "avaliacao", "treino")
atr["rotulo_A"] = atr.grupo_A.map(ROTULOS_A); atr["rotulo_B"] = atr.topico_B.map(ROTULOS_B)
atr["peso_topico_B"] = We.max(1) / np.clip(We.sum(1), 1e-12, None)
atr["dist_centroide_A"] = kmA.transform(Ze).min(1)
atr = df[["file_sha", "idioma"]].merge(atr, on="file_sha", how="left")
atr["conjunto"] = atr.conjunto.fillna("fora_nao_ingles")
atr.to_parquet(mc.DIR_MINER / "001_atribuicoes.parquet", index=False)
print(atr.conjunto.value_counts().to_dict(), "| linhas:", len(atr), "| file_sha único:", atr.file_sha.is_unique)
print(f"tempo total: {(time.time() - T0) / 60:.1f} min")
""")

md(interp("sintese"))

nb = nbf.v4.new_notebook()
nb.cells = C
nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3 (ipykernel)", "language": "python"}
nb.metadata["language_info"] = {"name": "python"}
rot = json.loads((Path(__file__).parent / "001_rotulos.json").read_text(encoding="utf-8")) \
    if (Path(__file__).parent / "001_rotulos.json").exists() else {"A": {}, "B": {}}
for c in nb.cells:
    if c.cell_type == "code":
        c.source = c.source.replace("__ROTULOS_F__", "{\n" + "".join(f"    {k!r}: {v!r},\n" for k, v in rot.get("F", {}).items()) + "}")
        c.source = c.source.replace("__ROTULOS_A__", "{\n" + "".join(f"    {k!r}: {v!r},\n" for k, v in rot["A"].items()) + "}") \
                           .replace("__ROTULOS_B__", "{\n" + "".join(f"    {k!r}: {v!r},\n" for k, v in rot["B"].items()) + "}")
SAIDA.parent.mkdir(parents=True, exist_ok=True)
nbf.write(nb, SAIDA)
print("escrito", SAIDA, len(C), "células")
