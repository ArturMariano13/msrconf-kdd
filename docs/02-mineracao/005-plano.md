# 005 — Plano: tipos de guardrail por modelagem de tópicos (RQ5)

- **Data:** 2026-11-11. Escrito antes de executar qualquer modelo desta
  rodada. Antes do plano só foram vistos: o dicionário e o handoff §7 do
  Engenheiro (contagens marginais da extração, templates mais repetidos,
  precisão por leitura) e três contagens de tamanho feitas pelo Minerador
  (trechos e textos distintos por corpus e por conjunto treino/avaliação,
  abaixo). Nenhum embedding, tópico ou cruzamento foi calculado antes deste
  documento.
- **Agente:** Minerador
- **Pergunta (RQ5):** que tipos de guardrail (restrições impostas ao agente)
  aparecem nas agent skills, e como se distribuem por grupo de propósito
  (k = 8), áreas do SWEBOK (dec. 017) e reuso (`faixa_reuso`, 1 dono vs 2+)?
- **Objetivos de mineração:** 1 (tipos de conhecimento, agora no recorte
  "restrições"), 4 (relações entre características) e 3 (geral vs.
  específico via reuso). **Iteração 1** da RQ5.
- **Decisões que regem:** 020 (guardrails e modelagem de tópicos, aceita;
  libera embeddings só nesta rodada), 021 (regras de extração), 012
  (complexidade mínima no restante; sem anotação, sem classificador, só
  inglês), 011 (conjunto separado), 013 (1 por dono), 014 (critério de
  relação), 017 (dicionário SWEBOK). Novas: **022** (corpus, representação,
  algoritmos e critérios de escolha) e **023** (atribuição de tópicos às
  skills e cruzamentos).
- **Notebook:** `codigo/notebooks/005_guardrails_topicos.ipynb`, gerado por
  `codigo/notebooks/geradores/gerar_005.py`; funções em
  `codigo/scripts/topicos_comum.py`. O notebook é didático: cada passo do
  BERTopic e do LDA tem uma célula de explicação com o papel de cada
  hiperparâmetro.

## Corpus

| Corpus | Trechos | Skills | Textos distintos no treino | Textos só na avaliação |
| --- | --- | --- | --- | --- |
| **Principal**: `fonte ∈ {I, S+I}` e `~eh_introducao` | 19.059 | 5.571 | 13.920 | 3.162 |
| Completo (sensibilidade): todas as fontes | 52.609 | 6.794 | 38.842 | 9.159 |

- **Por que o principal é este:** precisão estimada por leitura (dec. 021):
  I 84%, S+I 10/10, S 52% (80% com duvidosos). Frases introdutórias
  ("Do NOT use this skill for:") não têm conteúdo próprio.
- **Documento = texto distinto** (`texto_limpo`). Os modelos são ajustados
  sobre textos deduplicados, então um template em 100 skills pesa 1 no
  ajuste. A prevalência é medida depois, por skill (cada skill conta os
  tópicos dos seus trechos), por conteúdo e com 1 por dono.
- **Texto usado:** `texto_limpo` (minúsculas, sem código em linha, com
  stopwords). O modelo de embeddings é *uncased*, então as minúsculas não
  perdem informação para ele. `texto_limpo_com_codigo` não é usado
  (decisão de simplicidade; nomes de comandos ficam fora — limitação).
- **Conjunto separado (dec. 011):** a mesma partição da rodada 001
  (`001_atribuicoes.parquet`, coluna `conjunto`, 80/20 estratificado por
  `faixa_reuso`, semente 42). Os modelos são ajustados só nos textos de
  skills do treino. Textos que só aparecem em skills da avaliação ficam
  fora do ajuste e de toda escolha de hiperparâmetro; são usados uma vez,
  no fim, para (i) coerência no conjunto separado e (ii) proporção de
  tópicos em texto novo. Limitação herdada: a separação é por skill, não por
  dono nem por texto; templates caem nos dois lados.

## Abordagem A — BERTopic (principal)

Passos e parâmetros (dec. 022):

1. **Embeddings:** `sentence-transformers/all-MiniLM-L6-v2` (384 dimensões,
   normalizados), versões das bibliotecas registradas no notebook. Cache em
   `data/intermediario/mineracao/005_embeddings.npy` com índice dos textos
   em `005_embeddings_textos.parquet`; calculados uma vez para os 48.001
   textos distintos do corpus completo.
2. **UMAP:** `n_neighbors = 15` (padrão; vizinhança local, compatível com
   grupos de algumas dezenas de textos), `n_components = 5`,
   `min_dist = 0`, `metric = "cosine"`, `random_state = 42`.
3. **HDBSCAN:** `min_samples = 10` fixo, `metric = "euclidean"`,
   `cluster_selection_method = "eom"`. Grade de `min_cluster_size` ∈
   {15, 30, 60, 120}. **Critério:** maior DBCV (`relative_validity_`) entre
   as configurações com ≥ 30 tópicos brutos (30 é o teto da faixa legível;
   assim o número final é decidido pela redução, com critério de coerência,
   e não pela densidade). Relato de nº de tópicos e fração de ruído em todas.
