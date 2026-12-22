"""Etapa 1 do notebook 03 (banco inteiro) fora do Colab, em paralelo nos núcleos do computador.

Executa o MESMO código do notebook (as células são lidas do próprio .ipynb), só que num script, onde o
multiprocessing funciona também no Windows. Os resultados (`part-NNNNN_{skills,frases}.parquet` e
`_meta.json`) são idênticos aos do Colab e vão para `data/intermediario/bertopic_completo/shards/`.
Depois, copie esses arquivos para `Trabalho de KDD/saidas/bertopic_completo/shards/` no Drive: o notebook
pula os shards que já estão lá.

Uso (da raiz do repositório):
    python codigo/scripts/processar_shards_local.py                 # todos os pendentes, do último para o 1º
    python codigo/scripts/processar_shards_local.py 30 29 28        # só estes shards
    python codigo/scripts/processar_shards_local.py --processos 12
"""
import argparse
import json
import os
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
NOTEBOOK = RAIZ / "codigo" / "notebooks" / "03_guardrails_bertopic_completo.ipynb"

# --- parâmetros que no notebook vêm das células 0.1 e 0.2 ---
REPO_HF = "mvaccargiu/gitskills"
REVISAO_HF = "ae4ecf2e96889dbf258c9af3a3e77e1f3ff95eb3"
PASTA_SHARDS = RAIZ / "data" / "intermediario" / "bertopic_completo" / "shards"
PASTA_HF = RAIZ / "data" / "gitskills_hf"
APAGAR_SHARD_APOS = True
N_PROCESSOS = max(1, (os.cpu_count() or 2) - 2)

# --- código do notebook: regras (1.1–1.4) e processar_shard, lidos do .ipynb ---
import gc, hashlib, re, time                                      # noqa: E401,F401  (usados pelo código do notebook)
from multiprocessing import Pool                                  # noqa: F401
import numpy as np                                                # noqa: F401
import pandas as pd                                               # noqa: F401
import pyarrow.compute as pc                                      # noqa: F401
import pyarrow.parquet as pq                                      # noqa: F401
from huggingface_hub import HfApi, hf_hub_download                # noqa: F401
from langdetect import DetectorFactory, detect_langs              # noqa: F401

DetectorFactory.seed = 0
_celulas = ["".join(c["source"]) for c in json.loads(NOTEBOOK.read_text(encoding="utf-8"))["cells"]
            if c["cell_type"] == "code"]
_regras = [c for c in _celulas if "RE_TITULO_GUARDRAIL = re.compile" in c]
_shard = [c for c in _celulas if "def processar_shard" in c]
assert len(_regras) == 1 and len(_shard) == 1, "células do notebook não encontradas"
exec(_regras[0].split("# Teste rápido")[0])
exec(_shard[0])


def main():
    global N_PROCESSOS
    ap = argparse.ArgumentParser()
    ap.add_argument("shards", nargs="*", type=int, help="números dos shards (padrão: todos os pendentes)")
    ap.add_argument("--processos", type=int, default=N_PROCESSOS)
    args = ap.parse_args()
    N_PROCESSOS = args.processos
    PASTA_SHARDS.mkdir(parents=True, exist_ok=True)
    PASTA_HF.mkdir(parents=True, exist_ok=True)

    todos = sorted(f for f in HfApi().list_repo_files(REPO_HF, repo_type="dataset", revision=REVISAO_HF)
                   if f.startswith("data/artifacts/") and f.endswith(".parquet"))
    if args.shards:
        escolhidos = [f"data/artifacts/part-{n:05d}.parquet" for n in args.shards]
        assert set(escolhidos) <= set(todos), "shard inexistente"
    else:
        escolhidos = todos[::-1]     # do último para o primeiro: o Colab vai do primeiro para o último
    print(f"{len(escolhidos)} shard(s), {N_PROCESSOS} processos, saída em {PASTA_SHARDS}", flush=True)
    t0 = time.time()
    for i, nome in enumerate(escolhidos, 1):
        print(f"[{i:>2}/{len(escolhidos)}] {Path(nome).name}: {processar_shard(nome)}", flush=True)
        gc.collect()
    print(f"Concluído em {(time.time() - t0) / 60:.1f} min", flush=True)


if __name__ == "__main__":
    main()
