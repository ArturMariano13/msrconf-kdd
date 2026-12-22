"""Gera codigo/notebooks/03_guardrails_bertopic_completo.ipynb (notebook do banco inteiro, via HuggingFace)."""
import json
import sys
from pathlib import Path

celulas = []


def md(texto):
    celulas.append({"cell_type": "markdown", "metadata": {}, "source": texto.strip("\n")})


def code(texto):
    celulas.append({"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [],
                    "source": texto.strip("\n")})


# ---------------------------------------------------------------------------------------------
md(r"""
# Guardrails em Agent Skills — BERTopic no banco inteiro (GitSkills via HuggingFace)

**Pergunta:** a mesma do notebook principal (`02_guardrails_bertopic_colab.ipynb`): que tipos de *guardrail*
(proibições, obrigações, pedidos de confirmação ao usuário) os autores de `SKILL.md` escrevem, e como eles se
distribuem? A diferença é o **corpus**: em vez da amostra SQLite (`agent_skills_sample.db`, 29.786 ocorrências,
13.000 conteúdos únicos), usamos o **dataset completo** publicado no HuggingFace
([`mvaccargiu/gitskills`](https://huggingface.co/datasets/mvaccargiu/gitskills)): 3.797.117 ocorrências de
`SKILL.md` em 282.200 repositórios, cerca de 1,8 milhão de conteúdos distintos.

As regras de pré-processamento e extração (Etapa 1) são **as mesmas** do notebook 02, copiadas sem mudança.
O que muda é **como** se processa, por causa da escala (~140× a amostra):

| Problema na escala completa | Solução neste notebook |
|---|---|
| A tabela `artifacts` tem 6,5 GB (31 arquivos Parquet) e não cabe na RAM do Colab | Processa **um arquivo (shard) por vez** e grava o resultado de cada um; nada do banco fica na memória |
| `langdetect` leva ~10 ms por skill (~5 h para 1,7 milhão) | Paraleliza nos núcleos da máquina e **retoma de onde parou** se a sessão cair |
| Milhões de frases: o UMAP e o HDBSCAN não rodam em milhões de pontos no Colab | Ajusta o BERTopic numa **amostra aleatória** de frases e atribui o tópico das demais pelos **vizinhos mais próximos** (k-NN) na amostra, na GPU |
| Embeddings de milhões de frases (~4–5 GB) | Calculados em **blocos**, gravados em disco (float16) e retomáveis |

**Roteiro**

| Etapa | O que faz | Principais saídas (em `saidas/bertopic_completo/` no Drive ou `data/intermediario/bertopic_completo/`) |
|---|---|---|
| 0 | Ambiente, caminhos, parâmetros, versão do dataset | — |
| 1 | Por shard: baixa, filtra representantes, corpo, idioma, extração (Regras S e I); depois consolida e deduplica | `shards/`, `skills_idioma.parquet`, `guardrails_frases.parquet`, `funil.csv` |
| 2 | Embeddings em blocos → BERTopic na amostra → k-NN para o resto; nomes, ruído, tamanhos | `embeddings/`, `modelo_bertopic_fit/`, `guardrails_com_topicos_bertopic.parquet`, `bertopic_topicos.csv` |
| 3 | Análises das RQs (como no 02): forma imperativa, repetição, HITL, tabela | `forma_imperativa_*.csv`, `repeticao_frases.*`, `hitl_por_micro_topico.csv`, `tabela_artigo_top10.csv` |
| 4 | Comparação com a amostra, limitações e como reproduzir | `comparacao_amostra.csv` |

**Ambiente recomendado:** Google Colab **com GPU** (*Ambiente de execução → Alterar o tipo → T4 GPU*). A Etapa 1
usa só CPU e é longa (horas); a Etapa 2 precisa de GPU. Tudo é gravado no Drive e cada célula pesada pula o que já
foi feito: se a sessão cair, basta *Executar tudo* de novo. Com milhões de frases em memória (Etapas 2 e 3), a RAM
padrão do Colab (12,7 GB) fica no limite: se houver **High-RAM** (Colab Pro), use.
""")

# ---------------------------------------------------------------------------------------------
md(r"""
---
# Etapa 0 — Configuração

## 0.1 Ambiente e caminhos (computador ou Google Colab)

- **No Google Colab**: instala as bibliotecas que faltam, monta o Google Drive e grava os resultados em
  `Trabalho de KDD/saidas/bertopic_completo/`. Os arquivos Parquet do HuggingFace são baixados para o disco
  **local** da máquina do Colab (`/content/gitskills_hf`), um por vez, e apagados depois de processados.
- **No computador** (clone do repositório): baixa para `data/gitskills_hf/` e grava em
  `data/intermediario/bertopic_completo/` (as duas pastas grandes estão no `.gitignore`). No Windows, o notebook
  processa os shards com 1 núcleo só; rode antes `python codigo/scripts/processar_shards_local.py`, que faz a
  Etapa 1 com o mesmo código em paralelo (~40 s a 3 min por shard com 14 processos), e o notebook pula os shards
  prontos. Execução de referência: local, 17–18/12/2026, RTX 2050 (4 GB), `torch` 2.14.1+cu126.
""")

code(r"""
import os
import subprocess
import sys
from pathlib import Path

EM_COLAB = "google.colab" in sys.modules

if EM_COLAB:
    # 1) bibliotecas que não vêm instaladas no Colab
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "bertopic", "sentence-transformers", "umap-learn",
                    "hdbscan", "langdetect", "gensim>=4.4", "huggingface_hub"], check=True)
    # 2) Google Drive (pede autorização na primeira vez da sessão)
    from google.colab import drive
    drive.mount("/content/drive")
    PASTA_DRIVE = Path("/content/drive/MyDrive/Trabalho de KDD")
    assert PASTA_DRIVE.exists(), f"Pasta {PASTA_DRIVE} não encontrada no Drive."
    SAIDA = PASTA_DRIVE / "saidas" / "bertopic_completo"     # resultados: no Drive, sobrevivem à sessão
    PASTA_HF = Path("/content/gitskills_hf")                 # shards baixados: disco local, temporários
else:
    # sobe de pasta em pasta até achar a raiz do projeto (a que tem 'data/')
    RAIZ = Path.cwd()
    while not (RAIZ / "data").exists() and RAIZ != RAIZ.parent:
        RAIZ = RAIZ.parent
    SAIDA = RAIZ / "data" / "intermediario" / "bertopic_completo"
    PASTA_HF = RAIZ / "data" / "gitskills_hf"

PASTA_SHARDS = SAIDA / "shards"        # resultado de cada arquivo Parquet processado (Etapa 1)
for pasta in (SAIDA, PASTA_SHARDS, PASTA_HF):
    pasta.mkdir(parents=True, exist_ok=True)
print("Ambiente:", "Colab" if EM_COLAB else "computador local")
print("Saídas:  ", SAIDA)
print("Shards:  ", PASTA_HF, "(temporários)")
""")

md(r"""
## 0.2 Bibliotecas, semente e parâmetros

Os parâmetros que mais pesam no tempo e no resultado ficam todos aqui:

| Parâmetro | Valor | Para quê |
|---|---|---|
| `REVISAO_HF` | commit `ae4ecf2…` (16/12/2026) | fixa a **versão** do dataset: se os autores publicarem outra, os números não mudam |
| `SHARDS_LIMITE` | `None` | `None` = os 31 arquivos. Para um **teste rápido**, use `1` ou `2` (os números não valem para o artigo) |
| `N_PROCESSOS` | nº de núcleos | processos em paralelo na detecção de idioma e extração. No Windows fica 1: lá o `multiprocessing` não consegue usar funções definidas num notebook |
| `AMOSTRA_FIT` | 250.000 frases | tamanho da amostra em que o BERTopic é ajustado (Etapa 2.2) |
| `MIN_CLUSTER_SIZE` | proporcional | 50 frases para 74.277 no notebook 02; aqui a **mesma proporção** aplicada à amostra (≈168 para 250 mil) |
| `K_VIZINHOS` | 10 | vizinhos usados para atribuir o tópico das frases fora da amostra (Etapa 2.3) |
""")

code(r"""
import gc
import hashlib
import json
import re
import time
import warnings
from collections import Counter
from multiprocessing import Pool

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pyarrow.compute as pc
import pyarrow.parquet as pq
from huggingface_hub import HfApi, hf_hub_download
from langdetect import DetectorFactory, detect_langs

warnings.filterwarnings("ignore")
pd.set_option("display.max_colwidth", 140)
plt.style.use("seaborn-v0_8-whitegrid")

SEMENTE = 42                 # fixa a aleatoriedade (amostra do BERTopic, UMAP, exemplos)
DetectorFactory.seed = 0     # o langdetect também sorteia; fixamos para dar sempre o mesmo idioma

# --- dataset ---
REPO_HF = "mvaccargiu/gitskills"
REVISAO_HF = "ae4ecf2e96889dbf258c9af3a3e77e1f3ff95eb3"   # commit do dataset em 16/12/2026
SHARDS_LIMITE = None          # None = todos; 1 ou 2 = teste rápido
APAGAR_SHARD_APOS = True      # apaga cada Parquet baixado depois de processado (economiza disco)
N_PROCESSOS = 1 if os.name == "nt" else (os.cpu_count() or 1)

# --- BERTopic ---
AMOSTRA_FIT = 250_000
FRASES_REFERENCIA, MCS_REFERENCIA = 74_277, 50      # corpus e min_cluster_size do notebook 02
K_VIZINHOS = 10
TAM_BLOCO_EMB = 250_000       # frases por arquivo de embeddings
LOTE_KNN = 2048               # frases por lote no k-NN (diminua se faltar memória na GPU)
print(f"Processos em paralelo: {N_PROCESSOS}")
""")

