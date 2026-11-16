"""Gera codigo/notebooks/005_guardrails_topicos.ipynb (rodada 005, RQ5: tipos de guardrail).

Uso (na raiz do repositório):
  python codigo/notebooks/geradores/gerar_005.py
  PYTHONIOENCODING=utf-8 python -m jupyter nbconvert --to notebook --execute --inplace \
      --ExecutePreprocessor.timeout=3600 codigo/notebooks/005_guardrails_topicos.ipynb
Regerar SOBRESCREVE as saídas do notebook. Embeddings e projeções UMAP ficam em cache
(data/intermediario/mineracao/005_embeddings.npy e 005_cache/); apague para recalcular.
Rótulos provisórios dos tópicos: codigo/notebooks/geradores/005_rotulos.json (escritos pelo
Minerador depois da leitura dos termos e exemplos da 1.ª execução; ausentes = 3 primeiros termos).
"""
from pathlib import Path

import nbformat as nbf

C = []
md = lambda s: C.append(nbf.v4.new_markdown_cell(s.strip()))
code = lambda s: C.append(nbf.v4.new_code_cell(s.strip()))

# =====================================================================================
md(r"""
# Rodada 005 — Tipos de guardrail por modelagem de tópicos (RQ5)

**Pergunta.** Que tipos de *guardrail* (restrições impostas ao agente) aparecem nas agent skills, e como se distribuem por grupo de propósito (k = 8), áreas do SWEBOK e reuso (1 dono vs. 2+)?

- Plano: `docs/02-mineracao/005-plano.md` (escrito antes desta execução). Decisões: 020 (guardrails e tópicos; libera embeddings só nesta rodada), 021 (extração), 012 (complexidade mínima), 011 (conjunto separado), 013 (1 por dono), 014 (critério de relação), 017 (dicionário SWEBOK), **022** (corpus, representação, algoritmos), **023** (atribuição às skills e cruzamentos).
- Entradas: `data/analitico/guardrails_trechos.parquet`, `guardrails_por_skill.parquet`, `populacao_principal.parquet`, `data/intermediario/mineracao/001_atribuicoes.parquet` (grupo k = 8 e conjunto treino/avaliação), `004_areas_por_skill.parquet` (menção às áreas do SWEBOK).
- **Abordagem A (principal): BERTopic** = embeddings de sentença → UMAP → HDBSCAN → c-TF-IDF → redução de tópicos → atribuição do ruído.
- **Abordagem B (comparação): LDA** sobre contagem de palavras.

O notebook é também material didático: antes de cada passo há uma explicação do que ele faz e do papel de cada hiperparâmetro.
""")

code(r"""
import sys, os, gc, json, time, warnings
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from pathlib import Path
from importlib.metadata import version
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from IPython.display import Image, display

RAIZ = Path.cwd().resolve()
while not (RAIZ / "codigo" / "scripts").exists():
    RAIZ = RAIZ.parent
sys.path.insert(0, str(RAIZ / "codigo" / "scripts"))
import mineracao_comum as mc
import topicos_comum as tc

from sentence_transformers import SentenceTransformer
from umap import UMAP
from hdbscan import HDBSCAN
from bertopic import BERTopic
from sklearn.decomposition import LatentDirichletAllocation
from sklearn.metrics import adjusted_rand_score as ARI, normalized_mutual_info_score as NMI

for p in ["bertopic", "sentence-transformers", "umap-learn", "hdbscan", "gensim", "scikit-learn", "torch", "numpy"]:
    print(f"{p:22s} {version(p)}")

SEED = tc.SEED                                    # 42
MODELO = "sentence-transformers/all-MiniLM-L6-v2"
UMAP_PARAMS = dict(n_neighbors=15, n_components=5, min_dist=0.0, metric="cosine", random_state=SEED)
MIN_SAMPLES = 10
GRADE_MCS = [15, 30, 60, 120]
GRADE_NN = [15, 30]
GRADE_N = [10, 15, 20, 25, 30]                    # alvo da redução (A)
GRADE_K = [5, 10, 15, 20, 25, 30]                 # nº de tópicos do LDA (B)
SEMENTES = [42, 43, 44]
MIN_TOPICOS_BRUTOS = 30
EMPATE = 0.01
DIR_CACHE = mc.DIR_MINER / "005_cache"; DIR_CACHE.mkdir(exist_ok=True)
FIG = mc.DIR_FIG
NOME = {"A00": "Negócio, produto e pesquisa", "A01": "Fluxo de trabalho do agente",
        "A02": "Boas práticas, segurança e operação", "A03": "Construção de código e testes",
        "A04": "Ferramentas, APIs, CLI", "A05": "Versionamento (git, PR, release)",
        "A06": "UI e design visual", "A07": "Ciência de dados e domínios científicos"}
GRUPOS = sorted(NOME)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40); pd.set_option("display.max_colwidth", 110)
T0 = time.time()
""")

# =====================================================================================
md(r"""
## 1. Dados e corpus

Cada linha de `guardrails_trechos` é um **trecho** (item de lista, frase ou linha de tabela) extraído de uma skill por regra (dec. 021). Duas fontes: **S** (sob um título restritivo, como *Rules*, *Anti-patterns*) e **I** (começa com um gatilho imperativo: *never, do not, must, always…*); **S+I** tem as duas.

- **Corpus principal** = `fonte ∈ {I, S+I}` e não introdução. A fonte S sozinha teve 52% de precisão na leitura do Engenheiro; I 84%; S+I 10/10.
- **Corpus completo** = todos os trechos (sensibilidade, §9).
- **Documento dos modelos = texto distinto** (`texto_limpo`). Um template repetido em 100 skills entra **uma vez** no ajuste; a prevalência por skill é medida depois (§10).
- **Conjunto separado (dec. 011):** mesma partição treino/avaliação da rodada 001 (por skill). Os modelos são ajustados só nos textos de skills do treino. Textos que **só** aparecem em skills da avaliação ficam guardados até o §8.
""")

code(r"""
tr = pd.read_parquet(mc.DIR_ANALITICO / "guardrails_trechos.parquet")
pop = pd.read_parquet(mc.DIR_ANALITICO / "populacao_principal.parquet",
                      columns=["file_sha", "owner", "faixa_reuso", "n_donos_fora_catalogo", "rec_ingles"])
atr = pd.read_parquet(mc.DIR_MINER / "001_atribuicoes.parquet", columns=["file_sha", "grupo_A", "conjunto"])
tr = tr.merge(pop[["file_sha", "owner"]], on="file_sha", how="left", validate="m:1") \
       .merge(atr, on="file_sha", how="left", validate="m:1")
assert tr.owner.notna().all() and tr.conjunto.isin(["treino", "avaliacao"]).all()
tr["principal"] = tr.fonte.isin(["I", "S+I"]) & ~tr.eh_introducao

def textos(mascara):
    s = tr[mascara]
    treino = np.array(sorted(set(s.loc[s.conjunto == "treino", "texto_limpo"])))
    so_aval = np.array(sorted(set(s.loc[s.conjunto == "avaliacao", "texto_limpo"]) - set(treino)))
    return treino, so_aval

TXT_TR, TXT_AV = textos(tr.principal)
TXT_TR_C, TXT_AV_C = textos(tr.fonte.notna())
TXT_PRINC = set(tr.loc[tr.principal, "texto_limpo"])
resumo = pd.DataFrame([
    dict(corpus="principal", trechos=int(tr.principal.sum()), skills=tr.loc[tr.principal, "file_sha"].nunique(),
         donos=tr.loc[tr.principal, "owner"].nunique(), textos_distintos=len(TXT_PRINC), textos_treino=len(TXT_TR), textos_so_avaliacao=len(TXT_AV)),
    dict(corpus="completo", trechos=len(tr), skills=tr.file_sha.nunique(), donos=tr.owner.nunique(),
         textos_distintos=tr.texto_limpo.nunique(), textos_treino=len(TXT_TR_C), textos_so_avaliacao=len(TXT_AV_C))])
print(resumo.to_string(index=False))
P0 = tr[tr.principal]
print("\npalavras por trecho (principal): mediana", P0.n_palavras.median(), "| p5", P0.n_palavras.quantile(.05), "| p95", P0.n_palavras.quantile(.95))
print("trechos do principal com texto em 2+ donos:", f"{(P0.n_donos_mesmo_texto >= 2).mean():.1%}")
print("maior dono no principal:", P0.owner.value_counts().head(3).to_dict())
""")

# =====================================================================================
md(r"""
## 2. Passo A1 — Embeddings de sentença

Um **embedding** é um vetor de números que representa o significado de um texto: textos de sentido parecido ficam com vetores próximos, mesmo sem palavras em comum ("never force push to main" e "do not rewrite git history" devem ficar perto). Usamos o modelo `all-MiniLM-L6-v2` (rede *transformer* pequena, treinada para similaridade de frases):

- saída: **384 dimensões** por texto; normalizamos para comprimento 1, então o produto interno é o **cosseno** (1 = mesmo sentido, 0 = sem relação);
- o modelo é *uncased* (ignora maiúsculas) e trunca textos acima de 256 *tokens* (só os trechos muito longos; p99 = 48 palavras);
- o modelo é **genérico** (não foi treinado em texto de engenharia de software): limitação.

Os embeddings não dependem de semente. São calculados uma vez para os 48.001 textos distintos do corpus completo e guardados em `005_embeddings.npy`.
""")

code(r"""
TODOS = np.array(sorted(tr.texto_limpo.unique()))
arq_E, arq_T = mc.DIR_MINER / "005_embeddings.npy", mc.DIR_MINER / "005_embeddings_textos.parquet"
if arq_E.exists() and arq_T.exists() and np.array_equal(pd.read_parquet(arq_T).texto.values, TODOS):
    E_ALL = np.load(arq_E); print("embeddings lidos do cache:", E_ALL.shape)
else:
    st = SentenceTransformer(MODELO, device="cpu"); t0 = time.time()
    E_ALL = st.encode(list(TODOS), batch_size=256, normalize_embeddings=True, show_progress_bar=False).astype(np.float32)
    np.save(arq_E, E_ALL); pd.DataFrame({"texto": TODOS}).to_parquet(arq_T, index=False)
    print(f"embeddings calculados: {E_ALL.shape} em {time.time() - t0:.0f} s")
POS = pd.Series(np.arange(len(TODOS)), index=TODOS)
emb = lambda xs: E_ALL[POS.loc[list(xs)].values]
E_TR = emb(TXT_TR)

# exemplo didático: cosseno entre pares
ex = ["never force push to main", "do not rewrite git history on shared branches", "always run the tests before committing", "never commit api keys or secrets"]
st_ex = SentenceTransformer(MODELO, device="cpu")
V = st_ex.encode(ex, normalize_embeddings=True)
print(pd.DataFrame(V @ V.T, index=ex, columns=[e[:20] for e in ex]).round(2))
""")

