"""Gera codigo/notebooks/000_didatico_passo_a_passo.ipynb (material de estudo da dupla).

Notebook didático: refaz, de forma simplificada e comentada, o caminho
TF-IDF -> LSA -> K-Means -> tópicos (NMF) -> regras de associação -> qui-quadrado,
relacionando cada passo aos conceitos da disciplina. Não substitui as rodadas
oficiais (001-003) nem gera arquivos usados por elas.

Uso: python gerar_didatico.py e depois
     jupyter nbconvert --to notebook --execute --inplace 000_didatico_passo_a_passo.ipynb
Regerar SOBRESCREVE as saídas do notebook.
"""
from pathlib import Path

import nbformat as nbf

C = []
md = lambda s: C.append(nbf.v4.new_markdown_cell(s.strip()))
code = lambda s: C.append(nbf.v4.new_code_cell(s.strip()))

# =============================================================== introdução
md(r"""
# KDD no GitSkills, passo a passo (notebook didático)

**Para quem é:** para a dupla (Artur e Felipe) entender o que os agentes fizeram nas rodadas 001–003, ligando cada passo ao que vimos na disciplina de KDD (CMP259):

| Conceito da aula | Onde aparece neste notebook | Rodada oficial correspondente |
| --- | --- | --- |
| CRISP-DM | a estrutura inteira (seções 1 → 7) | o projeto todo |
| Preparação de dados | seção 1 | Etapa I (`docs/01-dados/`) |
| (novo) texto → números: TF-IDF e LSA | seções 2 e 3 | rodada 001 |
| Agrupamento (K-Means, escolha de k) | seção 4 | rodada 001 |
| Modelagem de tópicos | seção 5 | rodada 001 (abordagem B, NMF) |
| Regras de associação (suporte, confiança, lift) | seção 6 | rodada 003 |
| (novo) tabela cruzada e qui-quadrado | seção 7 | rodada 002 |

**O que este notebook NÃO é.** É uma versão **simplificada** para estudo. As rodadas oficiais fazem mais coisas: separam 20% dos dados para avaliação, medem estabilidade, repetem tudo sorteando 1 skill por dono etc. Por isso os grupos daqui podem diferir um pouco dos oficiais (na seção 4.5 comparamos os dois). **Os números que valem para o artigo são os dos relatórios em `docs/02-mineracao/`.**

**Como rodar:** abra a partir de qualquer pasta do repositório. Ele lê só os Parquet de `data/analitico/` e `data/intermediario/mineracao/001_atribuicoes.parquet` e não grava nada. Bibliotecas: `pandas`, `numpy`, `scikit-learn`, `scipy`, `matplotlib`, `pyarrow`. Tempo total: 2–4 minutos.

> **Mapa mental do CRISP-DM aqui:**
> Entendimento do negócio (*que conhecimento de ES está nas skills?*) → Entendimento e preparação dos dados (seção 1) → Modelagem (seções 2–6) → Avaliação (seção 7 e as perguntas "isso é real?" espalhadas pelo caminho).
""")

code(r"""
# Bibliotecas. Nada aqui é exótico: pandas/numpy para tabelas, scikit-learn
# para TF-IDF, LSA, K-Means e NMF, scipy para o qui-quadrado.
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import chi2_contingency
from sklearn.cluster import KMeans
from sklearn.decomposition import NMF, TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.preprocessing import normalize

%matplotlib inline
pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 20)
pd.set_option("display.max_colwidth", 80)

SEED = 42  # mesma semente do projeto: rodar de novo dá o mesmo resultado

# Acha a raiz do repositório subindo pastas até encontrar data/analitico.
RAIZ = Path.cwd().resolve()
while not (RAIZ / "data" / "analitico").exists():
    RAIZ = RAIZ.parent
print("Raiz do projeto:", RAIZ)
""")

# =============================================================== 1. dados
md(r"""
## 1. Os dados e a preparação (CRISP-DM: entendimento e preparação dos dados)

O banco bruto (`data/agent_skills_sample.db`) tem **29.786 ocorrências** de arquivos `SKILL.md`. O Engenheiro de Dados já fez a preparação e salvou tabelas prontas em Parquet (um formato de tabela compacto, que o pandas lê com `read_parquet`). Os passos foram os clássicos da aula:

1. **Remover duplicatas.** O mesmo arquivo copiado em vários repositórios conta **uma vez**. A unidade de análise é o *conteúdo distinto* (identificado pelo hash `file_sha`). 29.786 ocorrências → 13.000 conteúdos.
2. **Filtrar o que não serve:** front matter inválido, links simbólicos, textos com menos de 20 palavras → **11.098** conteúdos (a "população principal").
3. **Recorte por idioma:** só inglês (decisão 012 da dupla) → **9.657**.
4. **Limpar o texto:** a coluna `texto_limpo` já vem sem blocos de código, URLs e HTML, em minúsculas.
5. **Criar atributos (feature engineering):** número de palavras, se a pasta tem scripts, se tem referências, em quantos donos diferentes o conteúdo aparece etc.

Vamos carregar e olhar.
""")