md(r"""
## 0.3 Lista de arquivos do dataset

A tabela `artifacts` (uma linha por `SKILL.md` encontrado) está dividida em arquivos
`data/artifacts/part-000NN.parquet`. As outras tabelas (`artifact_siblings`, 7 GB, com os scripts e
arquivos vizinhos de cada skill; `repos`; `mining_runs`) não são usadas aqui. O esquema de `artifacts` é
**o mesmo** da tabela do banco SQLite da amostra (mesmas colunas: `file_sha`, `dedup_primary`, `content`…).
""")

code(r"""
api = HfApi()
SHARDS = sorted(f for f in api.list_repo_files(REPO_HF, repo_type="dataset", revision=REVISAO_HF)
                if f.startswith("data/artifacts/") and f.endswith(".parquet"))
print(f"Arquivos da tabela artifacts nesta versão: {len(SHARDS)}")
if SHARDS_LIMITE:
    SHARDS = SHARDS[:SHARDS_LIMITE]
    print(f"ATENÇÃO: modo de teste, só {len(SHARDS)} arquivo(s). Os números não valem para o artigo.")
""")

# ---------------------------------------------------------------------------------------------
md(r"""
---
# Etapa 1 — Pré-processamento (shard a shard)

Mesmo caminho do notebook 02, mas aplicado a cada arquivo Parquet separadamente:

```
para cada shard:  baixa  ─►  1.1 só representantes (dedup_primary = 1)  ─►  1.2 corpo  ─►  1.3 só inglês
                  ─►  1.4 frases de guardrail (Regras S e I)  ─►  grava em shards/
depois:           1.5 junta os shards e tira frases repetidas  ─►  1.6 funil, impressão digital, grava
```

## 1.1 a 1.4 — As regras (idênticas às do notebook 02)

- **1.1 Duplicatas exatas.** Só a linha representante de cada conteúdo (`dedup_primary = 1`) tem o texto.
  Conferido no shard `part-00030`: 113.875 ocorrências, 52.784 representantes, e **só** eles têm `content`.
- **1.2 Corpo.** Tira o front matter YAML e os blocos de código.
- **1.3 Idioma.** `langdetect` nos primeiros 1.500 caracteres sem símbolos de Markdown; fica `en` com
  probabilidade ≥ 0,90.
- **1.4 Extração.** Regra S (frase sob título de seção de restrições) ou Regra I (frase que começa com imperativo
  restritivo); frases com menos de 3 palavras e linhas de tabela ficam de fora. Explicação completa e limitações
  conhecidas na seção 1.4 do notebook 02.

O código abaixo é cópia literal do notebook 02 (para mudar uma regra, mude nos dois).
""")

code(r"""
# ---------- 1.2 corpo ----------
# \A = início do texto; ﻿? = marca BOM opcional; re.S faz o "." casar também com quebras de linha
RE_FRONT_MATTER = re.compile(r"\A﻿?---\s*\n.*?\n---\s*(\n|\Z)", re.S)
# um bloco de código começa com ``` (ou ~~~) e termina no mesmo marcador (\1) ou no fim do texto
RE_BLOCO_CODIGO = re.compile(r"(```|~~~).*?(\1|\Z)", re.S)

def extrair_corpo(conteudo: str) -> str:
    texto = conteudo.replace("\r\n", "\n")            # quebras de linha do Windows -> padrão
    texto = RE_FRONT_MATTER.sub("", texto, count=1)   # tira o front matter
    texto = RE_BLOCO_CODIGO.sub("\n", texto)          # tira blocos de código
    return texto

# ---------- 1.3 idioma ----------
RE_SIMBOLOS_MD = re.compile(r"[#*`>|_\-\[\]()]")
LIMIAR_IDIOMA = 0.90

def detectar_idioma(texto: str):
    # Devolve (idioma, probabilidade) do idioma mais provável, ou (None, 0.0).
    amostra = RE_SIMBOLOS_MD.sub(" ", texto)[:1500].strip()
    if not amostra or len(amostra.split()) < 3:
        return None, 0.0
    try:
        melhor = detect_langs(amostra)[0]   # lista ordenada do mais para o menos provável
        return melhor.lang, melhor.prob
    except Exception:          # texto sem letras
        return None, 0.0

# ---------- 1.4 extração ----------
# Palavras que, no TÍTULO de uma seção, indicam uma seção de restrições (Regra S)
RE_TITULO_GUARDRAIL = re.compile(
    r"guard ?-?rails?|constraints?|\brules?\b|limitations?|restrictions?|anti ?-?patterns?|"
    r"pitfalls?|mistakes|warnings?|cautions?|safety|security|boundar(y|ies)|malpractices|"
    r"do(s|'s)? and don'?t?s?|vulnerabilit(y|ies)|leaks?|leakage|unacceptable|prohibited|"
    r"disallowed|scope boundaries|out-of-scope|"
    r"what not to|when not to|what to avoid|\bdo not\b|\bdon'?ts?\b|\bnever\b|\bavoid\b|"
    r"out of scope|forbidden|prohibit",
    re.I,   # re.I = ignora maiúsculas/minúsculas
)

# Palavras no INÍCIO de uma frase que indicam um imperativo restritivo (Regra I); ^ = início
RE_IMPERATIVO = re.compile(
    r"^(never|do not ever|don'?t ever|do not|don'?t|must not|must|should not|shouldn'?t|always|avoid|only|"
    r"under no circumstances|ask (the user )?(for|before)|confirm with the user|"
    r"prohibit(ed)?|forbidden|refrain from|strictly|mandatory|do not proceed|"
    r"(important|warning|caution|critical)\s*:)\b",
    re.I,
)
RE_TITULO_MD = re.compile(r"^(#{1,6})\s+(.*)$")           # "## Título" -> nível 2, "Título"
RE_QUEBRA_FRASE = re.compile(r"(?<=[.!?])\s+(?=[A-Z])")   # quebra após . ! ? seguido de maiúscula

def limpar_frase(s: str) -> str:
    s = s.replace("’", "'")                     # apóstrofo curvo -> reto (Don’t -> Don't)
    s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s)   # [texto](link) -> texto
    s = s.replace("**", "").replace("__", "")        # tira marcas de negrito
    s = re.sub(r"^[^A-Za-z`'\"!]+", "", s)           # tira marcadores, números, emojis no início
    return s.strip()

def extrair_guardrails(corpo: str):
    # Devolve uma lista de (frase, regra, titulo_da_secao).
    trechos = []
    nivel_secao = None      # nível (#, ##, ...) da seção de restrições em que estamos; None = fora
    titulo_secao = ""
    for linha in corpo.split("\n"):
        linha = linha.strip()
        m = RE_TITULO_MD.match(linha)
        if m:                                        # a linha é um título
            nivel, titulo = len(m.group(1)), m.group(2)
            if nivel_secao is not None and nivel <= nivel_secao:
                nivel_secao = None                   # título de mesmo nível ou acima: saiu da seção
            if nivel_secao is None and RE_TITULO_GUARDRAIL.search(titulo):
                nivel_secao, titulo_secao = nivel, titulo   # entrou numa seção de restrições
            continue
        if not linha or linha.startswith("|"):       # linha vazia ou de tabela
            continue
        for frase in RE_QUEBRA_FRASE.split(linha):
            frase = limpar_frase(frase)
            if len(frase.split()) < 3:
                continue
            regra_s = nivel_secao is not None
            regra_i = bool(RE_IMPERATIVO.match(frase))
            if regra_s or regra_i:
                regra = "S+I" if (regra_s and regra_i) else ("S" if regra_s else "I")
                trechos.append((frase, regra, titulo_secao if regra_s else ""))
    return trechos

# Teste rápido com o mesmo exemplo inventado do notebook 02
exemplo = '''
# Deploy helper
Run the script to deploy.
## Guardrails
- **Never** push directly to `main`.
- Secrets are stored in the vault.
## Usage
1. Always ask the user before deleting files.
'''
extrair_guardrails(exemplo)
""")

