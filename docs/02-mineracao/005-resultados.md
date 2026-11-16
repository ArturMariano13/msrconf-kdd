# 005 — Resultados: tipos de guardrail por modelagem de tópicos (RQ5)

- **Data:** 2026-11-11 · **Agente:** Minerador
- **Pergunta e objetivos:** RQ5 (que tipos de guardrail aparecem nas skills e
  como se distribuem por grupo k = 8, área do SWEBOK e reuso); objetivos 1, 4
  e 3. **Iteração 1.**
- **Plano:** `docs/02-mineracao/005-plano.md`, escrito antes da execução.
- **Notebooks:** `codigo/notebooks/005_guardrails_topicos.ipynb` (≈ 10 min em
  CPU) e `codigo/notebooks/005b_guardrails_corpus_completo.ipynb` (≈ 2 min),
  gerados por `codigo/notebooks/geradores/gerar_005.py`; funções em
  `codigo/scripts/topicos_comum.py`; rótulos provisórios em
  `codigo/notebooks/geradores/005_rotulos.json`.
- **Saídas:** `data/intermediario/mineracao/005_*` (dicionário em
  `docs/01-dados/dicionario-mineracao-005.md`). **Figuras:**
  `docs/02-mineracao/figuras/005_grades.png`, `005_mapa_2d.png`,
  `005_topicos_barras.png`, `005_topico_grupo.png`, `005_topico_area.png`.
- **Decisões:** 020 e 021 (herdadas), **022** (corpus, representação,
  algoritmos, critérios; com a revisão pós-execução) e **023** (atribuição
  às skills e cruzamentos).
- **Bibliotecas:** bertopic 0.17.4, sentence-transformers 6.3.0 (modelo
  `all-MiniLM-L6-v2`), umap-learn 0.6.0, hdbscan 0.8.44, gensim 4.4.0,
  scikit-learn 1.9.0, torch 2.15.0 (CPU).

> **Errata pós-parecer 005 (2026-11-11; ACEITO com ressalvas G1–G6).** Pontos 2, 3, 4, 5, 7 e 9 do
> parecer corrigidos neste texto, sem reexecutar os notebooks. A tabela por estrato (ponto 3) e a margem
> entre centróides (ponto 2) vêm de `codigo/scripts/v02_errata_005.py`, que gera
> `data/intermediario/mineracao/005_errata_estratos.csv` e `005_errata_margem.csv`. Trechos alterados
> estão marcados com **[errata]**.

## 0. Histórico de execuções e mudanças em relação ao plano

| # | O que aconteceu | Consequência |
| --- | --- | --- |
| 1 | Execução interrompida pelo sistema por falta de memória, na seção do LDA | Nada aproveitado, exceto o cache de embeddings e de UMAP. Na saída parcial apareceu o defeito de stopwords (abaixo) |
| 2 | Execução completa do pipeline **planejado**, com as stopwords corrigidas e com redução de memória (sem `copy.deepcopy`; o corpus completo passou para o notebook 005b) | Redução degenerada (§2). Arquivada com código e saídas: `codigo/notebooks/arquivo/005_execucao2_planejado.ipynb`, `data/intermediario/mineracao/005_planejado/`, `docs/02-mineracao/figuras/005_planejado/` |
| 3 | Execução com os desvios **D1** e **D2** e os rótulos provisórios | Números deste relatório (§3–§6) |
| 005b-1 | Corpus completo com o mesmo `min_cluster_size` (120) | 3 tópicos, um com 98,9% dos textos (resultado relatado em §4) |
| 005b-2 | Corpus completo com a mesma *regra* D1 numa grade dobrada, mais a medida de cobertura por centróide | Números de §4 |

**Mudanças posteriores à 1.ª execução (todas explícitas):**

1. **Stopwords sem apóstrofo.** `texto_limpo` não tem apóstrofo, então
   "don't" chega como `dont`, que não estava na lista e dominava os termos
   dos tópicos. Acrescentei `dont`, `doesnt`, `cant` e afins. Era a
   intenção declarada no plano (remover resíduos de contração), não um
   critério novo.
2. **Notebook separado para o corpus completo** (005b) e liberação de
   memória (ajuste sequencial de cada N, `del` + `gc.collect()`). Os
   números do pipeline não mudam com isso.
3. **D1 — sem `reduce_topics`** (§2). Decidido depois de ver o resultado,
   portanto **exploratório**.
4. **D2 — LDA também com K = 20**, para comparar com A na mesma
   granularidade (§3).
5. **005b com a regra D1 em grade dobrada** e medida de cobertura por
   centróide (§4).
6. **Rótulos provisórios** escritos depois de ler os termos, 6 textos
   típicos e 4 sorteados de cada tópico D1. Lidos fora do notebook e depois
   fixados no JSON; não influenciam números.

## Resumo

