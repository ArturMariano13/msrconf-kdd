"""Funções da rodada 005 (modelagem de tópicos dos guardrails).

Coerência NPMI e c_v, diversidade, sorteios de 1 por dono, testes de
associação (V de Cramér, resíduos ajustados, Holm, phi vetorizado para
tabelas 2 x 2). Parâmetros que afetam resultados ficam nas constantes, com a
decisão ao lado (dec. 022 e 023).
"""
from __future__ import annotations

import itertools

import numpy as np
import pandas as pd
from scipy import sparse, stats
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, CountVectorizer

SEED = 42
N_SORTEIOS = 200            # dec. 013
LIMIAR, ROBUSTO = 0.10, 0.80  # dec. 014
N_TERMOS = 10               # termos por tópico (coerência, diversidade, leitura)

# Stopwords (dec. 022): lista do sklearn + resíduos de contração que o
# token_pattern padrão gera ("don't" -> "don").
RESIDUOS_CONTRACAO = {"don", "doesn", "didn", "isn", "aren", "wasn", "weren", "won", "wouldn",
                      "shouldn", "couldn", "hasn", "haven", "hadn", "ll", "ve", "re", "let",
                      # texto_limpo não tem apóstrofo: "don't" chega como "dont" (correção pós 1.ª execução
                      # interrompida; era a intenção do plano, não critério novo)
                      "dont", "doesnt", "didnt", "isnt", "arent", "wasnt", "werent", "wont", "wouldnt",
                      "shouldnt", "couldnt", "hasnt", "havent", "hadnt", "cant", "youre", "youll", "youve",
                      "its", "thats", "theres", "lets"}
STOPWORDS = sorted(set(ENGLISH_STOP_WORDS) | RESIDUOS_CONTRACAO)
TOKEN_PATTERN = r"(?u)\b[a-z][a-z0-9]+\b"   # começa com letra; descarta números soltos


def vetorizador_ctfidf() -> CountVectorizer:
    """Vetorizador do c-TF-IDF do BERTopic (min_df sobre documentos-tópico)."""
    return CountVectorizer(stop_words=STOPWORDS, token_pattern=TOKEN_PATTERN, ngram_range=(1, 2), min_df=1)


def vetorizador_lda() -> CountVectorizer:
    return CountVectorizer(stop_words=STOPWORDS, token_pattern=TOKEN_PATTERN, ngram_range=(1, 1),
                           min_df=5, max_df=0.5)


def vetorizador_referencia() -> CountVectorizer:
    """Matriz de referência da coerência: mesmos tokens para A e B."""
    return CountVectorizer(stop_words=STOPWORDS, token_pattern=TOKEN_PATTERN, ngram_range=(1, 2),
                           min_df=1, binary=True, dtype=np.float32)


# ---------------------------------------------------------------- coerência
class Referencia:
    """Coocorrência documental para NPMI (documento = texto distinto)."""

    def __init__(self, textos):
        self.vec = vetorizador_referencia()
        self.B = self.vec.fit_transform(textos).tocsc()
        self.N = self.B.shape[0]
        self.df = np.asarray(self.B.sum(axis=0)).ravel()
        self.vocab = self.vec.get_feature_names_out()
        self.idx = {t: i for i, t in enumerate(self.vocab)}
        self.analisador = self.vec.build_analyzer()

    def npmi(self, termos) -> float:
        """NPMI médio dos pares; termo ausente da referência é ignorado;
        par com palavra em comum ("unit"/"unit test") é ignorado."""
        termos = [t for t in termos if t in self.idx]
        if len(termos) < 2:
            return np.nan
        ids = [self.idx[t] for t in termos]
        sub = self.B[:, ids]
        co = (sub.T @ sub).toarray()
        vals = []
        for i, j in itertools.combinations(range(len(ids)), 2):
            if set(termos[i].split()) & set(termos[j].split()):
                continue
            pij = co[i, j] / self.N
            if pij == 0:
                vals.append(-1.0)
                continue
            pi, pj = self.df[ids[i]] / self.N, self.df[ids[j]] / self.N
            if pij >= 1:
                vals.append(1.0)
                continue
            vals.append(np.log(pij / (pi * pj)) / -np.log(pij))
        return float(np.mean(vals)) if vals else np.nan

    def npmi_topicos(self, topicos: dict) -> pd.Series:
        return pd.Series({k: self.npmi(v) for k, v in topicos.items()})

    def nula(self, n_conj: int = 200, n_termos: int = N_TERMOS, seed: int = SEED) -> np.ndarray:
        rng = np.random.default_rng(seed)
        uni = np.array([i for i, t in enumerate(self.vocab) if " " not in t])
        p = self.df[uni] / self.df[uni].sum()
        return np.array([self.npmi(list(self.vocab[rng.choice(uni, n_termos, replace=False, p=p)]))
                         for _ in range(n_conj)])