md(r"""
## Processamento de um shard

Para cada arquivo Parquet, `processar_shard`:

1. baixa o arquivo (≈150–230 MB) da versão fixada do dataset;
2. lê só as colunas necessárias e fica com as linhas `dedup_primary = 1` que têm `content` (1.1);
3. aplica 1.2 → 1.3 → 1.4 a cada skill, em paralelo (`processar_skill`);
4. grava dois arquivos em `shards/`: `*_skills.parquet` (uma linha por conteúdo único, com idioma e número
   de frases) e `*_frases.parquet` (uma linha por frase de guardrail, antes da deduplicação), mais um
   `*_meta.json` com o número de ocorrências.

Cada frase recebe uma **chave**: um *hash* de 64 bits da frase normalizada (minúsculas, espaços). Com ela a
deduplicação (1.5) compara números em vez de textos, o que cabe na memória mesmo com milhões de frases. A chance
de duas frases diferentes terem a mesma chave é desprezível (da ordem de 1 em 10¹² para 10 milhões de frases).

**Retomada:** um shard com `*_skills.parquet` já gravado é pulado. Se a sessão cair, *Executar tudo* continua do
próximo shard.
""")

code(r"""
detect_langs("warm up so the language profiles load once, before the worker processes are forked")

def normalizar_frase(frase: str) -> str:
    return re.sub(r"\s+", " ", frase.lower()).strip()      # mesma normalização do 1.5 do notebook 02

def chave_frase(frase: str) -> int:
    digest = hashlib.blake2b(normalizar_frase(frase).encode("utf-8"), digest_size=8).digest()
    return int.from_bytes(digest, "little", signed=True)     # inteiro de 64 bits

def processar_skill(conteudo: str):
    # 1.2 -> 1.3 -> 1.4 para uma skill. Devolve (idioma, probabilidade, frases de guardrail).
    corpo = extrair_corpo(conteudo)
    idioma, prob = detectar_idioma(corpo)
    if idioma == "en" and prob >= LIMIAR_IDIOMA:
        return idioma, prob, extrair_guardrails(corpo)
    return idioma, prob, []

def caminhos_shard(nome_hf: str):
    base = PASTA_SHARDS / Path(nome_hf).stem              # ex.: shards/part-00030
    return (base.with_name(base.name + "_skills.parquet"), base.with_name(base.name + "_frases.parquet"),
            base.with_name(base.name + "_meta.json"))

def processar_shard(nome_hf: str):
    arq_skills, arq_frases, arq_meta = caminhos_shard(nome_hf)
    if arq_skills.exists() and arq_frases.exists() and arq_meta.exists():
        return "já processado"
    t0 = time.time()
    local = PASTA_HF / nome_hf
    if not local.exists():
        local = Path(hf_hub_download(REPO_HF, nome_hf, repo_type="dataset", revision=REVISAO_HF,
                                     local_dir=PASTA_HF))
    tabela = pq.read_table(local, columns=["file_sha", "repo_full_name", "dedup_primary", "content"])
    n_ocorrencias = tabela.num_rows
    tabela = tabela.filter(pc.and_(pc.equal(tabela["dedup_primary"], 1), pc.is_valid(tabela["content"])))
    df = tabela.select(["file_sha", "repo_full_name", "content"]).to_pandas()
    del tabela

    if N_PROCESSOS > 1:
        with Pool(N_PROCESSOS) as pool:
            resultados = pool.map(processar_skill, df["content"], chunksize=256)
    else:
        resultados = [processar_skill(c) for c in df["content"]]

    skills = pd.DataFrame({"file_sha": df["file_sha"], "repo_full_name": df["repo_full_name"],
                           "idioma": [r[0] for r in resultados],
                           "idioma_prob": [r[1] for r in resultados],
                           "n_frases": [len(r[2]) for r in resultados]})
    linhas = [(sha, ordem, frase, regra, titulo)
              for sha, (_, _, trechos) in zip(df["file_sha"], resultados)
              for ordem, (frase, regra, titulo) in enumerate(trechos)]
    frases = pd.DataFrame(linhas, columns=["file_sha", "ordem", "frase", "regra", "titulo_secao"])
    frases["chave"] = np.array([chave_frase(f) for f in frases["frase"]], dtype=np.int64)

    # grava primeiro as frases e o meta; o arquivo de skills por último marca o shard como concluído
    frases.to_parquet(arq_frases, index=False)
    arq_meta.write_text(json.dumps({"arquivo": nome_hf, "ocorrencias": n_ocorrencias}))
    skills.to_parquet(arq_skills, index=False)
    if APAGAR_SHARD_APOS:
        local.unlink(missing_ok=True)
    return (f"{n_ocorrencias:>7} ocorrências | {len(skills):>6} únicos | "
            f"{(skills['n_frases'] > 0).sum():>6} com guardrail | {len(frases):>7} frases | {time.time() - t0:.0f} s")
""")

md(r"""
Agora todos os shards. **É a célula mais longa do notebook**: medido no shard `part-00030` (52.784 skills),
8 min com 1 núcleo; no Colab (2 núcleos), ~4–5 min por shard, ou seja, **2 a 3 horas** no total.
Esse shard rendeu 300.548 frases (253.594 únicas): o banco inteiro deve chegar a **~7–9 milhões de frases únicas**. Pode ser feita em várias sessões: o que já foi gravado não é
refeito.
""")

code(r"""
t_inicio = time.time()
for i, nome in enumerate(SHARDS, 1):
    print(f"[{i:>2}/{len(SHARDS)}] {Path(nome).name}: {processar_shard(nome)}", flush=True)
    gc.collect()
print(f"Etapa 1 (shards) concluída em {(time.time() - t_inicio) / 60:.1f} min")
""")

md(r"""
## 1.5 Juntar os shards e remover frases duplicadas

Como no notebook 02, uma frase copiada de um modelo (template) para muitas skills entra **uma vez só**, na
**primeira** skill em que aparece (ordem: shard e, dentro dele, ordem das linhas do Parquet). A comparação usa a
chave (frase normalizada).

Também contamos, para cada frase, **em quantas skills** ela aparece (`repeticoes`, usado em 3.2). Como cada
conteúdo único está em um só shard, essa conta é a soma das contas de cada shard.
""")

code(r"""
arquivos = [caminhos_shard(nome) for nome in SHARDS]
faltando = [a[0].name for a in arquivos if not a[0].exists()]
assert not faltando, f"Shards ainda não processados: {faltando}"

n_ocorrencias = sum(json.loads(a[2].read_text())["ocorrencias"] for a in arquivos)
skills = pd.concat([pd.read_parquet(a[0]) for a in arquivos], ignore_index=True)
assert skills["file_sha"].is_unique, "o mesmo conteúdo apareceu como representante em dois lugares"
eh_ingles = (skills["idioma"] == "en") & (skills["idioma_prob"] >= LIMIAR_IDIOMA)
skills.to_parquet(SAIDA / "skills_idioma.parquet", index=False)

n_frases_total = 0
contagens = []      # por shard: chave -> nº de skills com a frase
partes = []         # por shard: frases ainda não vistas em shards anteriores (primeira ocorrência)
chaves_vistas = np.array([], dtype=np.int64)
for arq_skills, arq_frases, _ in arquivos:
    f = pd.read_parquet(arq_frases)
    n_frases_total += len(f)
    contagens.append(f.groupby("chave")["file_sha"].nunique())
    f = f.drop_duplicates("chave")
    f = f[~f["chave"].isin(chaves_vistas)]
    chaves_vistas = np.concatenate([chaves_vistas, f["chave"].to_numpy()])
    partes.append(f)
guardrails_unicos = pd.concat(partes, ignore_index=True)
del partes
repeticoes = (pd.concat(contagens).groupby(level=0).sum()
              .sort_values(ascending=False).rename("n_skills"))
del contagens, chaves_vistas, f
gc.collect()
assert len(repeticoes) == len(guardrails_unicos)

n_skills_com = int((skills["n_frases"] > 0).sum())
print(f"Conteúdos únicos: {len(skills):,} | em inglês: {int(eh_ingles.sum()):,} | com >= 1 guardrail: {n_skills_com:,}")
print(f"Frases: {n_frases_total:,} | depois da deduplicação: {len(guardrails_unicos):,} "
      f"(removidas {n_frases_total - len(guardrails_unicos):,})\n")
print(guardrails_unicos["regra"].value_counts().to_string())
print("\nIdiomas mais frequentes:")
print(skills["idioma"].value_counts().head(10).to_string())
""")

code(r"""
# Uma amostra aleatória para LER e julgar se a extração faz sentido
guardrails_unicos.sample(15, random_state=SEMENTE)[["regra", "titulo_secao", "frase"]]
""")

md(r"""
## 1.6 Funil, impressão digital e gravação

Mesmo funil e mesma impressão digital (SHA-256 das frases únicas, na ordem) do notebook 02. O cálculo é feito aos
poucos, sem montar um texto único de centenas de MB, mas dá **o mesmo valor** que `"\n".join(frases)`.
""")