code(r"""
colunas = ["file_sha", "owner", "name", "description", "rec_ingles",
           "n_palavras_corpo", "has_scripts", "has_references", "faixa_reuso"]
pop = pd.read_parquet(RAIZ / "data/analitico/populacao_principal.parquet", columns=colunas)
txt = pd.read_parquet(RAIZ / "data/analitico/conteudos_texto.parquet", columns=["file_sha", "texto_limpo"])

# Junção 1:1 por file_sha (como um JOIN em SQL). validate garante que não há duplicata.
df = pop.merge(txt, on="file_sha", how="left", validate="1:1")
print("População principal:", len(df), "conteúdos distintos")

# Recorte: só inglês. Ordenar por file_sha deixa a ordem das linhas reprodutível.
df = df[df.rec_ingles].sort_values("file_sha").reset_index(drop=True)
print("Só inglês:          ", len(df))
df[["name", "description", "n_palavras_corpo", "has_scripts", "faixa_reuso"]].head()
""")

md(r"""
Uma skill, para termos noção do que estamos agrupando. Repare que o texto já está limpo (minúsculas, sem código):
""")

code(r"""
exemplo = df[df.name == "commit"].head(1)
if exemplo.empty:
    exemplo = df.sample(1, random_state=SEED)
print(exemplo.texto_limpo.iloc[0][:800], "...")
""")

md(r"""
**A variável `faixa_reuso`** é como o projeto operacionaliza "geral vs. específico" (objetivo 3): se o *mesmo* texto aparece em vários donos (usuários/organizações do GitHub) diferentes, ele está sendo reutilizado, o que é um indício de conhecimento mais geral.

- `1_dono`: só um dono tem essa skill (indício de algo específico)
- `2a4_donos`, `5+_donos`: copiada por vários donos (indício de algo mais geral)
- `so_catalogo`: só aparece copiada em repositórios-catálogo (coleções do tipo "awesome-skills"). Isso é replicação em massa, não reuso de verdade, por isso fica fora da comparação.
""")

code(r"""
df.faixa_reuso.value_counts().to_frame("n_skills")
""")

# =============================================================== 2. TF-IDF
md(r"""
## 2. Transformar texto em números: TF-IDF

**Por que isso é necessário.** No Titanic, cada passageiro já era uma linha de números (idade, classe, tarifa). K-Means e regras de associação precisam desse formato. Um texto não tem colunas, então precisamos **inventá-las**.

**A ideia (bag of words).** Cada palavra do vocabulário vira uma coluna. A célula diz quanto aquela palavra importa naquele texto. A ordem das palavras é ignorada (é como despejar as palavras num saco).

**TF-IDF** é a forma de medir essa importância:

- **TF** (*term frequency*): quantas vezes a palavra aparece **neste** texto. Mais vezes, mais importante.
- **IDF** (*inverse document frequency*): em quantos textos **da coleção** a palavra aparece. Se aparece em quase todos ("the", "use", "skill"), ela não ajuda a distinguir nada e recebe peso baixo.
- **TF-IDF = TF × IDF.** Peso alto = palavra frequente *aqui* e rara *no resto*.

### 2.1 Exemplo de brinquedo

Quatro "skills" de uma frase. Veja os pesos que saem:
""")

code(r"""
brinquedo = [
    "write unit tests before changing the code",
    "run the tests and fix failing tests",
    "create a git commit with a clear message",
    "open a pull request after the commit",
]
vec_toy = TfidfVectorizer(stop_words="english")  # remove "the", "a", "with"...
X_toy = vec_toy.fit_transform(brinquedo)

pd.DataFrame(X_toy.toarray(), columns=vec_toy.get_feature_names_out(),
             index=[f"skill {i+1}" for i in range(4)]).round(2)
""")