4. **c-TF-IDF:** `CountVectorizer` com stopwords em inglês do sklearn +
   resíduos de contração (`don`, `doesn`, `isn`, `ll`, `ve`, `re`…),
   n-gramas (1, 2), `min_df = 1` (no BERTopic o vetorizador é ajustado
   sobre os documentos-tópico, então `min_df > 1` excluiria termos
   exclusivos de um tópico). Os gatilhos fora da lista do sklearn (`avoid`,
   `important`, `warning`) são mantidos: o tipo de restrição também é
   informação. 10 termos por tópico.
5. **Redução do nº de tópicos:** `reduce_topics` (aglomerativo, ligação
   média, distância cosseno entre os embeddings dos tópicos — média dos
   embeddings dos membros; é o padrão da versão 0.17, `use_ctfidf =
   False`) com alvo N ∈ {10, 15, 20, 25, 30}. **Critério:** maior NPMI
   médio no treino; diferença < 0,01 entre alvos conta como empate e
   vence o menor N (legibilidade).
6. **Outliers:** o ruído do HDBSCAN é relatado antes de qualquer
   tratamento. Depois, cada texto de ruído (e cada texto só da avaliação)
   recebe o tópico de maior cosseno entre seu embedding e o centróide
   (média normalizada dos embeddings dos membros) de cada tópico final.
   Implementação própria, equivalente a `reduce_outliers(strategy =
   "embeddings")`, para não depender de detalhes internos da biblioteca.
   Os termos e exemplos dos tópicos vêm só dos membros originais (antes).

## Abordagem B — LDA (comparação)

- `sklearn.decomposition.LatentDirichletAllocation`, `learning_method =
  "batch"`, `max_iter = 50`, priores padrão (1/K para documento e termo),
  `random_state = 42`.
- Vocabulário: `CountVectorizer` com as mesmas stopwords, unigramas,
  `min_df = 5`, `max_df = 0,5`. Textos sem nenhum termo do vocabulário
  ficam com tópico −1 (contados).
- **K** ∈ {5, 10, 15, 20, 25, 30}. **Critério:** o mesmo da redução do
  BERTopic (maior NPMI no treino; empate < 0,01 → menor K). Perplexidade e
  c_v relatados, sem decidir.
- Tópico do texto = argmax de θ.

## Comparação A × B (mesmas medidas, mesmos tokens)

| Medida | Definição |
| --- | --- |
| Coerência NPMI | média dos pares dos 10 termos principais, coocorrência no documento, matriz binária do `CountVectorizer` (1, 2) com as mesmas stopwords; pares com palavra em comum ignorados (como em `mineracao_comum.Coerencia`). No treino e no conjunto separado. Referência nula: 200 conjuntos de 10 termos sorteados com prob. ∝ frequência documental (semente 42) |
| Coerência c_v | `gensim.models.CoherenceModel`, mesmos 10 termos, textos tokenizados pelo mesmo analisador (unigramas + bigramas). Secundária |
| Diversidade | fração de termos distintos entre os 10 principais de todos os tópicos |
| Estabilidade | ARI médio entre pares de 3 ajustes (sementes 42, 43, 44) do tópico de cada texto do treino. BERTopic: a semente muda o UMAP; cada ajuste é reduzido ao mesmo N; ARI com ruído como rótulo próprio e depois da atribuição do ruído |
| Concordância | NMI entre o tópico A (depois da atribuição) e o tópico B, nos textos distintos do treino |
| Concentração | por tópico: nº de skills e de donos, participação do maior dono (marca `[dono]` se ≥ 30%, como na dec. 011), fração de trechos de texto repetido em 2+ donos |
| Leitura | 10 termos + 5 textos representativos por tópico (A: maior cosseno com o centróide; B: maior θ) |

**Escolha do modelo para os cruzamentos:** A, salvo se B superar A ao
mesmo tempo em NPMI no conjunto separado e em estabilidade.

## Sensibilidades (todas relatadas)

1. `min_cluster_size` (grade acima) e `n_neighbors` ∈ {15, 30}: nº de
   tópicos brutos, ruído, DBCV; NMI do tópico final com o principal.
2. Alvo da redução (N) e K do LDA: NPMI, c_v, diversidade por valor.
3. **Corpus completo:** mesmo pipeline A (mesmos parâmetros e mesmo N) nos
   38.842 textos distintos do treino do corpus completo. Comparação: NMI
   nos textos em comum; para cada tópico do completo, fração de textos que
   vêm só de S; tópicos sem correspondente (correspondência = tópico do
   principal com maior sobreposição de textos). Resposta esperada: "os
   tópicos mudam / não mudam".
4. Atribuição do ruído: cruzamentos com e sem (só membros originais).
5. Templates: prevalência só com trechos de texto em 1 dono.