| Item | Resultado | Limitação no mesmo lugar |
| --- | --- | --- |
| Corpus | 19.059 trechos (I e S+I, sem introduções), 17.082 textos distintos, 5.571 skills, 3.970 donos. Ajuste em 13.920 textos do treino; 3.162 só no conjunto separado | precisão da extração por leitura: I 84%, S+I 10/10 (dec. 021); falsos negativos não medidos |
| Pipeline planejado | `min_cluster_size` 15 (DBCV) → 172 tópicos → redução a **N = 10**. Degenera: um tópico com 47% dos membros e 69% depois da atribuição | o critério NPMI favorece o menor N (§2) |
| **Tópicos (A, D1)** | **[errata]** Na granularidade de tópicos com ≥ 120 textos: **22 tópicos** de guardrail legíveis (22–25 entre sementes; 47–172 com granularidade mais fina), maior com 7,1% dos membros; ruído 44%; os 22 com NPMI acima do p95 da referência nula; nenhum com maior dono ≥ 30% (máx. 7%) | D1 é exploratório; NPMI absoluto negativo (−0,12); 44% dos textos foram atribuídos por centróide |
| A × B | A é estável (ARI 0,61); o LDA não é (ARI 0,07 com K = 5 e 0,06 com K = 20). O LDA K = 5 tem NPMI maior (0,015 contra −0,122), mas tópicos genéricos; com K = 20 o NPMI empata (−0,126). NMI A × B 0,09 | NPMI documental em textos de 11 palavras é ruidoso. H5b: refutada na coerência, sustentada na estabilidade. **[errata]** A vantagem de A é só de estabilidade: em coerência não há vencedor (c_v do LDA K = 10 é 0,425, acima de A) |
| Sensibilidade | NMI com A: sementes 0,65–0,69; `n_neighbors` 30 0,65; demais `min_cluster_size` 0,47–0,65; partição planejada 0,22 | a partição fina muda com a semente (22, 25 e 25 tópicos) |
| Corpus completo | Com a regra D1, 16 tópicos; NMI 0,46 nos textos em comum; 9 de 16 tópicos do completo têm ≥ 60% dos textos em comum num único tópico A; surgem temas de **desempenho/limites** e de **tratamento de erro**; 29% dos textos que só existem fora do principal ficam longe de qualquer centróide A (esperado: 10%) | 64% dos textos do completo vêm só de S (precisão 52%) |
| Prevalência | **[errata]** Intervalo antes–depois da atribuição do ruído (% das skills com guardrail): segredos 13,5–19,2, escopo de arquivos 12,1–19,2, estilo visual 10,0–16,7, escopo da mudança de código 8,1–19,1, forma da resposta 6,1–15,8. Menos comuns: React 1,7–4,1, revisão 2,3–5,8, subagentes 3,9–5,7, aprovação 3,4–6,4, testes 4,8–7,7. Ordem antes × depois: Spearman 0,71 | T04, T06 e T17 dependem da atribuição para mais da metade da prevalência; presença acompanha o nº de trechos (Spearman 0,92) |
| F1 cobertura | 57,7% das skills têm trecho do principal. A01 72%, A05 69%; **A02 36% e A07 32%**. V 0,26, robusta. Reuso: 58,9% × 59,9% (V 0,005) | ausência = "nenhum trecho casou as regras" |
| F2 tópico × grupo | Dominante × grupo V 0,36 (1 por dono 0,35), robusta; mantém-se por estrato de nº de trechos (0,33 / 0,39 / 0,41). **[errata]** Por tópico, 21 de 22 com relação e **20 de 22 robustas**. Abaixo do limiar na base: "executar só quando pedido" (V 0,088, mas 0,13–0,14 nos estratos 2–3 e 4+). Não robusto: "validar antes de prosseguir" | grupos e tópicos vêm do mesmo texto; parte da relação é vocabulário compartilhado |
| F3 tópico × área | 22 de 374 pares com relação robusta (**[errata]** convergência descritiva, circular). git → gerência de configuração (V 0,34; lift 2,3), testes → testes (0,26; 2,4), segredos → segurança (0,20; 1,7), estilo → UI (0,19; 2,0), revisão → qualidade (lift 2,4) | convergência em parte circular (mesmos termos) |
| F4 tópico × reuso | **0 de 23** testes passam (maior V 0,083) | V ≥ 0,10 é exigente com taxa base de 8% |

## 1. Corpus e conjunto separado

| Corpus | Trechos | Skills | Donos | Textos distintos | Treino | Só avaliação |
| --- | --- | --- | --- | --- | --- | --- |
| Principal | 19.059 | 5.571 | 3.970 | 17.082 | 13.920 | 3.162 |
| Completo | 52.609 | 6.794 | 4.569 | 48.001 | 38.842 | 9.159 |

Mediana de 11 palavras por trecho no principal (p5 4, p95 28); 12,6% dos
trechos têm texto repetido em 2+ donos; maior dono `MikeCheng1208` com 994
trechos (5,2%). Os modelos foram ajustados nos textos distintos do treino
(partição da rodada 001). Os 3.162 textos só da avaliação não entraram em
nenhuma escolha e foram usados uma vez, no §3.

## 2. O pipeline planejado e o desvio D1

**Embeddings e UMAP.** Exemplo didático de cosseno (notebook §2): "never
force push to main" × "do not rewrite git history on shared branches" = 0,16;
× "always run the tests before committing" = 0,33. O modelo genérico
aproxima pela forma imperativa tanto quanto pelo assunto. Isso já sinaliza
por que todos os guardrails ficam próximos entre si.

**HDBSCAN** (`005_hdbscan_grade.csv`, min_samples 10):

| n_neighbors | min_cluster_size | tópicos | ruído | DBCV |
| --- | --- | --- | --- | --- |
| 15 | **15 (plano)** | 172 | 39,0% | **0,196** |
| 15 | 30 | 97 | 41,6% | 0,179 |
| 15 | 60 | 47 | 42,3% | 0,177 |
| 15 | **120 (D1)** | 22 | 44,1% | 0,093 |
| 30 | 15 / 30 / 60 / 120 | 151 / 89 / 41 / 21 | 45–47% | 0,160 / 0,169 / 0,227 / 0,114 |

Os 172 tópicos brutos são muito legíveis (segredos, testes, uso de skills,
métricas de negócio, subagentes, evidência, confirmação, componentes React,
edição de arquivos, aprovação…).

**Redução** (`005_reducao_grade.csv`, `005_desvio_D1.csv`):

| Variante | N | maior tópico (membros) | menor tópico | NPMI |
| --- | --- | --- | --- | --- |
| planejada (embeddings dos tópicos) | 10 / 15 / 20 / 25 / 30 | 46,8 / 30,9 / 19,7 / 19,6 / 19,6% | 15–17 textos | −0,166 / −0,211 / −0,261 / −0,273 / −0,282 |
| alternativa (c-TF-IDF) | 10 / 15 / 20 / 25 / 30 | 52,3 / 45,6 / 44,0 / 42,3 / 41,7% | 15–16 | −0,316 / −0,328 / −0,295 / −0,333 / −0,275 |
| **D1: sem redução, mcs 120** | 22 | **7,1%** | 126 | **−0,122** |