# =====================================================================================
md(r"""
## 3. Passo A2 — UMAP (redução de dimensão)

Agrupar por densidade em 384 dimensões funciona mal (em dimensão alta todas as distâncias ficam parecidas). O **UMAP** constrói um grafo de vizinhos no espaço original e procura uma posição em poucas dimensões que preserve esse grafo.

| Hiperparâmetro | Valor | Papel |
| --- | --- | --- |
| `n_neighbors` | 15 (sensibilidade 30) | tamanho da vizinhança considerada: pequeno preserva estrutura local (grupos pequenos), grande preserva a forma global |
| `n_components` | 5 | dimensões de saída; 5 é o padrão do BERTopic (suficiente para o HDBSCAN, sem a perda de 2D) |
| `min_dist` | 0,0 | quão juntos os pontos podem ficar; 0 deixa os grupos compactos, o que ajuda o agrupamento por densidade (para visualizar usamos 0,1 em 2D) |
| `metric` | cosseno | a mesma medida de similaridade dos embeddings |
| `random_state` | 42 | o UMAP é estocástico; a semente fixa torna o resultado reproduzível (e o deixa em uma thread) |

As projeções ficam em cache (`005_cache/`), com os parâmetros no nome do arquivo.
""")

code(r"""
def umap_cache(nome, X, **params):
    chave = nome + "_" + "_".join(f"{k}-{v}" for k, v in sorted(params.items()))
    arq = DIR_CACHE / f"{chave}.npy"
    if arq.exists():
        Z = np.load(arq)
        if Z.shape[0] == X.shape[0]:
            return Z
    t0 = time.time(); Z = UMAP(**params).fit_transform(X).astype(np.float32); np.save(arq, Z)
    print(f"  UMAP {chave}: {time.time() - t0:.0f} s")
    return Z

Z = {nn: umap_cache("principal_treino", E_TR, **{**UMAP_PARAMS, "n_neighbors": nn}) for nn in GRADE_NN}
print({k: v.shape for k, v in Z.items()})
""")

# =====================================================================================
md(r"""
## 4. Passo A3 — HDBSCAN (agrupamento por densidade) e escolha de `min_cluster_size`

O **HDBSCAN** procura regiões densas na projeção do UMAP. Diferente do K-Means, (i) não recebe o número de grupos e (ii) pode deixar pontos **sem grupo** (ruído, rótulo −1): textos que não estão em nenhuma região densa.

| Hiperparâmetro | Valor | Papel |
| --- | --- | --- |
| `min_cluster_size` | grade {15, 30, 60, 120} | menor grupo aceito; controla quantos tópicos brutos saem |
| `min_samples` | 10 | quão conservador é o critério de densidade; maior = mais ruído. Fixo para não multiplicar a grade |
| `cluster_selection_method` | `eom` | escolhe os grupos mais "persistentes" da hierarquia (padrão) |

**Critério de escolha (plano):** maior **DBCV** (`relative_validity_`, índice de validade para agrupamento por densidade: compara densidade dentro dos grupos com a separação entre eles; maior = melhor) entre as configurações com `n_neighbors = 15` e **≥ 30 tópicos brutos**. O número final de tópicos é decidido depois, pela redução (§5).
""")

code(r"""
def hdbscan(mcs, gen_tree=False):
    return HDBSCAN(min_cluster_size=mcs, min_samples=MIN_SAMPLES, metric="euclidean", cluster_selection_method="eom",
                   gen_min_span_tree=gen_tree, prediction_data=False)

linhas, ROT_GRADE = [], {}
for nn in GRADE_NN:
    for mcs in GRADE_MCS:
        h = hdbscan(mcs, gen_tree=True).fit(Z[nn]); lab = h.labels_; ROT_GRADE[(nn, mcs)] = lab
        tam = np.bincount(lab[lab >= 0])
        linhas.append(dict(n_neighbors=nn, min_cluster_size=mcs, n_topicos_brutos=int(lab.max() + 1), frac_ruido=float((lab == -1).mean()),
                           dbcv=float(h.relative_validity_), maior_topico_frac=float(tam.max() / len(lab)), mediana_tamanho=float(np.median(tam))))
grade_h = pd.DataFrame(linhas)
eleg = grade_h[(grade_h.n_neighbors == 15) & (grade_h.n_topicos_brutos >= MIN_TOPICOS_BRUTOS)]
MCS = int(eleg.loc[eleg.dbcv.idxmax(), "min_cluster_size"])
grade_h["escolhido"] = (grade_h.n_neighbors == 15) & (grade_h.min_cluster_size == MCS)
grade_h.to_csv(mc.DIR_MINER / "005_hdbscan_grade.csv", index=False)
print(grade_h.round(3).to_string(index=False))
print("\nmin_cluster_size escolhido:", MCS)
""")

# =====================================================================================
md(r"""
## 5. Passos A4 e A5 — c-TF-IDF (palavras de cada tópico) e redução do número de tópicos

**c-TF-IDF.** Para descrever um tópico, o BERTopic junta todos os textos do tópico num único "documento" e calcula um TF-IDF *por classe*: a frequência de um termo no tópico, ponderada por quão raro ele é entre os tópicos. Os termos de maior peso são as palavras do tópico. Vetorizador: stopwords em inglês (lista do sklearn + resíduos de contração como `don`), unigramas e bigramas, `min_df = 1` (aqui o "documento" é o tópico; `min_df > 1` excluiria termos exclusivos de um tópico). Os embeddings decidem **quem fica junto**; o c-TF-IDF só **descreve**.

**Montagem.** O UMAP já foi calculado (§3), então o BERTopic recebe um redutor "pronto" que devolve a mesma projeção (mesmos parâmetros, sem recalcular); o HDBSCAN é ajustado de novo com o `min_cluster_size` escolhido e o resultado é conferido contra a grade (ARI = 1).

**Redução.** Dezenas de tópicos brutos são difíceis de ler. `reduce_topics` junta tópicos por agrupamento aglomerativo (ligação média, distância cosseno entre os embeddings dos tópicos) até sobrar o alvo N. **Critério (plano):** maior NPMI médio no treino entre N ∈ {10, 15, 20, 25, 30}; diferença < 0,01 é empate e vence o menor N.

**Coerência NPMI** de um tópico: para cada par de seus 10 termos, $\mathrm{NPMI}(a,b) = \log\frac{P(a,b)}{P(a)P(b)} / (-\log P(a,b))$, com P = fração de textos que contêm o termo (ou os dois). Vai de −1 (nunca juntos) a 1 (sempre juntos); 0 = independentes. Média dos pares, depois média dos tópicos. **c_v** (gensim) é uma coerência alternativa, relatada como secundária. **Diversidade** = fração de termos distintos entre os 10 de todos os tópicos (1 = nenhum termo repetido).
""")

code(r"""
class ProjecaoPronta:
    # Redutor "falso" para o BERTopic: devolve a projeção UMAP já calculada (mesmos parâmetros).
    def __init__(self, Z): self.Z = Z
    def fit(self, X, y=None): return self
    def transform(self, X):
        assert X.shape[0] == self.Z.shape[0]
        return self.Z

def ajustar_bertopic(docs, E, Zp, mcs):
    m = BERTopic(umap_model=ProjecaoPronta(Zp), hdbscan_model=hdbscan(mcs), vectorizer_model=tc.vetorizador_ctfidf(),
                 top_n_words=tc.N_TERMOS, calculate_probabilities=False, verbose=False)
    m.fit_transform(list(docs), embeddings=E)
    return m

def pipeline_A(docs, E, Zp, mcs, N, use_ctfidf=False):
    # ajuste completo (HDBSCAN + c-TF-IDF) seguido da redução a N; guarda só rótulos e termos e libera o modelo
    # (substitui o copy.deepcopy da 1.ª execução, interrompida por falta de memória)
    m = ajustar_bertopic(docs, E, Zp, mcs)
    if N is not None:  # N = None: sem redução (desvio D1)
        m.reduce_topics(list(docs), nr_topics=N + (1 if -1 in m.topics_ else 0), use_ctfidf=use_ctfidf)
    lab, termos = renumerar(m)
    del m; gc.collect()
    return lab, termos

def renumerar(m):
    # tópicos finais T00.. em ordem de nº de textos membros; -1 = ruído
    lab = np.array(m.topics_); tam = pd.Series(lab[lab >= 0]).value_counts()
    ordem = {t: i for i, t in enumerate(tam.index)}
    novo = np.array([ordem.get(t, -1) for t in lab])
    termos = {ordem[t]: [w for w, _ in m.get_topic(t)][:tc.N_TERMOS] for t in tam.index}
    return novo, dict(sorted(termos.items()))

def centroides(E, lab, n):
    Cn = np.stack([E[lab == t].mean(0) for t in range(n)]); return Cn / np.linalg.norm(Cn, axis=1, keepdims=True)

def atribuir(E, Cn):
    S = E @ Cn.T; return S.argmax(1), S.max(1)

t0 = time.time()
M_A = ajustar_bertopic(TXT_TR, E_TR, Z[15], MCS)
bruto = np.array(M_A.topics_)
print(f"BERTopic ajustado em {time.time() - t0:.0f} s | tópicos brutos {bruto.max() + 1} | ruído {np.mean(bruto == -1):.1%}")
print("ARI com o HDBSCAN da grade:", round(ARI(bruto, ROT_GRADE[(15, MCS)]), 4))
assert ARI(bruto, ROT_GRADE[(15, MCS)]) > 0.999
print("\n10 maiores tópicos brutos:")
print(M_A.get_topic_info().head(11)[["Topic", "Count", "Representation"]].to_string(index=False))
N_BRUTOS = int(bruto.max() + 1)
del M_A; gc.collect()
""")

