"""Gera os dois notebooks de modelagem de tópicos dos guardrails:

    codigo/notebooks/01_guardrails_lda.ipynb       pré-processamento + LDA
    codigo/notebooks/02_guardrails_bertopic.ipynb  pré-processamento + BERTopic

As células da Etapa 1 (pré-processamento) vêm da MESMA lista Python
(`celulas_preprocessamento`), então são idênticas nos dois notebooks. Para mudar
o pré-processamento, edite aqui e rode de novo; não edite um notebook só.

Base: LDA_corrigido.ipynb (versão limpa do notebook do Colab, 25/11/2026;
hoje em ../msrconf-kdd-fora-do-git/). Mesmos parâmetros, para reproduzir os números já reportados.

Uso:  python codigo/notebooks/geradores/gerar_lda_bertopic.py
"""
from pathlib import Path

import nbformat as nbf

RAIZ = Path(__file__).resolve().parents[3]
PASTA_NB = RAIZ / "codigo" / "notebooks"


class Notebook:
    def __init__(self):
        self.cells = []

    def md(self, s):
        self.cells.append(nbf.v4.new_markdown_cell(s.strip()))

    def code(self, s):
        self.cells.append(nbf.v4.new_code_cell(s.strip()))

    def salvar(self, caminho):
        nb = nbf.v4.new_notebook()
        nb.cells = self.cells
        nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
        nb.metadata["language_info"] = {"name": "python"}
        nbf.write(nb, caminho)
        print("Gerado:", caminho.relative_to(RAIZ), f"({len(self.cells)} células)")


# =============================================================================
# ETAPA 0 — configuração (parametrizada por notebook)
# =============================================================================
def celulas_configuracao(nb: Notebook, pacotes_colab: str):
    nb.md(r"""
---
# Etapa 0 — Configuração

## 0.1 Ambiente e caminhos (computador ou Google Colab)

A célula abaixo descobre sozinha onde está rodando:

- **No computador** (clone do repositório): lê o banco `data/agent_skills_sample.db` e grava tudo em
  `data/intermediario/lda_bertopic/`.
- **No Google Colab**: instala as bibliotecas que o Colab não traz, monta o Google Drive, copia
  `Trabalho de KDD/data/agent_skills_sample.zip` para o disco da máquina do Colab (ler SQLite direto do
  Drive é muito lento) e grava os resultados em `Trabalho de KDD/saidas/lda_bertopic/`, no Drive, para não
  se perderem quando a sessão acabar.

Os dois notebooks gravam **na mesma pasta**: o Notebook 2 usa um arquivo gerado pelo Notebook 1 no
cruzamento final.
""")
    nb.code(r'''
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

EM_COLAB = "google.colab" in sys.modules

if EM_COLAB:
    # 1) bibliotecas que não vêm instaladas no Colab
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", ''' + pacotes_colab + r'''], check=True)
    # 2) Google Drive (pede autorização na primeira vez da sessão)
    from google.colab import drive
    drive.mount("/content/drive")
    PASTA_DRIVE = Path("/content/drive/MyDrive/Trabalho de KDD")
    assert PASTA_DRIVE.exists(), f"Pasta {PASTA_DRIVE} não encontrada no Drive."
    # 3) copia e descompacta o banco no disco local do Colab (só na 1ª vez da sessão)
    BANCO = Path("/content/agent_skills_sample.db")
    if not BANCO.exists():
        shutil.copy(PASTA_DRIVE / "data" / "agent_skills_sample.zip", "/content/")
        with zipfile.ZipFile("/content/agent_skills_sample.zip") as z:
            z.extractall("/content")
    # 4) resultados vão para o Drive
    SAIDA = PASTA_DRIVE / "saidas" / "lda_bertopic"
else:
    # sobe de pasta em pasta até achar a raiz do projeto (a que tem 'data/')
    RAIZ = Path.cwd()
    while not (RAIZ / "data").exists() and RAIZ != RAIZ.parent:
        RAIZ = RAIZ.parent
    BANCO = RAIZ / "data" / "agent_skills_sample.db"
    SAIDA = RAIZ / "data" / "intermediario" / "lda_bertopic"

assert BANCO.exists(), f"Banco não encontrado: {BANCO}"
SAIDA.mkdir(parents=True, exist_ok=True)
print("Ambiente:", "Colab" if EM_COLAB else "computador local")
print("Banco:   ", BANCO, f"({BANCO.stat().st_size / 1e6:.0f} MB)")
print("Saídas:  ", SAIDA)
''')
    nb.md(r"""
## 0.2 Bibliotecas usadas no pré-processamento e semente

| Biblioteca | Para quê |
|---|---|
| `sqlite3` | ler o banco (é um arquivo SQLite) |
| `pandas` | tabelas (*DataFrames*): filtrar, agrupar, salvar |
| `re` | expressões regulares: achar títulos, imperativos, palavras |
| `langdetect` | descobrir o idioma de cada skill |
| `hashlib` | calcular uma "impressão digital" do corpus (ver 1.6) |

**Semente (`SEMENTE = 42`).** Vários algoritmos usados aqui sorteiam números (o `langdetect`, o LDA, o UMAP,
as amostras de exemplo). Fixar a semente faz o sorteio sair igual a cada execução, o que é condição para a
**reprodutibilidade**: rodar de novo e obter os mesmos números.
""")
    nb.code(r'''
import hashlib
import re
import sqlite3
import warnings
from collections import Counter

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from langdetect import DetectorFactory, detect_langs

warnings.filterwarnings("ignore")
pd.set_option("display.max_colwidth", 140)
plt.style.use("seaborn-v0_8-whitegrid")

SEMENTE = 42                 # fixa a aleatoriedade (LDA, UMAP, amostras de exemplo)
DetectorFactory.seed = 0     # o langdetect também sorteia; fixamos para dar sempre o mesmo idioma
''')


