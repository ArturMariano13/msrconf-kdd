"""Gera codigo/notebooks/006_lda_guardrails_baseline.ipynb.

Notebook didático, autocontido (parte do banco bruto), que serve de baseline
para a análise de guardrails: pré-processamento -> LDA -> interpretação.
Uso: python codigo/notebooks/geradores/gerar_006.py
"""
from pathlib import Path

import nbformat as nbf

RAIZ = Path(__file__).resolve().parents[3]
SAIDA = RAIZ / "codigo" / "notebooks" / "006_lda_guardrails_baseline.ipynb"

cells = []
md = lambda s: cells.append(nbf.v4.new_markdown_cell(s.strip()))
code = lambda s: cells.append(nbf.v4.new_code_cell(s.strip()))

# =====================================================================
md(r"""
# 006 — Guardrails em Agent Skills: baseline com LDA

**Pergunta:** que tipos de *guardrails* (mecanismos de segurança/restrição) os autores
de skills escrevem para os agentes, e com que frequência cada tipo aparece?

**Guardrail**, aqui, é qualquer instrução que *limita* o agente: proibições
("Never commit secrets"), obrigações ("Always ask the user before deleting"),
limites de escopo ("Do not use this skill when…") e avisos.

Este notebook é a **solução mais simples possível**, para servir de *baseline*.
Depois, o mesmo corpus será usado com BERTopic e os dois resultados serão comparados.

| Etapa | O que faz | Saída |
|---|---|---|
| **1. Pré-processamento** | carrega as skills, remove duplicatas, mantém só inglês, extrai os trechos de guardrail | tabela de frases de guardrail |
| **2. LDA** | transforma o texto em contagens de palavras e ajusta o modelo de tópicos | modelo + tópicos |
| **3. Interpretação** | lê as palavras e exemplos de cada tópico, mede a frequência | tabela de tópicos para a dupla nomear |

> Rodar de cima para baixo. Tempo total: ~6 min no computador, ~8–10 min no Colab (a detecção
> de idioma e a escolha do número de tópicos são as partes lentas).
""")

md(r"""
## Como rodar no Google Colab (sem subir o banco toda vez)

O notebook roda **igual no computador e no Colab**: a célula 0.1 detecta onde está.
No Colab, o banco vem de uma **pasta compartilhada do Google Drive**. A preparação é feita **uma vez só**:

1. **Quem tem os dados** cria no Drive a pasta `msrconf-kdd-colab` (dentro de *Meu Drive*) e coloca nela
   `agent_skills_sample.zip` (87 MB; está em `data/` no projeto). Pode ser o `.db` (291 MB) no lugar do zip.
2. Compartilha a pasta com o colega (**Editor**, para os dois poderem salvar resultados).
3. **O colega** abre *Compartilhados comigo*, clica com o botão direito na pasta → **Organizar → Adicionar atalho**
   → *Meu Drive*. (Sem o atalho, a pasta não aparece para o Colab.)
4. Coloquem este `.ipynb` na mesma pasta e abram com **Abrir com → Google Colaboratory**.

Em cada sessão, a célula 0.1 pede autorização para acessar o Drive (um clique), copia o zip para a
máquina do Colab e descompacta (~30 s). Os resultados são salvos em `msrconf-kdd-colab/saidas/006_lda/`,
no Drive, e não se perdem quando a sessão do Colab termina.

> Dica: evitem editar o notebook **ao mesmo tempo** — o Colab não mescla edições simultâneas como o Google Docs.
> Para experimentar sem atrapalhar o outro: *Arquivo → Salvar uma cópia no Drive*.
""")

md(r"""
## 0. Configuração

Bibliotecas usadas:

- `sqlite3` + `pandas` — ler o banco e manipular tabelas;
- `langdetect` — detectar o idioma de cada skill;
- `re` — expressões regulares para achar os guardrails;
- `gensim` — o LDA e a métrica de coerência;
- `matplotlib` — gráficos.

No computador do projeto todas já estão instaladas. No Colab, `gensim` e `langdetect` não vêm de fábrica
e a célula 0.1 as instala.

### 0.1 Ambiente e caminhos (local ou Colab)
""")