- **Encontrado:** a redução aglomerativa por ligação média encadeia os
  tópicos, porque os embeddings de guardrails são parecidos entre si. O
  resultado é um tópico genérico enorme (planejado N = 10: "user, use, run,
  files, skill…", 47% dos membros e 69% depois da atribuição, presente em
  83% das skills) e sobras de 17–21 textos (doses de medicamento, áudio,
  *vault* do Obsidian). Pela c-TF-IDF degenera ainda mais. O NPMI **cai** com
  N nas duas reduções e no LDA (§3). Como critério, ele escolhe sempre o
  menor N. A causa provável: mais tópicos trazem termos mais raros, e com
  documentos de ~11 palavras a coocorrência de termos raros é quase sempre
  zero (NPMI −1).
- **Desvio D1 (exploratório):** sem `reduce_topics`; `min_cluster_size` = menor
  valor da grade original (nn 15) com 15–30 tópicos → 120. Esta é a
  partição usada daqui em diante.
- **O que se perde com D1:** o DBCV de mcs 120 é o menor da grade (0,093), e
  o ruído sobe de 39% para 44%. D1 troca validade de densidade por
  legibilidade e equilíbrio. A partição planejada continua relatada (NMI com
  D1 = 0,22) e seus cruzamentos estão arquivados: F2 com 8 de 11 testes com
  relação, F4 com 0 de 11 e F1 idêntica.

## 3. Os tópicos (A, D1) e a comparação com o LDA

### 3.1 Os 22 tópicos

Rótulos **provisórios** (os nomes finais são da dupla). Membros = textos
do treino no HDBSCAN; skills e donos no corpus principal inteiro, depois da
atribuição do ruído. Exemplos em `005_exemplos_A.csv` (5 por tópico,
maior cosseno com o centróide).

| Tópico | Rótulo provisório | Termos principais | Membros | Skills | NPMI | Exemplo típico |
| --- | --- | --- | --- | --- | --- | --- |
| T00 | Estilo visual, layout e formatação | use, text, avoid, image, colors, layout | 985 | 933 | −0,17 | "never use only text-and-bullets layouts" |
| T01 | Segredos, credenciais e dados sensíveis | secrets, api, credentials, keys, tokens | 906 | 1.072 | **0,27** | "never expose tokens or credentials" |
| T02 | Escopo de arquivos (não modificar/sobrescrever) | files, file, overwrite, paths, existing | 787 | 1.069 | 0,01 | "never modify existing files only add new ones" |
| T03 | Git: commits, branches e push | commit, branch, push, repo, worktree | 573 | 612 | −0,05 | "do not force-push or amend prior commits" |
| T04 | Escopo da mudança de código (refatoração) | code, comments, type, refactor, patterns | 515 | 1.064 | −0,14 | "do not refactor unrelated code" |
| T05 | Evidência: não inventar afirmações | evidence, findings, claim, citations, invent | 376 | 738 | −0,14 | "do not invent findings" |
| T06 | Forma da resposta e das perguntas ao usuário | questions, ask, answer, summarize | 365 | 880 | −0,21 | "do not include explanations unless requested" |
| T07 | Testes (não pular, não apagar, TDD) | test, tests, mock, failing, coverage | 350 | 428 | −0,17 | "do not delete or skip failing tests" |
| T08 | Subagentes: quando criar ou despachar | agent, subagent, spawn, orchestrator | 289 | 315 | −0,08 | "never spawn sub-agents for trivial work…" |
| T09 | Consultas, esquema e banco de dados | queries, schema, sql, columns | 289 | 575 | −0,17 | "never execute queries or modify schemas without explicit confirmation" |
| T10 | Uso e limites de outras skills | skill, skills, invoke, role | 261 | 495 | −0,30 | "never install a skill without vetting it first" |
| T11 | Dependências e versões | version, dependencies, import, release | 254 | 616 | −0,47 | "don't introduce new dependencies" |
| T12 | Negócio: não inventar métricas e valores | revenue, pricing, metrics, valuation | 252 | 563 | −0,19 | "do not invent market sizes" |
| T13 | Seguir fases e passos em ordem | phase, skip, step, proceed | 217 | 613 | −0,43 | "never skip or reorder steps within a phase" |
| T14 | Parar e esperar confirmação do usuário | confirmation, wait, stop, confirm | 209 | 462 | 0,11 | "stop and wait for confirmation" |
| T15 | Aprovação explícita do usuário | approval, explicit, draft, approves | 201 | 358 | 0,16 | "do not write any code until the user explicitly approves" |
| T16 | Execução de comandos e scripts | commands, scripts, install, bash, shell | 192 | 464 | −0,00 | "never execute commands autonomously" |
| T17 | Executar só quando pedido | run, session, prompt, execute, dryrun | 178 | 743 | −0,24 | "never run unless explicitly instructed" |
| T18 | Validar e verificar antes de prosseguir | validation, validate, check, verification | 171 | 705 | −0,00 | "never claim success until the relevant validation commands… have actually run" |
| T19 | Revisão de código | review, diff, reviewer, pr | 156 | 323 | −0,16 | "don't skip the review even if implementation felt clean" |
| T20 | Tarefas e conclusão do trabalho | task, workflow, complete, mark | 129 | 391 | −0,24 | "never mark a task complete without proving it works" |
| T21 | Componentes React e estado de UI | components, render, props, react, useeffect | 126 | 230 | −0,07 | "don't use hooks in server components" |

**Leitura transversal (provisória, do Minerador; não é taxonomia).** Os 22
tópicos se distribuem em seis famílias:

- **(a) controle humano e autonomia:** T13–T17, T20 (parar, pedir
  confirmação ou aprovação, executar só quando pedido, seguir as fases);
- **(b) escopo da ação:** T02, T04 (não tocar em arquivos e código fora do
  pedido);
- **(c) segurança da informação:** T01;
- **(d) práticas de ES nomeadas:** T03 git, T07 testes, T18 verificação,
  T19 revisão, T11 dependências, T09 banco de dados, T21 React, T00 estilo
  visual;
- **(e) integridade do conteúdo gerado:** T05 evidência, T12 não inventar
  números, T06 forma da resposta;
- **(f) orquestração do próprio agente:** T08 subagentes, T10 outras skills.

