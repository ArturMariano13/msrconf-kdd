"""Funções reutilizáveis da mineração (rodada 001 em diante).

Representação TF-IDF/LSA, ajuste de K-Means e NMF, coerência NPMI,
estabilidade por subamostragem e concentração por dono. Parâmetros que afetam
resultados ficam nas constantes abaixo, com o registro de decisão ao lado.
"""
from __future__ import annotations

import itertools
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse
from sklearn.cluster import KMeans
from sklearn.decomposition import NMF, TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import adjusted_rand_score
from sklearn.preprocessing import normalize

RAIZ = Path(__file__).resolve().parents[2]
DIR_ANALITICO = RAIZ / "data" / "analitico"
DIR_MINER = RAIZ / "data" / "intermediario" / "mineracao"
DIR_FIG = RAIZ / "docs" / "02-mineracao" / "figuras"

SEED = 42  # mesma semente do pipeline de dados (config.py)

# TF-IDF (dec. 009)
TFIDF_PARAMS = dict(
    stop_words="english",
    ngram_range=(1, 2),
    min_df=5,
    max_df=0.5,
    sublinear_tf=True,
    max_features=40_000,
    dtype=np.float32,
)
N_COMP_LSA = 100  # dec. 009

# Algoritmos (dec. 010)
KMEANS_N_INIT = 10
NMF_PARAMS = dict(init="nndsvda", beta_loss="frobenius", max_iter=1000)
N_TERMOS_COERENCIA = 10
N_TERMOS_DESCRICAO = 12


# ------------------------------------------------------------------ dados
def carregar_populacao() -> pd.DataFrame:
    """População principal com o texto (junção 1:1 por file_sha)."""
    pop = pd.read_parquet(DIR_ANALITICO / "populacao_principal.parquet")
    txt = pd.read_parquet(DIR_ANALITICO / "conteudos_texto.parquet",
                          columns=["file_sha", "texto_limpo"])
    df = pop.merge(txt, on="file_sha", how="left", validate="1:1")
    assert df["texto_limpo"].notna().all()
    return df.sort_values("file_sha").reset_index(drop=True)


# ------------------------------------------------------------ representação
def ajustar_tfidf(textos, **kw) -> tuple[TfidfVectorizer, sparse.csr_matrix]:
    params = {**TFIDF_PARAMS, **kw}
    vec = TfidfVectorizer(**params)
    X = vec.fit_transform(textos)
    return vec, X.tocsr()


def ajustar_lsa(X, n_comp: int = N_COMP_LSA, seed: int = SEED):
    svd = TruncatedSVD(n_components=n_comp, random_state=seed)
    Z = normalize(svd.fit_transform(X))
    return svd, Z


# ------------------------------------------------------------- algoritmos
def ajustar_kmeans(Z, k: int, seed: int = SEED) -> KMeans:
    return KMeans(n_clusters=k, n_init=KMEANS_N_INIT, random_state=seed).fit(Z)


def ajustar_nmf(X, k: int, seed: int = SEED) -> NMF:
    return NMF(n_components=k, random_state=seed, **NMF_PARAMS).fit(X)


def termos_por_grupo(X, rotulos, vocab, n: int = N_TERMOS_DESCRICAO) -> dict[int, list[str]]:
    """Termos de maior TF-IDF médio entre os membros de cada grupo."""
    out = {}
    for g in np.unique(rotulos):
        media = np.asarray(X[rotulos == g].mean(axis=0)).ravel()
        out[int(g)] = [vocab[i] for i in np.argsort(-media)[:n]]
    return out


def termos_por_topico(nmf: NMF, vocab, n: int = N_TERMOS_DESCRICAO) -> dict[int, list[str]]:
    return {t: [vocab[i] for i in np.argsort(-linha)[:n]] for t, linha in enumerate(nmf.components_)}


# --------------------------------------------------------------- coerência
class Coerencia:
    """NPMI médio entre pares de termos, por coocorrência em documentos.

    Pares em que um termo contém o outro como palavra (``unit``/``unit test``)
    são ignorados: coocorrem por construção do vocabulário de bigramas.
    """

    def __init__(self, X, vocab):
        self.B = (X > 0).astype(np.float32).tocsc()
        self.N = self.B.shape[0]
        self.df = np.asarray(self.B.sum(axis=0)).ravel()
        self.idx = {t: i for i, t in enumerate(vocab)}

    @staticmethod
    def _sobrepoe(a: str, b: str) -> bool:
        pa, pb = set(a.split()), set(b.split())
        return bool(pa & pb)

    def npmi(self, termos: list[str]) -> float:
        ids = [self.idx[t] for t in termos]
        sub = self.B[:, ids]
        co = (sub.T @ sub).toarray()
        vals = []
        for i, j in itertools.combinations(range(len(ids)), 2):
            if self._sobrepoe(termos[i], termos[j]):
                continue
            pij = co[i, j] / self.N
            if pij == 0:
                vals.append(-1.0)
                continue
            pi, pj = self.df[ids[i]] / self.N, self.df[ids[j]] / self.N
            vals.append(np.log(pij / (pi * pj)) / -np.log(pij))
        return float(np.mean(vals)) if vals else np.nan

    def referencia_nula(self, vocab, n_conj: int = 200, n_termos: int = N_TERMOS_COERENCIA,
                        seed: int = SEED) -> np.ndarray:
        """NPMI de conjuntos sorteados com prob. proporcional à freq. documental."""
        rng = np.random.default_rng(seed)
        p = self.df / self.df.sum()
        vocab = np.asarray(vocab)
        return np.array([self.npmi(list(vocab[rng.choice(len(vocab), n_termos, replace=False, p=p)]))
                         for _ in range(n_conj)])


# ------------------------------------------------------------ estabilidade
def estabilidade(ajustar_e_rotular, n_docs: int, n_rep: int = 5, frac: float = 0.9) -> float:
    """ARI médio entre pares de ajustes em subamostras (sementes 0..n_rep-1).

    ``ajustar_e_rotular(indices, seed)`` ajusta sobre ``indices`` e devolve os
    rótulos de TODOS os n_docs documentos.
    """
    partes = []
    for s in range(n_rep):
        rng = np.random.default_rng(s)
        idx = np.sort(rng.choice(n_docs, int(frac * n_docs), replace=False))
        partes.append(ajustar_e_rotular(idx, s))
    return float(np.mean([adjusted_rand_score(a, b) for a, b in itertools.combinations(partes, 2)]))


# ------------------------------------------------------------ concentração
def concentracao_por_dono(df: pd.DataFrame, col_grupo: str, col_dono: str = "owner") -> pd.DataFrame:
    linhas = []
    for g, sub in df.groupby(col_grupo):
        cont = sub[col_dono].value_counts()
        quota = cont / cont.sum()
        linhas.append({
            col_grupo: g,
            "n": int(len(sub)),
            "n_donos": int(cont.size),
            "maior_dono": cont.index[0],
            "frac_maior_dono": float(quota.iloc[0]),
            "donos_efetivos": float(1 / (quota ** 2).sum()),
        })
    return pd.DataFrame(linhas)


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (np.nan, np.nan)
    p = k / n
    den = 1 + z ** 2 / n
    c = (p + z ** 2 / (2 * n)) / den
    m = z * np.sqrt(p * (1 - p) / n + z ** 2 / (4 * n ** 2)) / den
    return (c - m, c + m)