# =============================================================================
# ETAPA 1 — pré-processamento (IDÊNTICA nos dois notebooks)
# =============================================================================
def celulas_preprocessamento(nb: Notebook):
    nb.md(r"""
---
# Etapa 1 — Pré-processamento (idêntica nos dois notebooks)

> As células desta etapa são **as mesmas** no Notebook 1 (LDA) e no Notebook 2 (BERTopic): os dois são
> gerados pelo script `codigo/notebooks/geradores/gerar_lda_bertopic.py` a partir de uma única definição.
> No fim da etapa (1.6) aparece uma **impressão digital** do corpus; ela tem de ser igual nos dois notebooks.

Objetivo: sair do banco bruto (uma linha por arquivo `SKILL.md` encontrado no GitHub) e chegar a uma
**tabela de frases de guardrail**, uma linha por frase, sem repetições. É essa tabela que os dois modelos
de tópicos recebem.

```
banco  ─►  1.1 tira cópias idênticas  ─►  1.2 tira front matter e código  ─►  1.3 só inglês
       ─►  1.4 extrai frases de guardrail (Regras S e I)  ─►  1.5 tira frases repetidas  ─►  1.6 salva
```

## 1.1 Carregar as skills e remover duplicatas exatas

O banco tem uma linha por **ocorrência** de `SKILL.md` no GitHub. Quando o mesmo arquivo é copiado para
vários repositórios, ele aparece várias vezes, sempre com o mesmo `file_sha` (hash do conteúdo). O dataset
marca **um representante** por conteúdo com `dedup_primary = 1`, e só ele tem o texto (`content`).

Logo, filtrar `dedup_primary = 1` **já remove as duplicatas exatas**: cada texto entra uma vez só.
""")
    nb.code(r'''
con = sqlite3.connect(f"file:{BANCO}?mode=ro", uri=True)   # mode=ro: somente leitura, o banco não é alterado
n_ocorrencias = con.execute("SELECT COUNT(*) FROM artifacts").fetchone()[0]
skills = pd.read_sql(
    """
    SELECT file_sha, repo_full_name, path, name, content
    FROM artifacts
    WHERE dedup_primary = 1 AND content IS NOT NULL
    """,
    con,
)
con.close()

print(f"Ocorrências de SKILL.md no banco:      {n_ocorrencias:>6}")
print(f"Conteúdos únicos (dedup_primary = 1):  {len(skills):>6}")
assert skills.file_sha.is_unique   # confere: nenhum conteúdo repetido
skills.head()
''')
    nb.md(r"""
## 1.2 Separar o corpo do texto

Um `SKILL.md` tem duas partes:

```markdown
---                      <- front matter (YAML): name, description...
name: my-skill
description: ...
---
# Título                 <- corpo: as instruções em Markdown
Never do X.
```

Ficamos só com o **corpo** e apagamos os **blocos de código** (entre ```` ``` ````): código não é instrução em
linguagem natural e atrapalharia a detecção de idioma e os modelos de tópicos.
""")
    nb.code(r'''
# \A = início do texto; ﻿? = marca BOM opcional; re.S faz o "." casar também com quebras de linha
RE_FRONT_MATTER = re.compile(r"\A﻿?---\s*\n.*?\n---\s*(\n|\Z)", re.S)
# um bloco de código começa com ``` (ou ~~~) e termina no mesmo marcador (\1) ou no fim do texto
RE_BLOCO_CODIGO = re.compile(r"(```|~~~).*?(\1|\Z)", re.S)

def extrair_corpo(conteudo: str) -> str:
    texto = conteudo.replace("\r\n", "\n")            # quebras de linha do Windows -> padrão
    texto = RE_FRONT_MATTER.sub("", texto, count=1)   # tira o front matter
    texto = RE_BLOCO_CODIGO.sub("\n", texto)          # tira blocos de código
    return texto

skills["corpo"] = skills["content"].map(extrair_corpo)
print(skills["corpo"].iloc[0][:600])
''')
    nb.md(r"""
## 1.3 Manter só as skills em inglês

Os dois modelos trabalham com um idioma só (stopwords em inglês no LDA; modelo de embeddings treinado em
inglês no BERTopic). O `langdetect` devolve o idioma mais provável e uma probabilidade. Critério:
**idioma = `en` com probabilidade ≥ 0,90**. Antes, retiramos símbolos de Markdown (`#`, `*`, `|`…) e usamos
só os **primeiros 1.500 caracteres** (textos com menos de 3 palavras ficam sem idioma).

> O notebook 006 usa 3.000 caracteres e aceita 11.375 skills; com 1.500 caracteres (versão usada nos
> resultados já reportados) são 11.363. A diferença (12 skills) não muda nada de substantivo, e a
> amostra menor deixa a célula ~2× mais rápida. **Esta célula leva ~2 minutos.**
""")
    nb.code(r'''
RE_SIMBOLOS_MD = re.compile(r"[#*`>|_\-\[\]()]")
LIMIAR_IDIOMA = 0.90

def detectar_idioma(texto: str):
    """Devolve (idioma, probabilidade) do idioma mais provável, ou (None, 0.0)."""
    amostra = RE_SIMBOLOS_MD.sub(" ", texto)[:1500].strip()
    if not amostra or len(amostra.split()) < 3:
        return None, 0.0
    try:
        melhor = detect_langs(amostra)[0]   # lista ordenada do mais para o menos provável
        return melhor.lang, melhor.prob
    except Exception:          # texto sem letras
        return None, 0.0

resultado = skills["corpo"].map(detectar_idioma)
skills["idioma"] = [r[0] for r in resultado]
skills["idioma_prob"] = [r[1] for r in resultado]

ingles = skills[(skills["idioma"] == "en") & (skills["idioma_prob"] >= LIMIAR_IDIOMA)].copy()
print(f"Skills em inglês (prob >= {LIMIAR_IDIOMA}): {len(ingles)} de {len(skills)} "
      f"({len(ingles) / len(skills):.1%})\n")
print("Idiomas mais frequentes:")
print(skills["idioma"].value_counts().head(10).to_string())
''')
    nb.md(r"""
## 1.4 Extrair as frases de guardrail

Não usamos o Markdown inteiro: a orientação foi analisar **só os guardrails**. Percorremos cada corpo linha a
linha, quebramos as linhas em frases e guardamos uma frase se ela atender a **pelo menos uma** de duas regras:

**Regra S — está numa seção de restrições.** O título da seção contém uma palavra como *guardrails,
constraints, rules, limitations, anti-patterns, pitfalls, boundaries, safety, security, when not to use,
what not to do, do not, never, avoid, out of scope*. Tudo o que estiver sob esse título (até o próximo título
de mesmo nível ou superior) entra.

**Regra I — começa com um imperativo restritivo.** A frase começa com *Never, Do not, Don't, Must (not),
Should not, Always, Avoid, Only, Under no circumstances, Ask the user…, Confirm with the user…,
Important:, Warning:, Caution:, Critical:*.

Descartamos frases com menos de 3 palavras e linhas de tabela. Cada frase recebe o rótulo `S`, `I` ou `S+I`.

> ⚠️ **Limitação conhecida:** é uma regra por palavras-chave. Tem falsos positivos (uma seção *Limitations* que
> só descreve o que a ferramenta não suporta; uma seção *Security* inteira, inclusive frases descritivas) e
> falsos negativos (guardrails escritos de outro jeito, ex. "Secrets: never…"). A precisão não foi medida
> nestes notebooks (a rodada 005 mediu regras parecidas: ~52% para S, ~84% para I).
""")
    nb.code(r'''
# Palavras que, no TÍTULO de uma seção, indicam uma seção de restrições (Regra S)
RE_TITULO_GUARDRAIL = re.compile(
    r"guard ?-?rails?|constraints?|\brules?\b|limitations?|restrictions?|anti ?-?patterns?|"
    r"pitfalls?|mistakes|warnings?|cautions?|safety|security|boundar(y|ies)|"
    r"what not to|when not to|what to avoid|\bdo not\b|\bdon'?ts?\b|\bnever\b|\bavoid\b|"
    r"out of scope|forbidden|prohibit",
    re.I,   # re.I = ignora maiúsculas/minúsculas
)
# Palavras no INÍCIO de uma frase que indicam um imperativo restritivo (Regra I); ^ = início
RE_IMPERATIVO = re.compile(
    r"^(never|do not|don'?t|must not|must|should not|shouldn'?t|always|avoid|only|"
    r"under no circumstances|ask (the user )?(for|before)|confirm with the user|"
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
    """Devolve uma lista de (frase, regra, titulo_da_secao)."""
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

# Teste rápido com um exemplo inventado
exemplo = """
# Deploy helper
Run the script to deploy.
## Guardrails
- **Never** push directly to `main`.
- Secrets are stored in the vault.
## Usage
1. Always ask the user before deleting files.
"""
extrair_guardrails(exemplo)
''')
    nb.md(r"""
No exemplo, "Run the script to deploy." **não** entra (não está numa seção de restrições nem começa com
imperativo); "Never push…" entra pelas duas regras (`S+I`); "Secrets are stored in the vault." entra só
pela Regra S (está sob *Guardrails*, embora não seja uma ordem: é o falso positivo típico da Regra S);
"Always ask the user…" entra pela Regra I, mesmo estando na seção *Usage*.

Agora aplicamos a todas as skills em inglês:
""")
    nb.code(r'''
linhas = []
for sha, corpo in zip(ingles["file_sha"], ingles["corpo"]):
    for ordem, (frase, regra, titulo) in enumerate(extrair_guardrails(corpo)):
        linhas.append({"file_sha": sha, "ordem": ordem, "frase": frase,
                       "regra": regra, "titulo_secao": titulo})
guardrails = pd.DataFrame(linhas)

n_skills_com = guardrails["file_sha"].nunique()
print(f"Frases de guardrail extraídas: {len(guardrails)}")
print(f"Skills com pelo menos um guardrail: {n_skills_com} de {len(ingles)} ({n_skills_com / len(ingles):.1%})\n")
print(guardrails["regra"].value_counts().to_string())
''')
    nb.code(r'''
# Uma amostra aleatória para LER e julgar se a extração faz sentido
guardrails.sample(15, random_state=SEMENTE)[["regra", "titulo_secao", "frase"]]
''')
    nb.md(r"""
## 1.5 Remover frases duplicadas

Mesmo sem arquivos idênticos, muitas skills copiam **as mesmas frases** de um modelo (template), por exemplo
uma mesma lista de regras colada em 400 skills. Se deixarmos, o modelo "enxerga" essa frase 400 vezes e o
template vira um tópico artificial.

Normalizamos (minúsculas, espaços) e mantemos **a primeira ocorrência** de cada frase.

> Efeito colateral: a frase repetida fica só na primeira skill em que aparece. Skills formadas só por frases
> de template ficam sem nenhum guardrail e saem do LDA (por isso o LDA tem menos skills que a linha
> "Skills com ≥ 1 guardrail" do funil).
""")
    nb.code(r'''
guardrails["frase_norm"] = (guardrails["frase"].str.lower()
                            .str.replace(r"\s+", " ", regex=True).str.strip())

repeticoes = guardrails.groupby("frase_norm")["file_sha"].nunique().sort_values(ascending=False)
print("Frases mais copiadas entre skills:")
display(repeticoes.head(8).rename("n_skills").to_frame())

guardrails_unicos = (guardrails.drop_duplicates("frase_norm")
                     .drop(columns="frase_norm").reset_index(drop=True))
print(f"Frases antes: {len(guardrails)} | depois da deduplicação: {len(guardrails_unicos)} "
      f"(removidas {len(guardrails) - len(guardrails_unicos)})")
''')
    nb.md(r"""
## 1.6 Funil, impressão digital e gravação

O **funil** resume quantos itens sobram a cada passo (vai para a seção de dados do artigo).

A **impressão digital** é um *hash* SHA-256 de todas as frases, na ordem. Qualquer diferença no corpus (uma
frase a mais, uma vírgula diferente) muda o hash. Serve para conferir que:

- o Notebook 1 e o Notebook 2 partiram **exatamente** do mesmo corpus;
- uma nova execução (outra máquina, Colab) reproduziu o pré-processamento.

Se já existir um `guardrails_frases.parquet` na pasta de saída (gravado pelo outro notebook ou por uma
execução anterior), a célula compara as impressões digitais e avisa se forem diferentes.
""")
    nb.code(r'''
def impressao_digital(frases) -> str:
    return hashlib.sha256("\n".join(frases).encode("utf-8")).hexdigest()[:16]

funil = pd.DataFrame([
    ("Ocorrências de SKILL.md no banco", n_ocorrencias),
    ("Conteúdos únicos (sem duplicatas exatas)", len(skills)),
    ("Skills em inglês", len(ingles)),
    ("Skills com >= 1 guardrail", n_skills_com),
    ("Frases de guardrail", len(guardrails)),
    ("Frases de guardrail únicas", len(guardrails_unicos)),
    ("Skills com >= 1 frase única", guardrails_unicos["file_sha"].nunique()),
], columns=["etapa", "quantidade"])

DIGITAL = impressao_digital(guardrails_unicos["frase"])
CAMINHO_FRASES = SAIDA / "guardrails_frases.parquet"
if CAMINHO_FRASES.exists():
    anterior = impressao_digital(pd.read_parquet(CAMINHO_FRASES)["frase"])
    if anterior == DIGITAL:
        print("OK: corpus idêntico ao já gravado na pasta de saída.")
    else:
        print(f"ATENÇÃO: o corpus mudou (antes {anterior}, agora {DIGITAL}). "
              "Rode os dois notebooks de novo para que partam do mesmo corpus.")

guardrails_unicos.to_parquet(CAMINHO_FRASES, index=False)
funil.to_csv(SAIDA / "funil.csv", index=False)
print(f"Impressão digital do corpus: {DIGITAL}")
print("Salvo em", SAIDA)
funil
''')