**Concentração e templates** (`005_topicos_A.csv`): o maior dono tem entre
2,8% e 7,0% das skills de cada tópico (marca `[dono]` em nenhum). A fração de
trechos com texto em 2+ donos vai de 1,8% (T08) a 26,9% (T18). T18 é o
tópico mais afetado por template: o bloco de gerador "Stop and ask for
clarification if… safety boundaries…" e variantes.

**Ruído e atribuição** (§6 do notebook): 6.139 de 13.920 textos (44,1%) são
ruído. Cosseno mediano com o centróide atribuído: membros 0,48, ruído 0,40
(p10 0,27). Em 79% dos membros o centróide mais próximo é o do próprio
tópico, o que indica que a atribuição por centróide é uma aproximação
grosseira do HDBSCAN. Depois da atribuição, o maior tópico tem 9,9% dos
textos. **[errata]** Em **31,0%** dos textos de ruído, a diferença de cosseno
entre o 1.º e o 2.º centróide mais próximos é < 0,02 (mediana 0,037). Nos
membros, essa fração é 12,1% (mediana 0,102). Para um terço do ruído, o
tópico atribuído é quase um empate (`005_errata_margem.csv`).

### 3.2 LDA (B)

`005_lda_grade.csv`: vocabulário de 3.228 unigramas; 40 textos sem nenhum
termo.

| K | NPMI | c_v | diversidade | perplexidade |
| --- | --- | --- | --- | --- |
| **5 (critério)** | **0,015** | 0,389 | 0,90 | 1.820 |
| 10 | 0,012 | 0,425 | 0,86 | 1.968 |
| 15 | −0,020 | 0,401 | 0,89 | 2.117 |
| **20 (D2)** | −0,126 | 0,358 | 0,93 | 2.261 |
| 25 | −0,144 | 0,361 | 0,92 | 2.396 |
| 30 | −0,204 | 0,334 | 0,95 | 2.576 |