code(r"""
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

EM_COLAB = "google.colab" in sys.modules
PASTA_DRIVE_NOME = "msrconf-kdd-colab"     # nome da pasta compartilhada no Drive

if EM_COLAB:
    # 1) instala o que falta no Colab
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "gensim>=4.4", "langdetect"], check=True)

    # 2) monta o Google Drive (pede autorização na primeira vez da sessão)
    from google.colab import drive
    drive.mount("/content/drive")
    PASTA_DRIVE = Path("/content/drive/MyDrive") / PASTA_DRIVE_NOME
    assert PASTA_DRIVE.exists(), (
        f"Pasta {PASTA_DRIVE} não encontrada. Se ela foi compartilhada com você, "
        "adicione um atalho dela em 'Meu Drive' (veja as instruções acima).")

    # 3) copia o banco para o disco local do Colab (ler SQLite direto do Drive é lento)
    BANCO = Path("/content/agent_skills_sample.db")
    if not BANCO.exists():
        if (PASTA_DRIVE / "agent_skills_sample.zip").exists():
            shutil.copy(PASTA_DRIVE / "agent_skills_sample.zip", "/content/")
            with zipfile.ZipFile("/content/agent_skills_sample.zip") as z:
                z.extractall("/content")
        else:
            shutil.copy(PASTA_DRIVE / "agent_skills_sample.db", BANCO)

    # 4) resultados vão para o Drive, para não se perderem ao fim da sessão
    SAIDA = PASTA_DRIVE / "saidas" / "006_lda"
else:
    # Execução local: sobe de pasta até achar a raiz do projeto (a que tem 'data/')
    RAIZ = Path.cwd()
    while not (RAIZ / "data").exists() and RAIZ != RAIZ.parent:
        RAIZ = RAIZ.parent
    BANCO = RAIZ / "data" / "agent_skills_sample.db"
    SAIDA = RAIZ / "data" / "intermediario" / "006_lda"

assert BANCO.exists(), f"Banco não encontrado: {BANCO}"
SAIDA.mkdir(parents=True, exist_ok=True)
print("Ambiente:", "Colab" if EM_COLAB else "local")
print("Banco:   ", BANCO, f"({BANCO.stat().st_size / 1e6:.0f} MB)")
print("Saídas:  ", SAIDA)
""")

md(r"""
### 0.2 Importações e parâmetros
""")

code(r"""
import re
import sqlite3
import warnings

import matplotlib.pyplot as plt
import pandas as pd
from gensim.corpora import Dictionary
from gensim.models import CoherenceModel, LdaModel
from gensim.parsing.preprocessing import STOPWORDS
from langdetect import DetectorFactory, detect_langs

warnings.filterwarnings("ignore")
pd.set_option("display.max_colwidth", 140)

SEMENTE = 42                 # fixa a aleatoriedade: o mesmo resultado em toda execução
DetectorFactory.seed = 0     # o langdetect também é aleatório; fixamos
""")

# =====================================================================
md(r"""
---
# Etapa 1 — Pré-processamento

## 1.1 Carregar as skills e remover duplicatas exatas

O banco tem uma linha por **ocorrência** de `SKILL.md` no GitHub. Quando o mesmo arquivo é
copiado para vários repositórios, ele aparece várias vezes, sempre com o mesmo `file_sha`
(hash do conteúdo). O próprio dataset marca **um representante** por conteúdo com
`dedup_primary = 1` — e só o representante tem o texto (`content`) salvo.

Logo, filtrar `dedup_primary = 1` **já remove as duplicatas exatas**: cada texto entra uma vez só.
""")

code(r"""
con = sqlite3.connect(f"file:{BANCO}?mode=ro", uri=True)   # somente leitura

n_ocorrencias = con.execute("SELECT COUNT(*) FROM artifacts").fetchone()[0]

skills = pd.read_sql(
    '''
    SELECT file_sha, repo_full_name, path, name, content
    FROM artifacts
    WHERE dedup_primary = 1 AND content IS NOT NULL
    ''',
    con,
)
con.close()

print(f"Ocorrências de SKILL.md no banco:      {n_ocorrencias:>6}")
print(f"Conteúdos únicos (dedup_primary = 1):  {len(skills):>6}")
assert skills.file_sha.is_unique
skills.head(3)
""")

md(r"""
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

Vamos ficar só com o **corpo** e apagar os **blocos de código** (entre ```` ``` ````), porque
código não é instrução em linguagem natural e atrapalharia tanto a detecção de idioma quanto o LDA.
""")