code(r"""
def impressao_digital(frases) -> str:
    h = hashlib.sha256()
    for i, frase in enumerate(frases):
        h.update(("\n" if i else "").encode("utf-8") + frase.encode("utf-8"))
    return h.hexdigest()[:16]

funil = pd.DataFrame([
    ("Ocorrências de SKILL.md no dataset", n_ocorrencias),
    ("Conteúdos únicos (sem duplicatas exatas)", len(skills)),
    ("Skills em inglês", int(eh_ingles.sum())),
    ("Skills com >= 1 guardrail", n_skills_com),
    ("Frases de guardrail", n_frases_total),
    ("Frases de guardrail únicas", len(guardrails_unicos)),
    ("Skills com >= 1 frase única", guardrails_unicos["file_sha"].nunique()),
], columns=["etapa", "quantidade"])

DIGITAL = impressao_digital(guardrails_unicos["frase"])
CAMINHO_FRASES = SAIDA / "guardrails_frases.parquet"
if CAMINHO_FRASES.exists():
    anterior = impressao_digital(pd.read_parquet(CAMINHO_FRASES, columns=["frase"])["frase"])
    if anterior == DIGITAL:
        print("OK: corpus idêntico ao já gravado na pasta de saída.")
    else:
        print(f"ATENÇÃO: o corpus mudou (antes {anterior}, agora {DIGITAL}). "
              "Embeddings e modelo salvos não valem para este corpus: a Etapa 2 vai refazê-los.")

guardrails_unicos.to_parquet(CAMINHO_FRASES, index=False)
funil.to_csv(SAIDA / "funil.csv", index=False)
(SAIDA / "versao_dataset.json").write_text(json.dumps(
    {"repo": REPO_HF, "revisao": REVISAO_HF, "shards": len(SHARDS), "impressao_digital": DIGITAL}, indent=2))
print(f"Impressão digital do corpus: {DIGITAL}")
funil
""")

# ---------------------------------------------------------------------------------------------
md(r"""
---
# Etapa 2 — BERTopic

Mesmas quatro peças do notebook 02 (Sentence-BERT → UMAP → HDBSCAN → c-TF-IDF; a explicação está na seção 2.0
de lá). O que muda é a escala: o UMAP e o HDBSCAN não rodam em milhões de pontos no Colab, então:

```
 todas as frases únicas ── (2.1) embeddings, em blocos ──────────────────────────┐
                                                                                 │
 amostra aleatória (AMOSTRA_FIT) ── (2.2) UMAP → HDBSCAN → c-TF-IDF = tópicos    │
                                          │                                      │
                                          ▼                                      ▼
                          (2.3) cada frase fora da amostra recebe o tópico dos seus
                                K_VIZINHOS vizinhos mais próximos na amostra
```

O k-NN usa a mesma medida que o UMAP usa (similaridade de cosseno entre embeddings). O voto é **ponderado** pela
similaridade, e o ruído (−1) também é um rótulo que pode ganhar: uma frase cujos vizinhos na amostra são ruído
continua ruído. A seção 2.3 mede quanto o k-NN concorda com o próprio HDBSCAN dentro da amostra.

**Esta etapa precisa de GPU.** Sem GPU, os embeddings (2.1) e o k-NN (2.3) levam muitas horas.
""")

code(r"""
# No Windows, o torch com CUDA tem de ser importado DEPOIS do pandas/pyarrow (célula 0.2): na ordem inversa,
# um conflito de DLLs derruba o processo (access violation).
import torch
from bertopic import BERTopic
from gensim.parsing.preprocessing import STOPWORDS   # stopwords do gensim, só para a análise do ruído (2.5)
from hdbscan import HDBSCAN
from sentence_transformers import SentenceTransformer
from umap import UMAP

DISPOSITIVO = "cuda" if torch.cuda.is_available() else "cpu"
if DISPOSITIVO == "cpu":
    print("ATENÇÃO: sem GPU. No Colab: Ambiente de execução → Alterar o tipo → T4 GPU.")

df_guardrails = guardrails_unicos            # mesma tabela; ganha a coluna de tópico em 2.3
N_FRASES = len(df_guardrails)   # sem lista Python das frases: com ~8 milhões, ela ocuparia 1–2 GB a mais de RAM
print(f"Frases únicas para o BERTopic: {N_FRASES:,} | dispositivo: {DISPOSITIVO}"
      + (f" ({torch.cuda.get_device_name(0)})" if DISPOSITIVO == "cuda" else "") + f" | torch {torch.__version__}")
""")

md(r"""
## 2.1 Embeddings (Sentence-BERT), em blocos

Mesmo modelo do notebook 02 (`all-MiniLM-L6-v2`, 384 números por frase; ele já devolve vetores de norma 1, então
o produto escalar é a similaridade de cosseno). Os embeddings são gravados em blocos de `TAM_BLOCO_EMB` frases,
em **float16** (metade do espaço; a perda de precisão não muda vizinhanças), numa pasta com o nome da impressão
digital: um corpus diferente nunca reaproveita embeddings de outro. Bloco já gravado é pulado.

Espaço: cerca de 0,8 GB por milhão de frases (~6–7 GB para o banco inteiro: confira o espaço livre no Drive).
Numa T4, ~1 milhão de frases leva 5–10 min, ou seja, ~1 h no total.
""")

code(r"""
modelo_sbert = SentenceTransformer("all-MiniLM-L6-v2", device=DISPOSITIVO)
PASTA_EMB = SAIDA / "embeddings" / DIGITAL
PASTA_EMB.mkdir(parents=True, exist_ok=True)
INICIOS = list(range(0, N_FRASES, TAM_BLOCO_EMB))

def arquivo_bloco(i: int) -> Path:
    return PASTA_EMB / f"bloco_{i:04d}.npy"

for i, ini in enumerate(INICIOS):
    if arquivo_bloco(i).exists():
        continue
    t0 = time.time()
    emb = modelo_sbert.encode(df_guardrails["frase"].iloc[ini:ini + TAM_BLOCO_EMB].tolist(), batch_size=512, show_progress_bar=False,
                              convert_to_numpy=True, normalize_embeddings=True).astype(np.float16)
    temporario = PASTA_EMB / f"bloco_{i:04d}.tmp.npy"
    np.save(temporario, emb)
    temporario.replace(arquivo_bloco(i))          # só vira "bloco pronto" depois de gravado por inteiro
    print(f"bloco {i + 1}/{len(INICIOS)}: {len(emb):,} frases em {time.time() - t0:.0f} s", flush=True)

def blocos_embeddings():
    # Percorre os blocos em ordem: (posição da 1ª frase, matriz do bloco lida do disco sob demanda).
    for i, ini in enumerate(INICIOS):
        yield ini, np.load(arquivo_bloco(i), mmap_mode="r")

def embeddings_de(indices: np.ndarray) -> np.ndarray:
    # Embeddings (float32) das frases nas posições indicadas, lendo só os blocos necessários.
    saida = np.empty((len(indices), 384), dtype=np.float32)
    for ini, bloco in blocos_embeddings():
        dentro = (indices >= ini) & (indices < ini + len(bloco))
        if dentro.any():
            saida[dentro] = bloco[indices[dentro] - ini]
    return saida

print(f"Embeddings prontos: {len(INICIOS)} blocos em {PASTA_EMB}")
""")

md(r"""
## 2.2 Ajuste do BERTopic numa amostra aleatória

Sorteamos `AMOSTRA_FIT` frases (semente fixa) e ajustamos o BERTopic nelas, com os parâmetros do notebook 02,
exceto `min_cluster_size`, que segue a **mesma proporção**: 50 frases em 74.277 lá → ≈168 em 250 mil aqui. Com o
valor absoluto 50, a amostra maior daria centenas de tópicos minúsculos (o HDBSCAN encontra grupos de pelo menos
esse tamanho, e numa amostra maior há muito mais grupos pequenos).

Como no 02, o modelo é **carregado** em vez de treinado de novo quando já existe e corresponde ao corpus (mesma
impressão digital, mesma amostra). `TREINAR = True` força o treino, o que **muda os números**.

Tempo: ~10–20 min de UMAP + alguns minutos de HDBSCAN (CPU) para 250 mil frases.
""")