Com K = 5 os tópicos são genéricos ("code, files, skip, create…", "user,
ask, output, explicit…", "use, unless, add, explicitly…"); θ máximo
mediano 0,62 e 24% dos textos com θ máx. < 0,5. Com K = 20 aparecem temas
reconhecíveis (segredos: "secrets, api, keys, tokens"; arquivos; commit,
aprovação e testes misturados), mas 57% dos textos ficam com θ máx. < 0,5.

### 3.3 Comparação (`005_comparacao.csv`)

| Medida | A (BERTopic D1) | B (LDA K = 5, plano) | B (LDA K = 20, D2) |
| --- | --- | --- | --- |
| nº de tópicos | 22 | 5 | 20 |
| textos sem tópico no ajuste | 44,1% | 0,3% | 0,3% |
| NPMI médio, treino | −0,122 | **0,015** | −0,126 |
| tópicos com NPMI > p95 da nula (−0,477) | 22/22 | 5/5 | 20/20 |
| NPMI médio, conjunto separado (nula p95 −0,660) | −0,447 | **−0,152** | −0,479 |
| c_v médio | **0,395** | 0,389 | 0,358 |
| diversidade | 0,886 | 0,900 | 0,925 |
| estabilidade ARI (3 sementes) | **0,610** (0,635 antes da atribuição) | 0,072 | 0,057 |
| variação total treino × separado | 0,062 | 0,014 | 0,043 |
| NMI com A | — | 0,090 | 0,093 |

- **Escolha para os cruzamentos:** A. Pela regra do plano, nenhum B supera A
  ao mesmo tempo em NPMI no conjunto separado e em estabilidade. O LDA K = 5
  ganha em NPMI e perde em estabilidade por uma ordem de grandeza.
  **[errata]** A vantagem de A é **só de estabilidade** (ARI 0,61 × 0,06–0,07).
  Em coerência não há vencedor.
- **H5b (A mais coerente e mais estável): refutada na parte de coerência e
  sustentada na de estabilidade.** O LDA com K = 5 tem NPMI maior porque os
  termos são frequentes ("user", "use", "code"), o que diz pouco sobre
  tipos. Na mesma granularidade (K = 20) os dois empatam em NPMI. O LDA não
  reproduz a própria partição com outra semente (ARI 0,06–0,07): em textos de
  11 palavras, a mistura de tópicos é mal determinada.
- **Concordância muito baixa** (NMI 0,09): os dois métodos não descrevem a
  mesma estrutura. A correspondência tópico a tópico (`005_correspondencia_A_B.csv`)
  só passa de 30% em segredos (33%), subagentes (34%), confirmação (35%),
  aprovação (33%) e arquivos (29%).
- **Conjunto separado:** o NPMI de A cai de −0,12 para −0,45 (B K = 20: de
  −0,13 para −0,48). Os dois ficam acima da referência nula do separado
  (p95 −0,66). A queda vem em parte do tamanho (3.162 textos dão menos
  coocorrências) e em parte de termos ajustados ao treino. A proporção de
  tópicos no texto novo fica perto da do treino (variação total 0,06), e o
  cosseno mediano do texto novo com o centróide (0,44) fica entre o dos
  membros e o do ruído.
- **Explicação alternativa:** o NPMI documental pode ser a medida errada
  para textos tão curtos. **[errata]** O c_v também não decide. Na grade
  inteira do LDA, K = 10 (0,425) e K = 15 (0,401) ficam acima de A (0,395),
  e a redução planejada a N = 10 tem 0,406. A diferença entre A e LDA K = 5
  (0,395 × 0,389) é desprezível. Sem leitura humana sistemática (dec. 012),
  qual modelo é "mais coerente" fica em aberto.

## 4. Sensibilidades

**Hiperparâmetros e sementes** (`005_sensibilidade.csv`; NMI/ARI com a
partição principal, todos sem redução e com atribuição do ruído):

| Configuração | tópicos | ruído | NMI | ARI |
| --- | --- | --- | --- | --- |
| semente 43 / 44 | 25 / 25 | 42,4 / 44,8% | 0,654 / 0,686 | 0,563 / 0,642 |
| nn 30, mcs 120 | 21 | 45,8% | 0,650 | 0,590 |
| nn 15, mcs 60 / 30 / 15 | 47 / 97 / 172 | 42–39% | 0,652 / 0,533 / 0,492 | 0,537 / 0,263 / 0,191 |
| nn 30, mcs 60 / 30 / 15 | 41 / 89 / 151 | 47–45% | 0,583 / 0,494 / 0,475 | 0,480 / 0,254 / 0,193 |
| planejado (mcs 15 → N = 10) | 10 | 39,0% | 0,219 | 0,031 |

Os macrotemas (segredos, git, testes, arquivos, estilo, confirmação) se
repetem entre sementes. O número exato de tópicos e as fronteiras entre
tópicos vizinhos (T13/T14/T17/T20, T04/T09) não se repetem: 22 ou 25
tópicos, NMI ≈ 0,65–0,69.

**Corpus completo** (005b; `005_completo_*.csv`, `005_sensibilidade_completo.csv`):

- Com o mesmo `min_cluster_size` (120), o HDBSCAN no corpus de 38.842
  textos deu **3 tópicos, um com 98,9%**. O valor absoluto não se transfere
  para um corpus 2,8× maior.
- Com a regra D1 na grade {120, 240, 480, 960} (35, 16 e 8 tópicos nos três
  últimos), mcs = 480: **16 tópicos**, ruído 50,5%, maior tópico 8,0%.
- NMI com A nos 13.920 textos em comum: **0,464** (ARI 0,358). 64,2% dos
  textos do completo só existem fora do principal (S sozinho ou
  introduções).
- Tópicos que se mantêm (≥ 60% dos textos em comum vão para um tópico A):
  segredos (C00 → T01), estilo (C02 → T00), git (C04 → T03), arquivos (C05
  → T02), testes (C07 → T07), evidência (C09 → T05), subagentes (C11 → T08),
  métricas de negócio (C13 → T12), outras skills (C14 → T10). No sentido
  inverso, 16 de 22 tópicos A mandam ≥ 50% dos textos para um único tópico
  do completo.
- Temas que **aparecem ou crescem** com a fonte S: desempenho, memória e
  limites de taxa (C03: "rate, memory, async, performance, limits"; 77% dos
  textos só fora do principal); tratamento de erro, *retry* e *logs* (C08);
  tipos, campos e nulos (C10). As seções "Common pitfalls" e "Anti-patterns"
  trazem conselhos técnicos de domínio sem gatilho imperativo.
- **Cobertura sem reagrupar** (`005_completo_cobertura.csv`): cosseno
  mediano com o centróide A mais próximo de 0,44 nos textos do principal e
  0,36 nos que só existem fora dele. **29,4%** destes ficam abaixo do p10
  dos de dentro (esperado 10%).
- **Resposta à pergunta da sensibilidade:** os tópicos **mudam em parte**. Os
  tipos de restrição sobre o agente se mantêm. O corpus completo acrescenta
  uma camada de conselho técnico (desempenho, erros, tipos), que é mais
  "boa prática" do que "restrição ao agente", e funde os tópicos de
  controle humano (T13, T14, T17, T20 → C15). Limitação: 64% dos textos do
  completo vêm de uma fonte com 52% de precisão.

## 5. Prevalência e cruzamentos

### 5.1 Prevalência (`005_prevalencia.csv`, `005_topicos_barras.png`)

Base: 5.571 skills com trecho do principal; mediana de 2 tópicos por skill
(média 2,45).

| Tópico | % skills | 1 por dono [IC] | dominante | sem template | antes da atribuição |
| --- | --- | --- | --- | --- | --- |
| T02 Escopo de arquivos | 19,2 | 21,0 [20,7; 21,2] | 10,6 | 19,0 | 12,1 |
| T01 Segredos | 19,2 | 17,7 [17,4; 18,0] | 13,2 | 19,3 | 13,5 |
| T04 Escopo da mudança de código | 19,1 | 20,3 [20,0; 20,6] | 8,7 | 17,8 | 8,1 |
| T00 Estilo visual | 16,7 | 18,0 | 11,8 | 16,4 | 10,0 |
| T06 Forma da resposta | 15,8 | 16,9 | 5,6 | 15,0 | 6,1 |
| T17 Executar só quando pedido | 13,3 | 13,5 | 2,8 | 12,3 | 3,6 |
| T05 Evidência | 13,2 | 13,5 | 5,9 | 13,2 | 5,8 |
| T18 Validar antes de prosseguir | 12,7 | 10,6 | 3,9 | 10,9 | 3,3 |
| T11 Dependências | 11,1 | 11,8 | 3,4 | 11,5 | 3,8 |
| T03 Git | 11,0 | 12,6 | 5,7 | 10,7 | 7,3 |
| T13 Fases e passos | 11,0 | 11,7 | 3,0 | 10,4 | 3,8 |
| T09 Banco de dados | 10,3 | 9,8 | 4,5 | 9,8 | 4,8 |
| T12 Métricas de negócio | 10,1 | 9,7 | 3,6 | 10,2 | 3,4 |
| T10 Outras skills | 8,9 | 9,0 | 2,7 | 8,4 | 4,9 |
| T14 Confirmação | 8,3 | 8,9 | 2,0 | 7,6 | 3,9 |
| T16 Comandos e scripts | 8,3 | 8,3 | 1,9 | 7,8 | 3,1 |
| T07 Testes | 7,7 | 8,0 | 3,3 | 7,6 | 4,8 |
| T20 Tarefas | 7,0 | 6,9 | 1,5 | 6,4 | 2,5 |
| T15 Aprovação | 6,4 | 6,7 | 1,2 | 6,3 | 3,4 |
| T19 Revisão de código | 5,8 | 6,2 | 1,3 | 5,4 | 2,3 |
| T08 Subagentes | 5,7 | 5,9 | 2,4 | 6,0 | 3,9 |
| T21 React | 4,1 | 4,6 | 1,0 | 4,3 | 1,7 |

- **Encontrado:** as restrições mais frequentes são de **escopo** (o que o
  agente pode tocar: arquivos e código) e de **segredos**. **[errata]** Com o
  intervalo antes–depois da atribuição: segredos 13,5–19,2%, escopo de
  arquivos 12,1–19,2%, escopo de código 8,1–19,1%. Só segredos e arquivos
  ficam no topo nos dois extremos. A ordem antes × depois tem Spearman 0,71. Restrições ligadas a práticas de ES nomeadas
  (testes 7,7%, revisão 5,8%, git 11,0%) são menos frequentes. Se somadas as
  famílias de controle humano (T13–T17, T20), elas são comuns, mas cada
  forma isolada fica em 6–13%.
- **Robustez:** a ordem quase não muda com 1 por dono (diferenças de até 2
  pontos) nem sem templates. O que muda é a contagem "antes da atribuição",
  porque 44% dos textos estavam no ruído. **[errata]** T17 (3,6 → 13,3), T04
  (8,1 → 19,1) e T06 (6,1 → 15,8) devem mais da metade da prevalência à
  atribuição por centróide.
- **Ausências relativas:** guardrails de requisitos, arquitetura ou
  processo não formam tópico próprio. Restrições de manutenção e evolução
  aparecem só como "não refatore o que não foi pedido" (T04). Ressalva: um
  tópico com < 120 textos não pode existir nesta configuração (mcs 120), e
  na grade fina (172 tópicos) há tópicos menores que não foram lidos um a um.

### 5.2 F1 — Cobertura (`005_f1_cobertura.csv`)

| Grupo | % com trecho do principal (1 por dono) | % com trecho, completo |
| --- | --- | --- |
| A01 Fluxo de trabalho do agente | 72,4 (73,2) | 80,7 |
| A05 Versionamento | 68,7 (69,6) | 75,7 |
| A06 UI e design visual | 64,4 (67,3) | 75,9 |
| A00 Negócio, produto e pesquisa | 63,1 (67,5) | 77,0 |
| A03 Construção de código e testes | 57,0 (58,9) | 73,3 |
| A04 Ferramentas, APIs, CLI | 55,1 (58,0) | 64,4 |
| A02 Boas práticas, segurança e operação | **36,1** (40,5) | 50,5 |
| A07 Ciência de dados e domínios científicos | **32,2** (44,8) | 65,5 |

Testes: principal × grupo V 0,263 (1 por dono 0,204, 100% dos sorteios),
completo × grupo V 0,218: **relação robusta**. Reuso: principal 58,9% (1
dono) × 59,9% (2+), V 0,005; completo V 0,005.

- **H5e: sustentada** (V ≥ 0,10). A metade "A01 mais alto" se confirmou; a
  metade "A02 alto" foi **refutada**: o grupo de boas práticas e segurança é
  o que menos tem guardrail imperativo.
- **Explicação alternativa para A02:** A02 tem 40% de skills de geradores em
  lote (rodada 004), que escrevem orientação descritiva, sem "never/must".
  Com 1 por dono a taxa sobe só para 40,5%, então não se trata de um único
  dono. A07 sobe de 32% para 45% com 1 por dono: geradores científicos sem
  guardrail pesam por conteúdo.

### 5.3 F2 — Tópico × grupo (`005_f2_topico_grupo.csv`, `005_topico_grupo.png`)

Dominante × grupo: V **0,356** (1 por dono 0,346; 100% dos sorteios). Por
tópico, 21 de 22 com relação e 20 robustas.

**[errata] Estratos de nº de trechos** (parecer, ponto 3;
`005_errata_estratos.csv`). O nº de tópicos presentes acompanha o nº de
trechos da skill (Spearman 0,92), e os grupos diferem nesse número: média de
4,1 trechos em A01 e 4,2 em A06, contra 2,5 em A02 e 2,4 em A07. Abaixo, o V
de Cramér (mesmo teste da dec. 014) dentro de cada estrato:

| Teste × grupo | base (5.571) | 1 trecho (1.923) | 2–3 (1.920) | 4+ (1.728) |
| --- | --- | --- | --- | --- |
| dominante | 0,356 | 0,327 | 0,385 | 0,407 |
| T00 estilo | 0,419 | 0,447 | 0,464 | 0,400 |
| T01 segredos | 0,269 | 0,269 | 0,335 | 0,311 |
| T02 arquivos | 0,199 | 0,144 | 0,192 | 0,231 |
| T03 git | 0,369 | 0,277 | 0,405 | 0,427 |
| T04 escopo do código | 0,230 | 0,176 | 0,235 | 0,268 |
| T05 evidência | 0,251 | 0,178 | 0,245 | 0,302 |
| T06 forma da resposta | 0,252 | 0,204 | 0,243 | 0,287 |
| T07 testes | 0,199 | 0,169 | 0,212 | 0,243 |
| T08 subagentes | 0,157 | **0,074** | 0,131 | 0,214 |
| T09 banco de dados | 0,130 | 0,109 | 0,213 | 0,188 |
| T10 outras skills | 0,140 | 0,138 | 0,117 | 0,200 |
| T11 dependências | 0,129 | **0,065** | 0,140 | 0,181 |
| T12 métricas | 0,296 | 0,309 | 0,344 | 0,292 |
| T13 fases | 0,164 | 0,103 | 0,144 | 0,181 |
| T14 confirmação | 0,155 | 0,132 | 0,129 | 0,191 |
| T15 aprovação | 0,135 | **0,099** | 0,121 | 0,164 |
| T16 comandos | 0,161 | 0,159 | 0,184 | 0,198 |
| T17 executar só quando pedido | **0,088** | **0,092** | 0,133 | 0,139 |
| T18 validar | 0,162 | 0,171 | 0,282 | 0,177 |
| T19 revisão | 0,150 | **0,081** | 0,112 | 0,215 |
| T20 tarefas | 0,171 | 0,143 | 0,123 | 0,214 |
| T21 React | 0,227 | 0,168 | 0,238 | 0,296 |

A relação dominante × grupo se mantém (e cresce) dentro dos estratos.
Quatro tópicos ficam abaixo de 0,10 só no estrato de 1 trecho (T08, T11,
T15, T19). O V tende a crescer com o nº de trechos, de modo que parte da
relação por presença vem de skills longas.

| Grupo | Tópicos sobrerrepresentados (lift; % das skills do grupo com guardrail) |
| --- | --- |
| A00 Negócio, produto e pesquisa | T12 métricas 3,2× (32%), T05 evidência 2,2× (30%), T06 forma da resposta 2,2× (34%) |
| A01 Fluxo de trabalho do agente | T08 subagentes 2,0× (11%), T20 tarefas 2,0× (14%), T15 aprovação 1,7× (11%), T02 arquivos (30%) |
| A02 Boas práticas, segurança e operação | T18 validar 2,2× (28%), T09 banco 1,6× (16%), T01 segredos 1,5× (29%) |
| A03 Construção de código e testes | T21 React 3,2× (13%), T07 testes 2,4× (19%), T04 escopo do código 1,8× (34%) |
| A04 Ferramentas, APIs, CLI | T01 segredos 2,1× (39%), T16 comandos 1,8× (15%) |
| A05 Versionamento | T03 git 4,2× (46%), T19 revisão 1,8× (11%), T07 testes 1,8× (14%) |
| A06 UI e design visual | T00 estilo 4,3× (72%), T21 React 3,1× (13%) |
| A07 Ciência de dados | T12 métricas 1,9× (19%) |

- **Abaixo do limiar só na base agregada [errata]:** T17 "executar só
  quando pedido" tem V 0,088 na base (9–18% em todos os grupos). Não se
  mantém por estrato (0,13 e 0,14 em 2–3 e 4+) nem sem atribuição do ruído
  (0,106). **Não é "transversal"**: o valor da base vem da mistura de
  estratos. T18 "validar antes de prosseguir" tem V 0,162 na base, mas não é
  robusto (1 por dono 0,097; passa em 25% dos sorteios): o excesso em A02
  vem de template de gerador (26,9% dos trechos de T18 são texto repetido
  entre donos).
- **H5c: refutada como formulada.** A previsão era que os tópicos de
  comportamento do agente não se relacionassem com o grupo. Confirmação (T14,
  V 0,155) e aprovação (T15, 0,135) se relacionam, concentradas em A01 e
  A04/A05. **[errata]** Nenhum tópico se mostrou transversal de forma
  robusta (T17 fica abaixo do limiar só na base agregada). Os tópicos de
  domínio técnico se relacionam fortemente, como previsto.
- **Explicação alternativa:** grupo e tópico vêm do mesmo texto. Uma skill de
  UI (A06) cujos guardrails falam de cor tem relação garantida pelo
  vocabulário. A relação mostra que **o guardrail acompanha o assunto da
  skill**, e não que haja uma escolha independente de restringir.
  Distinguir as duas coisas exigiria guardrails de forma fixa (por exemplo,
  só controle humano).
- **Sensibilidade:** sem atribuição do ruído, os V caem 0,01–0,09 e a
  conclusão se mantém (T18 cai para 0,072; T17 sobe para 0,106).

### 5.4 F3 — Tópico × área do SWEBOK (`005_f3_topico_area.csv`, `005_topico_area.png`)

374 pares (22 × 17); 26 com relação e 22 robustas. Maiores correspondências
robustas:

| Tópico | Área (menção no texto completo) | V | lift | % da área com o tópico × base |
| --- | --- | --- | --- | --- |
| T03 Git | SCM gerência de configuração | 0,34 | 2,3 | 82,4 × 36,2 |
| T07 Testes | TST testes | 0,26 | 2,4 | 71,5 × 29,9 |
| T01 Segredos | SEG segurança | 0,20 | 1,7 | 43,2 × 25,1 |
| T00 Estilo | DES_UI interface | 0,19 | 2,0 | — |
| T12 Métricas | NEG negócio (contraste) | 0,19 | 2,1 | 43,9 × 21,2 |
| T04 Escopo do código | MAN 1,7×, ARQ 1,8×, CON, DES, QUA | 0,12–0,19 | 1,5–1,8 | — |
| T08 Subagentes | AGT operação do agente | 0,17 | 1,7 | 79,7 × 46,0 |
| T19 Revisão | QUA qualidade | 0,14 | 2,4 | 35,0 × 14,6 |

- **H5f [errata]: convergência descritiva (circular)**, não "sustentada",
  como o plano declarava. Os tópicos de git, testes, segredos e estilo têm o
  maior lift nas áreas SCM, TST, SEG e UI. Por estrato de nº de trechos
  (`005_errata_estratos.csv`), V de T03 × SCM 0,21 / 0,33 / 0,39 e de T07 ×
  TST 0,22 / 0,25 / 0,29. Arquitetura, requisitos, processo, modelos e gerência de engenharia não
  têm nenhum tópico com relação robusta (maior lift 1,3–2,2, V ≤ 0,12).
- **Explicação alternativa:** circularidade. Os termos `commit`, `test` e
  `secret` estão no tópico e no dicionário de áreas. O resultado confirma
  coerência entre dois instrumentos que leem o mesmo texto, não validade
  externa.

### 5.5 F4 — Tópico × reuso (`005_f4_topico_reuso.csv`)

Base 4.953 skills (2+ donos: 413, 8,3%). Dominante × reuso V 0,083 (Holm
0,77); por tópico, V de 0,001 a 0,037. **Nenhum passa.** As maiores razões de
presença em 2+ donos sobre 1 dono: revisão 1,39, comandos 1,37, estilo 1,31,
fases 1,31, executar só quando pedido 1,28; as menores: subagentes 0,76, git
0,82.

- **H5d: sustentada.** Repete a RQ4: características do texto não
  acompanham o reuso por cópia idêntica. Ter guardrail também não (F1, V
  0,005).
- **Limitação:** com taxa base de 8%, V ≥ 0,10 exige diferenças grandes;
  razões de 1,3–1,4 com ~40 skills de 2+ donos por tópico ficam abaixo do
  limiar sem que se possa afirmar ausência de qualquer diferença.

## 6. Todas as análises executadas

| # | Análise | Família | Resultado |
| --- | --- | --- | --- |
| — | grade HDBSCAN (8 configs), redução por embeddings e c-TF-IDF (10), grade LDA (6) | escolha | §2, §3.2 |
| — | pipeline planejado completo (tópicos, comparação, cruzamentos) | arquivado | §2; `005_planejado/` |
| — | comparação A × B (K 5 e 20), 3 sementes cada, conjunto separado | comparação | §3.3 |
| — | sensibilidade: 7 configs + planejado + 2 sementes; corpus completo (1.ª tentativa e regra D1); cobertura por centróide | sensibilidade | §4 |
| 1–4 | cobertura × grupo / reuso (principal e completo) | F1, 4 | 2 robustas (grupo) |
| 5–27 | dominante + 22 presenças × grupo | F2, 23 | 22 relações, 21 robustas (dominante + 20 de 22 tópicos) |
| — | **[errata]** F2 e 4 pares de F3 por estrato de nº de trechos (1 / 2–3 / 4+); margem entre centróides no ruído | descritivo | §5.3, §3.1 |
| 28–401 | 22 × 17 tópico × área | F3, 374 | 26 relações, 22 robustas |
| 402–424 | dominante + 22 presenças × reuso | F4, 23 | 0 |

Correção de Holm por família; dentro dos sorteios de 1 por dono, Bonferroni
pelo tamanho da família. O pós-hoc está marcado no texto: D1, D2, a regra no
completo, a cobertura por centróide e a leitura em seis famílias.

## 7. O que esta rodada permite e não permite afirmar

**Permite** (cada frase com a limitação ao lado):

- **[errata]** Nos guardrails imperativos das skills (57,7% das skills em
  inglês têm pelo menos um), a granularidade de tópicos com ≥ 120 textos dá
  22 tópicos legíveis (22–25 entre sementes); com granularidade mais fina,
  47–172. O número decorre do `min_cluster_size` escolhido após ver o
  resultado (D1), não dos dados. Os macrotemas são estáveis (segredos, git,
  testes, arquivos, estilo, confirmação; ARI 0,61 entre sementes). As
  fronteiras finas não são.
- Os tipos mais frequentes restringem o **escopo de ação** do agente
  (arquivos, código fora do pedido) e o **manuseio de segredos**:
  **[errata]** segredos 13,5–19,2%, arquivos 12,1–19,2%, código 8,1–19,1%
  das skills com guardrail (antes–depois da atribuição do ruído). Restrições ligadas a práticas
  clássicas de ES (testes, revisão, git) aparecem em 6–11%. A extração por
  regra tem 84% de precisão na fonte I e recall desconhecido.
- O tipo de guardrail acompanha o propósito da skill (V 0,36, robusto;
  0,33–0,41 dentro de estratos de nº de trechos). Em parte, isso ocorre
  porque tópico e grupo vêm do mesmo texto. **[errata]** A frase "executar só
  quando pedido é transversal" foi retirada; não se mantém por estrato.
- A presença e o tipo de guardrail não acompanham o reuso por cópia
  idêntica entre donos (0 de 23 testes; V ≤ 0,08).
- Skills de boas práticas/segurança (A02) e de ciência de dados (A07) são as
  que menos têm guardrail imperativo (32–36%).
- Em textos de ~11 palavras, BERTopic dá partições reproduzíveis e LDA não
  (ARI 0,61 × 0,06–0,07). **[errata]** É a única vantagem medida de A; em
  coerência não há vencedor. O NPMI documental cai com o nº de tópicos e não
  serve sozinho para escolher N/K.

**Não permite:**

- Usar os 22 tópicos como taxonomia. São rótulos provisórios de uma
  configuração escolhida depois de ver o resultado (D1); os nomes e a
  junção em famílias são da dupla.
- Afirmar que requisitos, arquitetura ou processo estão **ausentes** dos
  guardrails. Não formam tópico de ≥ 120 textos, e falsos negativos da
  extração não foram medidos.
- Dizer qual modelo é "mais coerente". NPMI e c_v discordam, e não houve
  leitura humana sistemática.
- Generalizar os tópicos para a fonte S. O corpus completo muda parte dos
  tópicos (NMI 0,46), acrescenta desempenho, erros e tipos, e tem 64% dos
  textos vindos de uma fonte com 52% de precisão.
- Atribuir a ausência de guardrail a uma escolha do autor. Pode ser forma
  de escrita (descritiva, sem gatilho).

## 8. Limitações gerais

- 44% dos textos do treino são ruído do HDBSCAN e receberam o tópico por
  centróide, com cosseno mediano de 0,40. **[errata]** 31% deles têm margem
  < 0,02 entre os dois centróides mais próximos; as prevalências devem ser
  lidas como intervalo antes–depois. Os cruzamentos "antes da
  atribuição" estão relatados.
- **[errata]** A presença de tópico acompanha o nº de trechos da skill
  (Spearman 0,92), e os grupos diferem nesse número (A01/A06 ≈ 4 trechos;
  A02/A07 ≈ 2,5). Por estrato (1 / 2–3 / 4+), o dominante × grupo (0,33 /
  0,39 / 0,41) e as correspondências T03 × SCM e T07 × TST se mantêm. Quatro
  tópicos ficam abaixo de 0,10 no estrato de 1 trecho. "T17 transversal" não
  se mantém. Sem controle nos demais cruzamentos (F3 completo, F4).
- Embeddings genéricos (`all-MiniLM-L6-v2`) aproximam frases pela forma
  imperativa; `texto_limpo` não tem nomes de comandos (código em linha
  removido).
- Separação treino/avaliação por skill, não por dono; templates caem nos dois
  lados.
- Figura `005_mapa_2d.png`: a paleta repete tons (T15 em cinza próximo ao do
  ruído; T02 e T11 em laranjas parecidos). A tabela e os rótulos no mapa são
  a referência.

## 9. Pendências

- **Dupla (P7 em `docs/PENDENCIAS_HUMANAS.md`):** nomear os 22 tópicos (ou as famílias) a partir de
  `005_topicos_A.csv`, `005_exemplos_A.csv` e da leitura em seis famílias
  (§3.1); decidir se a configuração D1 é aceita ou se prefere outra
  granularidade (ex.: 47 tópicos com mcs 60, NMI 0,65 com D1).
- **Avaliador:** julgar os desvios D1, D2 e a regra no corpus completo, todos
  exploratórios. Status das decs. 022 e 023: "proposta".