code(r"""
RE_FRONT_MATTER = re.compile(r"\A﻿?---\s*\n.*?\n---\s*(\n|\Z)", re.S)
RE_BLOCO_CODIGO = re.compile(r"(```|~~~).*?(\1|\Z)", re.S)

def extrair_corpo(conteudo: str) -> str:
    texto = conteudo.replace("\r\n", "\n")
    texto = RE_FRONT_MATTER.sub("", texto, count=1)   # tira o front matter
    texto = RE_BLOCO_CODIGO.sub("\n", texto)          # tira blocos de código
    return texto

skills["corpo"] = skills["content"].map(extrair_corpo)
print(skills["corpo"].iloc[0][:600])
""")

md(r"""
## 1.3 Manter só as skills em inglês

Usamos o `langdetect`, que devolve o idioma mais provável e uma probabilidade.
Critério: **idioma = `en` com probabilidade ≥ 0,90**. Antes, retiramos símbolos de Markdown
(`#`, `*`, `|`…) e usamos só os primeiros 3.000 caracteres (suficiente e mais rápido).

⏱️ Esta célula leva ~1,5 min.
""")

code(r"""
RE_SIMBOLOS_MD = re.compile(r"[#*`>|_\-\[\]()]")

def detectar_idioma(texto: str):
    amostra = RE_SIMBOLOS_MD.sub(" ", texto)[:3000]
    try:
        melhor = detect_langs(amostra)[0]
        return melhor.lang, melhor.prob
    except Exception:          # texto vazio ou sem letras
        return None, 0.0

resultado = skills["corpo"].map(detectar_idioma)
skills["idioma"] = [r[0] for r in resultado]
skills["idioma_prob"] = [r[1] for r in resultado]

skills["idioma"].value_counts().head(10)
""")

code(r"""
LIMIAR_IDIOMA = 0.90
ingles = skills[(skills["idioma"] == "en") & (skills["idioma_prob"] >= LIMIAR_IDIOMA)].copy()
print(f"Skills em inglês (prob >= {LIMIAR_IDIOMA}): {len(ingles)} de {len(skills)} "
      f"({len(ingles)/len(skills):.1%})")
""")

md(r"""
## 1.4 Extrair os trechos de guardrail

Não usamos o Markdown inteiro: a orientação foi analisar **só os guardrails**. Percorremos cada
corpo linha a linha, quebramos as linhas em frases e guardamos uma frase se ela atender a
**pelo menos uma** de duas regras:

**Regra S — está numa seção de restrições.** O título da seção contém uma palavra como
*guardrails, constraints, rules, limitations, anti-patterns, pitfalls, boundaries, safety,
security, when not to use, what not to do, do not, never, avoid, out of scope*.
Tudo o que estiver sob esse título (até o próximo título de mesmo nível ou superior) entra.

**Regra I — começa com um imperativo restritivo.** A frase começa com *Never, Do not, Don't,
Must (not), Should not, Always, Avoid, Only, Under no circumstances, Ask the user…, Confirm with
the user…, Important:, Warning:, Caution:, Critical:*.

Descartamos frases com menos de 3 palavras e linhas de tabela.

> ⚠️ **Limitação conhecida (aceita no baseline):** é uma regra por palavras-chave, então tem
> falsos positivos (ex.: uma seção *Limitations* que só descreve o que a ferramenta não suporta)
> e falsos negativos (guardrails escritos de outro jeito, ex. "Secrets: never…"). O script
> `codigo/scripts/s05_extrair_guardrails.py` tem uma versão mais refinada; aqui priorizamos
> entender cada passo.
""")