md(r"""
**Como ler a tabela:**
- "tests" pesa mais na skill 2 (aparece duas vezes) do que na 1.
- "commit" aparece nas skills 3 e 4, então pesa menos em cada uma do que "git", que só aparece na 3.
- As skills 1 e 2 têm valores nas **mesmas colunas** ("tests"), e as 3 e 4 também ("commit"). É exatamente isso que o K-Means vai usar para juntar textos parecidos.

### 2.2 TF-IDF nas 9.657 skills

Os parâmetros são os mesmos da rodada oficial (decisão 009):

| Parâmetro | Valor | O que faz |
| --- | --- | --- |
| `stop_words` | `"english"` | remove palavras funcionais (the, and, of...) |
| `ngram_range` | (1, 2) | além de palavras soltas, usa pares: "unit test", "pull request" |
| `min_df` | 5 | ignora termos que aparecem em menos de 5 skills (nomes próprios, erros de digitação) |
| `max_df` | 0,5 | ignora termos que aparecem em mais da metade das skills (não distinguem nada) |
| `sublinear_tf` | True | usa 1 + log(TF): uma skill que repete "test" 80 vezes não domina as outras |
| `max_features` | 40.000 | fica só com os 40 mil termos mais frequentes (limite de memória) |
""")

code(r"""
vec = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), min_df=5, max_df=0.5,
                      sublinear_tf=True, max_features=40_000, dtype=np.float32)
X = vec.fit_transform(df.texto_limpo)
termos = vec.get_feature_names_out()

print("Matriz TF-IDF:", X.shape[0], "skills ×", X.shape[1], "termos")
print(f"Células preenchidas: {X.nnz / (X.shape[0] * X.shape[1]):.2%}  (quase tudo é zero: matriz esparsa)")
""")

md(r"""
Os termos de maior peso numa skill qualquer resumem bem do que ela trata:
""")

code(r"""
def termos_mais_pesados(i, n=10):
    linha = X[i].toarray().ravel()
    top = linha.argsort()[::-1][:n]
    return pd.Series(linha[top], index=termos[top]).round(3)

i = exemplo.index[0]  # posição da skill de exemplo (o índice de df foi resetado)
print("Skill:", df.name[i])
termos_mais_pesados(i)
""")

# =============================================================== 3. LSA
md(r"""
## 3. Reduzir dimensões: LSA

40 mil colunas é demais. Muitas são quase sinônimas ("test", "tests", "testing", "unit test") e quase todas as células são zero. Com tantas dimensões, as distâncias entre pontos ficam pouco informativas, o que atrapalha o K-Means.

**LSA** (*Latent Semantic Analysis*) faz uma **SVD truncada** da matriz TF-IDF. Se você já viu **PCA**, é a mesma ideia: encontrar poucas direções que resumem a maior parte da variação. Cada direção ("componente") é uma combinação de termos que costumam aparecer juntos. Passamos de 40.000 para **100** colunas.

Depois **normalizamos** cada linha para ter comprimento 1. Assim, a distância euclidiana usada pelo K-Means passa a medir a diferença de *assunto* (o ângulo entre os vetores), e não de *tamanho* do texto.
""")

code(r"""
svd = TruncatedSVD(n_components=100, random_state=SEED)
Z = normalize(svd.fit_transform(X))

print("Nova matriz:", Z.shape)
print(f"Variância explicada pelos 100 componentes: {svd.explained_variance_ratio_.sum():.1%}")
""")

md(r"""
A variância explicada parece baixa, mas é o normal com texto: o vocabulário é enorme e cheio de ruído. O que importa é que os componentes capturem os padrões *recorrentes*. Veja os termos mais fortes dos primeiros componentes. Cada um já é um "tema" de vocabulário:
""")

code(r"""
for c in range(1, 6):  # o componente 0 é só o "texto médio"; pulamos
    top = svd.components_[c].argsort()[::-1][:8]
    print(f"componente {c}:", ", ".join(termos[top]))
""")

# =============================================================== 4. K-Means
md(r"""
## 4. Agrupamento com K-Means (o mesmo da aula)

Agora cada skill é um ponto num espaço de 100 dimensões, e textos parecidos estão próximos. A partir daqui é **o K-Means da aula, sem nada de diferente**:

1. sorteia k centróides;
2. associa cada ponto ao centróide mais próximo;
3. move cada centróide para a média dos seus pontos;
4. repete até estabilizar.

`n_init=10` roda o algoritmo 10 vezes com sorteios diferentes e fica com a melhor execução, porque o K-Means depende do sorteio inicial.

### 4.1 Escolher k: cotovelo e silhueta

Testamos k de 4 a 14 e olhamos duas medidas vistas em aula:
- **Inércia** (soma das distâncias ao centróide): sempre cai com k, e procuramos o "cotovelo".
- **Silhueta** (de −1 a 1): o quanto cada ponto está mais perto do próprio grupo do que do grupo vizinho. Maior é melhor.
""")