code(r"""
REF_TR = tc.Referencia(TXT_TR)
NULA = REF_TR.nula(); NULA_P95 = float(np.percentile(NULA, 95))
print(f"referência nula NPMI (200 conjuntos de 10 unigramas): média {NULA.mean():.3f}, p95 {NULA_P95:.3f}")

linhas, MODELOS_N = [], {}
for N in GRADE_N:
    lab, termos = pipeline_A(TXT_TR, E_TR, Z[15], MCS, N); MODELOS_N[N] = (lab, termos)
    npmi = REF_TR.npmi_topicos(termos); cv = tc.coerencia_cv(termos, TXT_TR, REF_TR.analisador)
    linhas.append(dict(N=N, n_topicos=len(termos), npmi=npmi.mean(), npmi_min=npmi.min(), cv=cv.mean(), diversidade=tc.diversidade(termos),
                       maior_topico_frac=float(np.bincount(lab[lab >= 0]).max() / len(lab))))
grade_n = pd.DataFrame(linhas)
melhor = grade_n.npmi.max()
N_ESC = int(grade_n.loc[grade_n.npmi >= melhor - EMPATE, "N"].min())
grade_n["escolhido"] = grade_n.N == N_ESC
grade_n.to_csv(mc.DIR_MINER / "005_reducao_grade.csv", index=False)
print(grade_n.round(3).to_string(index=False)); print("\nN escolhido:", N_ESC)
""")

# =====================================================================================
md(r"""
## 5b. Desvio D1 — a redução degenera; tópicos sem redução (posterior à execução planejada)

**O que o plano produziu.** Com o critério do plano (`min_cluster_size` 15 por DBCV → 172 tópicos brutos → redução a N por NPMI), o NPMI **cai** à medida que N cresce e o critério escolhe N = 10. A redução por ligação média junta quase tudo num tópico genérico (47% dos textos membros; 69% depois da atribuição do ruído) e deixa tópicos residuais de 17–21 membros (doses de medicamento, áudio, *vault*). Os embeddings de guardrails são todos parecidos ("não faça X"), e o aglomerativo de ligação média encadeia os tópicos. A tabela abaixo mostra também a redução **pelo c-TF-IDF** (`use_ctfidf = True`), testada como alternativa: degenera do mesmo jeito.

**Desvio D1 (explícito, decidido depois de ver o resultado — exploratório).** Não usar `reduce_topics`. O número de tópicos passa a ser controlado pelo próprio HDBSCAN: `min_cluster_size` = menor valor da grade (com `n_neighbors` = 15) cujo nº de tópicos brutos fica na faixa legível 15–30. Nenhum hiperparâmetro novo: o valor já estava na grade. A execução planejada fica arquivada com código e saídas: `codigo/notebooks/arquivo/005_execucao2_planejado.ipynb`, `data/intermediario/mineracao/005_planejado/`, `docs/02-mineracao/figuras/005_planejado/`. **Daqui em diante, "A" é a partição D1.**
""")

code(r"""
maior = lambda lab: float(np.bincount(lab[lab >= 0]).max() / len(lab))
linhas = []
for N in GRADE_N:
    for var, uc in [("planejado: reduce_topics (embeddings dos tópicos)", False), ("alternativa: reduce_topics (c-TF-IDF)", True)]:
        lab, termos = MODELOS_N[N] if not uc else pipeline_A(TXT_TR, E_TR, Z[15], MCS, N, use_ctfidf=True)
        linhas.append(dict(variante=var, min_cluster_size=MCS, N=len(termos), maior_topico_frac_membros=maior(lab), menor_topico=int(np.bincount(lab[lab >= 0]).min()),
                           npmi=REF_TR.npmi_topicos(termos).mean(), diversidade=tc.diversidade(termos)))
eleg = grade_h[(grade_h.n_neighbors == 15) & grade_h.n_topicos_brutos.between(15, 30)]
MCS_D1 = int(eleg.min_cluster_size.min())
LAB_ANTES, TERMOS_A = pipeline_A(TXT_TR, E_TR, Z[15], MCS_D1, None)
linhas.append(dict(variante=f"D1: sem redução, min_cluster_size {MCS_D1}", min_cluster_size=MCS_D1, N=len(TERMOS_A), maior_topico_frac_membros=maior(LAB_ANTES),
                   menor_topico=int(np.bincount(LAB_ANTES[LAB_ANTES >= 0]).min()), npmi=REF_TR.npmi_topicos(TERMOS_A).mean(), diversidade=tc.diversidade(TERMOS_A)))
TAB_D1 = pd.DataFrame(linhas); TAB_D1.to_csv(mc.DIR_MINER / "005_desvio_D1.csv", index=False)
print(TAB_D1.round(3).to_string(index=False))
grade_h["escolhido_D1"] = (grade_h.n_neighbors == 15) & (grade_h.min_cluster_size == MCS_D1)
grade_h.to_csv(mc.DIR_MINER / "005_hdbscan_grade.csv", index=False)
(mc.DIR_MINER / "005_config_final.json").write_text(json.dumps(dict(n_neighbors=15, min_cluster_size=MCS_D1, min_samples=MIN_SAMPLES, reducao=None,
                                                                    planejado=dict(min_cluster_size=MCS, N=N_ESC))), encoding="utf-8")
LAB_PLAN = MODELOS_N[N_ESC][0]; del MODELOS_N; gc.collect()
print("\nD1: min_cluster_size", MCS_D1, "| tópicos", len(TERMOS_A), "| ruído", f"{np.mean(LAB_ANTES == -1):.1%}")
""")

# =====================================================================================
md(r"""
## 6. Passo A6 — Ruído antes e depois da atribuição

O HDBSCAN deixa parte dos textos sem tópico. Relatamos o resultado **antes** (só membros) e **depois** de atribuir cada texto de ruído ao tópico de **maior cosseno** entre seu embedding e o **centróide** do tópico (média normalizada dos embeddings dos membros). É a estratégia `embeddings` do `reduce_outliers` do BERTopic, implementada aqui para ficar explícita. Termos e exemplos dos tópicos vêm só dos membros originais. A mesma regra atribui depois os textos do conjunto separado (§8) e os do corpus completo (§9).
""")

code(r"""
NA = len(TERMOS_A)
CENT = centroides(E_TR, LAB_ANTES, NA)
atr_tr, cos_tr = atribuir(E_TR, CENT)
LAB_DEPOIS = np.where(LAB_ANTES >= 0, LAB_ANTES, atr_tr)
ruido = LAB_ANTES == -1
print(f"ruído antes: {ruido.sum()} de {len(ruido)} textos ({ruido.mean():.1%})")
print("cosseno com o centróide atribuído — membros: mediana %.3f | ruído: mediana %.3f, p10 %.3f" %
      (np.median(cos_tr[~ruido]), np.median(cos_tr[ruido]), np.percentile(cos_tr[ruido], 10)))
print("membros cujo centróide mais próximo é o próprio tópico: %.1f%%" % (100 * np.mean(atr_tr[~ruido] == LAB_ANTES[~ruido])))
ant = pd.Series(LAB_ANTES[~ruido]).value_counts().sort_index(); dep = pd.Series(LAB_DEPOIS).value_counts().sort_index()
print(pd.DataFrame({"antes": ant, "depois": dep, "pct_antes": (100 * ant / ruido.size).round(1), "pct_depois": (100 * dep / dep.sum()).round(1)}).T.to_string())
""")

# =====================================================================================
md(r"""
## 7. Os tópicos da abordagem A

Para cada tópico: 10 termos do c-TF-IDF, NPMI, tamanho (textos membros e depois da atribuição), skills e donos com o tópico, participação do maior dono (marca `[dono]` se ≥ 30%, como na dec. 011), fração de trechos cujo texto se repete em 2+ donos (templates) e 5 textos representativos (maior cosseno com o centróide, entre os membros).

Os **rótulos provisórios** foram escritos pelo Minerador depois de ler os termos, 6 textos típicos e 4 sorteados de cada tópico D1 (`geradores/005_rotulos.json`). São descritivos; os nomes finais são da dupla.
""")

code(r"""
arq_rot = RAIZ / "codigo" / "notebooks" / "geradores" / "005_rotulos.json"
ROT = json.loads(arq_rot.read_text(encoding="utf-8")) if arq_rot.exists() else {}
TID = lambda t: f"T{t:02d}"
rotulo = lambda t: ROT.get(TID(t), " / ".join(TERMOS_A[t][:3]))

# tópico de cada texto do principal (treino: membros e atribuição; avaliação: atribuição)
E_AV = emb(TXT_AV); atr_av, cos_av = atribuir(E_AV, CENT)
del E_ALL; gc.collect()
tx = pd.concat([pd.DataFrame(dict(texto=TXT_TR, conjunto="treino", topico_A_antes=LAB_ANTES, topico_A=LAB_DEPOIS, cos_A=cos_tr)),
                pd.DataFrame(dict(texto=TXT_AV, conjunto="so_avaliacao", topico_A_antes=-2, topico_A=atr_av, cos_A=cos_av))], ignore_index=True)
P = tr[tr.principal].merge(tx[["texto", "topico_A", "topico_A_antes"]], left_on="texto_limpo", right_on="texto", how="left", validate="m:1")
assert P.topico_A.notna().all()

linhas, exemplos = [], []
npmi_A = REF_TR.npmi_topicos(TERMOS_A); cv_A = tc.coerencia_cv(TERMOS_A, TXT_TR, REF_TR.analisador)
for t in range(NA):
    sub = P[P.topico_A == t]; sk = sub.drop_duplicates("file_sha"); dono = sk.owner.value_counts()
    linhas.append(dict(topico=TID(t), rotulo=rotulo(t), termos=", ".join(TERMOS_A[t]), npmi=npmi_A[t], cv=cv_A[t],
                       textos_membros=int((LAB_ANTES == t).sum()), textos_treino_depois=int((LAB_DEPOIS == t).sum()),
                       trechos=len(sub), skills=sk.file_sha.nunique(), donos=dono.size, maior_dono=dono.index[0], frac_maior_dono=dono.iloc[0] / dono.sum(),
                       frac_trechos_template=float((sub.n_donos_mesmo_texto >= 2).mean())))
    idx = np.where(LAB_ANTES == t)[0]; s = E_TR[idx] @ CENT[t]
    for r, i in enumerate(idx[np.argsort(-s)][:5]):
        exemplos.append(dict(topico=TID(t), ordem=r + 1, cos=float(s[np.argsort(-s)][r]), texto=TXT_TR[i]))
TOP_A = pd.DataFrame(linhas); TOP_A["marca_dono"] = np.where(TOP_A.frac_maior_dono >= 0.30, "[dono]", "")
EX_A = pd.DataFrame(exemplos)
TOP_A.to_csv(mc.DIR_MINER / "005_topicos_A.csv", index=False); EX_A.to_csv(mc.DIR_MINER / "005_exemplos_A.csv", index=False)
print(TOP_A.drop(columns=["termos"]).round(3).to_string(index=False))
""")