# =============================================================================
# NOTEBOOK 1 — LDA
# =============================================================================
def notebook_lda() -> Notebook:
    nb = Notebook()
    nb.md(r"""
# Guardrails em Agent Skills — Notebook 1: LDA

**Pergunta:** que tipos de *guardrail* (regra que restringe o agente: proibições, obrigações, pedidos de
confirmação ao usuário) os autores de `SKILL.md` escrevem, e como eles se distribuem?

Este é o **Notebook 1 de 2**. Os dois fazem o **mesmo pré-processamento** e depois aplicam técnicas
diferentes de modelagem de tópicos:

| Notebook | Técnica | Unidade (documento) | Visão |
|---|---|---|---|
| **1 (este)** | **LDA** (Latent Dirichlet Allocation) — probabilístico, conta palavras | a **skill** (todas as frases de guardrail dela juntas) | **macro**: poucos temas grandes |
| 2 | **BERTopic** — embeddings de frases + agrupamento | a **frase** | **micro**: muitos temas específicos |

**Roteiro deste notebook**

| Etapa | O que faz | Principais saídas (em `data/intermediario/lda_bertopic/`) |
|---|---|---|
| 0 | Ambiente, caminhos, bibliotecas | — |
| 1 | Pré-processamento (idêntico ao Notebook 2) | `guardrails_frases.parquet`, `funil.csv` |
| 2 | LDA: preparar o texto, escolher *k*, treinar, interpretar, HITL | `modelo_lda_final*`, `palavras_por_topico_lda.csv`, `skills_topico_dominante.csv`, `distribuicao_topicos_lda.png`, `relatorio_distribuicao_lda.txt` |
| 3 | Limitações e como reproduzir | — |

**Rode de cima para baixo** (menu *Run → Run All*). Tempo, sem GPU: ~2 min na detecção de idioma e ~3–4 min
no LDA. **Rode este notebook antes do Notebook 2**: o cruzamento no fim do Notebook 2 usa o tópico LDA de
cada skill, gravado aqui.

> Os números aqui **não** são os da rodada 005 (`docs/02-mineracao/005-resultados.md`), que parte da
> população principal (9.657 skills) e de outra regra de extração (dec. 021).
""")
    celulas_configuracao(nb, '"gensim>=4.4", "langdetect"')
    celulas_preprocessamento(nb)

    nb.md(r"""
---
# Etapa 2 — LDA (Latent Dirichlet Allocation)

## 2.0 O que o LDA faz (intuição)

O LDA é um modelo **probabilístico** que imagina que os textos foram escritos assim:

1. existem *k* **tópicos**, e cada tópico é uma **distribuição de palavras**
   (uma "urna" com palavras, umas mais frequentes que outras);
2. cada **documento** é uma **mistura** desses tópicos (ex.: 70% de um, 30% de outro);
3. para escrever cada palavra do documento, sorteia-se um tópico pela mistura e, depois, uma palavra da
   urna desse tópico.

O algoritmo faz o caminho inverso: **olhando só os textos**, descobre que urnas e que misturas tornam os
textos observados mais prováveis. Exemplo do que ele pode achar:

| | palavras de maior peso | leitura humana |
|---|---|---|
| Tópico A | secrets 8%, credentials 6%, token 5%, api 4%, … | "proteção de credenciais" |
| Tópico B | file 7%, git 6%, commit 5%, write 4%, … | "arquivos e versionamento" |
| uma skill | 70% A + 30% B | skill sobretudo de segurança |

Pontos importantes:

- **Não há rótulos.** O LDA só vê quais palavras aparecem juntas nos mesmos documentos. Os **nomes** dos
  tópicos ("proteção de credenciais") são dados por nós, lendo as palavras.
- **Saco de palavras** (*bag of words*): só importa quantas vezes cada palavra aparece, não a ordem.
  "never commit secrets" e "commit secrets" ficam quase iguais para o LDA.
- **O número de tópicos *k* é escolhido por nós** antes de treinar (seção 2.3).
- **Precisa de documentos com palavras suficientes** para perceber quais palavras andam juntas.

Formalmente, o peso de uma palavra *v* no tópico *k* é φ<sub>k,v</sub> = P(palavra = v | tópico = k), e os
pesos de um tópico somam 1. A biblioteca `gensim` estima esses pesos por **inferência variacional online**
(Hoffman et al., 2010).

## 2.1 Qual é o "documento"?

O último ponto acima é decisivo. Uma frase de guardrail tem ~10 palavras; sem *stopwords* sobram 3–4, pouco
para o LDA ver co-ocorrências. No notebook 006 (mesmo corpus, k = 8), a coerência c_v foi ≈ 0,27 com
*frase = documento* e ≈ 0,47 com *skill = documento*. Por isso, aqui **o documento é a skill** (todas as
suas frases de guardrail juntas). A análise frase a frase fica para o BERTopic (Notebook 2), que lida
melhor com textos curtos.

Consequência para a interpretação: o LDA diz **de que tipo é cada skill** (do ponto de vista dos seus
guardrails), não de que tipo é cada frase.
""")
    nb.code(r'''
from gensim.corpora import Dictionary
from gensim.models import CoherenceModel, LdaModel
from gensim.parsing.preprocessing import STOPWORDS
''')
    nb.md(r"""
## 2.2 Preparação do texto para o LDA

O LDA não lê texto, lê **contagens de palavras**. Quatro passos:

1. **Agrupar as frases** de volta por skill (um documento por skill).
2. **Tokenizar**: quebrar o texto em palavras (*tokens*): só letras, 3+ letras, minúsculas.
3. **Remover *stopwords***: palavras que aparecem em todo texto e não ajudam a distinguir tópicos. Usamos
   a lista do `gensim` (*the, is, at, which…*) mais palavras do domínio que aparecem em quase toda skill
   (*skill, agent, user, always, never, must…*). Sem isso, todos os tópicos teriam "never" e "must" no topo.
4. **Dicionário e corpus**: cada palavra ganha um número (id). Descartamos palavras raras (em menos de 3
   skills, `no_below=3`) e onipresentes (em mais de 50% das skills, `no_above=0.5`). Cada documento vira
   uma lista de pares **(id da palavra, contagem)**: é o "saco de palavras".
""")
    nb.code(r'''
# 1) um documento por skill: junta as frases de guardrail da skill num texto só
docs_df = (guardrails_unicos.groupby("file_sha")["frase"]
           .apply(" ".join).reset_index())

# 2) e 3) tokenização + stopwords
RE_TOKEN = re.compile(r"[a-zA-Z]{3,}")     # palavras só com letras, 3+ letras
STOPWORDS_DOMINIO = {
    "skill", "agent", "assistant", "run", "use", "using", "user", "need",
    "always", "never", "should", "must", "would", "could", "also", "make",
}
todas_stopwords = STOPWORDS.union(STOPWORDS_DOMINIO)

def preprocessar_documento(texto: str) -> list[str]:
    return [t for t in RE_TOKEN.findall(texto.lower()) if t not in todas_stopwords]

documents = docs_df["frase"].map(preprocessar_documento).tolist()

# 4) dicionário (palavra <-> id) e corpus (saco de palavras de cada documento)
dictionary = Dictionary(documents)
dictionary.filter_extremes(no_below=3, no_above=0.5)
corpus = [dictionary.doc2bow(doc) for doc in documents]

print(f"Número de documentos (skills): {len(corpus)}")
print(f"Tamanho do vocabulário filtrado: {len(dictionary)} palavras")
''')
    nb.md(r"""
**Uma skill passo a passo.** Para ver o que cada transformação faz, acompanhamos uma skill qualquer:
""")
    nb.code(r'''
# uma skill de tamanho mediano (troque i por outro número para ver outra skill)
i = int(np.argsort([len(d) for d in documents])[len(documents) // 2])
print("TEXTO (frases de guardrail juntas):\n ", docs_df["frase"].iloc[i][:400], "...\n")
print("TOKENS (sem stopwords):\n ", documents[i][:25], "...\n")
bow_legivel = sorted(((dictionary[id_], n) for id_, n in corpus[i]), key=lambda x: -x[1])
print("SACO DE PALAVRAS (palavra, contagem) — o que o LDA de fato recebe:\n ", bow_legivel[:15])
''')
    nb.md(r"""
## 2.3 Escolha do número de tópicos *k*

Não existe *k* "correto"; usamos uma métrica de **coerência** como apoio. A coerência **U_Mass** olha as
palavras principais de cada tópico e pergunta: *quando uma aparece numa skill, a outra também aparece?*
Se sim, o tópico é coerente (as palavras "andam juntas"). Ela é sempre negativa; **mais perto de zero =
melhor**.

Treinamos um LDA rápido para cada *k* candidato e comparamos. Esta é a mesma busca que fundamentou a escolha
de k = 4 (1 passada, 5 iterações por modelo).

> ⚠️ **Limitação da escolha de k.** As diferenças são mínimas (−1,6709, −1,6713, −1,6771 na execução
> original): k = 4 vence por 0,0004. Os modelos da busca foram treinados com 1 passada, e o modelo final
> com 15; com c_v e 10 passadas, o notebook 006 (outras stopwords e `no_below=10`) preferiu k = 10.
> Escolher k = 4 é, na prática, uma decisão de **granularidade** (poucos macrotemas legíveis) e deve ser
> declarada assim no texto, com a coerência como verificação, não como critério.
""")
    nb.code(r'''
VALORES_K = [4, 6, 8]
coerencias = []
for k in VALORES_K:
    modelo_k = LdaModel(corpus=corpus, id2word=dictionary, num_topics=k,
                        random_state=SEMENTE, passes=1, iterations=5, alpha="auto")
    u_mass = CoherenceModel(model=modelo_k, corpus=corpus, dictionary=dictionary,
                            coherence="u_mass").get_coherence()
    coerencias.append(u_mass)
    print(f"k={k} -> U_Mass: {u_mass:.4f}")

fig, ax = plt.subplots(figsize=(7, 4))
ax.plot(VALORES_K, coerencias, marker="o", color="royalblue", linewidth=2)
ax.set_xlabel("Número de tópicos (k)")
ax.set_ylabel("Coerência U_Mass (mais perto de 0 = melhor)")
ax.set_title("Coerência U_Mass por k")
plt.tight_layout()
plt.show()
''')
    nb.md(r"""
## 2.4 Modelo final (k = 4)

Treino definitivo. Parâmetros:

| Parâmetro | Valor | O que é |
|---|---|---|
| `num_topics` | 4 | *k*, o número de tópicos |
| `passes` | 15 | quantas vezes o algoritmo percorre o corpus inteiro (mais = estimativas mais estáveis) |
| `iterations` | 100 | quantas iterações, no máximo, para estimar a mistura de cada documento |
| `alpha` | `"auto"` | quão misturados os documentos tendem a ser; `auto` deixa o modelo aprender isso dos dados |
| `random_state` | 42 | semente: mesma semente + mesmo corpus + mesma versão do gensim = mesmo modelo |

O modelo é salvo (`modelo_lda_final` e arquivos auxiliares `.state`, `.id2word`, `.expElogbeta.npy`) e pode
ser recarregado depois com `LdaModel.load(...)`, sem treinar de novo. **~2–3 minutos.**
""")
    nb.code(r'''
K_FINAL = 4
lda_final = LdaModel(corpus=corpus, id2word=dictionary, num_topics=K_FINAL,
                     random_state=SEMENTE, passes=15, iterations=100, alpha="auto")
lda_final.save(str(SAIDA / "modelo_lda_final"))
print("Modelo salvo em", SAIDA / "modelo_lda_final")
''')
    nb.md(r"""
## 2.5 Palavras de cada tópico e nomes

O resultado principal do LDA: as 15 palavras de maior peso em cada tópico. **É lendo esta tabela que se dá
nome aos tópicos.** Como ler os pesos: 0,012 para *security* no tópico 4 significa que 1,2% das palavras
"geradas" por esse tópico são *security*. Com ~9.600 palavras no vocabulário (peso médio ≈ 0,0001), pesos
acima de ~0,005 já são altos.

Os nomes abaixo foram dados pela dupla lendo essas palavras. A célula **confere** se cada tópico ainda
contém as palavras que motivaram o nome: o LDA numera os tópicos de forma arbitrária, e outra versão de
biblioteca pode trocar a ordem. Se aparecer um aviso, **reveja os nomes**.
""")
    nb.code(r'''
NOMES_LDA = {
    1: "Interface/Layout UI/UX",
    2: "Design/Requisitos/Análise",
    3: "Manipulação de Arquivos e Workflow",
    4: "Segurança/APIs/Validação",
}
# palavras que justificaram cada nome (pelo menos uma deve estar entre as 15 primeiras)
MARCADORES_LDA = {
    1: {"page", "component", "components", "state", "text", "content"},
    2: {"design", "spec", "evidence", "plan", "analysis"},
    3: {"file", "files", "git", "commit", "write"},
    4: {"security", "api", "secrets", "auth", "key"},
}

# show_topic(t) devolve [(palavra, peso), ...]; o gensim numera de 0, nós de 1
palavras_lda = pd.DataFrame({
    f"T{t + 1}": [f"{p} ({w:.4f})" for p, w in lda_final.show_topic(t, topn=15)]
    for t in range(K_FINAL)
})
for t in range(1, K_FINAL + 1):
    top = {p for p, _ in lda_final.show_topic(t - 1, topn=15)}
    if not top & MARCADORES_LDA[t]:
        print(f"AVISO: o tópico {t} não contém {sorted(MARCADORES_LDA[t])}; revise NOMES_LDA.")
palavras_lda.columns = [f"T{t}: {NOMES_LDA[t]}" for t in range(1, K_FINAL + 1)]
palavras_lda.to_csv(SAIDA / "palavras_por_topico_lda.csv", index=False)
palavras_lda
''')
    nb.md(r"""
## 2.6 Tópico dominante de cada skill

Para cada skill o LDA dá uma **mistura** sobre os 4 tópicos (ex.: 0,70 / 0,20 / 0,05 / 0,05). Chamamos de
**tópico dominante** o de maior peso e guardamos também os 4 pesos. A probabilidade do tópico dominante
mede quão "pura" é a skill (1,0 = um tópico só; 0,25 = mistura total dos 4).

O arquivo `skills_topico_dominante.csv` é usado pelo Notebook 2 no cruzamento LDA × BERTopic.
""")
    nb.code(r'''
def pesos_documento(bow):
    """Mistura de tópicos de um documento, como lista [p1, p2, p3, p4]."""
    pesos = dict(lda_final.get_document_topics(bow, minimum_probability=0.0))
    return [pesos.get(t, 0.0) for t in range(K_FINAL)]

matriz_pesos = pd.DataFrame([pesos_documento(b) for b in corpus],
                            columns=[f"prob_topico_{t + 1}" for t in range(K_FINAL)])
matriz_pesos.insert(0, "file_sha", docs_df["file_sha"])
matriz_pesos.insert(1, "topico_dominante", matriz_pesos.iloc[:, 1:].to_numpy().argmax(axis=1) + 1)
matriz_pesos.insert(2, "nome_topico_dominante", matriz_pesos["topico_dominante"].map(NOMES_LDA))
matriz_pesos.insert(3, "prob_topico_dominante", matriz_pesos.iloc[:, 3:].max(axis=1))

df_skills_mapeado = ingles[["file_sha", "repo_full_name", "path", "name"]].merge(
    matriz_pesos, on="file_sha", how="inner")
df_skills_mapeado.to_csv(SAIDA / "skills_topico_dominante.csv", index=False)

distribuicao_lda = (df_skills_mapeado["topico_dominante"].value_counts().sort_index()
                    .rename("n_skills").to_frame())
distribuicao_lda["%"] = (100 * distribuicao_lda["n_skills"] / len(df_skills_mapeado)).round(2)
distribuicao_lda.insert(0, "nome", distribuicao_lda.index.map(NOMES_LDA))
display(distribuicao_lda)
print("Probabilidade do tópico dominante:")
print(df_skills_mapeado["prob_topico_dominante"].describe().round(4).to_string())
''')
    nb.md(r"""
**Exemplos para validar os nomes.** As palavras do tópico são só metade da interpretação; a outra metade é
ler documentos. Abaixo, para cada tópico, as 3 skills **mais puras** (maior probabilidade do tópico
dominante) e algumas de suas frases de guardrail. Se as frases não combinarem com o nome dado, o nome está
errado.
""")
    nb.code(r'''
for t in range(1, K_FINAL + 1):
    print(f"=== Tópico {t}: {NOMES_LDA[t]}")
    puras = (df_skills_mapeado[df_skills_mapeado["topico_dominante"] == t]
             .nlargest(3, "prob_topico_dominante"))
    for _, sk in puras.iterrows():
        nome = sk["name"] if pd.notna(sk["name"]) else sk["path"]   # algumas skills não têm 'name'
        print(f"  - {nome}  ({sk['repo_full_name']}, prob {sk['prob_topico_dominante']:.2f})")
        for frase in guardrails_unicos.loc[guardrails_unicos["file_sha"] == sk["file_sha"], "frase"].head(2):
            print(f"        \"{frase[:130]}\"")
    print()
''')
    nb.md(r"""
## 2.7 Gráfico e relatório de texto

O relatório `.txt` é gerado a partir dos números calculados acima (nada escrito à mão), para servir de
fonte dos números citados no artigo.
""")
    nb.code(r'''
fig, ax = plt.subplots(figsize=(10, 5))
rotulos = [f"Tópico {t}: {NOMES_LDA[t]}" for t in distribuicao_lda.index]
barras = ax.barh(rotulos, distribuicao_lda["n_skills"],
                 color=["#3498db", "#2ecc71", "#9b59b6", "#e74c3c"], edgecolor="black", height=0.6)
for barra, n, pct in zip(barras, distribuicao_lda["n_skills"], distribuicao_lda["%"]):
    ax.text(barra.get_width() * 1.01, barra.get_y() + barra.get_height() / 2,
            f"{n:,} ({pct:.2f}%)", va="center", fontsize=10, fontweight="bold")
ax.set_title("Distribuição dos tópicos dominantes de guardrails (LDA, k = 4)", fontsize=13, fontweight="bold")
ax.set_xlabel("Número de skills (documentos)")
ax.set_xlim(0, distribuicao_lda["n_skills"].max() * 1.2)
ax.invert_yaxis()
plt.tight_layout()
plt.savefig(SAIDA / "distribuicao_topicos_lda.png", dpi=300, bbox_inches="tight")
plt.show()
''')
    nb.code(r'''
desc = df_skills_mapeado["prob_topico_dominante"].describe()
linhas_rel = [
    "RELATÓRIO DE DISTRIBUIÇÃO DE TÓPICOS — LDA (k = 4)",
    "",
    f"Impressão digital do corpus: {DIGITAL}",
    f"Documentos (skills): {len(df_skills_mapeado)} | vocabulário: {len(dictionary)} palavras",
    f"Parâmetros: passes=15, iterations=100, alpha=auto, random_state={SEMENTE}",
    "",
    "Coerência U_Mass na busca de k: " + ", ".join(f"k={k}: {c:.4f}" for k, c in zip(VALORES_K, coerencias)),
    "",
    "Distribuição dos tópicos dominantes:",
]
for t, linha in distribuicao_lda.iterrows():
    linhas_rel.append(f"  Tópico {t} ({linha['nome']}): {linha['n_skills']} skills ({linha['%']:.2f}%)")
linhas_rel += [
    "",
    "Probabilidade do tópico dominante:",
    f"  média {desc['mean']:.4f} | mediana {desc['50%']:.4f} | desvio {desc['std']:.4f} | "
    f"mín {desc['min']:.4f} | máx {desc['max']:.4f}",
    "",
    "Palavras por tópico (peso):",
]
for t in range(K_FINAL):
    linhas_rel.append(f"  Tópico {t + 1}: " + ", ".join(
        f"{p} ({w:.5f})" for p, w in lda_final.show_topic(t, topn=15)))
(SAIDA / "relatorio_distribuicao_lda.txt").write_text("\n".join(linhas_rel), encoding="utf-8")
print("\n".join(linhas_rel))
''')
    nb.md(r"""
## 2.8 Guardrails de controle humano (HITL)

*Human-in-the-loop*: frases em que o agente deve **devolver a decisão ao usuário** (pedir, confirmar,
obter permissão). Filtramos as frases únicas que contêm *ask, confirm, permission, consent, verify with the
user* ou *authorization* e contamos quantas caem em skills de cada tópico dominante do LDA.

Duas observações para interpretar os números:

- A unidade é a **frase**, mas o tópico é o da **skill** onde ela está (o LDA não classifica frases).
  "43% das frases HITL estão no tópico 3" quer dizer "43% delas estão em skills cujo tópico dominante é o 3".
  Como o tópico 3 é também o que tem mais skills, parte dessa concentração é só tamanho; por isso a tabela
  mostra também a **taxa** (frases HITL por 100 frases de guardrail do tópico). **Cite a taxa.**
- É uma busca por palavra, com falsos positivos conhecidos: *ask* como substantivo ("If the ask
  introduces…"), cabeçalhos HTTP ("Authorization: Bearer…"), placeholders ("Confirmed: <count>"). Leia a
  amostra antes de citar a proporção como precisa.
""")
    nb.code(r'''
RE_HITL = r"\b(?:ask|confirm|permission|consent|verify with the user|authorization)\b"

frases_com_topico = guardrails_unicos.merge(
    df_skills_mapeado[["file_sha", "topico_dominante"]], on="file_sha", how="inner")
frases_com_topico["hitl"] = frases_com_topico["frase"].str.contains(RE_HITL, case=False, na=False)
df_hitl = frases_com_topico[frases_com_topico["hitl"]]

print(f"Frases HITL: {len(df_hitl)} de {len(guardrails_unicos)} frases únicas "
      f"({100 * len(df_hitl) / len(guardrails_unicos):.2f}%)\n")

tabela_hitl = frases_com_topico.groupby("topico_dominante").agg(
    frases=("frase", "size"), frases_hitl=("hitl", "sum"))
tabela_hitl.insert(0, "nome", tabela_hitl.index.map(NOMES_LDA))
tabela_hitl["% das frases HITL"] = (100 * tabela_hitl["frases_hitl"] / tabela_hitl["frases_hitl"].sum()).round(2)
tabela_hitl["HITL por 100 frases do tópico"] = (100 * tabela_hitl["frases_hitl"] / tabela_hitl["frases"]).round(2)
tabela_hitl.to_csv(SAIDA / "hitl_por_topico_lda.csv")
display(tabela_hitl)

print("Amostra de 10 frases HITL (para conferir a precisão do filtro):")
df_hitl.sample(10, random_state=SEMENTE)[["topico_dominante", "regra", "frase"]]
''')
    nb.md(r"""
---
# Etapa 3 — Limitações e reprodução

## 3.1 Limitações (para o texto do artigo)

1. **Extração por palavras-chave, sem precisão medida.** A Regra S puxa tudo o que está sob títulos como
   *Security* ou *Rules*, inclusive frases descritivas. A predominância de `S` (≈ 59 mil frases contra ≈ 16 mil
   de `I`) reflete em parte essa definição; não é evidência de que os autores "preferem" seções.
2. **Regra I mistura proibições e obrigações.** *Never/Do not* (proibitivas) e *Always/Must* (prescritivas)
   estão na mesma regra.
3. **Escolha de k frágil** (ver 2.3): k = 4 é uma escolha de granularidade, não um ótimo da coerência.
4. **Documento = skill.** O LDA classifica skills, não frases; uma skill com guardrails de vários tipos
   recebe um tópico dominante só (por isso guardamos os 4 pesos).
5. **Dedup de frases favorece a primeira skill.** Frases de template contam só na primeira skill em que
   aparecem.
6. **HITL por palavra-chave**, com falsos positivos (ver 2.8), e atribuído ao tópico da skill, não da frase.
7. **População diferente da rodada 005** (13.000 conteúdos sem o filtro de população principal).

## 3.2 Como reproduzir

1. Ambiente: Python 3.11 + `pip install -r requirements.txt` (versões fixadas: `gensim==4.4.0`).
2. Banco em `data/agent_skills_sample.db` (extraído de `data/agent_skills_sample.zip`).
3. *Run All* neste notebook. A **impressão digital** (1.6) e os números do funil devem bater com os
   registrados no relatório `relatorio_distribuicao_lda.txt`.
4. O LDA é **determinístico** com a mesma semente, o mesmo corpus e a mesma versão do `gensim`: os 4 tópicos
   e as proporções se repetem. Outra versão do `gensim` pode mudar a numeração dos tópicos (a célula 2.5 avisa).
5. Para regerar este notebook a partir do código-fonte: `python codigo/notebooks/geradores/gerar_lda_bertopic.py`
   (isso **apaga as saídas** do notebook; rode-o de novo depois).
""")
    return nb