code(r"""
resultados = []
for k in range(4, 15):
    km = KMeans(n_clusters=k, n_init=10, random_state=SEED).fit(Z)
    sil = silhouette_score(Z, km.labels_, sample_size=4000, random_state=SEED)
    resultados.append({"k": k, "inercia": km.inertia_, "silhueta": sil})
res_k = pd.DataFrame(resultados)

fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 3.5))
a1.plot(res_k.k, res_k.inercia, "o-"); a1.set_title("Inércia (cotovelo)"); a1.set_xlabel("k")
a2.plot(res_k.k, res_k.silhueta, "o-", color="tab:orange"); a2.set_title("Silhueta"); a2.set_xlabel("k")
for a in (a1, a2):
    a.axvline(8, ls="--", color="gray")
plt.tight_layout(); plt.show()
res_k.round(4)
""")

md(r"""
**Leitura honesta deste gráfico:**
- A inércia cai suavemente, sem cotovelo nítido.
- A silhueta fica **abaixo de 0,1** para todo k. Isso significa que os grupos **se sobrepõem**: o texto é um contínuo, não caixas bem separadas.

Esse é um achado do projeto (síntese final, objetivo 1): existe estrutura temática, mas sem fronteiras nítidas. Como a silhueta sozinha não decide, a rodada 001 usou critérios adicionais: estabilidade (o agrupamento se repete quando se sorteiam subamostras?), coerência dos termos (NPMI) e não ter grupo dominado por um único dono. Com eles chegou a **k = 8**, que a dupla aprovou (pendência P5).

### 4.2 K-Means com k = 8
""")

code(r"""
K = 8
km = KMeans(n_clusters=K, n_init=10, random_state=SEED).fit(Z)
df["grupo_didatico"] = km.labels_

df.grupo_didatico.value_counts().sort_index().to_frame("n_skills").T
""")

md(r"""
### 4.3 Interpretar os grupos: termos do centróide

Como na aula, interpretamos cada grupo pelo seu **centróide**. O centróide vive no espaço LSA (100 dimensões), então primeiro o levamos de volta ao espaço dos termos (`svd.inverse_transform`). Depois listamos os termos de maior peso.
""")

code(r"""
centroides_termos = svd.inverse_transform(km.cluster_centers_)  # 8 × 40.000
perfil = pd.DataFrame({
    "n": df.grupo_didatico.value_counts().sort_index(),
    "termos_do_centroide": [", ".join(termos[c.argsort()[::-1][:12]]) for c in centroides_termos],
})
perfil
""")

md(r"""
### 4.4 Ler exemplos de cada grupo

Termos ajudam, mas **dar nome a um grupo exige ler exemplos**. É isso que a ficha `docs/02-mineracao/nomeacao-grupos.md` pede para a dupla fazer. Aqui vão os nomes e descrições das 4 skills mais próximas de cada centróide (as mais "típicas"):
""")

code(r"""
dist = km.transform(Z)  # distância de cada skill a cada centróide
for g in range(K):
    membros = np.where(km.labels_ == g)[0]
    tipicos = membros[dist[membros, g].argsort()[:4]]
    print(f"\n=== grupo {g} ({len(membros)} skills) ===")
    for j in tipicos:
        print(f"  - {df.name[j]}: {str(df.description[j])[:110]}")
""")

md(r"""
### 4.5 Bate com o agrupamento oficial?

A rodada 001 ajustou o K-Means só em 80% dos dados (os outros 20% ficaram para avaliação) e com outra ordem de sorteio. Então os números dos grupos (0–7 aqui, A00–A07 lá) **não** correspondem um a um. Para comparar duas partições usamos:

- uma **tabela cruzada**, para ver se cada grupo nosso cai majoritariamente num grupo oficial;
- o **ARI** (*Adjusted Rand Index*): 1 = partições idênticas, 0 = concordância de puro acaso. Ele não liga para o número de cada grupo, só para "quem está junto de quem".
""")

code(r"""
oficial = pd.read_parquet(RAIZ / "data/intermediario/mineracao/001_atribuicoes.parquet",
                          columns=["file_sha", "grupo_A"])
df = df.merge(oficial, on="file_sha", how="left", validate="1:1")

ROTULO = {"A00": "Negócio, produto e pesquisa", "A01": "Fluxo de trabalho do agente",
          "A02": "Boas práticas, segurança e operação", "A03": "Construção de código e testes",
          "A04": "Ferramentas, APIs, CLI", "A05": "Versionamento (git, PR, release)",
          "A06": "UI e design visual", "A07": "Ciência de dados e domínios científicos"}

print(f"ARI didático × oficial: {adjusted_rand_score(df.grupo_A, df.grupo_didatico):.2f}")
tab = pd.crosstab(df.grupo_didatico, df.grupo_A, normalize="index").round(2)
tab
""")

