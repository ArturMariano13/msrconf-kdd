"""Errata da rodada 005 (parecer 005, pontos 2 e 3). Não reexecuta modelos.

1. Margem entre o 1.º e o 2.º centróide mais próximos (texto de ruído vs. membros),
   a partir de 005_embeddings.npy e 005_textos_topicos.parquet.
2. V de Cramér de tópico × grupo (dominante e presença de cada tópico) dentro de
   estratos de nº de trechos do principal (1 / 2–3 / 4+), mesmo teste da dec. 014
   (V, Holm na família de cada estrato), e alguns pares de F3.

Uso: PYTHONIOENCODING=utf-8 python codigo/scripts/v02_errata_005.py
Saídas: data/intermediario/mineracao/005_errata_margem.csv, 005_errata_estratos.csv
"""
import numpy as np
import pandas as pd
from scipy import stats

import mineracao_comum as mc
import topicos_comum as tc

# ---------------------------------------------------------------- 1. margem
tx = pd.read_parquet(mc.DIR_MINER / "005_textos_topicos.parquet")
tr = tx[tx.conjunto == "treino"]
todos = pd.read_parquet(mc.DIR_MINER / "005_embeddings_textos.parquet").texto.values
pos = pd.Series(np.arange(len(todos)), index=todos)
E = np.load(mc.DIR_MINER / "005_embeddings.npy")[pos.loc[tr.texto.values].values]
lab = tr.topico_A_antes.values
n = lab.max() + 1
C = np.stack([E[lab == t].mean(0) for t in range(n)])
C /= np.linalg.norm(C, axis=1, keepdims=True)
S = np.sort(E @ C.T, axis=1)
marg = S[:, -1] - S[:, -2]
ruido = lab == -1
linhas = []
for nome, m in [("ruido", ruido), ("membros", ~ruido)]:
    linhas.append(dict(grupo=nome, n=int(m.sum()), margem_mediana=float(np.median(marg[m])),
                       frac_margem_menor_002=float(np.mean(marg[m] < 0.02))))
M = pd.DataFrame(linhas)
M.to_csv(mc.DIR_MINER / "005_errata_margem.csv", index=False)
print(M.round(3).to_string(index=False))

# ------------------------------------------------------------- 2. estratos
sk = pd.read_parquet(mc.DIR_MINER / "005_skills_topicos.parquet")
TOP = [c for c in sk.columns if c.startswith("T") and c[1:].isdigit()]
print("\nSpearman nº de trechos × nº de tópicos presentes:",
      round(stats.spearmanr(sk.n_trechos_principal, sk[TOP].sum(1)).statistic, 3))
print("média de trechos por grupo:", sk.groupby("grupo_A").n_trechos_principal.mean().round(1).to_dict())
sk["estrato"] = pd.cut(sk.n_trechos_principal, [0, 1, 3, np.inf], labels=["1", "2-3", "4+"])
linhas = []
for est in ["base", "1", "2-3", "4+"]:
    d = sk if est == "base" else sk[sk.estrato == est]
    testes = [("dominante", tc.cramer(pd.crosstab(d.dominante, d.grupo_A).values))]
    testes += [(t, tc.cramer(pd.crosstab(d[t], d.grupo_A).values)) for t in TOP]
    ph = tc.holm([r["p"] for _, r in testes])
    for (t, r), p in zip(testes, ph):
        linhas.append(dict(estrato=est, n=len(d), teste=t, V=r["V"], p_holm=p, relacao=(r["V"] >= tc.LIMIAR) and (p < 0.05)))
EST = pd.DataFrame(linhas)
# F3: pares principais, phi por estrato
areas = pd.read_parquet(mc.DIR_MINER / "004_areas_por_skill.parquet", columns=["file_sha", "full_SCM_mencao", "full_TST_mencao", "full_SEG_mencao", "full_DES_UI_mencao"])
sk2 = sk.merge(areas, on="file_sha", validate="1:1")
for t, a in [("T03", "SCM"), ("T07", "TST"), ("T01", "SEG"), ("T00", "DES_UI")]:
    for est in ["base", "1", "2-3", "4+"]:
        d = sk2 if est == "base" else sk2[sk2.estrato == est]
        V, p, *_ = tc.phi_2x2(d[[t]].values.astype(int), d[[f"full_{a}_mencao"]].values.astype(int))
        EST.loc[len(EST)] = dict(estrato=est, n=len(d), teste=f"{t} × {a}", V=float(V[0, 0]), p_holm=np.nan, relacao=np.nan)
EST.to_csv(mc.DIR_MINER / "005_errata_estratos.csv", index=False)
print(EST.pivot(index="teste", columns="estrato", values="V")[["base", "1", "2-3", "4+"]].round(3).to_string())
print(EST.groupby("estrato").n.first().to_dict())