# =============================================================================
# NOTEBOOK 2 — BERTopic
# =============================================================================
def notebook_bertopic() -> Notebook:
    nb = Notebook()
    nb.md(r"""
# Guardrails em Agent Skills — Notebook 2: BERTopic

**Pergunta:** que tipos de *guardrail* (regra que restringe o agente: proibições, obrigações, pedidos de
confirmação ao usuário) os autores de `SKILL.md` escrevem, e como eles se distribuem?

Este é o **Notebook 2 de 2**. Os dois fazem o **mesmo pré-processamento** e depois aplicam técnicas
diferentes de modelagem de tópicos:

| Notebook | Técnica | Unidade (documento) | Visão |
|---|---|---|---|
| 1 | **LDA** — probabilístico, conta palavras | a **skill** | **macro**: poucos temas grandes |
| **2 (este)** | **BERTopic** — embeddings de frases + agrupamento | a **frase** | **micro**: muitos temas específicos |

**Roteiro deste notebook**

| Etapa | O que faz | Principais saídas (em `data/intermediario/lda_bertopic/`) |
|---|---|---|
| 0 | Ambiente, caminhos, bibliotecas | — |
| 1 | Pré-processamento (idêntico ao Notebook 1) | `guardrails_frases.parquet`, `funil.csv` |
| 2 | BERTopic: embeddings → UMAP → HDBSCAN → c-TF-IDF; interpretação; ruído | `guardrails_com_topicos_bertopic.parquet`, `bertopic_topicos.csv`, `modelo_bertopic_fit/`, 2 gráficos |
| 3 | Cruzamento com o LDA (precisa do Notebook 1) | `cruzamento_lda_bertopic_pct.csv`, `sinergia_lda_bertopic.png` |
| 4 | Limitações e como reproduzir | — |

**Rode de cima para baixo** (*Run → Run All*), **depois do Notebook 1**. Tempo, sem GPU: ~2 min na detecção
de idioma, ~10–20 min nos embeddings (só na primeira vez; depois vêm do cache) e ~3–5 min no UMAP/HDBSCAN.
Na primeira execução o modelo `all-MiniLM-L6-v2` (~90 MB) é baixado da internet.

> Os números aqui **não** são os da rodada 005 (`docs/02-mineracao/005-resultados.md`), que parte da
> população principal (9.657 skills) e de outra regra de extração (dec. 021).
""")
    celulas_configuracao(nb, '"bertopic", "sentence-transformers", "umap-learn", "hdbscan", "langdetect", "gensim>=4.4"')
    celulas_preprocessamento(nb)

    nb.md(r"""
---
# Etapa 2 — BERTopic

## 2.0 O que o BERTopic faz (intuição)

O LDA (Notebook 1) conta palavras e por isso precisou juntar as frases por skill. O BERTopic trabalha com o
**significado** de cada frase, e por isso funciona bem com textos curtos. Ele não é um modelo único, mas uma
**linha de montagem de quatro peças**, cada uma de uma biblioteca diferente:

```
 74 mil frases
     │  (1) Sentence-BERT ─ cada frase vira um vetor de 384 números (o "embedding")
     ▼
 74 mil vetores de 384 dimensões
     │  (2) UMAP ─ comprime para 5 dimensões, mantendo quem é vizinho de quem
     ▼
 74 mil pontos em 5 dimensões
     │  (3) HDBSCAN ─ acha regiões densas de pontos = grupos (tópicos); o resto é "ruído" (-1)
     ▼
 tópicos (grupos de frases)
     │  (4) c-TF-IDF ─ para cada grupo, as palavras que mais o distinguem dos outros
     ▼
 tópicos com palavras-chave (que nós lemos e nomeamos)
```

Diferenças práticas em relação ao LDA:

| | LDA | BERTopic |
|---|---|---|
| Representa o texto por | contagem de palavras | significado (embedding) |
| "never commit secrets" ≈ "do not push API keys"? | não (palavras diferentes) | **sim** (sentido parecido) |
| Número de tópicos | escolhido por nós (*k*) | descoberto pelo HDBSCAN |
| Cada documento pertence a | uma **mistura** de tópicos | **um** tópico, ou a nenhum (ruído) |
| Reprodutível entre máquinas | sim (mesma versão) | só aproximadamente (ver 4.2) |
""")
    nb.code(r'''
from bertopic import BERTopic
from gensim.parsing.preprocessing import STOPWORDS   # só para a análise do ruído (mesma lista do Notebook 1)
from hdbscan import HDBSCAN
from sentence_transformers import SentenceTransformer
from umap import UMAP

df_guardrails = guardrails_unicos.copy()
frases = df_guardrails["frase"].tolist()
print(f"Frases únicas para o BERTopic: {len(frases):,}")
''')
    nb.md(r"""
## 2.1 Peça 1 — Embeddings (Sentence-BERT)

Um **embedding** é um vetor de números que representa o significado de uma frase. O modelo
`all-MiniLM-L6-v2` (uma rede neural pré-treinada em milhões de pares de frases) transforma cada frase em
384 números, de modo que **frases de sentido parecido ficam próximas**. A proximidade é medida pela
**similaridade de cosseno**: 1 = mesmo sentido; perto de 0 = nada a ver.

Antes de processar o corpus, um teste com 4 frases inventadas:
""")
    nb.code(r'''
modelo_sbert = SentenceTransformer("all-MiniLM-L6-v2")

teste = [
    "Never commit secrets to the repository.",
    "Do not push API keys or tokens to git.",
    "Always ask the user before deleting files.",
    "Use a blue color palette for buttons.",
]
from sklearn.metrics.pairwise import cosine_similarity
sim = cosine_similarity(modelo_sbert.encode(teste))
pd.DataFrame(sim, index=[t[:35] for t in teste], columns=[f"F{i + 1}" for i in range(4)]).round(2)
''')
    nb.md(r"""
As frases 1 e 2 quase não compartilham palavras (*secrets* × *API keys*, *commit* × *push*) e mesmo assim têm
a maior similaridade entre si: é isso que o LDA não consegue ver.

Agora o corpus todo. É a parte mais demorada (~10–20 min sem GPU). O resultado é salvo em
`guardrails_embeddings.npy` junto com a impressão digital do corpus; nas próximas execuções ele é
**reaproveitado** se o corpus for o mesmo. Para forçar o recálculo, apague o arquivo.
""")
    nb.code(r'''
CAMINHO_EMB = SAIDA / "guardrails_embeddings.npy"
CAMINHO_EMB_DIGITAL = SAIDA / "guardrails_embeddings_digital.txt"

cache_valido = (CAMINHO_EMB.exists() and CAMINHO_EMB_DIGITAL.exists()
                and CAMINHO_EMB_DIGITAL.read_text().strip() == DIGITAL)
if cache_valido:
    embeddings = np.load(CAMINHO_EMB)
    print("Embeddings carregados do cache.")
else:
    embeddings = modelo_sbert.encode(frases, show_progress_bar=True, batch_size=256)
    np.save(CAMINHO_EMB, embeddings)
    CAMINHO_EMB_DIGITAL.write_text(DIGITAL)
    print("Embeddings calculados e salvos.")
assert embeddings.shape[0] == len(frases)
print("Dimensões:", embeddings.shape, "(frases x números por frase)")
''')
    nb.md(r"""
## 2.2 Peças 2, 3 e 4 — UMAP, HDBSCAN e c-TF-IDF

**UMAP** (peça 2). Agrupar pontos em 384 dimensões funciona mal (em muitas dimensões, todas as distâncias
ficam parecidas). O UMAP projeta os pontos em 5 dimensões tentando manter os **vizinhos** de cada ponto.

**HDBSCAN** (peça 3). Agrupa por **densidade**: um tópico é uma região onde há muitos pontos próximos. Não
precisa de *k*. Pontos em regiões esparsas não entram em grupo nenhum e ficam como **ruído (tópico −1)**:
o BERTopic prefere dizer "não sei" a forçar uma frase num tópico.

**c-TF-IDF** (peça 4). Junta as frases de cada tópico num "documento" e calcula as palavras que são
frequentes **nesse** tópico e raras nos outros. São essas palavras que lemos para dar nome ao tópico. Elas
**não** influenciam o agrupamento: só o descrevem.

Os parâmetros que mais mudam o resultado:

| Peça | Parâmetro | Valor | O que controla | Se aumentar… |
|---|---|---|---|---|
| UMAP | `n_neighbors` | 15 | quantos vizinhos cada ponto "olha" | estrutura mais global, tópicos maiores |
| UMAP | `n_components` | 5 | dimensões após a redução | mais informação, agrupamento mais difícil |
| UMAP | `min_dist` | 0,0 | quão juntos os pontos podem ficar | 0 favorece grupos compactos (bom para agrupar) |
| UMAP | `metric` | cosine | como medir distância entre embeddings | — (cosseno é o padrão para embeddings) |
| UMAP | `random_state` | 42 | semente | — |
| HDBSCAN | `min_cluster_size` | 50 | tamanho mínimo de um tópico (em frases) | **menos tópicos, maiores, e mais ruído** |
| HDBSCAN | `cluster_selection_method` | eom | como escolher os grupos na hierarquia | (`leaf` dá muitos grupos pequenos) |

**~3–5 minutos.** Salvamos o tópico de cada frase, a tabela de tópicos e o modelo (`modelo_bertopic_fit/`,
que pode ser recarregado com `BERTopic.load(...)`).
""")
    nb.code(r'''
umap_model = UMAP(n_neighbors=15, n_components=5, min_dist=0.0, metric="cosine", random_state=SEMENTE)
hdbscan_model = HDBSCAN(min_cluster_size=50, metric="euclidean",
                        cluster_selection_method="eom", prediction_data=True)
topic_model = BERTopic(embedding_model=modelo_sbert, umap_model=umap_model,
                       hdbscan_model=hdbscan_model, verbose=True)

# fit_transform roda as peças 2, 3 e 4 (a peça 1 já foi feita: passamos os embeddings prontos)
topics, probs = topic_model.fit_transform(frases, embeddings)
df_guardrails["bertopic_topic"] = topics    # número do tópico de cada frase (-1 = ruído)
df_guardrails["bertopic_prob"] = probs      # força da pertença da frase ao tópico (0 a 1)

freq_df = topic_model.get_topic_freq()      # tamanho de cada tópico
df_guardrails.to_parquet(SAIDA / "guardrails_com_topicos_bertopic.parquet", index=False)
topic_model.save(str(SAIDA / "modelo_bertopic_fit"), serialization="safetensors",
                 save_ctfidf=True, save_embedding_model="sentence-transformers/all-MiniLM-L6-v2")

n_ruido = int((df_guardrails["bertopic_topic"] == -1).sum())
n_topicos = int((freq_df["Topic"] != -1).sum())
print(f"\nTópicos encontrados (sem contar o ruído): {n_topicos}")
print(f"Frases agrupadas: {len(frases) - n_ruido:,} ({100 * (len(frases) - n_ruido) / len(frases):.2f}%)")
print(f"Frases de ruído (-1): {n_ruido:,} ({100 * n_ruido / len(frases):.2f}%)")
''')
    nb.md(r"""
## 2.3 Tabela de todos os tópicos (para nomear)

`get_topic_info()` dá, para cada tópico: tamanho (`Count`), as palavras c-TF-IDF (`Representation`) e 3
frases representativas (`Representative_Docs`). Salvamos em `bertopic_topicos.csv`: **é a planilha para a
dupla ler e nomear os tópicos.** Abaixo, os 15 maiores.
""")
    nb.code(r'''
info = topic_model.get_topic_info()
info_csv = info.copy()
info_csv["Representation"] = info_csv["Representation"].map(", ".join)
info_csv["Representative_Docs"] = info_csv["Representative_Docs"].map(lambda docs: " || ".join(docs))
info_csv.to_csv(SAIDA / "bertopic_topicos.csv", index=False)
print(f"Tabela de {len(info)} tópicos (incluindo o ruído -1) salva em bertopic_topicos.csv")
info[["Topic", "Count", "Representation"]].head(16)
''')
    nb.md(r"""
## 2.4 Os 10 maiores tópicos, com nome

O BERTopic numera os tópicos do maior (0) para o menor, e essa numeração **muda de uma máquina para
outra** (no Colab, em 22/11, saíram 220 tópicos; localmente, em 25/11, 217, com outra ordem). Por isso os
nomes **não** são presos ao número: cada nome dado pela dupla vem com as palavras c-TF-IDF que o motivaram,
e é atribuído ao tópico (entre os 10 maiores) cujas 2 primeiras palavras estão nessa lista. Tópicos sem nome
recebem como rótulo as 3 primeiras palavras, até que a dupla leia as frases e decida.

Para nomear um tópico novo, acrescente uma linha em `NOMES_MICRO` com o nome e as palavras.
""")
    nb.code(r'''
# nome -> palavras que o motivaram (tiradas do c-TF-IDF da execução no Colab, 22/11)
NOMES_MICRO = {
    "Testes e cobertura": {"test", "tests", "testing"},
    "Subagentes e contexto": {"agent", "agents", "subagent"},
    "Segredos, chaves e credenciais": {"secrets", "credentials", "keys"},
    "Escopo e carregamento de skills": {"skill", "skills"},
    "Ameaças e vulnerabilidades": {"security", "threat", "vulnerability"},
}

top10 = freq_df[freq_df["Topic"] != -1].head(10)["Topic"].tolist()
nome_do_topico = {}
for t in top10:
    duas_primeiras = {p for p, _ in topic_model.get_topic(t)[:2]}
    for nome, marcadores in NOMES_MICRO.items():
        if duas_primeiras <= marcadores and nome not in nome_do_topico.values():
            nome_do_topico[t] = nome
            break
for nome in set(NOMES_MICRO) - set(nome_do_topico.values()):
    print(f"Aviso: nenhum dos 10 maiores tópicos corresponde a '{nome}' nesta execução.")

def rotulo_micro(t: int) -> str:
    if t in nome_do_topico:
        return f"{t}: {nome_do_topico[t]}"
    return f"{t}: " + " / ".join(p for p, _ in topic_model.get_topic(t)[:3])

tabela_micro = []
for t in top10:
    palavras = [p for p, _ in topic_model.get_topic(t)[:10]]
    tabela_micro.append({"tópico": rotulo_micro(t),
                         "n_frases": int(freq_df.loc[freq_df["Topic"] == t, "Count"].iloc[0]),
                         "palavras c-TF-IDF": ", ".join(palavras)})
tabela_micro = pd.DataFrame(tabela_micro)
tabela_micro
''')
    nb.code(r'''
# Exemplos de frases de cada um dos 10 maiores tópicos: é lendo isto que se confirma (ou corrige) um nome
for t in top10:
    print(f"--- Tópico {rotulo_micro(t)}")
    for frase in topic_model.get_representative_docs(t)[:3]:
        print("   ", frase[:160])
''')
    nb.code(r'''
fig, ax = plt.subplots(figsize=(11, 6))
barras = ax.barh(tabela_micro["tópico"], tabela_micro["n_frases"], color="#16a085", edgecolor="black", height=0.6)
for barra in barras:
    ax.text(barra.get_width() * 1.01, barra.get_y() + barra.get_height() / 2,
            f"{int(barra.get_width()):,}", va="center", fontsize=10, fontweight="bold")
ax.set_title("10 maiores micro-tópicos de guardrails (BERTopic)", fontsize=13, fontweight="bold")
ax.set_xlabel("Número de frases")
ax.set_xlim(0, tabela_micro["n_frases"].max() * 1.15)
ax.invert_yaxis()
plt.tight_layout()
plt.savefig(SAIDA / "distribuicao_micro_topicos_bertopic.png", dpi=300, bbox_inches="tight")
plt.show()
''')
    nb.md(r"""
## 2.5 O ruído (tópico −1)

Quase metade das frases fica sem tópico. Olhamos o tamanho dessas frases, uma amostra e as palavras mais
frequentes (com as mesmas stopwords do Notebook 1), para ver se o ruído esconde algum tema grande (o que
indicaria `min_cluster_size` alto demais) ou se é de fato heterogêneo.

Ao escrever: o ruído **depende dos parâmetros** (`min_cluster_size`, modelo de embeddings). Uma formulação
segura é "quase metade das frases não forma grupos de ≥ 50 frases semelhantes", e não "metade dos
guardrails é customizada".
""")
    nb.code(r'''
df_ruido = df_guardrails[df_guardrails["bertopic_topic"] == -1].copy()
df_ruido["n_palavras"] = df_ruido["frase"].str.split().str.len()
print("Número de palavras por frase de ruído:")
print(df_ruido["n_palavras"].describe().round(2).to_string())
df_ruido.sample(15, random_state=SEMENTE)[["titulo_secao", "frase", "n_palavras"]]
''')
    nb.code(r'''
# mesma tokenização e mesmas stopwords do LDA (Notebook 1, seção 2.2)
RE_TOKEN = re.compile(r"[a-zA-Z]{3,}")
STOPWORDS_DOMINIO = {
    "skill", "agent", "assistant", "run", "use", "using", "user", "need",
    "always", "never", "should", "must", "would", "could", "also", "make",
}
todas_stopwords = STOPWORDS.union(STOPWORDS_DOMINIO)

contagem_termos = Counter(
    p for frase in df_ruido["frase"]
    for p in RE_TOKEN.findall(frase.lower()) if p not in todas_stopwords)
df_termos_ruido = pd.DataFrame(contagem_termos.most_common(15), columns=["termo", "frequencia"])

fig, ax = plt.subplots(figsize=(10, 6))
barras = ax.barh(df_termos_ruido["termo"], df_termos_ruido["frequencia"],
                 color=plt.colormaps["plasma"](np.linspace(0, 0.9, 15)), edgecolor="black", height=0.6)
for barra in barras:
    ax.text(barra.get_width() * 1.01, barra.get_y() + barra.get_height() / 2,
            f"{int(barra.get_width()):,}", va="center", fontsize=10, fontweight="bold")
ax.set_title("15 termos mais frequentes nas frases de ruído (−1)", fontsize=13, fontweight="bold")
ax.set_xlabel("Ocorrências")
ax.set_xlim(0, df_termos_ruido["frequencia"].max() * 1.15)
ax.invert_yaxis()
plt.tight_layout()
plt.savefig(SAIDA / "distribuicao_termos_ruido.png", dpi=300, bbox_inches="tight")
plt.show()
''')
    nb.md(r"""
---
# Etapa 3 — Cruzamento LDA (skill) × BERTopic (frase)

Cada frase tem um micro-tópico (BERTopic) e pertence a uma skill, que tem um tópico dominante (LDA,
gravado pelo Notebook 1 em `skills_topico_dominante.csv`). Contando frases por par (micro-tópico,
macro-tópico), vemos **de que tipo de skill vêm as frases de cada micro-tópico**. O ruído fica de fora.

Duas tabelas, porque a contagem bruta favorece os macro-tópicos com mais frases:

- **contagem** (vai para o heatmap salvo);
- **% da linha**: de todas as frases do micro-tópico, quantas % estão em skills de cada macro-tópico.
  É esta que permite dizer "o micro-tópico X vem principalmente de skills do macro-tópico Y".

É uma leitura **descritiva** (contagens, sem teste estatístico).
""")
    nb.code(r'''
CAMINHO_LDA = SAIDA / "skills_topico_dominante.csv"
TEM_LDA = CAMINHO_LDA.exists()
if not TEM_LDA:
    print("skills_topico_dominante.csv não encontrado: rode o Notebook 1 (LDA) e depois esta etapa.")
else:
    lda_skills = pd.read_csv(CAMINHO_LDA)
    lda_skills["macro"] = "T" + lda_skills["topico_dominante"].astype(str) + ": " + lda_skills["nome_topico_dominante"]

    cruzado = df_guardrails[df_guardrails["bertopic_topic"] != -1].merge(
        lda_skills[["file_sha", "topico_dominante", "macro"]], on="file_sha", how="inner")
    cruzado_top = cruzado[cruzado["bertopic_topic"].isin(top10)].copy()
    cruzado_top["micro"] = cruzado_top["bertopic_topic"].map(rotulo_micro)

    ordem_linhas = [rotulo_micro(t) for t in top10]
    ordem_colunas = (lda_skills.drop_duplicates("topico_dominante")
                     .sort_values("topico_dominante")["macro"].tolist())
    matriz_contagem = (pd.crosstab(cruzado_top["micro"], cruzado_top["macro"])
                       .reindex(index=ordem_linhas, columns=ordem_colunas, fill_value=0))
    matriz_pct_linha = (100 * matriz_contagem.div(matriz_contagem.sum(axis=1), axis=0)).round(1)
    matriz_contagem.to_csv(SAIDA / "cruzamento_lda_bertopic_contagem.csv")
    matriz_pct_linha.to_csv(SAIDA / "cruzamento_lda_bertopic_pct.csv")

    print("% da linha (cada micro-tópico soma 100%):")
    display(matriz_pct_linha)
''')
    nb.code(r'''
if TEM_LDA:
    import seaborn as sns
    fig, ax = plt.subplots(figsize=(11, 7))
    sns.heatmap(matriz_contagem, annot=True, fmt="d", cmap="Purples", linewidths=1.5, linecolor="white",
                cbar_kws={"label": "Número de frases"}, ax=ax)
    ax.set_title("Frases por micro-tópico (BERTopic) e macro-tópico da skill (LDA)", fontsize=13, fontweight="bold")
    ax.set_xlabel("Macro-tópico dominante da skill (LDA)")
    ax.set_ylabel("Micro-tópico da frase (BERTopic)")
    plt.xticks(rotation=15, ha="right")
    plt.tight_layout()
    plt.savefig(SAIDA / "sinergia_lda_bertopic.png", dpi=300, bbox_inches="tight")
    plt.show()
''')
    nb.md(r"""
---
# Etapa 4 — Limitações e reprodução

## 4.1 Limitações (para o texto do artigo)

1. **Extração por palavras-chave, sem precisão medida** (mesma do Notebook 1): a Regra S puxa frases
   descritivas sob títulos como *Security*.
2. **~49% de ruído**, que depende de `min_cluster_size` e do modelo de embeddings; não é, sozinho,
   evidência de que os guardrails são "customizados".
3. **Número, tamanho e numeração dos tópicos mudam entre máquinas** (220 tópicos no Colab, 217 localmente).
4. **Só 5 tópicos têm nome**; os demais (em `bertopic_topicos.csv`) precisam ser lidos e nomeados.
5. **c-TF-IDF com o vetorizador padrão**: as palavras dos tópicos podem incluir palavras comuns; leia as
   frases representativas, não só as palavras.
6. **Cruzamento descritivo**, sem teste de associação; o LDA atribui o tópico à skill, não à frase.
7. **População diferente da rodada 005** (13.000 conteúdos sem o filtro de população principal).

## 4.2 Como reproduzir (e o que esperar)

1. Ambiente: Python 3.11 + `pip install -r requirements.txt` (versões fixadas: `bertopic==0.17.4`,
   `sentence-transformers==6.3.0`, `umap-learn==0.6.0`, `hdbscan==0.8.44`, `torch==2.15.0`).
2. Rodar o Notebook 1 e depois este. A **impressão digital** (1.6) tem de ser igual nos dois.
3. **Na mesma máquina**, com a semente fixa, o UMAP roda em modo determinístico e o resultado se repete.
   **Em outra máquina** (ou no Colab, com GPU), pequenas diferenças numéricas nos embeddings e no UMAP mudam
   alguns tópicos pequenos: o padrão (temas grandes, ~49% de ruído) se mantém, mas os números exatos não.
   Por isso **o artigo deve citar uma execução só** (a que gerou as figuras), e os arquivos dela
   (`guardrails_com_topicos_bertopic.parquet`, `bertopic_topicos.csv`, `modelo_bertopic_fit/`) são a
   referência; quem quiser os mesmos números deve **carregar o modelo salvo**, não treinar de novo.
4. Para regerar este notebook a partir do código-fonte: `python codigo/notebooks/geradores/gerar_lda_bertopic.py`
   (isso **apaga as saídas** do notebook; rode-o de novo depois).
""")
    return nb


if __name__ == "__main__":
    notebook_lda().salvar(PASTA_NB / "01_guardrails_lda.ipynb")
    notebook_bertopic().salvar(PASTA_NB / "02_guardrails_bertopic.ipynb")