## Cruzamentos (dec. 023)

Unidade = **skill** (conteúdo distinto) com ≥ 1 trecho do corpus principal
(5.571), cada trecho com o tópico do seu texto. Duas codificações:
**presença** (a skill tem ≥ 1 trecho do tópico t) e **tópico dominante**
(mais trechos; empate → tópico de menor número, que é o maior).

Critério de relação (dec. 014): V de Cramér ≥ 0,10 **e** Holm < 0,05;
**robusta** se passa (V ≥ 0,10 e p × m < 0,05, Bonferroni dentro do
sorteio) em ≥ 80% de 200 sorteios de 1 por dono (semente 42). Resíduos
ajustados com corte de Bonferroni pelo nº de células. Famílias de Holm:

| Família | Testes |
| --- | --- |
| F1 cobertura | `tem_guardrail` (principal e completo) × grupo (8 × 2); × reuso (2 × 2, sem `so_catalogo`). 4 testes, base 9.657 (8.400 no reuso) |
| F2 tópico × grupo | dominante × grupo (N × 8) + presença de cada tópico × grupo (2 × 8). N + 1 testes |
| F3 tópico × área | presença de cada tópico × menção a cada uma das 17 categorias de `004_areas_por_skill` (`full_*_mencao`; 2 × 2). 17 N testes. Relato também do lift |
| F4 tópico × reuso | dominante × reuso (N × 2) + presença de cada tópico × reuso (2 × 2), sem `so_catalogo`. N + 1 testes. Razão de taxas relatada |

Prevalência de cada tópico: % dos trechos, % dos textos distintos, % das
skills com trecho (por conteúdo ↔ 1 por dono, média e quantis 2,5/97,5%).

## Hipóteses

- **H5a (tipos):** os guardrails do corpus principal se organizam em tópicos
  legíveis, com NPMI acima da referência nula, que correspondem a tipos de
  restrição de ES distinguíveis (esperados: versionamento/git destrutivo,
  segredos e credenciais, pedir confirmação ao usuário, escopo da edição,
  verificar/testar antes de declarar pronto, regras de código de uma
  linguagem/framework, formato da saída, uso de ferramentas). **Refutada**
  se ruído > 60% dos textos, ou se a maioria dos tópicos tiver maior dono
  ≥ 30% ou for formada por templates (> 50% dos trechos de texto em 2+
  donos), ou se o NPMI médio não superar o p95 da referência nula.
- **H5b (método):** em texto curto, A tem NPMI (no conjunto separado) e
  estabilidade maiores que B. **Refutada** se B ≥ A em qualquer das duas.
- **H5c (grupo):** tópicos de domínio técnico (git, código, UI, dados)
  relacionam-se com o grupo (critério acima, robusto), e tópicos de
  comportamento do agente (confirmação, escopo) não. **Refutada** se
  nenhum tópico ou todos os tópicos passarem o critério.
- **H5d (reuso):** nenhum tópico se relaciona com o reuso (V < 0,10),
  como os atributos de texto da RQ4. **Refutada** se algum tópico passar o
  critério de forma robusta. As taxas de `tem_guardrail` por reuso já
  foram vistas no handoff (71,7 / 69,1 / 74,5%); F1 × reuso não é
  confirmatório.
- **H5e (cobertura × grupo):** a taxa de skills com guardrail difere entre
  grupos (V ≥ 0,10), maior em A01 (fluxo do agente) e A02 (boas práticas,
  segurança). **Refutada** se V < 0,10.
- **H5f (áreas):** os tópicos de domínio têm o maior lift na área do
  SWEBOK correspondente (git → gerência de configuração; segredos →
  segurança; testes → testes). Convergência parcialmente circular (os
  termos podem estar nos dois lados); só descritiva quanto à
  correspondência.

## Saídas previstas

`data/intermediario/mineracao/005_*` (embeddings, atribuições de texto e
trecho, por skill, grades, métricas, termos e exemplos, testes),
figuras `docs/02-mineracao/figuras/005_*` (grades, barras de prevalência,
mapa 2D, heatmaps tópico × grupo e tópico × área), dicionário
`docs/01-dados/dicionario-mineracao-005.md`, relatório
`docs/02-mineracao/005-resultados.md`.

## Limites declarados de antemão

- Extração por regra (dec. 021): falsos positivos em I (16%) e falsos
  negativos não medidos; ausência de guardrail = "nenhum trecho casou".
- Rótulos dos tópicos são provisórios e descritivos; os nomes finais são
  da dupla. Sem anotação nem medida de concordância (dec. 012).
- Embeddings genéricos (não treinados em texto de engenharia); textos de
  3–4 palavras dão embedding pouco informativo.
- O BERTopic tem várias fontes de arbitrariedade (UMAP, HDBSCAN, redução);
  as sensibilidades acima existem para medir o quanto o resultado depende
  delas.