code(r"""
for t in range(NA):
    r = TOP_A.iloc[t]
    print(f"\n{TID(t)} — {r.rotulo}  | membros {r.textos_membros}, skills {r.skills}, donos {r.donos}, NPMI {r.npmi:.3f} {r.marca_dono}")
    print("   termos:", r.termos)
    for x in EX_A[EX_A.topico == TID(t)].texto: print("   •", x[:160])
""")

# =====================================================================================
md(r"""
## 8. Abordagem B — LDA e comparação com A

**LDA** (*Latent Dirichlet Allocation*) supõe que cada documento é uma **mistura** de K tópicos e cada tópico é uma distribuição de probabilidade sobre palavras. Não usa a ordem nem o sentido das palavras: só contagens (*bag-of-words*).

| Hiperparâmetro | Valor | Papel |
| --- | --- | --- |
| K | grade {5, 10, 15, 20, 25, 30} | nº de tópicos (o LDA não decide sozinho) |
| prior documento-tópico (α) | 1/K (padrão) | pequeno = cada documento usa poucos tópicos |
| prior tópico-palavra (η) | 1/K (padrão) | pequeno = cada tópico usa poucas palavras |
| vocabulário | unigramas, mesmas stopwords, `min_df = 5`, `max_df = 0,5` | tira palavras raras (ruído) e onipresentes |
| `learning_method`, `max_iter` | batch, 50 | inferência variacional sobre todo o corpus a cada passo |
| `random_state` | 42 | inicialização |

**Critério para K (plano):** o mesmo da redução em A (maior NPMI no treino; empate < 0,01 → menor K). O tópico de um texto é o de maior θ. Textos curtos dão pouca evidência para a mistura — a fraqueza conhecida do LDA aqui.
""")

code(r"""
vec_lda = tc.vetorizador_lda(); X_TR = vec_lda.fit_transform(TXT_TR); VOC = vec_lda.get_feature_names_out()
vazios_tr = np.asarray(X_TR.sum(1)).ravel() == 0
print("vocabulário LDA:", len(VOC), "| textos do treino sem nenhum termo:", int(vazios_tr.sum()))

def ajustar_lda(K, seed=SEED):
    return LatentDirichletAllocation(n_components=K, learning_method="batch", max_iter=50, random_state=seed, n_jobs=1).fit(X_TR)

def termos_lda(m):
    return {t: [VOC[i] for i in np.argsort(-c)[:tc.N_TERMOS]] for t, c in enumerate(m.components_)}

def rotulos_lda(m, X, vazios):
    th = m.transform(X); lab = th.argmax(1); lab[vazios] = -1; return lab, th

linhas, LDAS = [], {}
for K in GRADE_K:
    t0 = time.time(); m = ajustar_lda(K); LDAS[K] = m; termos = termos_lda(m)
    npmi = REF_TR.npmi_topicos(termos); cv = tc.coerencia_cv(termos, TXT_TR, REF_TR.analisador)
    linhas.append(dict(K=K, npmi=npmi.mean(), npmi_min=npmi.min(), cv=cv.mean(), diversidade=tc.diversidade(termos),
                       perplexidade=m.perplexity(X_TR), segundos=time.time() - t0))
grade_k = pd.DataFrame(linhas)
K_ESC = int(grade_k.loc[grade_k.npmi >= grade_k.npmi.max() - EMPATE, "K"].min())
grade_k["escolhido"] = grade_k.K == K_ESC
grade_k.to_csv(mc.DIR_MINER / "005_lda_grade.csv", index=False)
print(grade_k.round(3).to_string(index=False)); print("\nK escolhido:", K_ESC)
""")

code(r"""
# B planejado (K escolhido pelo critério) e, como desvio D2, B na granularidade mais próxima da de A (comparação justa)
K_COMP = int(min(GRADE_K, key=lambda k: (abs(k - NA), -k)))
def descrever_lda(K):
    M = LDAS[K]; termos = termos_lda(M); lab, th = rotulos_lda(M, X_TR, vazios_tr)
    npmi = REF_TR.npmi_topicos(termos); cv = tc.coerencia_cv(termos, TXT_TR, REF_TR.analisador)
    top, ex = [], []
    for t in range(K):
        idx = np.where(lab == t)[0]
        top.append(dict(K=K, topico=f"K{K}_L{t:02d}", termos=", ".join(termos[t]), npmi=npmi[t], cv=cv[t], textos=len(idx),
                        theta_mediana=float(np.median(th[idx, t])) if len(idx) else np.nan))
        for r, i in enumerate(np.argsort(-th[:, t])[:5]):
            ex.append(dict(K=K, topico=f"K{K}_L{t:02d}", ordem=r + 1, theta=float(th[i, t]), texto=TXT_TR[i]))
    return dict(M=M, termos=termos, lab=lab, th=th, npmi=npmi, cv=cv, top=pd.DataFrame(top).sort_values("textos", ascending=False), ex=pd.DataFrame(ex))
BS = {K: descrever_lda(K) for K in sorted({K_ESC, K_COMP})}
pd.concat([b["top"] for b in BS.values()]).to_csv(mc.DIR_MINER / "005_topicos_B.csv", index=False)
pd.concat([b["ex"] for b in BS.values()]).to_csv(mc.DIR_MINER / "005_exemplos_B.csv", index=False)
M_B, TERMOS_B, LAB_B, TH_B, npmi_B, cv_B = (BS[K_ESC][k] for k in ["M", "termos", "lab", "th", "npmi", "cv"])
for K, b in BS.items():
    print(f"\n===== LDA K = {K} ({'planejado' if K == K_ESC else 'D2: granularidade de A'}) | θ máximo mediano {np.median(b['th'].max(1)):.3f} | θ máx < 0,5: {np.mean(b['th'].max(1) < 0.5):.1%}")
    for _, r in b["top"].iterrows():
        print(f"\n{r.topico} | textos {r.textos} | NPMI {r.npmi:.3f} | termos: {r.termos}")
        for x in b["ex"][b["ex"].topico == r.topico].texto: print("   •", x[:150])
""")

md(r"""
### 8.1 Estabilidade, concordância e conjunto separado

- **Estabilidade:** 3 ajustes com sementes 42, 43 e 44. Em A a semente muda o UMAP (o HDBSCAN é determinístico); cada ajuste usa a configuração D1. **ARI** (*Adjusted Rand Index*) compara duas partições dos mesmos textos: 1 = idênticas, 0 = o que se espera por acaso; não depende dos nomes dos tópicos.
- **Concordância A × B:** **NMI** (informação mútua normalizada, 0 a 1) entre o tópico A (depois da atribuição) e o tópico B nos textos do treino.
- **Desvio D2:** como o K planejado do LDA (5) tem granularidade muito diferente da de A (22 tópicos), o LDA com o K da grade mais próximo do nº de tópicos de A entra também na comparação.
- **Conjunto separado:** só agora os 3.162 textos que só existem em skills da avaliação são usados: NPMI dos mesmos termos medido nesses textos, e proporção de tópicos neles comparada à do treino.
""")

code(r"""
PART_A_ANT, PART_A_DEP = {42: LAB_ANTES}, {42: LAB_DEPOIS}
for s in SEMENTES[1:]:
    Zs = umap_cache("principal_treino", E_TR, **{**UMAP_PARAMS, "random_state": s})
    la, _ = pipeline_A(TXT_TR, E_TR, Zs, MCS_D1, None); del Zs
    PART_A_ANT[s] = la; PART_A_DEP[s] = np.where(la >= 0, la, atribuir(E_TR, centroides(E_TR, la, la.max() + 1))[0])
par = lambda d: float(np.mean([ARI(d[a], d[b]) for a, b in [(42, 43), (42, 44), (43, 44)]]))
estab = dict(A_antes=par(PART_A_ANT), A_depois=par(PART_A_DEP))
for K in BS:
    PB = {42: BS[K]["lab"]}
    for s in SEMENTES[1:]:
        PB[s] = rotulos_lda(ajustar_lda(K, s), X_TR, vazios_tr)[0]
    estab[f"B_K{K}"] = par(PB)
print("estabilidade (ARI médio entre 3 sementes):", {k: round(v, 3) for k, v in estab.items()})
print("ruído por semente (A):", {s: round(float(np.mean(v == -1)), 3) for s, v in PART_A_ANT.items()}, "| tópicos por semente:", {s: int(v.max() + 1) for s, v in PART_A_ANT.items()})

gc.collect()
REF_AV = tc.Referencia(TXT_AV)
X_AV = vec_lda.transform(TXT_AV); vazios_av = np.asarray(X_AV.sum(1)).ravel() == 0
NULA_AV_P95 = float(np.percentile(REF_AV.nula(), 95))
prop = lambda lab, n: np.bincount(lab[lab >= 0], minlength=n) / max(1, (lab >= 0).sum())
npmi_A_av = REF_AV.npmi_topicos(TERMOS_A)
dist_A = 0.5 * np.abs(prop(LAB_DEPOIS, NA) - prop(atr_av, NA)).sum()
cols = {"A (BERTopic D1)": dict(n=NA, sem=100 * ruido.mean(), npmi=npmi_A, npmi_av=npmi_A_av, cv=cv_A, div=tc.diversidade(TERMOS_A),
                                estab=estab["A_depois"], estab_ant=estab["A_antes"], dist=dist_A, nmi=np.nan)}
for K, b in BS.items():
    b["lab_av"] = rotulos_lda(b["M"], X_AV, vazios_av)[0]
    okk = b["lab"] >= 0
    cols[f"B (LDA K={K}{', planejado' if K == K_ESC else ', D2'})"] = dict(
        n=K, sem=100 * vazios_tr.mean(), npmi=b["npmi"], npmi_av=REF_AV.npmi_topicos(b["termos"]), cv=b["cv"], div=tc.diversidade(b["termos"]),
        estab=estab[f"B_K{K}"], estab_ant=np.nan, dist=0.5 * np.abs(prop(b["lab"], K) - prop(b["lab_av"], K)).sum(),
        nmi=NMI(LAB_DEPOIS[okk], b["lab"][okk]))
LAB_B_AV = BS[K_ESC]["lab_av"]
med = [("nº de tópicos", lambda c: c["n"]), ("textos sem tópico no ajuste (%)", lambda c: c["sem"]),
       ("NPMI médio, treino", lambda c: c["npmi"].mean()), ("NPMI mínimo, treino", lambda c: c["npmi"].min()),
       ("tópicos com NPMI > p95 da nula, treino", lambda c: int((c["npmi"] > NULA_P95).sum())),
       ("NPMI médio, conjunto separado", lambda c: c["npmi_av"].mean()), ("c_v médio, treino", lambda c: c["cv"].mean()),
       ("diversidade (10 termos)", lambda c: c["div"]), ("estabilidade ARI (A antes da atribuição)", lambda c: c["estab_ant"]),
       ("estabilidade ARI", lambda c: c["estab"]), ("variação total treino × separado", lambda c: c["dist"]), ("NMI com A (treino)", lambda c: c["nmi"])]
COMP = pd.DataFrame([{"medida": m, **{k: f(c) for k, c in cols.items()}} for m, f in med])
COMP = pd.concat([COMP, pd.DataFrame([{"medida": "referência nula NPMI p95 (treino / separado)", "A (BERTopic D1)": NULA_P95, list(cols)[1]: NULA_AV_P95}])], ignore_index=True)
COMP.to_csv(mc.DIR_MINER / "005_comparacao.csv", index=False)
cA = cols["A (BERTopic D1)"]
B_MELHOR = any((c["npmi_av"].mean() > cA["npmi_av"].mean()) and (c["estab"] > cA["estab"]) for k, c in cols.items() if k.startswith("B"))
print(COMP.round(3).to_string(index=False))
print(f"\ncosseno mediano do texto separado com o centróide atribuído: {np.median(cos_av):.3f} (ruído do treino: {np.median(cos_tr[ruido]):.3f}; membros: {np.median(cos_tr[~ruido]):.3f})")
print("algum B supera A em NPMI separado e estabilidade ao mesmo tempo?", B_MELHOR, "→ cruzamentos com", "B" if B_MELHOR else "A")
""")