code(r"""
MIN_CLUSTER_SIZE = round(MCS_REFERENCIA * min(AMOSTRA_FIT, N_FRASES) / FRASES_REFERENCIA)
umap_model = UMAP(n_neighbors=15, n_components=5, min_dist=0.0, metric="cosine", random_state=SEMENTE)
hdbscan_model = HDBSCAN(min_cluster_size=MIN_CLUSTER_SIZE, metric="euclidean",
                        cluster_selection_method="eom", prediction_data=True)

rng = np.random.default_rng(SEMENTE)
IDX_FIT = np.sort(rng.choice(N_FRASES, size=min(AMOSTRA_FIT, N_FRASES), replace=False))
frases_fit = df_guardrails["frase"].take(IDX_FIT).tolist()

TREINAR = False
CAMINHO_MODELO = SAIDA / "modelo_bertopic_fit"
CAMINHO_FIT = SAIDA / "amostra_fit_topicos.parquet"      # índice, frase e tópico de cada frase da amostra
CAMINHO_INFO = SAIDA / "bertopic_topicos.csv"
ASSINATURA = f"{DIGITAL}-{len(IDX_FIT)}-{SEMENTE}-{MIN_CLUSTER_SIZE}"
CAMINHO_ASSINATURA = SAIDA / "modelo_bertopic_assinatura.txt"

reaproveitar = (not TREINAR and CAMINHO_MODELO.exists() and CAMINHO_FIT.exists() and CAMINHO_INFO.exists()
                and CAMINHO_ASSINATURA.exists() and CAMINHO_ASSINATURA.read_text().strip() == ASSINATURA)

if reaproveitar:
    topic_model = BERTopic.load(str(CAMINHO_MODELO), embedding_model=modelo_sbert)
    fit = pd.read_parquet(CAMINHO_FIT)
    assert (fit["indice"].to_numpy() == IDX_FIT).all()
    topicos_fit = fit["bertopic_topic"].to_numpy()
    info_salvo = pd.read_csv(CAMINHO_INFO)
    topic_model.representative_docs_ = {int(r.Topic): str(r.Representative_Docs).split(" || ")
                                        for r in info_salvo.itertuples()}
    print("Modelo CARREGADO da execução salva (não treinou de novo).")
else:
    t0 = time.time()
    emb_fit = embeddings_de(IDX_FIT)
    topic_model = BERTopic(embedding_model=modelo_sbert, umap_model=umap_model,
                           hdbscan_model=hdbscan_model, verbose=True)
    topicos_fit, _ = topic_model.fit_transform(frases_fit, emb_fit)
    topicos_fit = np.asarray(topicos_fit)
    pd.DataFrame({"indice": IDX_FIT, "frase": frases_fit, "bertopic_topic": topicos_fit}).to_parquet(CAMINHO_FIT, index=False)
    topic_model.save(str(CAMINHO_MODELO), serialization="safetensors",
                     save_ctfidf=True, save_embedding_model="sentence-transformers/all-MiniLM-L6-v2")
    CAMINHO_ASSINATURA.write_text(ASSINATURA)
    del emb_fit
    print(f"Modelo TREINADO e salvo em {time.time() - t0:.0f} s.")

print(f"min_cluster_size = {MIN_CLUSTER_SIZE}")
print(f"Tópicos na amostra (sem o ruído): {len(set(topicos_fit) - {-1})}")
print(f"Ruído na amostra: {100 * np.mean(topicos_fit == -1):.2f}%")
""")

md(r"""
## 2.3 Tópico de todas as frases: k-NN na amostra

Para cada frase, procuramos as `K_VIZINHOS` frases **da amostra** de embedding mais parecido (cosseno) e somamos
as similaridades por tópico; vence o tópico com maior soma (o ruído −1 concorre como qualquer tópico). As
frases da própria amostra mantêm o tópico dado pelo HDBSCAN.

**Validação.** Antes, aplicamos o mesmo k-NN a 20 mil frases **da amostra**, sem deixar a frase votar em si
mesma, e medimos quantas recebem o mesmo tópico que o HDBSCAN deu. É uma estimativa de quanto a atribuição das
frases de fora da amostra se parece com o que o HDBSCAN faria.
""")

code(r"""
CAMINHO_TOPICOS = SAIDA / "guardrails_com_topicos_bertopic.parquet"
CAMINHO_TOPICOS_ASSINATURA = SAIDA / "guardrails_com_topicos_assinatura.txt"
DTYPE_KNN = torch.float16 if DISPOSITIVO == "cuda" else torch.float32

referencia = torch.from_numpy(embeddings_de(IDX_FIT)).to(DISPOSITIVO, DTYPE_KNN)   # amostra x 384
rotulos_ref = torch.from_numpy(topicos_fit + 1).to(DISPOSITIVO)                    # +1: o ruído -1 vira 0
N_ROTULOS = int(rotulos_ref.max()) + 1

def votar(consulta: np.ndarray, pular_primeiro: bool = False) -> np.ndarray:
    # Tópico de cada linha de 'consulta' pelo voto ponderado dos K_VIZINHOS vizinhos na amostra.
    saida = np.empty(len(consulta), dtype=np.int32)
    k = K_VIZINHOS + (1 if pular_primeiro else 0)
    for s in range(0, len(consulta), LOTE_KNN):
        q = torch.from_numpy(np.ascontiguousarray(consulta[s:s + LOTE_KNN], dtype=np.float32)).to(DISPOSITIVO, DTYPE_KNN)
        sim, pos = (q @ referencia.T).topk(k, dim=1)
        if pular_primeiro:                       # na validação, o vizinho mais próximo é a própria frase
            sim, pos = sim[:, 1:], pos[:, 1:]
        votos = torch.zeros(len(q), N_ROTULOS, device=DISPOSITIVO, dtype=torch.float32)
        votos.scatter_add_(1, rotulos_ref[pos], sim.float())
        saida[s:s + len(q)] = (votos.argmax(dim=1) - 1).cpu().numpy()
    return saida

# Validação dentro da amostra
val = np.random.default_rng(SEMENTE).choice(len(IDX_FIT), size=min(20_000, len(IDX_FIT)), replace=False)
previsto = votar(embeddings_de(IDX_FIT[val]), pular_primeiro=True)
real = topicos_fit[val]
print(f"Concordância k-NN × HDBSCAN na amostra: {100 * np.mean(previsto == real):.1f}%")
print(f"  só frases agrupadas pelo HDBSCAN:     {100 * np.mean(previsto[real != -1] == real[real != -1]):.1f}%")
print(f"  frases de ruído que continuam ruído:  {100 * np.mean(previsto[real == -1] == -1):.1f}%")

ASSINATURA_TOPICOS = f"{ASSINATURA}-k{K_VIZINHOS}"
if (CAMINHO_TOPICOS.exists() and CAMINHO_TOPICOS_ASSINATURA.exists()
        and CAMINHO_TOPICOS_ASSINATURA.read_text().strip() == ASSINATURA_TOPICOS):
    df_guardrails = pd.read_parquet(CAMINHO_TOPICOS)
    guardrails_unicos = df_guardrails          # evita manter duas cópias da tabela na memória
    gc.collect()
    print("Tópicos de todas as frases CARREGADOS.")
else:
    t0 = time.time()
    topicos_todos = np.empty(N_FRASES, dtype=np.int32)
    for ini, bloco in blocos_embeddings():
        topicos_todos[ini:ini + len(bloco)] = votar(bloco)
    topicos_todos[IDX_FIT] = topicos_fit                  # a amostra fica com o tópico do HDBSCAN
    df_guardrails["bertopic_topic"] = topicos_todos
    df_guardrails["na_amostra_fit"] = False
    df_guardrails.loc[IDX_FIT, "na_amostra_fit"] = True
    df_guardrails.to_parquet(CAMINHO_TOPICOS, index=False)
    CAMINHO_TOPICOS_ASSINATURA.write_text(ASSINATURA_TOPICOS)
    print(f"k-NN em {N_FRASES:,} frases: {time.time() - t0:.0f} s")

assert len(df_guardrails) == N_FRASES and impressao_digital(df_guardrails["frase"]) == DIGITAL   # mesmas frases, mesma ordem
del referencia
torch.cuda.empty_cache() if DISPOSITIVO == "cuda" else None

# tamanho de cada tópico no corpus INTEIRO (o get_topic_freq() do modelo conta só a amostra)
freq_df = (df_guardrails["bertopic_topic"].value_counts().rename_axis("Topic").reset_index(name="Count"))
freq_df = pd.concat([freq_df[freq_df["Topic"] != -1], freq_df[freq_df["Topic"] == -1]], ignore_index=True)
n_ruido = int((df_guardrails["bertopic_topic"] == -1).sum())
n_topicos = int((freq_df["Topic"] != -1).sum())
print(f"\nTópicos (sem contar o ruído): {n_topicos}")
print(f"Frases agrupadas: {N_FRASES - n_ruido:,} ({100 * (N_FRASES - n_ruido) / N_FRASES:.2f}%)")
print(f"Frases de ruído (-1): {n_ruido:,} ({100 * n_ruido / N_FRASES:.2f}%)")
""")

md(r"""
## 2.4 Tabela de todos os tópicos (para nomear)

`get_topic_info()` dá, para cada tópico, as palavras c-TF-IDF e 3 frases representativas, **calculadas na
amostra**. Acrescentamos `Count_total`, o tamanho no corpus inteiro (depois do k-NN). A tabela é ordenada por
`Count_total`, e é ela que define os "10 maiores".
""")