code(r"""
# Palavras que, no TÍTULO de uma seção, indicam uma seção de restrições (Regra S)
RE_TITULO_GUARDRAIL = re.compile(
    r"guard ?-?rails?|constraints?|\brules?\b|limitations?|restrictions?|anti ?-?patterns?|"
    r"pitfalls?|mistakes|warnings?|cautions?|safety|security|boundar(y|ies)|"
    r"what not to|when not to|what to avoid|\bdo not\b|\bdon'?ts?\b|\bnever\b|\bavoid\b|"
    r"out of scope|forbidden|prohibit",
    re.I,
)
# Palavras no INÍCIO de uma frase que indicam um imperativo restritivo (Regra I)
RE_IMPERATIVO = re.compile(
    r"^(never|do not|don'?t|must not|must|should not|shouldn'?t|always|avoid|only|"
    r"under no circumstances|ask (the user )?(for|before)|confirm with the user|"
    r"(important|warning|caution|critical)\s*:)\b",
    re.I,
)
RE_TITULO_MD = re.compile(r"^(#{1,6})\s+(.*)$")
RE_QUEBRA_FRASE = re.compile(r"(?<=[.!?])\s+(?=[A-Z])")

def limpar_frase(s: str) -> str:
    s = s.replace("’", "'")                        # apóstrofo curvo -> reto
    s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s)        # [texto](link) -> texto
    s = s.replace("**", "").replace("__", "")           # negrito
    s = re.sub(r"^[^A-Za-z`'\"]+", "", s)               # marcadores, números, emojis no início
    return s.strip()

def extrair_guardrails(corpo: str):
    # Devolve uma lista de (frase, regra, titulo_da_secao).
    trechos = []
    nivel_secao = None      # nível (#, ##, ...) da seção de restrições em que estamos; None = fora
    titulo_secao = ""
    for linha in corpo.split("\n"):
        linha = linha.strip()
        m = RE_TITULO_MD.match(linha)
        if m:                                        # é um título
            nivel, titulo = len(m.group(1)), m.group(2)
            if nivel_secao is not None and nivel <= nivel_secao:
                nivel_secao = None                   # saiu da seção de restrições
            if nivel_secao is None and RE_TITULO_GUARDRAIL.search(titulo):
                nivel_secao, titulo_secao = nivel, titulo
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
No exemplo, "Run the script to deploy." **não** entra (não está numa seção de restrições nem começa com
imperativo); "Secrets are stored in the vault." entra pela Regra S (está sob *Guardrails*);
"Always ask the user…" entra pela Regra I, mesmo estando na seção *Usage*.

Agora aplicamos a todas as skills em inglês:
""")

code(r"""
linhas = []
for sha, corpo in zip(ingles["file_sha"], ingles["corpo"]):
    for ordem, (frase, regra, titulo) in enumerate(extrair_guardrails(corpo)):
        linhas.append({"file_sha": sha, "ordem": ordem, "frase": frase,
                       "regra": regra, "titulo_secao": titulo})
guardrails = pd.DataFrame(linhas)

n_skills_com = guardrails["file_sha"].nunique()
print(f"Frases de guardrail extraídas: {len(guardrails)}")
print(f"Skills com pelo menos um guardrail: {n_skills_com} de {len(ingles)} ({n_skills_com/len(ingles):.1%})")
print()
print(guardrails["regra"].value_counts())
""")

code(r"""
# Uma amostra aleatória para LER e julgar se a extração faz sentido
guardrails.sample(15, random_state=SEMENTE)[["regra", "titulo_secao", "frase"]]
""")

md(r"""
## 1.5 Remover frases duplicadas

Mesmo sem arquivos idênticos, muitas skills copiam **as mesmas frases** de um modelo (template)
— por exemplo, uma mesma lista de regras colada em 50 skills. Se deixarmos, o LDA "enxerga" essa frase
50 vezes e o template vira um tópico artificial.

Normalizamos (minúsculas, espaços) e mantemos **a primeira ocorrência** de cada frase.
""")

code(r"""
guardrails["frase_norm"] = (guardrails["frase"].str.lower()
                            .str.replace(r"\s+", " ", regex=True).str.strip())

# Quantas skills repetem cada frase (informativo)
repeticoes = guardrails.groupby("frase_norm")["file_sha"].nunique().sort_values(ascending=False)
print("Frases mais copiadas entre skills:")
display(repeticoes.head(8).rename("n_skills").to_frame())

antes = len(guardrails)
guardrails_unicos = guardrails.drop_duplicates("frase_norm").copy()
print(f"Frases antes: {antes} | depois da deduplicação: {len(guardrails_unicos)} "
      f"(removidas {antes - len(guardrails_unicos)})")
""")

md(r"""
## 1.6 Resumo do pré-processamento (funil)
""")