md(r"""
**Como ler:** cada linha é um grupo nosso, e os valores dizem que fração dele caiu em cada grupo oficial. Uma linha com um valor alto (0,7 ou mais) indica um grupo nosso que corresponde a um oficial. Linhas divididas mostram onde as fronteiras são instáveis, o que é de se esperar dada a silhueta baixa.

**A partir daqui usamos a partição oficial (`grupo_A`)**, para que os números batam com os relatórios. Os rótulos são **provisórios** (dados pelo agente Minerador). A nomeação definitiva é tarefa da dupla.
""")

code(r"""
df["grupo"] = df.grupo_A.map(ROTULO)
df.grupo.value_counts().to_frame("n_skills")
""")

# =============================================================== 5. NMF
md(r"""
## 5. Modelagem de tópicos com NMF

Na aula vimos a ideia de tópicos (provavelmente com LDA): **cada documento é uma mistura de tópicos, e cada tópico é uma distribuição de palavras**. O **NMF** (*Non-negative Matrix Factorization*) chega à mesma coisa por álgebra linear. Ele decompõe a matriz TF-IDF em duas:

$$\underbrace{X}_{\text{skills} \times \text{termos}} \approx \underbrace{W}_{\text{skills} \times \text{tópicos}} \times \underbrace{H}_{\text{tópicos} \times \text{termos}}$$

- **H**: o peso de cada termo em cada tópico (é o "o que é o tópico").
- **W**: o peso de cada tópico em cada skill (é "do que a skill trata").

**A diferença para o K-Means:** o K-Means põe cada skill em **um** grupo. O NMF diz, por exemplo, *"60% ferramentas, 40% testes"*. Na rodada 001 o NMF foi a **segunda abordagem**, usada para conferir se o K-Means não estava inventando os grupos.
""")

code(r"""
nmf = NMF(n_components=K, init="nndsvda", max_iter=400, random_state=SEED)
W = nmf.fit_transform(X)   # skills × tópicos
H = nmf.components_        # tópicos × termos

for t in range(K):
    print(f"tópico {t}:", ", ".join(termos[H[t].argsort()[::-1][:10]]))
""")

md(r"""
A mistura de tópicos de uma skill (cada linha de W, normalizada para somar 1):
""")

code(r"""
mistura = W / W.sum(axis=1, keepdims=True).clip(min=1e-12)
print("Skill:", df.name[i])
pd.Series(mistura[i], index=[f"tópico {t}" for t in range(K)]).round(2).sort_values(ascending=False)
""")

code(r"""
# Quantas skills são "mistas" (nenhum tópico com mais de 50% do peso)?
frac_mistas = (mistura.max(axis=1) < 0.5).mean()
print(f"Skills sem tópico dominante (> 50%): {frac_mistas:.0%}")
""")

md(r"""
**Repare nos tópicos estranhos** (por exemplo "rube mcp, composio" ou "deterministic scoring, rollback"). São **tópicos-template**: um único autor publicou dezenas de skills quase iguais, geradas a partir do mesmo modelo, e o NMF dedicou um tópico só a elas. A rodada 001 encontrou 6 tópicos assim. Esse foi um dos motivos para preferir o K-Means como partição de referência.

Uma fração grande de skills mistas explica a silhueta baixa do K-Means: muitas skills tratam de mais de um assunto. A rodada oficial encontrou 54%. O valor aqui pode variar um pouco por causa das diferenças de configuração.

Para comparar as duas abordagens, a rodada 001 também mediu a **coerência NPMI** de cada grupo/tópico, que responde se os termos principais costumam aparecer juntos nos mesmos textos. Não refazemos isso aqui. Basta saber que valores maiores indicam um tema mais "de verdade".
""")