code(r"""
info = topic_model.get_topic_info().rename(columns={"Count": "Count_amostra"})
info = info.merge(freq_df.rename(columns={"Count": "Count_total"}), on="Topic", how="left")
info["Count_total"] = info["Count_total"].fillna(0).astype(int)
info = info.sort_values("Count_total", ascending=False, key=lambda s: s.where(info["Topic"] != -1, -1))
if not reaproveitar:
    info_csv = info.copy()
    info_csv["Representation"] = info_csv["Representation"].map(", ".join)
    info_csv["Representative_Docs"] = info_csv["Representative_Docs"].map(lambda docs: " || ".join(docs))
    info_csv.to_csv(CAMINHO_INFO, index=False)
    print(f"Tabela de {len(info)} tópicos (incluindo o ruído -1) salva em bertopic_topicos.csv")
info[["Topic", "Count_total", "Count_amostra", "Representation"]].head(16)
""")

md(r"""
## 2.5 Os 10 maiores tópicos, com nome

Mesmo mecanismo do notebook 02: um nome só é atribuído se as 2 primeiras palavras c-TF-IDF do tópico estiverem
entre as palavras que motivaram o nome. Os nomes abaixo foram dados aos tópicos **da amostra SQLite**; num corpus
140× maior, é esperado que vários não encontrem par (a célula avisa). Tópicos sem nome recebem as 3 primeiras
palavras como rótulo até que a dupla leia as frases e decida; para nomear, acrescente uma linha em `NOMES_MICRO`.
""")

code(r"""
# nome -> palavras que o motivaram (nomes aprovados pela dupla em 09/12 para a amostra; acrescente os novos)
NOMES_MICRO = {
    "Testes e cobertura": {"test", "tests", "testing"},
    "Subagentes e contexto": {"agent", "agents", "subagent"},
    "Segredos, chaves e credenciais": {"secrets", "credentials", "keys"},
    "Escopo e carregamento de skills": {"skill", "skills"},
    "Ameaças e vulnerabilidades": {"security", "threat", "vulnerability"},
    "Cores e tema visual": {"color", "colors", "dark"},
    "Métricas de negócio e preço": {"revenue", "market", "price"},
    "Evidência × suposição": {"evidence", "assumptions", "claim"},
    "Revisão de código": {"review", "reviewer", "reviews"},
    "Idioma e tradução": {"language", "english", "chinese"},
    "Conceitos de química": {"peak", "ms", "spectra"},
}

top10 = freq_df[freq_df["Topic"] != -1].head(10)["Topic"].tolist()
nome_do_topico = {}
for t in top10:
    duas_primeiras = {p for p, _ in topic_model.get_topic(t)[:2]}
    for nome, marcadores in NOMES_MICRO.items():
        if duas_primeiras <= marcadores and nome not in nome_do_topico.values():
            nome_do_topico[t] = nome
            break
print(f"{len(nome_do_topico)} dos 10 maiores tópicos receberam um nome de NOMES_MICRO.")

def rotulo_micro(t: int) -> str:
    if t in nome_do_topico:
        return f"{t}: {nome_do_topico[t]}"
    return f"{t}: " + " / ".join(p for p, _ in topic_model.get_topic(t)[:3])

tamanho = dict(zip(freq_df["Topic"], freq_df["Count"]))
tabela_micro = pd.DataFrame([{"tópico": rotulo_micro(t), "n_frases": int(tamanho[t]),
                              "palavras c-TF-IDF": ", ".join(p for p, _ in topic_model.get_topic(t)[:10])}
                             for t in top10])
tabela_micro
""")

code(r"""
# Exemplos de frases de cada um dos 10 maiores tópicos: as 3 representativas (da amostra) e 3 sorteadas do corpus todo
for t in top10:
    print(f"--- Tópico {rotulo_micro(t)}")
    for frase in topic_model.get_representative_docs(t)[:3]:
        print("   [rep]", frase[:160])
    for frase in df_guardrails.loc[df_guardrails["bertopic_topic"] == t, "frase"].sample(3, random_state=SEMENTE):
        print("   [sorteio]", frase[:160])
""")

code(r"""
fig, ax = plt.subplots(figsize=(11, 6))
barras = ax.barh(tabela_micro["tópico"], tabela_micro["n_frases"], color="#16a085", edgecolor="black", height=0.6)
for barra in barras:
    ax.text(barra.get_width() * 1.01, barra.get_y() + barra.get_height() / 2,
            f"{int(barra.get_width()):,}", va="center", fontsize=10, fontweight="bold")
ax.set_title("10 maiores micro-tópicos de guardrails (BERTopic, banco inteiro)", fontsize=13, fontweight="bold")
ax.set_xlabel("Número de frases")
ax.set_xlim(0, tabela_micro["n_frases"].max() * 1.15)
ax.invert_yaxis()
plt.tight_layout()
plt.savefig(SAIDA / "distribuicao_micro_topicos_bertopic.png", dpi=300, bbox_inches="tight")
plt.show()
""")

md(r"""
## 2.6 O ruído (tópico −1)

Mesma análise do notebook 02. Para contar termos, usamos uma amostra de até 500 mil frases de ruído (o resultado
de uma contagem de frequência não muda com mais frases, e a contagem em milhões de frases é lenta).
""")

code(r"""
df_ruido = df_guardrails[df_guardrails["bertopic_topic"] == -1]
n_palavras = df_ruido["frase"].str.split().str.len()
print("Número de palavras por frase de ruído:")
print(n_palavras.describe().round(2).to_string())
df_ruido.sample(15, random_state=SEMENTE)[["titulo_secao", "frase"]]
""")

code(r"""
RE_TOKEN = re.compile(r"[a-zA-Z]{3,}")
STOPWORDS_DOMINIO = {
    "skill", "agent", "assistant", "run", "use", "using", "user", "need",
    "always", "never", "should", "must", "would", "could", "also", "make",
}
todas_stopwords = STOPWORDS.union(STOPWORDS_DOMINIO)

amostra_ruido = df_ruido["frase"].sample(min(500_000, len(df_ruido)), random_state=SEMENTE)
contagem_termos = Counter(
    p for frase in amostra_ruido
    for p in RE_TOKEN.findall(frase.lower()) if p not in todas_stopwords)
df_termos_ruido = pd.DataFrame(contagem_termos.most_common(15), columns=["termo", "frequencia"])

fig, ax = plt.subplots(figsize=(10, 6))
barras = ax.barh(df_termos_ruido["termo"], df_termos_ruido["frequencia"],
                 color=plt.colormaps["plasma"](np.linspace(0, 0.9, 15)), edgecolor="black", height=0.6)
for barra in barras:
    ax.text(barra.get_width() * 1.01, barra.get_y() + barra.get_height() / 2,
            f"{int(barra.get_width()):,}", va="center", fontsize=10, fontweight="bold")
ax.set_title(f"15 termos mais frequentes no ruído (−1), amostra de {len(amostra_ruido):,} frases",
             fontsize=13, fontweight="bold")
ax.set_xlabel("Ocorrências")
ax.set_xlim(0, df_termos_ruido["frequencia"].max() * 1.15)
ax.invert_yaxis()
plt.tight_layout()
plt.savefig(SAIDA / "distribuicao_termos_ruido.png", dpi=300, bbox_inches="tight")
plt.show()
""")

md(r"""
## 2.7 Distribuição dos tamanhos dos tópicos e concentração por repositório

Como no notebook 02: cauda longa (mediana, tópicos ≥ 100/200/500 frases) e, para os 10 maiores, de quantas skills
e repositórios vêm as frases, e quanto o maior repositório responde pelo tópico (≥ 30% = o tópico reflete uma
coleção, não muitos autores). Como as frases repetidas ficam só na primeira skill (1.5), a contagem de skills é
um **piso**.
""")

code(r"""
tamanhos = freq_df.loc[freq_df["Topic"] != -1, "Count"]
print(f"Tópicos: {len(tamanhos)} | mediana: {tamanhos.median():.0f} frases | "
      f"média: {tamanhos.mean():.0f} | mínimo: {tamanhos.min()} | máximo: {tamanhos.max()}")
for limite in (100, 200, 500, 1000, 5000):
    print(f"  tópicos com >= {limite} frases: {(tamanhos >= limite).sum()}")

com_repo = df_guardrails[["file_sha", "bertopic_topic"]].merge(skills[["file_sha", "repo_full_name"]], on="file_sha")
skills_por_topico = df_guardrails.groupby("bertopic_topic")["file_sha"].nunique()
repos_por_topico = com_repo.groupby("bertopic_topic")["repo_full_name"].nunique()
linhas = []
for t in top10:
    contagem = com_repo.loc[com_repo["bertopic_topic"] == t, "repo_full_name"].value_counts()
    linhas.append({"tópico": rotulo_micro(t), "frases": int(contagem.sum()),
                   "skills distintas": int(skills_por_topico[t]), "repositórios": len(contagem),
                   "maior repositório": contagem.index[0],
                   "% do maior": round(100 * contagem.iloc[0] / contagem.sum(), 1)})
concentracao = pd.DataFrame(linhas)
concentracao.to_csv(SAIDA / "concentracao_repositorios_top10.csv", index=False)
concentracao
""")