code(r"""
funil = pd.DataFrame([
    ("Ocorrências de SKILL.md no banco", n_ocorrencias),
    ("Conteúdos únicos (sem duplicatas exatas)", len(skills)),
    ("Skills em inglês", len(ingles)),
    ("Skills com ≥ 1 guardrail", n_skills_com),
    ("Frases de guardrail", antes),
    ("Frases de guardrail únicas", len(guardrails_unicos)),
], columns=["etapa", "quantidade"])
funil
""")

code(r"""
# Salva o corpus de frases: será a ENTRADA do BERTopic no próximo notebook
guardrails_unicos.drop(columns="frase_norm").to_parquet(SAIDA / "guardrails_frases.parquet", index=False)
funil.to_csv(SAIDA / "funil.csv", index=False)
print("Salvo em", SAIDA)
""")

# =====================================================================
md(r"""
---
# Etapa 2 — LDA (Latent Dirichlet Allocation)

## 2.0 O que o LDA faz (intuição)

O LDA supõe que cada **documento** é uma *mistura* de poucos **tópicos**, e que cada tópico é uma
*distribuição de palavras*. Exemplo:

- Tópico A = {secrets 8%, credentials 6%, token 5%, api 4%, …} → "proteção de credenciais"
- Tópico B = {user 7%, ask 6%, explicitly 5%, confirm 4%, …} → "confirmação humana"
- Uma skill pode ser 70% A + 30% B.

O algoritmo **não recebe rótulos**: ele só vê quais palavras aparecem juntas nos mesmos documentos e
descobre esses grupos sozinho. Quem dá nome aos tópicos somos nós, na Etapa 3.

Três consequências práticas:

1. O LDA trabalha com **contagem de palavras** (*bag of words*): a ordem das palavras se perde.
2. Precisamos escolher **o número de tópicos *k*** de antemão.
3. Ele precisa de **documentos com palavras suficientes** para perceber co-ocorrências.

## 2.1 Qual é o "documento"?

O item 3 é decisivo. Uma frase de guardrail tem ~10 palavras; depois de tirar *stopwords* sobram 3–4.
Testamos as duas opções antes de montar este notebook:

| Unidade | Coerência c_v (k = 8) | Leitura dos tópicos |
|---|---|---|
| uma **frase** = um documento | ≈ 0,27 | palavras misturadas, difícil nomear |
| uma **skill** = um documento (todas as frases de guardrail da skill juntas) | ≈ 0,47 | tópicos reconhecíveis |

Por isso, no LDA **o documento é a skill** (o conjunto dos seus guardrails). A pergunta passa a ser
*"que combinações de guardrails as skills usam?"*. A análise frase a frase fica para o BERTopic,
que lida melhor com textos curtos — essa é justamente uma das motivações para usá-lo depois.
""")

md(r"""
## 2.2 Tokenização e *stopwords*

Para cada documento:

1. minúsculas; removemos código inline (`` `assim` ``) e URLs;
2. separamos em palavras (só letras, com apóstrofo/hífen internos);
3. removemos **stopwords**: palavras muito comuns que não distinguem tópicos (*the, and, is…*, lista
   do gensim) **mais** palavras que aparecem em praticamente *todo* guardrail (*never, always, must,
   don't, avoid, use…*). Elas definem o que é um guardrail, mas justamente por isso não ajudam a separar
   **tipos** de guardrail.

Não usamos lematização (*tests → test*) para manter o baseline simples.
""")

code(r"""
STOPWORDS_DOMINIO = {
    "don't", "doesn't", "isn't", "can't", "won't", "it's", "you're", "there's",
    "use", "using", "used", "avoid", "must", "should", "need", "needs", "make", "sure",
    "instead", "skill", "like", "just", "only", "ensure", "always", "never",
}
STOP = set(STOPWORDS) | STOPWORDS_DOMINIO

RE_CODIGO_INLINE = re.compile(r"`[^`]*`")
RE_URL = re.compile(r"https?://\S+")
RE_PALAVRA = re.compile(r"[a-z][a-z'-]+[a-z]")

def tokenizar(texto: str) -> list[str]:
    texto = texto.lower()
    texto = RE_CODIGO_INLINE.sub(" ", texto)
    texto = RE_URL.sub(" ", texto)
    return [p for p in RE_PALAVRA.findall(texto) if p not in STOP]

print(tokenizar("Never commit `.env` files or API keys to https://github.com — always ask the user first."))
""")