code(r"""
# correspondência A × B: para cada tópico A, o tópico B mais frequente entre seus textos
bc = BS[K_COMP]; ok = bc["lab"] >= 0
ct = pd.crosstab(pd.Series(LAB_DEPOIS[ok]).map(TID), pd.Series(bc["lab"][ok]).map(lambda t: f"K{K_COMP}_L{t:02d}"))
corr = pd.DataFrame(dict(topico_A=ct.index, rotulo=[rotulo(int(t[1:])) for t in ct.index], topico_B=ct.idxmax(1).values,
                         frac=(ct.max(1) / ct.sum(1)).round(3).values))
corr["termos_B"] = corr.topico_B.map(bc["top"].set_index("topico").termos)
corr.to_csv(mc.DIR_MINER / "005_correspondencia_A_B.csv", index=False)
print(corr.to_string(index=False))
""")

# =====================================================================================
md(r"""
## 9. Sensibilidades de A

1. **Hiperparâmetros:** para cada configuração da grade (`n_neighbors` × `min_cluster_size`), o mesmo pipeline D1 (sem redução, atribuição do ruído) e o NMI/ARI com a partição principal; também a partição planejada (redução a N = 10) e as sementes 43 e 44.
2. **Corpus completo:** fica no notebook separado `005b_guardrails_corpus_completo.ipynb` (executado depois deste, por limite de memória; mudança posterior à 1.ª execução, que foi interrompida pelo sistema).
""")

code(r"""
linhas = []
for nn in GRADE_NN:
    for mcs in GRADE_MCS:
        if (nn, mcs) == (15, MCS_D1):
            continue
        la, _ = pipeline_A(TXT_TR, E_TR, Z[nn], mcs, None)
        ld = np.where(la >= 0, la, atribuir(E_TR, centroides(E_TR, la, la.max() + 1))[0])
        linhas.append(dict(n_neighbors=nn, min_cluster_size=mcs, n_topicos=int(la.max() + 1), nmi_com_principal=NMI(LAB_DEPOIS, ld),
                           ari_com_principal=ARI(LAB_DEPOIS, ld), frac_ruido=float(np.mean(la == -1)), nota="sem redução"))
lp = np.where(LAB_PLAN >= 0, LAB_PLAN, atribuir(E_TR, centroides(E_TR, LAB_PLAN, LAB_PLAN.max() + 1))[0])
linhas.append(dict(n_neighbors=15, min_cluster_size=MCS, n_topicos=int(LAB_PLAN.max() + 1), nmi_com_principal=NMI(LAB_DEPOIS, lp), ari_com_principal=ARI(LAB_DEPOIS, lp),
                   frac_ruido=float(np.mean(LAB_PLAN == -1)), nota=f"planejado (redução a N = {N_ESC})"))
for s in SEMENTES[1:]:
    linhas.append(dict(n_neighbors=15, min_cluster_size=MCS_D1, semente=s, n_topicos=int(PART_A_ANT[s].max() + 1), nmi_com_principal=NMI(LAB_DEPOIS, PART_A_DEP[s]),
                       ari_com_principal=ARI(LAB_DEPOIS, PART_A_DEP[s]), frac_ruido=float(np.mean(PART_A_ANT[s] == -1)), nota="semente"))
SENS = pd.DataFrame(linhas); SENS.to_csv(mc.DIR_MINER / "005_sensibilidade.csv", index=False)
print(SENS.round(3).to_string(index=False))
""")

# =====================================================================================
md(r"""
## 10. Figuras: grades, mapa 2D e tamanho dos tópicos

O mapa 2D usa um UMAP separado (`n_components = 2`, `min_dist = 0,1`, mesma semente), só para visualização: as distâncias no desenho não são as usadas pelo HDBSCAN (que trabalhou em 5 dimensões).
""")

code(r"""
fig, ax = plt.subplots(1, 3, figsize=(16, 4.2))
for nn, mk in zip(GRADE_NN, ["o", "s"]):
    g = grade_h[grade_h.n_neighbors == nn]
    ax[0].plot(g.min_cluster_size, g.n_topicos_brutos, marker=mk, label=f"tópicos brutos (nn={nn})")
    ax[0].plot(g.min_cluster_size, 100 * g.frac_ruido, marker=mk, ls="--", label=f"% ruído (nn={nn})")
ax[0].axvline(MCS, color="grey", lw=0.8, ls=":"); ax[0].axvline(MCS_D1, color="black", lw=0.8); ax[0].set_xscale("log"); ax[0].set_xticks(GRADE_MCS); ax[0].set_xticklabels(GRADE_MCS)
ax[0].set_xlabel("min_cluster_size"); ax[0].set_title("A: HDBSCAN"); ax[0].legend(fontsize=7)
ax[1].plot(grade_n.N, grade_n.npmi, marker="o", label="A (BERTopic reduzido)"); ax[1].plot(grade_k.K, grade_k.npmi, marker="s", label="B (LDA)")
ax[1].scatter([NA], [npmi_A.mean()], marker="*", s=180, color="black", zorder=5, label="A D1 (sem redução)")
ax[1].axhline(NULA_P95, color="grey", ls=":", label="nula p95"); ax[1].set_xlabel("N / K"); ax[1].set_ylabel("NPMI médio (treino)"); ax[1].set_title("Coerência NPMI"); ax[1].legend(fontsize=8)
ax[2].plot(grade_n.N, grade_n.diversidade, marker="o", label="A diversidade"); ax[2].plot(grade_k.K, grade_k.diversidade, marker="s", label="B diversidade")
ax[2].plot(grade_n.N, grade_n.cv, marker="o", ls="--", label="A c_v"); ax[2].plot(grade_k.K, grade_k.cv, marker="s", ls="--", label="B c_v")
ax[2].set_xlabel("N / K"); ax[2].set_title("Diversidade e c_v"); ax[2].legend(fontsize=8)
plt.tight_layout(); plt.savefig(FIG / "005_grades.png", dpi=130); plt.close(); display(Image(FIG / "005_grades.png"))
""")

code(r"""
Z2 = umap_cache("principal_treino_2d", E_TR, n_neighbors=15, n_components=2, min_dist=0.1, metric="cosine", random_state=SEED)
cores = plt.cm.tab20(np.linspace(0, 1, 20)); cores = np.vstack([cores, plt.cm.tab20b(np.linspace(0, 1, 20))])
fig, ax = plt.subplots(figsize=(11, 9))
ax.scatter(Z2[ruido, 0], Z2[ruido, 1], s=1.5, c="lightgrey", alpha=0.4, label=f"ruído ({ruido.mean():.0%})")
for t in range(NA):
    m = LAB_ANTES == t
    ax.scatter(Z2[m, 0], Z2[m, 1], s=2, color=cores[t % len(cores)], alpha=0.6)
    cx, cy = np.median(Z2[m], axis=0)
    ax.text(cx, cy, TID(t), fontsize=9, weight="bold", ha="center", bbox=dict(facecolor="white", alpha=0.7, lw=0, pad=1))
ax.set_title(f"Textos distintos do treino (n = {len(TXT_TR)}) no UMAP 2D, coloridos pelo tópico A (membros); cinza = ruído")
ax.set_xticks([]); ax.set_yticks([]); ax.legend(loc="lower right", markerscale=6)
plt.tight_layout(); plt.savefig(FIG / "005_mapa_2d.png", dpi=130); plt.close(); display(Image(FIG / "005_mapa_2d.png"))
""")

# =====================================================================================
md(r"""
## 11. Da unidade "texto" para a unidade "skill" (dec. 023)

Cada trecho do corpus principal recebe o tópico do seu texto (texto do treino: membro ou atribuído; texto só da avaliação: atribuído pelo centróide). A unidade dos cruzamentos é a **skill** (conteúdo distinto) com ≥ 1 trecho do principal:

- **presença:** a skill tem ≥ 1 trecho do tópico t (uma skill pode ter vários tópicos);
- **tópico dominante:** o de mais trechos na skill (empate → menor número, que é o maior tópico).

Prevalência de cada tópico: % dos trechos, % dos textos distintos, % das skills (por conteúdo ↔ 1 por dono, 200 sorteios, semente 42) e % das skills sem templates (só trechos cujo texto está em 1 dono).
""")