# =============================================================== 6. regras
md(r"""
## 6. Regras de associação (o exemplo do Titanic, com skills)

### 6.1 Relembrando com um exemplo de brinquedo

Na aula: `{classe=1ª, sexo=F} → {sobreviveu=sim}`. As três medidas, para uma regra `A → B` sobre N transações:

| Medida | Fórmula | Pergunta que responde |
| --- | --- | --- |
| **Suporte** | nº de linhas com A **e** B ÷ N | Quão comum é essa combinação? |
| **Confiança** | suporte(A e B) ÷ suporte(A) | Quando A acontece, com que frequência B acontece junto? |
| **Lift** | confiança ÷ suporte(B) | A ajuda a prever B, ou B já era comum de qualquer jeito? (> 1: associação positiva; ≈ 1: independentes; < 1: negativa) |

Vamos calcular à mão para 8 "skills" inventadas:
""")

code(r"""
toy = pd.DataFrame({
    "grande":      [1, 1, 1, 0, 0, 1, 0, 0],
    "tem_scripts": [1, 1, 0, 0, 0, 1, 0, 0],
    "tem_refs":    [1, 1, 1, 0, 1, 1, 0, 0],
}).astype(bool)

A = toy.grande & toy.tem_scripts     # antecedente: {grande, tem_scripts}
B = toy.tem_refs                     # consequente: {tem_refs}
sup = (A & B).mean(); conf = (A & B).sum() / A.sum(); lift = conf / B.mean()
print(f"Regra {{grande, tem_scripts}} → {{tem_refs}}")
print(f"  suporte   = {(A & B).sum()}/8 = {sup:.2f}")
print(f"  confiança = {(A & B).sum()}/{A.sum()} = {conf:.2f}")
print(f"  lift      = {conf:.2f} / {B.mean():.2f} = {lift:.2f}")
toy
""")

md(r"""
### 6.2 Montando as "transações" com as skills

Regras de associação trabalham com **itens** (verdadeiro/falso). Por isso precisamos **discretizar** os atributos, passo de preparação visto em aula:

| Atributo | Itens |
| --- | --- |
| grupo (K-Means oficial) | `grupo=Fluxo de trabalho do agente`, ... (8 itens) |
| tamanho (nº de palavras) | `tamanho=Q1` ... `tamanho=Q4` (quartis: Q1 = 25% menores) |
| pasta tem scripts? | `scripts=sim` / `scripts=não` |
| pasta tem referências? | `refs=sim` / `refs=não` |
| reuso | `reuso=1_dono`, `reuso=2+_donos`, `reuso=so_catalogo` |

Cada skill vira uma linha com True/False por item. É o mesmo formato do Titanic depois de transformado em "one-hot".
""")

code(r"""
base = df[df.has_scripts.notna()].copy()  # 10 skills sem informação de pasta ficam de fora

base["tamanho"] = pd.qcut(base.n_palavras_corpo, 4, labels=["Q1", "Q2", "Q3", "Q4"])
base["scripts"] = np.where(base.has_scripts == 1, "sim", "não")
base["refs"] = np.where(base.has_references == 1, "sim", "não")
base["reuso"] = base.faixa_reuso.replace({"2a4_donos": "2+_donos", "5+_donos": "2+_donos"})

atributos = ["grupo", "tamanho", "scripts", "refs", "reuso"]
itens = pd.get_dummies(base[atributos].astype(str), prefix_sep="=").astype(bool)
print(itens.shape[0], "transações ×", itens.shape[1], "itens")
itens.iloc[:5, :8]
""")

md(r"""
### 6.3 Gerando as regras (Apriori simplificado)

O Apriori da aula tem duas fases: (1) encontrar os **conjuntos frequentes** (suporte ≥ mínimo) e (2) gerar regras a partir deles. Com só 19 itens dá para fazer na força bruta: testamos todas as combinações de 2 e 3 itens. O código abaixo é exatamente a definição das fórmulas da tabela 6.1.

Limiares (os mesmos da rodada 003, decisão 015): **suporte ≥ 1%** e **lift ≥ 1,5**.
""")

code(r"""
SUP_MIN, LIFT_MIN = 0.01, 1.5
M = itens.to_numpy()
nomes = itens.columns.to_list()
suporte_item = M.mean(axis=0)
attr_de = [n.split("=")[0] for n in nomes]

regras = []
for tam in (2, 3):
    for conj in combinations(range(len(nomes)), tam):
        if len({attr_de[j] for j in conj}) < tam:
            continue  # dois valores do mesmo atributo nunca ocorrem juntos
        presente = M[:, conj].all(axis=1)
        sup = presente.mean()
        if sup < SUP_MIN:
            continue  # fase 1: só conjuntos frequentes
        for cons in conj:  # fase 2: cada item do conjunto vira consequente
            ante = [j for j in conj if j != cons]
            sup_ante = M[:, ante].all(axis=1).mean()
            conf = sup / sup_ante
            lift = conf / suporte_item[cons]
            regras.append({"antecedente": " & ".join(nomes[j] for j in ante),
                           "consequente": nomes[cons],
                           "suporte": sup, "confianca": conf, "lift": lift})

regras = pd.DataFrame(regras)
fortes = regras[regras.lift >= LIFT_MIN].sort_values("lift", ascending=False)
print(len(regras), "regras com suporte ≥ 1%;", len(fortes), "também com lift ≥ 1,5")
fortes.head(15).round(3)
""")