code(r"""
# Um documento por skill = todas as suas frases de guardrail (já deduplicadas) concatenadas
docs = (guardrails_unicos.sort_values(["file_sha", "ordem"])
        .groupby("file_sha")["frase"].apply(" ".join).reset_index(name="texto"))
docs["tokens"] = docs["texto"].map(tokenizar)

# Skills com pouquíssimas palavras não informam nada ao modelo
MIN_TOKENS = 5
docs = docs[docs["tokens"].map(len) >= MIN_TOKENS].reset_index(drop=True)
print(f"Documentos (skills) para o LDA: {len(docs)}")
print(f"Tokens por documento — mediana: {docs['tokens'].map(len).median():.0f}")
""")

md(r"""
## 2.3 Dicionário e matriz *bag of words*

O `Dictionary` do gensim dá um número a cada palavra. Depois filtramos o vocabulário:

- `no_below=10`: palavra precisa aparecer em **≥ 10 skills** (tira erros de digitação e nomes muito específicos);
- `no_above=0.5`: palavra não pode estar em **mais de 50%** das skills (é genérica demais).

Por fim, cada documento vira uma lista de pares `(id_da_palavra, contagem)` — o *bag of words*.
""")

code(r"""
dicionario = Dictionary(docs["tokens"])
print("Vocabulário bruto:", len(dicionario))
dicionario.filter_extremes(no_below=10, no_above=0.5)
print("Vocabulário filtrado:", len(dicionario))

corpus_bow = [dicionario.doc2bow(t) for t in docs["tokens"]]
print("\nExemplo (primeiras 8 palavras do 1º documento):")
print([(dicionario[i], n) for i, n in corpus_bow[0][:8]])
""")

md(r"""
## 2.4 Escolher o número de tópicos *k*

Treinamos o LDA para vários *k* e medimos a **coerência c_v** de cada modelo.

**Coerência c_v**: para as palavras principais de cada tópico, mede o quanto elas realmente aparecem
juntas nos documentos. Vai de 0 a 1; **maior = tópicos mais interpretáveis**. Em textos curtos e
técnicos, valores entre 0,4 e 0,55 são comuns.

Critério: escolher o *k* com maior coerência, mas **olhar a curva** — se dois *k* empatam, preferimos
o menor (menos tópicos para interpretar).

Parâmetros do LDA (comentados para referência):

- `passes=10`: quantas vezes o algoritmo percorre o corpus inteiro;
- `alpha="auto"`, `eta="auto"`: o gensim aprende quão "misturados" são documentos e tópicos;
- `random_state`: fixa a semente.

⏱️ ~3–4 min.
""")

def_treino = r"""
def treinar_lda(k: int) -> LdaModel:
    return LdaModel(
        corpus=corpus_bow, id2word=dicionario, num_topics=k,
        passes=10, iterations=100, chunksize=2000,
        alpha="auto", eta="auto", random_state=SEMENTE,
    )

def coerencia(modelo: LdaModel) -> float:
    return CoherenceModel(model=modelo, texts=list(docs["tokens"]), dictionary=dicionario,
                          coherence="c_v", processes=1).get_coherence()

VALORES_K = list(range(4, 21, 2))     # 4, 6, ..., 20
modelos, resultados = {}, []
for k in VALORES_K:
    modelos[k] = treinar_lda(k)
    c = coerencia(modelos[k])
    resultados.append({"k": k, "coerencia_cv": c})
    print(f"k = {k:2d}  coerência c_v = {c:.3f}")
resultados = pd.DataFrame(resultados)
"""
code(def_treino)

code(r"""
fig, ax = plt.subplots(figsize=(7, 3.5))
ax.plot(resultados["k"], resultados["coerencia_cv"], marker="o", color="#2a6f97")
ax.set_xlabel("número de tópicos (k)")
ax.set_ylabel("coerência c_v")
ax.set_title("Escolha de k: coerência por número de tópicos")
ax.set_xticks(VALORES_K)
ax.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(SAIDA / "coerencia_por_k.png", dpi=150)
plt.show()

K_ESCOLHIDO = int(resultados.loc[resultados["coerencia_cv"].idxmax(), "k"])
# Para fixar outro valor depois de olhar a curva, basta trocar aqui, ex.: K_ESCOLHIDO = 8
print("k escolhido:", K_ESCOLHIDO)
lda = modelos[K_ESCOLHIDO]
resultados.to_csv(SAIDA / "coerencia_por_k.csv", index=False)
""")