code(r"""
P["topico_B"] = P.texto_limpo.map(pd.concat([pd.Series(LAB_B, index=TXT_TR), pd.Series(LAB_B_AV, index=TXT_AV)]))
P[["trecho_id", "file_sha", "owner", "fonte", "topico_A", "topico_A_antes", "topico_B"]].to_parquet(mc.DIR_MINER / "005_trechos_topicos.parquet", index=False)
tx["topico_B"] = np.concatenate([LAB_B, LAB_B_AV]); tx[f"topico_B_K{K_COMP}"] = np.concatenate([BS[K_COMP]["lab"], BS[K_COMP]["lab_av"]]); tx.to_parquet(mc.DIR_MINER / "005_textos_topicos.parquet", index=False)

areas = pd.read_parquet(mc.DIR_MINER / "004_areas_por_skill.parquet")
AREAS = [c[5:-7] for c in areas.columns if c.startswith("full_") and c.endswith("_mencao")]
gps = pd.read_parquet(mc.DIR_ANALITICO / "guardrails_por_skill.parquet")
base = pop[pop.rec_ingles].merge(atr[["file_sha", "grupo_A"]], on="file_sha", validate="1:1").merge(gps, on="file_sha", validate="1:1") \
          .merge(areas[["file_sha"] + [f"full_{a}_mencao" for a in AREAS]], on="file_sha", validate="1:1").sort_values("file_sha").reset_index(drop=True)
assert len(base) == 9_657
base["reuso2"] = np.where(base.faixa_reuso == "so_catalogo", np.nan, (base.n_donos_fora_catalogo >= 2).astype(float))
cont = pd.crosstab(P.file_sha, P.topico_A).reindex(columns=range(NA), fill_value=0)
base["tem_principal"] = base.file_sha.isin(cont.index)
SK = base[base.tem_principal].merge(cont.add_prefix("n_T"), left_on="file_sha", right_index=True, validate="1:1").reset_index(drop=True)
NT = SK[[f"n_T{t}" for t in range(NA)]].values
PRES = (NT > 0).astype(int); DOM = NT.argmax(1); SK["dominante"] = DOM
cont_ant = pd.crosstab(P.file_sha, P.topico_A_antes).reindex(columns=range(NA), fill_value=0).reindex(SK.file_sha, fill_value=0)
PRES_ANT = (cont_ant.values > 0).astype(int)
Pnt = P[P.n_donos_mesmo_texto == 1]
cont_nt = pd.crosstab(Pnt.file_sha, Pnt.topico_A).reindex(columns=range(NA), fill_value=0)
out = SK[["file_sha", "owner", "grupo_A", "faixa_reuso", "reuso2", "dominante"]].copy()
for t in range(NA): out[TID(t)] = PRES[:, t].astype(bool)
out["n_trechos_principal"] = NT.sum(1); out.to_parquet(mc.DIR_MINER / "005_skills_topicos.parquet", index=False)
print("skills com trecho do principal:", len(SK), "| donos:", SK.owner.nunique(), "| tópicos por skill: mediana", np.median(PRES.sum(1)), "| média", PRES.sum(1).mean().round(2))

S_SK = tc.sorteios(SK.owner.values)
pres_1d = np.stack([PRES[i].mean(0) for i in S_SK])
linhas = []
for t in range(NA):
    m, lo, hi = tc.ic(100 * pres_1d[:, t])
    linhas.append(dict(topico=TID(t), rotulo=rotulo(t), pct_trechos=100 * (P.topico_A == t).mean(), pct_textos=100 * (tx.topico_A == t).mean(),
                       pct_skills=100 * PRES[:, t].mean(), pct_skills_1dono=m, pct_skills_1dono_p025=lo, pct_skills_1dono_p975=hi,
                       pct_skills_dominante=100 * (DOM == t).mean(), pct_skills_sem_template=100 * (cont_nt[t] > 0).mean(),
                       pct_skills_antes=100 * PRES_ANT[:, t].mean()))
PREV = pd.DataFrame(linhas); PREV.to_csv(mc.DIR_MINER / "005_prevalencia.csv", index=False)
print(f"skills com algum trecho fora de template: {len(cont_nt)}")
print(PREV.round(1).to_string(index=False))
""")

code(r"""
o = PREV.sort_values("pct_skills")
fig, ax = plt.subplots(figsize=(10, 0.38 * NA + 1.5))
y = np.arange(NA)
ax.barh(y + 0.2, o.pct_skills, height=0.4, label="por conteúdo")
ax.barh(y - 0.2, o.pct_skills_1dono, height=0.4, xerr=[o.pct_skills_1dono - o.pct_skills_1dono_p025, o.pct_skills_1dono_p975 - o.pct_skills_1dono], label="1 por dono (200 sorteios)")
ax.set_yticks(y); ax.set_yticklabels([f"{a} {b}" for a, b in zip(o.topico, o.rotulo)], fontsize=8)
ax.set_xlabel(f"% das {len(SK)} skills com guardrail (corpus principal) que têm o tópico"); ax.legend(); ax.set_title("Prevalência dos tópicos de guardrail (A)")
plt.tight_layout(); plt.savefig(FIG / "005_topicos_barras.png", dpi=130); plt.close(); display(Image(FIG / "005_topicos_barras.png"))
""")

# =====================================================================================
md(r"""
## 12. Cruzamentos (critério da dec. 014)

**Relação** = V de Cramér ≥ 0,10 **e** p de Holm < 0,05 dentro da família; **robusta** = passa (V ≥ 0,10 e p × m < 0,05) em ≥ 80% de 200 sorteios de 1 por dono. Para tabelas 2 × 2 o V é o |φ|. Famílias: F1 cobertura (4 testes), F2 tópico × grupo (N + 1), F3 tópico × área (17 N), F4 tópico × reuso (N + 1). Com n na casa dos milhares, o p quase sempre passa; o critério que decide é o tamanho do efeito.

### 12.1 F1 — Taxa de skills com guardrail por grupo e por reuso
""")

code(r"""
TESTES = []
def registra(fam, teste, r, V_s=None, p_s=None, m=1, extra=None):
    d = dict(familia=fam, teste=teste, n=r["n"], chi2=r["chi2"], gl=r["gl"], p=r["p"], V=r["V"], menor_esperado=r["menor_esperado"])
    if V_s is not None:
        V_s, p_s = np.asarray(V_s), np.asarray(p_s)
        d.update(V_1dono_mediana=float(np.nanmedian(V_s)), V_1dono_p025=float(np.nanpercentile(V_s, 2.5)), V_1dono_p975=float(np.nanpercentile(V_s, 97.5)),
                 frac_sorteios_passa=float(np.mean((V_s >= tc.LIMIAR) & (p_s * m < 0.05))))
    d.update(extra or {}); TESTES.append(d)

S_BASE = tc.sorteios(base.owner.values)
br = base[base.reuso2.notna()].reset_index(drop=True); S_BR = tc.sorteios(br.owner.values)
linhas = []
for var, nome in [("tem_principal", "principal"), ("tem_guardrail", "completo")]:
    for dfb, S, col, rot in [(base, S_BASE, "grupo_A", "grupo"), (br, S_BR, "reuso2", "reuso")]:
        tab = pd.crosstab(dfb[col], dfb[var]).values
        Vs, ps = zip(*[(lambda r: (r["V"], r["p"]))(tc.cramer(pd.crosstab(dfb[col].values[i], dfb[var].values[i]).values)) for i in S])
        registra("F1", f"tem_guardrail_{nome} × {rot}", tc.cramer(tab), Vs, ps, m=4)
        taxa = dfb.groupby(col)[var].mean(); taxa_1d = np.mean([dfb.iloc[i].groupby(col)[var].mean().reindex(taxa.index).values for i in S], 0)
        for k, v, v1 in zip(taxa.index, taxa.values, taxa_1d):
            linhas.append(dict(corpus=nome, variavel=rot, categoria=k, n=int((dfb[col] == k).sum()), pct=100 * v, pct_1dono=100 * v1))
COB = pd.DataFrame(linhas); COB.to_csv(mc.DIR_MINER / "005_f1_cobertura.csv", index=False)
print(COB.round(1).to_string(index=False))
""")

md(r"""
### 12.2 F2 — Tópico × grupo de propósito (k = 8)
""")

code(r"""
mF2 = NA + 1
g = SK.grupo_A.values
def v_pres_grupo(pres, g):
    return [tc.cramer(pd.crosstab(pres[:, t], g).values) for t in range(pres.shape[1])]
r_dom = tc.cramer(pd.crosstab(DOM, g).values)
sd = [tc.cramer(pd.crosstab(DOM[i], g[i]).values) for i in S_SK]
registra("F2", "dominante × grupo", r_dom, [x["V"] for x in sd], [x["p"] for x in sd], m=mF2)
rp = v_pres_grupo(PRES, g); rpa = v_pres_grupo(PRES_ANT, g)
sp = [v_pres_grupo(PRES[i], g[i]) for i in S_SK]
for t in range(NA):
    registra("F2", f"{TID(t)} presença × grupo", rp[t], [s[t]["V"] for s in sp], [s[t]["p"] for s in sp], m=mF2,
             extra=dict(topico=TID(t), V_antes_atribuicao=rpa[t]["V"]))
# % de presença por grupo, lift e resíduo da célula "presente"
linhas = []
for t in range(NA):
    tab = pd.crosstab(PRES[:, t], pd.Categorical(g, categories=GRUPOS), dropna=False).reindex([0, 1], fill_value=0)
    R = tc.residuos(tab.values)[1]; corte = 3.0  # |r| > 3 aprox. Bonferroni sobre 16 células
    for j, gr in enumerate(GRUPOS):
        mg = g == gr
        pct1 = np.mean([PRES[i][g[i] == gr, t].mean() for i in S_SK])
        linhas.append(dict(topico=TID(t), rotulo=rotulo(t), grupo=gr, nome_grupo=NOME[gr], n_grupo=int(mg.sum()), pct=100 * PRES[mg, t].mean(),
                           pct_1dono=100 * pct1, lift=PRES[mg, t].mean() / PRES[:, t].mean(), residuo=R[j]))
F2 = pd.DataFrame(linhas); F2.to_csv(mc.DIR_MINER / "005_f2_topico_grupo.csv", index=False)
print(pd.DataFrame(TESTES)[lambda d: d.familia == "F2"][["teste", "n", "V", "V_1dono_mediana", "frac_sorteios_passa", "V_antes_atribuicao"]].round(3).to_string(index=False))
print("\nskills com guardrail por grupo:", pd.Series(g).value_counts().sort_index().to_dict())
""")

code(r"""
piv = F2.pivot(index="topico", columns="grupo", values="pct"); lift = F2.pivot(index="topico", columns="grupo", values="lift")
fig, ax = plt.subplots(figsize=(12, 0.42 * NA + 2))
im = ax.imshow(np.log2(lift.values), cmap="RdBu_r", vmin=-2, vmax=2, aspect="auto")
for i in range(lift.shape[0]):
    for j in range(lift.shape[1]):
        ax.text(j, i, f"{piv.values[i, j]:.0f}", ha="center", va="center", fontsize=7)
ax.set_xticks(range(len(GRUPOS))); ax.set_xticklabels([f"{x}\n{NOME[x][:22]}" for x in GRUPOS], fontsize=7)
ax.set_yticks(range(NA)); ax.set_yticklabels([f"{t} {rotulo(int(t[1:]))[:40]}" for t in piv.index], fontsize=7)
plt.colorbar(im, label="log2(lift) = log2(% no grupo / % geral)")
ax.set_title("Tópico de guardrail × grupo: % das skills do grupo com o tópico (cor = lift)")
plt.tight_layout(); plt.savefig(FIG / "005_topico_grupo.png", dpi=130); plt.close(); display(Image(FIG / "005_topico_grupo.png"))
""")