def coerencia_cv(topicos: dict, textos, analisador) -> pd.Series:
    """c_v do gensim com tokens do mesmo analisador (unigramas + bigramas)."""
    from gensim.corpora import Dictionary
    from gensim.models import CoherenceModel
    toks = [analisador(t) for t in textos]
    dic = Dictionary(toks)
    chaves = list(topicos)
    lista = [[w for w in topicos[k] if w in dic.token2id] for k in chaves]
    cm = CoherenceModel(topics=lista, texts=toks, dictionary=dic, coherence="c_v", processes=1, topn=N_TERMOS)
    return pd.Series(cm.get_coherence_per_topic(), index=chaves)


def diversidade(topicos: dict) -> float:
    todos = [t for v in topicos.values() for t in v[:N_TERMOS]]
    return len(set(todos)) / len(todos) if todos else np.nan


# ----------------------------------------------------------- 1 por dono
def sorteios(owners, n: int = N_SORTEIOS, seed: int = SEED) -> list[np.ndarray]:
    """1 conteúdo por dono: permutação e primeiro de cada dono (dec. 013)."""
    oc = pd.Series(owners).astype("category").cat.codes.values
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(n):
        perm = rng.permutation(len(oc))
        _, prim = np.unique(oc[perm], return_index=True)
        out.append(np.sort(perm[prim]))
    return out


# ------------------------------------------------------------- testes
def cramer(t) -> dict:
    t = np.asarray(t, float)
    t = t[t.sum(axis=1) > 0][:, t.sum(axis=0) > 0]
    if min(t.shape) < 2:
        return dict(chi2=np.nan, gl=0, p=np.nan, V=np.nan, n=int(t.sum()), menor_esperado=np.nan)
    chi2, p, gl, esp = stats.chi2_contingency(t, correction=False)
    n = t.sum()
    k = min(t.shape) - 1
    return dict(chi2=chi2, gl=gl, p=p, V=np.sqrt(chi2 / (n * k)), n=int(n), menor_esperado=esp.min())


def residuos(t) -> np.ndarray:
    t = np.asarray(t, float)
    n = t.sum()
    r = t.sum(1, keepdims=True)
    c = t.sum(0, keepdims=True)
    e = r @ c / n
    with np.errstate(divide="ignore", invalid="ignore"):
        return (t - e) / np.sqrt(e * (1 - r / n) * (1 - c / n))


def holm(p) -> np.ndarray:
    p = np.asarray(p, float)
    m = len(p)
    o = np.argsort(p)
    adj = np.empty(m)
    run = 0.0
    for i, j in enumerate(o):
        run = max(run, (m - i) * p[j])
        adj[j] = min(1.0, run)
    return adj


def phi_2x2(P, A):
    """Para matrizes binárias P (n × T) e A (n × K): |phi| (= V de Cramér 2 × 2),
    p do χ² sem correção, e as taxas P(A | P) e P(A | não P). Saídas T × K."""
    P = np.asarray(P, float)
    A = np.asarray(A, float)
    n = P.shape[0]
    a = P.T @ A                          # P=1, A=1
    nP = P.sum(0)[:, None]
    nA = A.sum(0)[None, :]
    b = nP - a                           # P=1, A=0
    c = nA - a                           # P=0, A=1
    d = n - a - b - c
    den = np.sqrt(nP * (n - nP) * nA * (n - nA))
    with np.errstate(divide="ignore", invalid="ignore"):
        phi = (a * d - b * c) / den
        chi2 = n * phi ** 2
        p = stats.chi2.sf(chi2, 1)
        taxa_com = a / nP
        taxa_sem = c / (n - nP)
    return np.abs(phi), p, phi, taxa_com, taxa_sem


def ic(x):
    x = np.asarray(x, float)
    return np.nanmean(x), np.nanpercentile(x, 2.5), np.nanpercentile(x, 97.5)