md(r"""
### 6.4 Lendo uma regra como no Titanic

Pegue `tamanho=Q4 & scripts=sim → refs=sim` (se estiver na lista acima):
- **suporte ≈ 0,03:** cerca de 3% das skills são grandes, têm scripts e têm referências;
- **confiança ≈ 0,8:** entre as skills grandes com scripts, cerca de 80% também têm referências;
- **lift ≈ 3:** ter referências é ~3× mais provável nesse subconjunto do que no geral.

Interpretação: skills "empacotadas" (texto longo, scripts, documentos de referência) formam um perfil coerente. A rodada 003 encontrou o mesmo.

### 6.5 Cuidado: confiança alta não é sinônimo de regra interessante

Este é o motivo de o lift existir. Veja regras com **confiança altíssima e lift ≈ 1**:
""")

code(r"""
regras[(regras.confianca > 0.9) & (regras.lift.between(0.95, 1.05))] \
    .sort_values("confianca", ascending=False).head(5).round(3)
""")

md(r"""
`... → scripts=não` tem confiança de ~90% **porque quase 90% das skills não têm scripts**, seja qual for o antecedente. O antecedente não acrescenta nada, e o lift ≈ 1 denuncia isso. É o equivalente, no Titanic, a "→ tripulante" ter confiança alta só porque havia muitos tripulantes.

### 6.6 Regras que envolvem os grupos temáticos
""")

code(r"""
com_grupo = fortes[fortes.antecedente.str.contains("grupo=") | fortes.consequente.str.contains("grupo=")]
com_grupo.head(10).round(3)
""")

md(r"""
**O que a rodada 003 acrescentou e não está aqui:** ela repetiu as regras 200 vezes sorteando **1 skill por dono** e só chamou de "estáveis" as que sobreviveram em ≥ 80% dos sorteios. Motivo: um único autor prolífico (algumas contas publicaram centenas de skills) pode criar sozinho uma regra que não vale para a população. Das 312 regras oficiais, 150 foram estáveis.
""")

# =============================================================== 7. qui-quadrado
md(r"""
## 7. Tabela cruzada e qui-quadrado (rodada 002)

**Pergunta do objetivo 3:** algum tipo de skill é mais reutilizado entre donos do que outros?

O ponto de partida é uma **tabela cruzada** (`pd.crosstab`), como `classe × sobreviveu` no Titanic. Aqui: grupo × (1 dono vs. 2+ donos). `so_catalogo` fica de fora (replicação em massa não é reuso).
""")

code(r"""
cmp = base[base.reuso != "so_catalogo"]
tabela = pd.crosstab(cmp.grupo, cmp.reuso)
tabela["% em 2+ donos"] = (100 * tabela["2+_donos"] / tabela.sum(axis=1)).round(1)
tabela.sort_values("% em 2+ donos")
""")

md(r"""
As porcentagens variam entre os grupos. Mas **será que essa variação é maior do que o acaso produziria?** É a pergunta do **teste qui-quadrado (χ²)**:

1. Calcula a tabela **esperada** caso grupo e reuso fossem independentes: esperado = (total da linha × total da coluna) ÷ total geral.
2. Mede o quanto a tabela observada se afasta da esperada. Um p-valor pequeno indica que é improvável ver esse afastamento por acaso.

Depois respondemos duas outras perguntas:
- **Quais células fogem do esperado?** O **resíduo ajustado**, para cada célula: (observado − esperado), padronizado. Funciona como um escore-z, e |r| > 1,96 já chama atenção. O projeto usa um corte mais rígido (correção de Bonferroni, |r| > 3,0), porque testa 8 grupos ao mesmo tempo.
- **Quão forte é a relação?** O **V de Cramér**, de 0 (nenhuma) a 1 (total). Com 9 mil linhas, até relações minúsculas dão p pequeno. **O p diz se existe, o V diz quanto.**
""")