md(r"""
### 12.3 F3 — Tópico × áreas do SWEBOK (menção no texto completo, rodada 004)

Para cada par (tópico, área): tabela 2 × 2 entre ter o tópico e mencionar a área (`full_<área>_mencao`, dicionário da dec. 017), V = |φ|, lift = P(área | tópico) / P(área | skills com guardrail). Convergência em parte circular: os termos que formam o tópico podem ser os mesmos do dicionário.
""")

code(r"""
AM = SK[[f"full_{a}_mencao" for a in AREAS]].values.astype(int)
mF3 = NA * len(AREAS)
Vb, pb, phi_b, tx_com, tx_sem = tc.phi_2x2(PRES, AM)
base_area = AM.mean(0)
Vs = np.stack([tc.phi_2x2(PRES[i], AM[i])[0] for i in S_SK]); ps = np.stack([tc.phi_2x2(PRES[i], AM[i])[1] for i in S_SK])
passa = np.nanmean((Vs >= tc.LIMIAR) & (ps * mF3 < 0.05), axis=0)
ph = tc.holm(np.nan_to_num(pb.ravel(), nan=1.0)).reshape(pb.shape)
linhas = []
for t in range(NA):
    for k, a in enumerate(AREAS):
        linhas.append(dict(familia="F3", topico=TID(t), rotulo=rotulo(t), area=a, V=Vb[t, k], phi=phi_b[t, k], p=pb[t, k], p_holm=ph[t, k],
                           pct_area_com_topico=100 * tx_com[t, k], pct_area_base=100 * base_area[k], lift=tx_com[t, k] / base_area[k],
                           V_1dono_mediana=float(np.nanmedian(Vs[:, t, k])), frac_sorteios_passa=float(passa[t, k])))
F3 = pd.DataFrame(linhas)
F3["relacao"] = (F3.V >= tc.LIMIAR) & (F3.p_holm < 0.05); F3["robusta"] = F3.relacao & (F3.frac_sorteios_passa >= tc.ROBUSTO)
F3.to_csv(mc.DIR_MINER / "005_f3_topico_area.csv", index=False)
print(f"pares: {len(F3)} | relação: {F3.relacao.sum()} | robusta: {F3.robusta.sum()}")
print("\npor tópico, as áreas com relação robusta e positiva (lift):")
for t in range(NA):
    s = F3[(F3.topico == TID(t)) & F3.robusta & (F3.phi > 0)].sort_values("lift", ascending=False)
    print(f"  {TID(t)} {rotulo(t)[:45]:45s}", ", ".join(f"{a} {l:.1f}× (V {v:.2f})" for a, l, v in zip(s.area, s.lift, s.V)) or "—")
print("\nmaior lift por área (entre tópicos):")
print(F3.loc[F3.groupby("area").lift.idxmax(), ["area", "topico", "rotulo", "pct_area_base", "pct_area_com_topico", "lift", "V", "robusta"]].round(2).to_string(index=False))
""")

code(r"""
L = F3.pivot(index="topico", columns="area", values="lift")[AREAS]; Rb = F3.pivot(index="topico", columns="area", values="robusta")[AREAS]
fig, ax = plt.subplots(figsize=(14, 0.42 * NA + 2))
im = ax.imshow(np.log2(L.values), cmap="RdBu_r", vmin=-2, vmax=2, aspect="auto")
for i in range(L.shape[0]):
    for j in range(L.shape[1]):
        ax.text(j, i, f"{L.values[i, j]:.1f}" + ("*" if Rb.values[i, j] else ""), ha="center", va="center", fontsize=6.5)
ax.set_xticks(range(len(AREAS))); ax.set_xticklabels(AREAS, fontsize=8)
ax.set_yticks(range(NA)); ax.set_yticklabels([f"{t} {rotulo(int(t[1:]))[:40]}" for t in L.index], fontsize=7)
plt.colorbar(im, label="log2(lift)"); ax.set_title("Tópico de guardrail × menção a área do SWEBOK: lift (* = relação robusta)")
plt.tight_layout(); plt.savefig(FIG / "005_topico_area.png", dpi=130); plt.close(); display(Image(FIG / "005_topico_area.png"))
""")

md(r"""
### 12.4 F4 — Tópico × reuso (1 dono vs 2+ donos fora de catálogo; sem `so_catalogo`)
""")

code(r"""
mr = SK.reuso2.notna().values; SKr = SK[mr].reset_index(drop=True); PR = PRES[mr]; DR = DOM[mr]; PRA = PRES_ANT[mr]; y = SKr.reuso2.values.astype(int)
S_R = tc.sorteios(SKr.owner.values); mF4 = NA + 1
r_dom = tc.cramer(pd.crosstab(DR, y).values); sd = [tc.cramer(pd.crosstab(DR[i], y[i]).values) for i in S_R]
registra("F4", "dominante × reuso", r_dom, [x["V"] for x in sd], [x["p"] for x in sd], m=mF4)
Vb, pb, phi_b, tx_com, tx_sem = tc.phi_2x2(PR, y[:, None]); Va = tc.phi_2x2(PRA, y[:, None])[0]
Vs = np.stack([tc.phi_2x2(PR[i], y[i][:, None])[0] for i in S_R])[:, :, 0]; ps = np.stack([tc.phi_2x2(PR[i], y[i][:, None])[1] for i in S_R])[:, :, 0]
linhas = []
for t in range(NA):
    registra("F4", f"{TID(t)} presença × reuso", dict(n=len(y), chi2=len(y) * Vb[t, 0] ** 2, gl=1, p=pb[t, 0], V=Vb[t, 0], menor_esperado=np.nan),
             Vs[:, t], ps[:, t], m=mF4, extra=dict(topico=TID(t), V_antes_atribuicao=Va[t, 0]))
    p1 = 100 * PR[y == 0, t].mean(); p2 = 100 * PR[y == 1, t].mean()
    p1d = np.mean([PR[i][y[i] == 0, t].mean() for i in S_R]) * 100; p2d = np.mean([PR[i][y[i] == 1, t].mean() for i in S_R]) * 100
    linhas.append(dict(topico=TID(t), rotulo=rotulo(t), pct_1dono=p1, pct_2mais=p2, razao=p2 / p1 if p1 else np.nan, pct_1dono_pond=p1d, pct_2mais_pond=p2d,
                       taxa_2mais_com_topico=100 * tx_com[t, 0], taxa_2mais_sem_topico=100 * tx_sem[t, 0], phi=phi_b[t, 0]))
F4 = pd.DataFrame(linhas); F4.to_csv(mc.DIR_MINER / "005_f4_topico_reuso.csv", index=False)
print(f"skills: {len(y)} (2+ donos: {y.sum()}, {y.mean():.1%})")
print(F4.round(2).to_string(index=False))
""")

md(r"""
### 12.5 Todos os testes (Holm por família)
""")

code(r"""
TT = pd.DataFrame(TESTES)
TT["p_holm"] = np.nan
for f in TT.familia.unique():
    m = TT.familia == f; TT.loc[m, "p_holm"] = tc.holm(TT.loc[m, "p"].fillna(1).values)
TT["relacao"] = (TT.V >= tc.LIMIAR) & (TT.p_holm < 0.05)
TT["robusta"] = TT.relacao & (TT.frac_sorteios_passa >= tc.ROBUSTO)
f3 = F3.assign(teste=lambda d: d.topico + " × " + d.area)[["familia", "teste", "topico", "V", "p", "p_holm", "V_1dono_mediana", "frac_sorteios_passa", "relacao", "robusta"]]
TODOS_T = pd.concat([TT, f3], ignore_index=True); TODOS_T.to_csv(mc.DIR_MINER / "005_testes.csv", index=False)
print(TT[["familia", "teste", "n", "V", "p_holm", "V_1dono_mediana", "frac_sorteios_passa", "relacao", "robusta", "V_antes_atribuicao"]].round(3).to_string(index=False))
print("\nresumo por família:"); print(TODOS_T.groupby("familia").agg(testes=("teste", "size"), relacao=("relacao", "sum"), robusta=("robusta", "sum")))
print(f"\ntempo total: {(time.time() - T0) / 60:.1f} min")
""")