code(r"""
# Figura no formato do artigo: 10 maiores micro-tópicos, hachurados quando >= 30% vêm de um só repositório
LIMIAR_CONCENTRADO = 30
COR_BARRA, COR_TEXTO, COR_GRADE = "#4A8A55", "#1F2A22", "#DDE3DA"

def nome_curto(rotulo: str) -> str:
    return rotulo.split(": ", 1)[1] if ": " in rotulo else rotulo

dados_fig = concentracao.iloc[::-1]
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"],
                     "font.size": 8, "pdf.fonttype": 42})
fig, ax = plt.subplots(figsize=(3.5, 2.7))
desloc = dados_fig["frases"].max() * 0.01
for y, (frases_t, pct_maior) in enumerate(zip(dados_fig["frases"], dados_fig["% do maior"])):
    concentrado = pct_maior >= LIMIAR_CONCENTRADO
    ax.barh(y, frases_t, height=0.66, color="white" if concentrado else COR_BARRA,
            edgecolor=COR_BARRA, linewidth=0.8, hatch="//////" if concentrado else None)
    texto = f"{frases_t:,}".replace(",", ".")
    if concentrado:
        texto += f"  ({pct_maior:.0f}% de um único repositório)".replace(".", ",")
    ax.text(frases_t + desloc, y, texto, va="center", color=COR_TEXTO, fontsize=7.5)
ax.set_yticks(range(len(dados_fig)))
ax.set_yticklabels([nome_curto(r) for r in dados_fig["tópico"]], color=COR_TEXTO)
ax.set_xlabel("Número de frases", color=COR_TEXTO)
ax.set_xlim(0, dados_fig["frases"].max() * 1.18)
ax.xaxis.grid(True, color=COR_GRADE, linewidth=0.5)
ax.set_axisbelow(True)
for lado in ("top", "right", "left"):
    ax.spines[lado].set_visible(False)
ax.spines["bottom"].set_color("#9AA597")
ax.tick_params(axis="y", length=0)
ax.tick_params(axis="x", colors="#5A6658", labelsize=7)
ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:,.0f}".replace(",", ".")))
plt.tight_layout(pad=0.3)
plt.savefig(SAIDA / "figura_artigo_top10.pdf", bbox_inches="tight")
plt.savefig(SAIDA / "figura_artigo_top10.png", dpi=300, bbox_inches="tight")
plt.show()
plt.rcParams.update(plt.rcParamsDefault)
plt.style.use("seaborn-v0_8-whitegrid")
""")

# ---------------------------------------------------------------------------------------------
md(r"""
---
# Etapa 3 — Análises para as questões de pesquisa

Mesmas análises e mesmas expressões regulares do notebook 02 (Etapa 3), agora sobre todas as frases únicas.

## 3.1 Proibições × obrigações (RQ2)

Só frases das Regras `I` e `S+I`, classificadas pela palavra inicial (proibição testada antes de obrigação,
porque *must not* começa com *must*). A coluna **% proibição** é calculada sobre proibições + obrigações.
""")

code(r"""
RE_PROIBICAO = re.compile(r"^(?:never|do not|don'?t|must not|should not|shouldn'?t|avoid|under no circumstances|"
                          r"prohibit(?:ed)?|forbidden|refrain from)\b", re.I)
RE_OBRIGACAO = re.compile(r"^(?:must|always|only|strictly|mandatory)\b", re.I)
RE_CONFIRMACAO = re.compile(r"^(?:ask (?:the user )?(?:for|before)|confirm with the user)\b", re.I)

def forma_imperativa(frase: str):
    if RE_PROIBICAO.match(frase):        # antes da obrigação: "must not" também começa com "must"
        return "proibição"
    if RE_OBRIGACAO.match(frase):
        return "obrigação"
    if RE_CONFIRMACAO.match(frase):
        return "pedido de confirmação"
    return None

imperativas = df_guardrails.loc[df_guardrails["regra"].isin(["I", "S+I"]), ["frase", "bertopic_topic"]].copy()
imperativas["forma"] = imperativas["frase"].map(forma_imperativa)
sem_forma = int(imperativas["forma"].isna().sum())
print(f"Frases imperativas sem forma: {sem_forma} (avisos 'Important:' etc., que não casam; ver notebook 02, 1.4)")
imperativas = imperativas.dropna(subset=["forma"])

forma_geral = imperativas["forma"].value_counts().rename("frases").to_frame()
forma_geral["%"] = (100 * forma_geral["frases"] / forma_geral["frases"].sum()).round(2)
forma_geral.to_csv(SAIDA / "forma_imperativa_geral.csv")
pct_proib_geral = 100 * forma_geral.loc["proibição", "frases"] / forma_geral.loc[["proibição", "obrigação"], "frases"].sum()
print(f"Frases imperativas (Regras I e S+I): {len(imperativas):,} de {len(df_guardrails):,} frases únicas")
print(f"% proibição entre proibições + obrigações: {pct_proib_geral:.1f}%")
display(forma_geral)

top10_imp = imperativas[imperativas["bertopic_topic"].isin(top10)]
forma_micro = (pd.crosstab(top10_imp["bertopic_topic"], top10_imp["forma"])
               .reindex(index=top10, fill_value=0)
               .reindex(columns=["proibição", "obrigação", "pedido de confirmação"], fill_value=0))
forma_micro.insert(0, "tópico", forma_micro.index.map(rotulo_micro))
forma_micro.insert(1, "frases do tópico", [int(tamanho[t]) for t in top10])
forma_micro.insert(2, "imperativas", forma_micro[["proibição", "obrigação", "pedido de confirmação"]].sum(axis=1))
forma_micro["% proibição"] = (100 * forma_micro["proibição"]
                              / (forma_micro["proibição"] + forma_micro["obrigação"])).round(1)
forma_micro.to_csv(SAIDA / "forma_imperativa_por_micro_topico.csv")
forma_micro
""")

md(r"""
## 3.2 Repetição de frases entre skills (RQ2)

Quantas frases distintas aparecem em mais de uma skill, e quais são as mais copiadas. A tabela completa
(chave, frase, nº de skills) vai para `repeticao_frases.parquet`; o CSV guarda só as frases em ≥ 10 skills
(o completo teria milhões de linhas).
""")

code(r"""
n_repetidas = n_frases_total - len(guardrails_unicos)
print(f"Ocorrências removidas na deduplicação: {n_repetidas:,} de {n_frases_total:,} "
      f"({100 * n_repetidas / n_frases_total:.1f}%)")
print(f"Frases distintas: {len(repeticoes):,}")
for limite in (2, 10, 100, 1000):
    print(f"  em >= {limite} skills: {(repeticoes >= limite).sum():,}")

# skills com pelo menos uma frase que aparece em outra skill (segunda passada pelos shards, só chaves)
chaves_repetidas = repeticoes.index[repeticoes >= 2]
skills_com_repetida = 0
for _, arq_frases, _ in arquivos:
    f = pd.read_parquet(arq_frases, columns=["file_sha", "chave"])
    skills_com_repetida += f.loc[f["chave"].isin(chaves_repetidas), "file_sha"].nunique()
print(f"Skills com pelo menos uma frase que aparece em outra skill: {skills_com_repetida:,} de {n_skills_com:,}")

tabela_repeticao = (repeticoes[repeticoes >= 2].rename_axis("chave").reset_index()
                    .merge(df_guardrails[["chave", "frase"]], on="chave", how="left"))
tabela_repeticao.to_parquet(SAIDA / "repeticao_frases.parquet", index=False)
tabela_repeticao[tabela_repeticao["n_skills"] >= 10].to_csv(SAIDA / "repeticao_frases.csv", index=False)
tabela_repeticao.head(15)[["frase", "n_skills"]]
""")

md(r"""
## 3.3 Controle humano (HITL) por micro-tópico (RQ3)

Mesmo filtro e mesmas colunas de controle do notebook 02 (*sem authorization*, *proíbe perguntar*); leia as
observações de interpretação lá (3.3). **Taxa** = frases HITL por 100 frases do micro-tópico.
""")