code(r"""
obs = pd.crosstab(cmp.grupo, cmp.reuso)
chi2, p, gl, esperado = chi2_contingency(obs, correction=False)
n = obs.to_numpy().sum()
v_cramer = np.sqrt(chi2 / (n * (min(obs.shape) - 1)))
print(f"χ² = {chi2:.1f}   gl = {gl}   p = {p:.1e}   V de Cramér = {v_cramer:.3f}")

# Resíduo ajustado de cada célula
lin = obs.sum(axis=1).to_numpy()[:, None] / n
col = obs.sum(axis=0).to_numpy()[None, :] / n
residuo = (obs - esperado) / np.sqrt(esperado * (1 - lin) * (1 - col))

resumo = pd.DataFrame({
    "observado em 2+": obs["2+_donos"],
    "esperado em 2+": esperado[:, list(obs.columns).index("2+_donos")].round(1),
    "resíduo ajustado": residuo["2+_donos"].round(2),
})
resumo["leitura"] = np.select(
    [resumo["resíduo ajustado"] > 3.0, resumo["resíduo ajustado"] < -3.0],
    ["MAIS reutilizado que o esperado", "MENOS reutilizado que o esperado"], "dentro do acaso")
resumo.sort_values("resíduo ajustado")
""")

md(r"""
**Resultado.** O relatório 002 dá χ² = 39,1 e V = 0,068. Aqui sai χ² ≈ 38,9, porque as 10 skills sem informação de pasta ficaram fora da base desta seção (seção 6.2). A conclusão é a mesma:
- Existe associação (p minúsculo), mas ela é **pequena** (V ≈ 0,07).
- **Fluxo de trabalho do agente** aparece *menos* entre as skills copiadas por vários donos (resíduo ≈ −4). Esse é o achado mais robusto do objetivo 3: ele se manteve em 200 de 200 sorteios de 1 skill por dono.
- **UI e design visual** aparece *mais* (≈ +4), mas a rodada 002 mostrou que isso é **frágil**: depende de um único pacote de skills de design e cai quando se sorteia 1 por dono.

Ou seja, o teste daqui é o ponto de partida. Os controles da rodada 002 é que dizem quanto podemos confiar nele.
""")

# =============================================================== resumo
md(r"""
## 8. Resumo: o que fizemos e como contar para alguém

| Passo | Técnica | Conceito da aula | Resultado |
| --- | --- | --- | --- |
| 1 | limpeza, deduplicação, filtros | preparação de dados | 9.657 skills distintas em inglês |
| 2 | TF-IDF | (novo) representar texto como tabela | 9.657 × 40.000 termos |
| 3 | LSA (SVD) | redução de dimensionalidade (como PCA) | 9.657 × 100 |
| 4 | K-Means, k = 8 | agrupamento | 8 grupos temáticos, que se sobrepõem (silhueta < 0,1) |
| 5 | NMF | modelagem de tópicos | confirma os grupos; muitas skills são mistas |
| 6 | Apriori, suporte/confiança/lift | regras de associação | perfis como "grande + scripts → referências" |
| 7 | tabela cruzada + χ² | (novo) teste estatístico | relação pequena entre grupo e reuso; "fluxo do agente" menos reutilizado |

**Em uma frase:** *transformamos os textos das skills em números (TF-IDF/LSA), agrupamos com K-Means em 8 temas, conferimos com modelagem de tópicos (NMF) e depois usamos regras de associação e qui-quadrado para relacionar esses temas a outras características, como tamanho, empacotamento e reuso entre projetos.*

**O que as rodadas oficiais fazem a mais, e por quê** (a camada de "isso é real?"):

| Controle | Por quê |
| --- | --- |
| Separar 20% dos dados antes de ajustar | ver se os grupos valem para dados não vistos (como treino/teste) |
| Estabilidade por subamostragem | um bom agrupamento deve se repetir quando muda um pouco a amostra |
| Coerência NPMI | os termos de um grupo aparecem juntos de verdade? |
| 1 skill por dono (200 sorteios) | impedir que um único autor prolífico fabrique um resultado |
| Correção de Holm/Bonferroni | ao fazer muitos testes, algum dá "significativo" por acaso |

**Para continuar lendo:** `docs/03-avaliacao/sintese-final.md` (o que foi concluído e com que confiança) e `docs/02-mineracao/nomeacao-grupos.md` (a tarefa pendente da dupla: dar nome aos 8 grupos).
""")

nb = nbf.v4.new_notebook()
nb["cells"] = C
nb["metadata"] = {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"},
                  "language_info": {"name": "python"}}
saida = Path(__file__).resolve().parents[1] / "000_didatico_passo_a_passo.ipynb"
nbf.write(nb, saida)
print("Gerado:", saida)