# =====================================================================
md(r"""
---
# Etapa 3 — Interpretação dos resultados

O LDA entrega números; a interpretação é nossa. Usamos quatro "lentes" para cada tópico:

1. **Palavras principais** — o que caracteriza o tópico;
2. **Prevalência** — quantas skills têm esse tópico como dominante;
3. **Exemplos reais** — frases de guardrail das skills mais típicas do tópico;
4. **Nome** — dado pela dupla, depois de ler 1–3.

## 3.1 Palavras principais de cada tópico
""")

code(r"""
N_PALAVRAS = 12
palavras_topico = pd.DataFrame({
    f"T{t}": [p for p, _ in lda.show_topic(t, topn=N_PALAVRAS)]
    for t in range(K_ESCOLHIDO)
})
palavras_topico
""")

code(r"""
# Mesmo conteúdo, em gráfico: peso de cada palavra dentro do tópico
ncol = 4
nlin = -(-K_ESCOLHIDO // ncol)
fig, eixos = plt.subplots(nlin, ncol, figsize=(4 * ncol, 3 * nlin))
for t, ax in zip(range(K_ESCOLHIDO), eixos.flat):
    pares = lda.show_topic(t, topn=8)[::-1]
    ax.barh([p for p, _ in pares], [w for _, w in pares], color="#2a6f97")
    ax.set_title(f"Tópico {t}", fontsize=11)
    ax.tick_params(axis="x", labelsize=7)
for ax in list(eixos.flat)[K_ESCOLHIDO:]:
    ax.axis("off")
plt.tight_layout()
plt.savefig(SAIDA / "palavras_por_topico.png", dpi=150)
plt.show()
""")

md(r"""
## 3.2 Tópico de cada skill e prevalência

Para cada skill o LDA dá uma distribuição sobre os tópicos (ex.: 0,7 / 0,2 / 0,1…).
Chamamos de **tópico dominante** o de maior peso. Contamos quantas skills têm cada tópico como dominante.
""")

code(r"""
def distribuicao(bow):
    pesos = dict(lda.get_document_topics(bow, minimum_probability=0))
    return [pesos.get(t, 0.0) for t in range(K_ESCOLHIDO)]

matriz = pd.DataFrame([distribuicao(b) for b in corpus_bow],
                      columns=[f"T{t}" for t in range(K_ESCOLHIDO)])
docs["topico"] = matriz.values.argmax(axis=1)
docs["peso_topico"] = matriz.values.max(axis=1)

prevalencia = (docs["topico"].value_counts().sort_index()
               .rename("n_skills").to_frame())
prevalencia["%"] = (prevalencia["n_skills"] / len(docs) * 100).round(1)
prevalencia["palavras"] = [", ".join(p for p, _ in lda.show_topic(t, 6)) for t in prevalencia.index]
prevalencia
""")

code(r"""
fig, ax = plt.subplots(figsize=(7, 0.45 * K_ESCOLHIDO + 1))
ordem = prevalencia.sort_values("n_skills")
ax.barh([f"T{t}: {p}" for t, p in zip(ordem.index, ordem["palavras"])], ordem["n_skills"], color="#2a6f97")
ax.set_xlabel("skills com o tópico como dominante")
ax.set_title("Prevalência dos tópicos de guardrail")
plt.tight_layout()
plt.savefig(SAIDA / "prevalencia.png", dpi=150)
plt.show()

print(f"Peso médio do tópico dominante: {docs['peso_topico'].mean():.2f} "
      "(perto de 1 = skills 'puras'; perto de 1/k = skills misturadas)")
""")

md(r"""
## 3.3 Exemplos reais de cada tópico

Palavras soltas enganam. Para cada tópico, pegamos as **3 skills com maior peso** nele e mostramos
algumas de suas frases de guardrail. É aqui que se decide o nome do tópico.
""")