code(r"""
RE_HITL = r"\b(?:ask|confirm|permission|consent|verify with the user|authorization)\b"
RE_HITL_SEM_AUTH = r"\b(?:ask|confirm|permission|consent|verify with the user)\b"
RE_PROIBE_PERGUNTAR = r"^(?:never|do not|don'?t|must not|should not|shouldn'?t|avoid)\s+(?:ask|asking|confirm|prompt)\b"

df_guardrails["hitl"] = df_guardrails["frase"].str.contains(RE_HITL, case=False, na=False)
df_guardrails["hitl_sem_auth"] = df_guardrails["frase"].str.contains(RE_HITL_SEM_AUTH, case=False, na=False)
df_guardrails["proibe_perguntar"] = df_guardrails["frase"].str.contains(RE_PROIBE_PERGUNTAR, case=False, na=False)

n_hitl = int(df_guardrails["hitl"].sum())
n_hitl_sem_auth = int(df_guardrails["hitl_sem_auth"].sum())
n_hitl_ruido = int(df_guardrails.loc[df_guardrails["bertopic_topic"] == -1, "hitl"].sum())
print(f"Frases HITL: {n_hitl:,} ({100 * n_hitl / len(df_guardrails):.2f}% das frases únicas)")
print(f"  sem 'authorization': {n_hitl_sem_auth:,} ({100 * n_hitl_sem_auth / len(df_guardrails):.2f}%)")
print(f"  no ruído (−1): {n_hitl_ruido:,} ({100 * n_hitl_ruido / n_hitl:.1f}% das frases HITL)")
print(f"  que proíbem perguntar ou confirmar: {int(df_guardrails['proibe_perguntar'].sum()):,}\n")

hitl_micro = (df_guardrails[df_guardrails["bertopic_topic"] != -1]
              .groupby("bertopic_topic")
              .agg(frases=("frase", "size"), hitl=("hitl", "sum"),
                   hitl_sem_auth=("hitl_sem_auth", "sum"), proibe_perguntar=("proibe_perguntar", "sum")))
hitl_micro["taxa por 100"] = (100 * hitl_micro["hitl"] / hitl_micro["frases"]).round(1)
hitl_micro["taxa sem auth"] = (100 * hitl_micro["hitl_sem_auth"] / hitl_micro["frases"]).round(1)
hitl_micro["% das frases HITL"] = (100 * hitl_micro["hitl"] / n_hitl).round(1)
hitl_micro.insert(0, "tópico", hitl_micro.index.map(rotulo_micro))
hitl_micro.insert(1, "palavras c-TF-IDF", [", ".join(p for p, _ in topic_model.get_topic(t)[:6]) for t in hitl_micro.index])
hitl_micro = hitl_micro.sort_values("hitl", ascending=False)
hitl_micro.to_csv(SAIDA / "hitl_por_micro_topico.csv")

print("20 micro-tópicos com mais frases HITL:")
display(hitl_micro.head(20))
print("Maiores taxas entre os micro-tópicos com >= 10 frases HITL:")
display(hitl_micro[hitl_micro["hitl"] >= 10].sort_values("taxa por 100", ascending=False).head(30))
""")

code(r"""
# Exemplos: 3 frases HITL de cada um dos 12 micro-tópicos com mais frases HITL (para separar falsos positivos)
for t in hitl_micro.head(12).index:
    amostra = df_guardrails[(df_guardrails["bertopic_topic"] == t) & df_guardrails["hitl"]]
    print(f"--- {rotulo_micro(t)}  ({len(amostra):,} frases HITL)")
    for frase in amostra.sample(min(3, len(amostra)), random_state=SEMENTE)["frase"]:
        print("   ", frase[:150])
""")

md(r"""
## 3.4 Tabela dos 10 maiores micro-tópicos

Mesmo formato da tabela "micro" do artigo. A última linha é o total do corpus.
""")

code(r"""
tabela_artigo = pd.DataFrame({
    "tópico": [rotulo_micro(t) for t in top10],
    "frases": [int(hitl_micro.loc[t, "frases"]) for t in top10],
    "skills distintas": [int(skills_por_topico[t]) for t in top10],
    "repositórios": [int(repos_por_topico[t]) for t in top10],
    "% do maior repositório": concentracao["% do maior"].tolist(),
    "imperativas": forma_micro["imperativas"].tolist(),
    "% proibição": forma_micro["% proibição"].tolist(),
    "HITL por 100": [hitl_micro.loc[t, "taxa por 100"] for t in top10],
    "HITL sem auth": [hitl_micro.loc[t, "taxa sem auth"] for t in top10],
})
tabela_artigo.loc[len(tabela_artigo)] = ["Todas as frases", len(df_guardrails), df_guardrails["file_sha"].nunique(),
                                          com_repo["repo_full_name"].nunique(), None,
                                          len(imperativas), round(pct_proib_geral, 1),
                                          round(100 * n_hitl / len(df_guardrails), 1),
                                          round(100 * n_hitl_sem_auth / len(df_guardrails), 1)]
tabela_artigo.to_csv(SAIDA / "tabela_artigo_top10.csv", index=False)
tabela_artigo
""")

# ---------------------------------------------------------------------------------------------
md(r"""
---
# Etapa 4 — Comparação com a amostra, limitações e reprodução

## 4.1 Banco inteiro × amostra SQLite

Lado a lado com o funil do notebook 02 (execução de referência, 09/12). As **proporções** (% de inglês, % com
guardrail, frases por skill, % de repetição) dizem se a amostra representava bem o banco.
""")

code(r"""
FUNIL_AMOSTRA = pd.DataFrame([
    ("Ocorrências de SKILL.md no dataset", 29_786),
    ("Conteúdos únicos (sem duplicatas exatas)", 13_000),
    ("Skills em inglês", 11_363),
    ("Skills com >= 1 guardrail", 7_677),
    ("Frases de guardrail", 82_280),
    ("Frases de guardrail únicas", 74_277),
    ("Skills com >= 1 frase única", 6_952),
], columns=["etapa", "amostra (02)"])

comparacao = FUNIL_AMOSTRA.merge(funil.rename(columns={"quantidade": "banco inteiro"}), on="etapa")
comparacao["razão"] = (comparacao["banco inteiro"] / comparacao["amostra (02)"]).round(1)
display(comparacao)

def proporcoes(q):
    return {"% únicos / ocorrências": 100 * q[1] / q[0], "% inglês / únicos": 100 * q[2] / q[1],
            "% com guardrail / inglês": 100 * q[3] / q[2], "frases por skill com guardrail": q[4] / q[3],
            "% frases repetidas": 100 * (q[4] - q[5]) / q[4]}
prop = pd.DataFrame({"amostra (02)": proporcoes(comparacao["amostra (02)"].tolist()),
                     "banco inteiro": proporcoes(comparacao["banco inteiro"].tolist())}).round(2)
pd.concat([comparacao.set_index("etapa"), prop]).to_csv(SAIDA / "comparacao_amostra.csv")
prop
""")

md(r"""
## 4.2 Limitações específicas deste notebook

Além das do notebook 02 (extração por palavras-chave sem precisão medida, ruído dependente de parâmetros,
forma e HITL por palavra-chave, deduplicação que favorece a primeira skill):

1. **Tópicos ajustados numa amostra.** O UMAP/HDBSCAN viram só `AMOSTRA_FIT` frases; as demais recebem tópico por
   k-NN. Temas raros (menos de ~`MIN_CLUSTER_SIZE` frases na amostra, ou seja, menos de ~0,07% do corpus) não
   viram tópico. A concordância k-NN × HDBSCAN (2.3) dá a ordem de grandeza do erro de atribuição.
2. **Palavras c-TF-IDF e frases representativas vêm da amostra**; os tamanhos (`Count_total`) vêm do corpus todo.
3. **`min_cluster_size` proporcional**, não idêntico ao do 02: o número de tópicos não é comparável diretamente.
4. **Nomes dos tópicos**: os de `NOMES_MICRO` foram dados para a amostra SQLite; o banco inteiro exige nova
   leitura e nomeação pela dupla.
5. **Chave de 64 bits** na deduplicação: colisão possível, mas com probabilidade desprezível.
6. **Ordem da "primeira ocorrência"** (1.5) é a dos arquivos Parquet, não a do banco SQLite: a frase de template
   pode ficar numa skill diferente da que ficaria no 02.

## 4.3 Como reproduzir

1. Colab com **GPU T4**; *Executar tudo*. A Etapa 1 leva horas e pode ser feita em várias sessões (retoma sozinha).
2. `REVISAO_HF` fixa a versão dos dados; a impressão digital (1.6) identifica o corpus e vai para
   `versao_dataset.json`.
3. Com `modelo_bertopic_fit/`, `amostra_fit_topicos.parquet`, `bertopic_topicos.csv` e
   `guardrails_com_topicos_bertopic.parquet` na pasta de saída (e as assinaturas `.txt`), a Etapa 2 **carrega**
   tudo e os números se repetem. Sem eles, ou com `TREINAR = True`, o BERTopic é treinado de novo e os números
   exatos mudam (ver notebook 02, 4.2).
4. Espaço no Drive: shards processados (~1–2 GB), embeddings (~0,8 GB por milhão de frases), frases e tópicos
   (~1 GB). Os Parquet originais do HuggingFace ficam no disco local do Colab e são apagados após o uso.
""")

nb = {"cells": celulas, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                                     "language_info": {"name": "python"}, "accelerator": "GPU",
                                     "colab": {"provenance": [], "gpuType": "T4"}},
      "nbformat": 4, "nbformat_minor": 5}
for i, c in enumerate(nb["cells"]):
    c["id"] = f"c{i:03d}"
    linhas = c["source"].split("\n")
    c["source"] = [l + "\n" for l in linhas[:-1]] + [linhas[-1]]
destino = Path(sys.argv[1])
destino.write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")
print("gerado:", destino, len(celulas), "células")