nb = nbf.v4.new_notebook(); nb["cells"] = C
nb["metadata"]["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
destino = Path(__file__).resolve().parents[1] / "005_guardrails_topicos.ipynb"
nbf.write(nb, destino)
print("escrito:", destino)


# =====================================================================================
# Notebook 005b — sensibilidade ao corpus completo (separado por limite de memória;
# mudança posterior à 1.ª execução, interrompida pelo sistema). Executar DEPOIS do 005.
# =====================================================================================
C = []
md(r"""
# Rodada 005b — Sensibilidade: tópicos de guardrail no corpus completo

Complemento de `005_guardrails_topicos.ipynb` (executar depois dele). Separado do notebook principal porque a 1.ª execução da rodada foi interrompida pelo sistema por falta de memória; o conteúdo é o previsto no plano (`docs/02-mineracao/005-plano.md`, sensibilidade 3).

**Pergunta:** os tópicos mudam se o corpus incluir também a fonte S sozinha (precisão 52%) e as frases introdutórias? Mesmo pipeline A (mesmo modelo de embeddings, UMAP e configuração D1 do 005: `min_cluster_size` escolhido, sem redução), ajustado nos textos distintos de skills do treino de **todas** as fontes. Comparação nos textos em comum com o corpus principal (NMI) e, para cada tópico do completo, a fração de textos que só existem fora do principal e o tópico do principal com maior sobreposição.
""")

code(r"""
import sys, gc, json, time, warnings
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from pathlib import Path
RAIZ = Path.cwd().resolve()
while not (RAIZ / "codigo" / "scripts").exists():
    RAIZ = RAIZ.parent
sys.path.insert(0, str(RAIZ / "codigo" / "scripts"))
import mineracao_comum as mc
import topicos_comum as tc
from umap import UMAP
from hdbscan import HDBSCAN
from bertopic import BERTopic
from sklearn.metrics import adjusted_rand_score as ARI, normalized_mutual_info_score as NMI

SEED = tc.SEED
UMAP_PARAMS = dict(n_neighbors=15, n_components=5, min_dist=0.0, metric="cosine", random_state=SEED)
MIN_SAMPLES = 10
DIR_CACHE = mc.DIR_MINER / "005_cache"
CFG = json.loads((mc.DIR_MINER / "005_config_final.json").read_text(encoding="utf-8"))
MCS = CFG["min_cluster_size"]; assert CFG["reducao"] is None and CFG["n_neighbors"] == 15
print("configuração herdada do 005 (desvio D1, sem redução): min_cluster_size", MCS)
arq_rot = RAIZ / "codigo" / "notebooks" / "geradores" / "005_rotulos.json"
ROT = json.loads(arq_rot.read_text(encoding="utf-8")) if arq_rot.exists() else {}
TOPA = pd.read_csv(mc.DIR_MINER / "005_topicos_A.csv").set_index("topico")
rotulo = lambda tid: ROT.get(tid, TOPA.loc[tid, "rotulo"])

tr = pd.read_parquet(mc.DIR_ANALITICO / "guardrails_trechos.parquet", columns=["file_sha", "fonte", "eh_introducao", "texto_limpo"])
atr = pd.read_parquet(mc.DIR_MINER / "001_atribuicoes.parquet", columns=["file_sha", "conjunto"])
tr = tr.merge(atr, on="file_sha", how="left", validate="m:1")
TXT_TR_C = np.array(sorted(set(tr.loc[tr.conjunto == "treino", "texto_limpo"])))
TXT_PRINC = set(tr.loc[tr.fonte.isin(["I", "S+I"]) & ~tr.eh_introducao, "texto_limpo"])
del tr; gc.collect()
tx = pd.read_parquet(mc.DIR_MINER / "005_textos_topicos.parquet")
tx = tx[tx.conjunto == "treino"]
TODOS = pd.read_parquet(mc.DIR_MINER / "005_embeddings_textos.parquet").texto.values
POS = pd.Series(np.arange(len(TODOS)), index=TODOS)
E_TR_C = np.load(mc.DIR_MINER / "005_embeddings.npy", mmap_mode="r")[np.sort(POS.loc[TXT_TR_C].values)]
assert np.array_equal(TODOS[np.sort(POS.loc[TXT_TR_C].values)], TXT_TR_C)  # TODOS e TXT_TR_C estão ordenados
E_TR_C = np.ascontiguousarray(E_TR_C)
print("textos distintos do treino, corpus completo:", len(TXT_TR_C), "| do principal:", len(tx))
""")

code(r"""
class ProjecaoPronta:
    def __init__(self, Z): self.Z = Z
    def fit(self, X, y=None): return self
    def transform(self, X): return self.Z

def renumerar(m):
    lab = np.array(m.topics_); tam = pd.Series(lab[lab >= 0]).value_counts()
    ordem = {t: i for i, t in enumerate(tam.index)}
    return np.array([ordem.get(t, -1) for t in lab]), dict(sorted({ordem[t]: [w for w, _ in m.get_topic(t)][:tc.N_TERMOS] for t in tam.index}.items()))

arq = DIR_CACHE / ("completo_treino_" + "_".join(f"{k}-{v}" for k, v in sorted(UMAP_PARAMS.items())) + ".npy")
t0 = time.time()
if arq.exists() and np.load(arq, mmap_mode="r").shape[0] == len(TXT_TR_C):
    Z_C = np.load(arq)
else:
    Z_C = UMAP(**UMAP_PARAMS).fit_transform(E_TR_C).astype(np.float32); np.save(arq, Z_C)
print(f"UMAP: {time.time() - t0:.0f} s")
# 1.ª execução do 005b: o valor absoluto min_cluster_size = 120 deu 3 tópicos (um com 99% dos textos) no corpus 2,8× maior.
# Desvio declarado: aplicar a mesma REGRA D1 (menor min_cluster_size com 15–30 tópicos) numa grade dobrada.
GRADE_C = [120, 240, 480, 960]
linhas = []
for mcs in GRADE_C:
    lab = HDBSCAN(min_cluster_size=mcs, min_samples=MIN_SAMPLES, metric="euclidean", cluster_selection_method="eom").fit(Z_C).labels_
    tam = np.bincount(lab[lab >= 0]) if (lab >= 0).any() else np.array([0])
    linhas.append(dict(min_cluster_size=mcs, n_topicos=int(lab.max() + 1), frac_ruido=float(np.mean(lab == -1)), maior_topico_frac=float(tam.max() / len(lab))))
GRADE_HC = pd.DataFrame(linhas); GRADE_HC.to_csv(mc.DIR_MINER / "005_completo_grade.csv", index=False)
print(GRADE_HC.round(3).to_string(index=False))
eleg = GRADE_HC[GRADE_HC.n_topicos.between(15, 30)]
MCS_C = int(eleg.min_cluster_size.min()) if len(eleg) else MCS
print("min_cluster_size do completo pela regra D1:", MCS_C, "" if len(eleg) else "(nenhum valor da grade dá 15–30 tópicos; mantido o do principal)")
m = BERTopic(umap_model=ProjecaoPronta(Z_C), hdbscan_model=HDBSCAN(min_cluster_size=MCS_C, min_samples=MIN_SAMPLES, metric="euclidean", cluster_selection_method="eom"),
             vectorizer_model=tc.vetorizador_ctfidf(), top_n_words=tc.N_TERMOS, calculate_probabilities=False, verbose=False)
m.fit_transform(list(TXT_TR_C), embeddings=E_TR_C)
N_BRUTOS_C = int(max(m.topics_) + 1); RUIDO_C = float(np.mean(np.array(m.topics_) == -1))
LAB_C_ANT, TERMOS_C = renumerar(m); del m, Z_C; gc.collect()
Cn = np.stack([E_TR_C[LAB_C_ANT == t].mean(0) for t in range(len(TERMOS_C))]); Cn /= np.linalg.norm(Cn, axis=1, keepdims=True)
LAB_C = np.where(LAB_C_ANT >= 0, LAB_C_ANT, (E_TR_C @ Cn.T).argmax(1))
print(f"tópicos {N_BRUTOS_C} (sem redução) | ruído {RUIDO_C:.1%} | {time.time() - t0:.0f} s")
""")

code(r"""
mapa_c = pd.Series(LAB_C, index=TXT_TR_C)
assert set(tx.texto) <= set(TXT_TR_C)
lc = mapa_c.loc[tx.texto.values].values; la = tx.topico_A.values
NMI_C, ARI_C = NMI(la, lc), ARI(la, lc)
print(f"NMI principal × completo nos {len(tx)} textos em comum: {NMI_C:.3f} | ARI {ARI_C:.3f}")
so_fora = ~np.isin(TXT_TR_C, list(TXT_PRINC))
print(f"textos do completo que só existem fora do principal: {so_fora.mean():.1%}")
linhas = []
for t in range(len(TERMOS_C)):
    mk = LAB_C == t; cm = pd.Series(la[lc == t]).value_counts()
    tid = f"T{int(cm.index[0]):02d}" if len(cm) else ""
    linhas.append(dict(topico_C=f"C{t:02d}", termos=", ".join(TERMOS_C[t]), textos=int(mk.sum()), frac_textos=float(mk.mean()),
                       frac_so_fora_do_principal=float(so_fora[mk].mean()), textos_em_comum=int((lc == t).sum()),
                       topico_A_mais_comum=tid, rotulo_A=rotulo(tid) if tid else "", frac_sobreposicao=float(cm.iloc[0] / cm.sum()) if len(cm) else np.nan))
TOP_C = pd.DataFrame(linhas); TOP_C.to_csv(mc.DIR_MINER / "005_completo_topicos.csv", index=False)
print(TOP_C.drop(columns=["frac_textos"]).round(3).to_string(index=False))
ca = pd.crosstab(pd.Series(la).map(lambda t: f"T{t:02d}"), pd.Series(lc).map(lambda t: f"C{t:02d}"))
dest = pd.DataFrame(dict(rotulo=[rotulo(i) for i in ca.index], destino=ca.idxmax(1), frac=(ca.max(1) / ca.sum(1)).round(3)))
dest.to_csv(mc.DIR_MINER / "005_completo_destino_A.csv")
print("\ntópico do principal → tópico do completo que mais recebe seus textos:"); print(dest.to_string())
pd.DataFrame([dict(nota="corpus completo", n_textos=len(TXT_TR_C), min_cluster_size=MCS_C, n_topicos=N_BRUTOS_C, frac_ruido=RUIDO_C,
                   nmi_com_principal=NMI_C, ari_com_principal=ARI_C, frac_textos_so_fora_principal=float(so_fora.mean()))]) \
  .to_csv(mc.DIR_MINER / "005_sensibilidade_completo.csv", index=False)
""")


code(r"""
# Cobertura sem reagrupar: cosseno de cada texto do completo com o centróide mais próximo dos tópicos A (membros do principal)
txa = tx[tx.topico_A_antes >= 0]
EA = E_TR_C[pd.Series(np.arange(len(TXT_TR_C)), index=TXT_TR_C).loc[txa.texto.values].values]
CA = np.stack([EA[txa.topico_A_antes.values == t].mean(0) for t in range(txa.topico_A_antes.max() + 1)]); CA /= np.linalg.norm(CA, axis=1, keepdims=True)
cmax = (E_TR_C @ CA.T).max(1)
dentro = ~so_fora
q = lambda x: f"mediana {np.median(x):.3f}, p10 {np.percentile(x, 10):.3f}, p90 {np.percentile(x, 90):.3f}"
limiar = float(np.percentile(cmax[dentro], 10))
print("cosseno com o centróide A mais próximo — textos do principal:", q(cmax[dentro]))
print("                                       — textos só fora do principal:", q(cmax[so_fora]))
print(f"textos fora do principal abaixo do p10 dos de dentro ({limiar:.3f}): {np.mean(cmax[so_fora] < limiar):.1%} (esperado 10% se cobertos igualmente)")
pd.DataFrame([dict(grupo="principal", n=int(dentro.sum()), cos_mediana=float(np.median(cmax[dentro])), frac_abaixo_p10=0.10),
              dict(grupo="so_fora_do_principal", n=int(so_fora.sum()), cos_mediana=float(np.median(cmax[so_fora])), frac_abaixo_p10=float(np.mean(cmax[so_fora] < limiar)))]) \
  .to_csv(mc.DIR_MINER / "005_completo_cobertura.csv", index=False)
""")

nb = nbf.v4.new_notebook(); nb["cells"] = C
nb["metadata"]["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
destino = Path(__file__).resolve().parents[1] / "005b_guardrails_corpus_completo.ipynb"
nbf.write(nb, destino)
print("escrito:", destino)