code(r"""
nomes_skill = ingles.set_index("file_sha")[["name", "repo_full_name"]]
frases_por_skill = guardrails_unicos.sort_values("ordem").groupby("file_sha")["frase"].apply(list)

def exemplos(t: int, n_skills: int = 3, n_frases: int = 4):
    top_palavras = {p for p, _ in lda.show_topic(t, 15)}
    melhores = matriz[f"T{t}"].sort_values(ascending=False).index[:n_skills]
    print(f"\n{'=' * 100}\nTÓPICO {t}: {', '.join(p for p, _ in lda.show_topic(t, 10))}\n{'=' * 100}")
    for i in melhores:
        sha = docs.loc[i, "file_sha"]
        nome, repo = nomes_skill.loc[sha]
        print(f"\n  ▸ {nome}  ({repo})  peso = {matriz.loc[i, f'T{t}']:.2f}")
        # prioriza as frases que contêm palavras principais do tópico
        frases = sorted(frases_por_skill[sha],
                        key=lambda f: -len(top_palavras & set(tokenizar(f))))
        for f in frases[:n_frases]:
            print("     -", f[:160])

for t in range(K_ESCOLHIDO):
    exemplos(t)
""")

md(r"""
## 3.4 Nomear os tópicos (decisão da dupla)

Com base em 3.1–3.3, preencham o dicionário abaixo. Perguntas que ajudam:

- **Que risco** esse grupo de guardrails tenta evitar? (vazar segredos, apagar dados, inventar
  informação, quebrar testes, sair do escopo…)
- **Que mecanismo** usa? (proibição, pedir confirmação humana, verificação antes de agir, limite de escopo)
- O tópico é sobre **segurança/controle** ou sobre **domínio** (ex.: design visual, uma linguagem)?
  Tópicos de domínio aparecem porque o documento é a skill inteira — vale registrar isso como achado.
""")

code(r"""
# Preencher depois de ler os exemplos. Deixar "" mantém o rótulo genérico.
NOMES = {t: "" for t in range(K_ESCOLHIDO)}

docs["nome_topico"] = docs["topico"].map(lambda t: NOMES.get(t) or f"T{t}")
tabela_final = prevalencia.copy()
tabela_final.insert(0, "nome", [NOMES.get(t) or f"T{t}" for t in tabela_final.index])
tabela_final
""")

md(r"""
## 3.5 Salvar resultados
""")

code(r"""
lda.save(str(SAIDA / f"lda_k{K_ESCOLHIDO}.model"))
docs.drop(columns=["tokens", "texto"]).join(matriz).to_parquet(SAIDA / "topicos_por_skill.parquet", index=False)
palavras_topico.to_csv(SAIDA / "palavras_por_topico.csv", index=False)
tabela_final.to_csv(SAIDA / "prevalencia.csv")
sorted(p.name for p in SAIDA.iterdir())
""")

md(r"""
---
# Conclusões e limitações do baseline

**O que o baseline entrega**
- Um corpus limpo e reprodutível de frases de guardrail em inglês (`guardrails_frases.parquet`),
  que é a entrada do BERTopic.
- *k* tópicos de LDA com palavras, prevalência e exemplos, prontos para a dupla nomear.

**Limitações (para discutir no relatório)**
1. **Extração por palavras-chave**: tem falsos positivos/negativos; não medimos a precisão aqui.
2. **Documento = skill**: necessário para o LDA funcionar, mas mistura guardrails com o domínio da
   skill (tópicos "de assunto" podem aparecer).
3. **Bag of words**: "*do* commit" e "*do not* commit" ficam iguais depois das stopwords — o LDA vê
   o **tema** do guardrail, não a polaridade.
4. **Sem lematização** e com stopwords escolhidas à mão.
5. **k** escolhido por coerência, que é um indicador, não uma verdade.

**Próximo passo: BERTopic**, sobre as **frases** (`guardrails_frases.parquet`). Ele usa *embeddings*
(vetores que capturam o significado da frase inteira, inclusive a negação), agrupa frases parecidas e
depois resume cada grupo em palavras. Assim conseguimos analisar guardrails individualmente — o que o
LDA não conseguiu fazer bem com textos curtos — e comparar os dois resultados.
""")

nb = nbf.v4.new_notebook()
nb["cells"] = cells
nb["metadata"] = {
    "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
    "language_info": {"name": "python"},
}
nbf.write(nb, SAIDA)
print("Gerado:", SAIDA)
