# 022 — Modelagem de tópicos dos guardrails: corpus, representação, algoritmos e critérios

- **Data:** 2026-11-11
- **Agente:** Minerador
- **Etapa:** mineração (rodada 005)
- **Status:** proposta (detalha a dec. 020, aceita)

## Contexto

A dec. 020 fixou BERTopic como abordagem principal e LDA como comparação,
sobre trechos de guardrail extraídos por regra (dec. 021). Faltava definir
o corpus, o documento, o tratamento de templates, os hiperparâmetros e os
critérios de escolha. Textos curtos (mediana 10 palavras), 12,4% de
trechos repetidos entre skills e fonte S com precisão de 52%.

## Alternativas consideradas

**Corpus.** (a) Todas as fontes: mais texto, mas metade da fonte S não é
restrição (linhas de tabela de referência, procedimento sob "Rules").
(b) **`fonte ∈ {I, S+I}` sem introduções** (escolhida): precisão 84–100%;
perde as restrições escritas sem gatilho sob título restritivo. O completo
entra como sensibilidade.

**Documento.** (a) Trecho (com repetições): templates de geradores viram
tópicos próprios e o maior dono pesa 5,8%. (b) **Texto distinto**
(escolhida): o ajuste vê cada formulação uma vez; a prevalência é medida
depois, por skill e com 1 por dono.

**Conjunto separado.** Reusar a partição treino/avaliação da rodada 001
(por skill, estratificada por `faixa_reuso`), em vez de criar outra: mantém
uma única separação no projeto. Textos só da avaliação ficam fora do ajuste
e das escolhas.

**BERTopic.**
- Embeddings `all-MiniLM-L6-v2`: pequeno, roda em CPU, padrão do BERTopic.
  Alternativas (`all-mpnet-base-v2`, modelos de código) são mais lentas e
  fora da complexidade mínima.
- UMAP `n_neighbors` 15 (padrão) com sensibilidade 30; `n_components` 5,
  `min_dist` 0, cosseno, semente 42.
- HDBSCAN `min_samples` 10 fixo e `min_cluster_size` ∈ {15, 30, 60, 120}
  escolhido por DBCV entre configurações com ≥ 30 tópicos brutos.
  Alternativa: escolher pelo menor ruído (tenderia ao menor
  `min_cluster_size` e a centenas de tópicos) ou por NPMI (o NPMI é usado na
  etapa seguinte; usar o mesmo critério duas vezes misturaria as escolhas).
- Redução para N ∈ {10…30} por NPMI no treino (empate < 0,01 → menor N).
  Alternativa: `nr_topics = "auto"` (deixa o HDBSCAN decidir de novo sobre os
  tópicos; número não controlado).
- Ruído atribuído ao centróide de maior cosseno (equivalente a
  `reduce_outliers(strategy = "embeddings")`), relatado antes e depois.
  Alternativa: descartar o ruído (perde parte grande dos textos e subconta a
  prevalência por skill) ou atribuir por c-TF-IDF (depende só das palavras,
  o que anula a vantagem dos embeddings).
- c-TF-IDF com stopwords do sklearn + resíduos de contração, n-gramas
  (1, 2), `min_df` 1. Gatilhos fora da lista do sklearn mantidos.

**LDA.** sklearn (batch, 50 iterações, priores 1/K, semente 42) em vez de
gensim: determinístico com semente, mesmo vetorizador do resto do projeto;
gensim fica só para a coerência c_v. Vocabulário de unigramas, `min_df` 5,
`max_df` 0,5. K ∈ {5…30} pelo mesmo critério da redução do BERTopic.

**Métricas.** NPMI documental (a mesma das rodadas 001–004) como principal,
nos mesmos tokens para A e B; c_v secundária (popular no MSR, mas com
correlação fraca com julgamento humano em textos curtos); diversidade;
estabilidade por ARI entre 3 sementes; NMI entre A e B.

## Decisão

As escolhas em negrito acima, com os valores escolhidos pelos critérios
registrados no notebook `codigo/notebooks/005_guardrails_topicos.ipynb` e no
relatório `docs/02-mineracao/005-resultados.md` (§1–§3).

## Revisão após a execução (desvios explícitos, exploratórios)

- **Correção de stopwords.** `texto_limpo` não tem apóstrofo, então "don't"
  chega como `dont`. As formas sem apóstrofo (`dont`, `doesnt`, `cant`…)
  foram acrescentadas a `topicos_comum.STOPWORDS`. Era a intenção do plano,
  e a correção foi feita antes da execução que produziu os números.
- **D1 — sem `reduce_topics`.** O pipeline planejado (`min_cluster_size` 15
  por DBCV → 172 tópicos → redução a N por NPMI) degenerou. O NPMI cai com
  N, o critério escolheu N = 10, e um tópico genérico ficou com 47% dos
  membros (69% depois da atribuição). A redução pelo c-TF-IDF também
  degenera (42–52%). Alternativa adotada: nenhum `reduce_topics`; o nº de
  tópicos é controlado pelo HDBSCAN, com `min_cluster_size` = menor valor da
  grade original (`n_neighbors` 15) que dá 15–30 tópicos → **120 (22
  tópicos; maior 7,1% dos textos; ruído 44%)**. Nenhum hiperparâmetro novo.
  A execução planejada está arquivada (`codigo/notebooks/arquivo/`,
  `data/intermediario/mineracao/005_planejado/`).
- **D2 — LDA também com K = 20.** O K escolhido pelo critério (5) não é
  comparável a 22 tópicos. O LDA com o K da grade mais próximo de A entra
  na comparação, e o K = 5 continua relatado.
- **Corpus completo (005b).** O valor absoluto 120 deu 3 tópicos (um com
  99%) no corpus 2,8× maior. Por isso aplica-se a mesma *regra* D1 numa
  grade dobrada {120, 240, 480, 960}, e soma-se uma medida que não depende do
  agrupamento: o cosseno dos textos de fora do principal com os centróides
  de A.
- **Critério que não se sustentou.** Neste corpus, o NPMI documental cai
  monotonamente com o nº de tópicos, tanto no LDA quanto na redução do
  BERTopic, porque mais tópicos trazem termos raros sem coocorrência. Como
  critério de escolha de N/K, ele favorece o menor valor da grade. Isso fica
  registrado como lição de método.

## Justificativa

Cada critério foi fixado no plano antes da execução e é o mesmo para A e B
onde há equivalente (N e K pelo mesmo NPMI). O texto distinto e o 1 por dono
tratam os dois confundidores conhecidos (templates e megadonos) em etapas
diferentes: o primeiro no ajuste, o segundo na medida.

## Consequências e riscos

- Dependências novas (dec. 020) com versões registradas no notebook.
- DBCV e NPMI são critérios internos; nenhum mede se o tópico corresponde a
  um tipo de restrição reconhecível por pessoas. A leitura dos exemplos e a
  nomeação pela dupla continuam necessárias.
- O BERTopic é sensível à semente do UMAP e a `min_cluster_size`; a
  estabilidade e a grade estão relatadas.
- Reversível: todos os valores são constantes no início do notebook;
  embeddings e projeções em cache.
