# 001 — Resultados: agrupamento textual dos tipos de conhecimento de ES

- **Data:** 2026-10-19 · **Agente:** Minerador
- **Objetivos de mineração:** 1 e 5 · **Iteração:** 1 (primeira rodada; não
  há parecer anterior). Cruzamento exploratório com 3/4.
- **Plano:** `docs/02-mineracao/001-plano.md` (escrito antes da execução;
  três ajustes feitos antes de rodar, registrados no próprio plano:
  estabilidade por subamostragem, exclusão de pares sobrepostos na NPMI, k
  do teste de idioma).
- **Notebook executado:** `codigo/notebooks/001_mineracao_agrupamento.ipynb`
  (≈ 9–13 min). Funções: `codigo/scripts/mineracao_comum.py`. O notebook é
  gerado por `codigo/notebooks/geradores/gerar_001.py` (textos de leitura em
  `001_interp.json`, rótulos em `001_rotulos.json`); regerar sobrescreve as
  saídas. Kernel: Python 3.11 global (sklearn 1.9.0, pandas 3.0.3).
- **Saídas:** `data/intermediario/mineracao/001_*` (atribuições por
  conteúdo, métricas por k, perfis, exemplos, sensibilidade, cruzamentos);
  figuras em `docs/02-mineracao/figuras/001_*.png`.
- **Decisões:** 009 (representação e idioma), 010 (algoritmos e k), 011
  (avaliação separada e controles de dono).
- **Unidade:** conteúdo distinto (`file_sha`). Base: população principal ∩
  `rec_ingles` = 9.657; treino 7.725, avaliação separada 1.932 (semente 42,
  estratificada por `faixa_reuso`).

**Os grupos abaixo são rótulos descritivos provisórios, dados pelo Minerador
a partir de termos e exemplos. Não são taxonomia nem anotação validada.**

## Errata (2026-10-19, rodada 002)

Correções dos pontos menores e das frases apontadas no parecer 001
(`docs/03-avaliacao/001-parecer.md`). Nenhum número da rodada foi
recalculado; as marcas [E*] indicam onde o texto mudou.

| Marca | Onde | O que mudou | Origem |
| --- | --- | --- | --- |
| E1 | §3.1 | "0,0102" → "0,0101" | parecer, conferência |
| E2 | §3.1, §9 | H3 rebaixada para "confirmada em 13 de 14 configurações; limítrofe em A k = 25 (0,101)" | ponto 5 |
| E3 | §3.2, §3.5, §10 | Removidas as frações "4 de 8 em ES", "~18% fora de ES", "~25% sobre o agente" como achado; viram leitura provisória não validada | R3 |
| E4 | §3.4 | "próxima à de A" → "ainda acima de A (diferença 0,021)"; escolha de A declarada como fora do critério pré-registrado, apoiada em estabilidade e H4 | R1 |
| E5 | §4 | Diferença de 1,9 ponto vale só para donos vistos; donos novos: até 9,0 pontos | R4 |
| E6 | §5 | Uma linha sobre o TF-IDF não reajustado nos controles | ponto 9 |
| E7 | §6 | Frase sobre ICs corrigida (A06 também não se sobrepõe a A00, A02, A07) e marcada como descritiva | ponto 6 |
| — | `docs/01-dados/dicionario-mineracao-001_atribuicoes.md` | Dicionário de `001_atribuicoes.parquet` criado; `rotulo_A`/`rotulo_B` marcados como provisórios | ponto 8 |

Nos rótulos de `001_atribuicoes.parquet` e de `001_rotulos.json`, A00
continua escrito "Negócio, produto e pesquisa (fora de ES)": o arquivo não
foi regravado para não mudar uma entrada já avaliada. O sufixo "(fora de
ES)" é parte do rótulo provisório e não é julgamento validado (ver o
dicionário). A partir da rodada 002 os rótulos curtos não o usam.

## Resumo

| | Resultado | Limitação que o acompanha |
| --- | --- | --- |
| Representação | TF-IDF (1–2-gramas) sobre `texto_limpo`, só inglês; LSA-100 para K-Means | 13% da população (1.441) fica fora; bag-of-words não vê código nem negação |
| Abordagens | A = K-Means/LSA; B = NMF/TF-IDF | mesma representação nas duas |
| k | A: **8** (estab. 0,85; NPMI 0,204). B: **12** (estab. 0,66; NPMI 0,427) | limiares de regra convencionais; k = 8 é grosso |
| Concordância A × B | NMI 0,53, ARI 0,46; 7 de 8 grupos de A com correspondente em B | — |
| Partição recomendada | A, k = 8 (nenhum grupo dominado por dono) | desvio declarado do critério "maior coerência", que escolheria B (ver §3.4) |
| Generalização | silhueta e NPMI no conjunto separado dentro de ±0,013 do treino | separação por conteúdo, não por dono |
| Controle de donos/catálogos | ARI 0,58 (teto 3/dono) e 0,39 (sem catálogo/massivo); referência de acaso 0,91 | A02 e A07 dependem em parte de replicação |

## 1. Idioma da representação (pré-registrado)

- **Pergunta:** TF-IDF sobre a população inteira agrupa por tema ou por
  idioma?
- **Técnica:** o mesmo pipeline (TF-IDF, LSA-100, K-Means) sobre as 11.098,
  k = 10 e k = 20; fração de não inglês por grupo. Critério: algum grupo com
  ≥ 80% de não inglês → restringir a `rec_ingles`.
- **Encontrado:** k = 10: 2 grupos ≥ 80% não inglês (500 e 175 conteúdos,
  100% e 98,9%), com 673 dos 1.441 não ingleses. k = 20: 4 grupos (950 dos
  1.441). Os demais não ingleses ficam espalhados (ex.: um grupo de 1.192
  com 50,5% de não inglês em k = 10).
- **Decisão:** representação só em inglês (dec. 009). Não ingleses descritos
  à parte (§8).
- **Limitação:** nada aqui fala de skills em outras línguas. A pendência P2
  continua aberta; a escolha (b) exigiria embeddings multilíngues.

## 2. Representação

- TF-IDF ajustado só no treino: 40.000 termos (limite atingido), densidade
  0,0072. Termos acima de `max_df = 0,5` saem: `use` (90% dos documentos),
  `when` (86%), `skill` (63%), `user` (56%).
- LSA-100 explica 13,5% da variância do TF-IDF.
- **Referência nula de coerência:** 200 conjuntos de 10 termos sorteados
  por frequência documental: NPMI média −0,101, p95 0,065, máximo 0,103.

## 3. Comparação das abordagens e escolha de k

### 3.1 Varredura (treino, 7.725)

| k | A silhueta | A estab. | A NPMI | A grupos dono≥30% | B silhueta | B estab. | B NPMI | B tópicos dono≥30% |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 6 | 0,063 | 0,857 | 0,194 | 0 | 0,071 | 0,689 | 0,357 | 1 |
| **8** | 0,070 | **0,849** | **0,204** | 0 | 0,080 | 0,695 | 0,338 | 2 |
| 10 | 0,068 | 0,654 | 0,201 | 0 | 0,084 | 0,726 | 0,410 | 4 |
| **12** | 0,069 | 0,550 | 0,214 | 0 | 0,083 | **0,662** | **0,427** | 5 |
| 15 | 0,080 | 0,550 | 0,210 | 0 | 0,082 | 0,469 | 0,392 | 5 |
| 20 | 0,088 | 0,542 | 0,206 | 0 | 0,094 | 0,603 | 0,400 | 6 |
| 25 | 0,101 | 0,501 | 0,249 | 1 | 0,100 | 0,567 | 0,391 | 6 |

Arquivo: `data/intermediario/mineracao/001_metricas_por_k.csv`; figura
`docs/02-mineracao/figuras/001_metricas_por_k.png`. Todos os ajustes NMF
convergiram com `max_iter = 1000`.

- **Regra do plano:** A → k = 8 (k estáveis 6, 8, 10; k = 6 fica 0,0101
  abaixo do máximo [E1], fora da margem de empate por pouco: 6 e 8 são
  praticamente equivalentes). B → k = 12 (k estáveis 6, 8, 10, 12, 20).
- **Sensibilidade ao limiar:** com estabilidade ≥ 0,5, A iria para k = 25
  (NPMI 0,249). O resultado "k = 8" depende do limiar 0,6.
- **Silhueta** < 0,1 em 13 das 14 configurações; A com k = 25 fica em
  0,101, limítrofe [E2]. O texto é um contínuo (H3 confirmada em 13 de 14,
  limítrofe em A k = 25). Ela
  cresce com k e não indica k natural; não foi usada para escolher.

### 3.2 Grupos da abordagem A (k = 8)

| Grupo | Rótulo provisório | n treino | % | Donos | Maior dono (%) | Donos efetivos | % catálogo | % gerador em lote | NPMI |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A01 | Fluxo de trabalho do agente: planejar, executar, contexto | 1.705 | 22,1 | 1.447 | MikeCheng1208 (5,0) | 259 | 10,7 | 2,8 | 0,160 |
| A04 | Ferramentas, APIs, CLI e integrações | 1.427 | 18,5 | 976 | MikeCheng1208 (6,5) | 107 | 18,6 | 12,7 | 0,150 |
| A02 | Boas práticas, segurança e operação (genérico) | 1.136 | 14,7 | 515 | MikeCheng1208 (6,1) | 75 | 23,7 | 33,6 | 0,176 |
| A03 | Construção de código: linguagens, padrões, testes | 1.015 | 13,1 | 792 | MikeCheng1208 (9,1) | 87 | 20,0 | 2,9 | 0,163 |
| A00 | Negócio, produto e pesquisa (fora de ES) | 939 | 12,2 | 651 | MikeCheng1208 (6,0) | 149 | 19,2 | 12,1 | 0,156 |
| A05 | Versionamento: git, commits, PR, release | 562 | 7,3 | 491 | MikeCheng1208 (5,3) | 172 | 13,0 | 3,4 | 0,296 |
| A06 | UI e design visual | 489 | 6,3 | 417 | MikeCheng1208 (7,0) | 131 | 14,9 | 4,3 | 0,364 |
| A07 | Ciência de dados e domínios científicos | 452 | 5,9 | 249 | HolobiomicsLab (14,6) | 31 | 18,4 | 29,6 | 0,167 |

Termos característicos (TF-IDF médio dos membros):

- A01: read, file, agent, run, task, files, step, md, context, code, work, project
- A04: api, cli, search, url, run, json, file, server, check, default, id, command
- A02: security, practices, best practices, best, production, step, patterns, data, performance, documentation, validation
- A03: tests, code, patterns, test, api, testing, data, error, type, logic, functions, types
- A00: product, specific, data, research, content, analysis, step, time, questions, market, output, risk
- A05: commit, pr, branch, changes, git, commits, push, run, fix, github, release, files
- A06: color, visual, css, design, ui, layout, text, component, colors, px, html, elements
- A07: data, model, analysis, models, using, input, python, evaluation, training, dataset, based, output

Exemplos (6 por grupo, um por dono, mais próximos do centróide):
`data/intermediario/mineracao/001_exemplos_A.csv`. Perfis completos:
`001_perfil_grupos_A.csv`.

**O que significa em ES (leitura provisória do Minerador, não validada
[E3]).** Pelos termos e exemplos, alguns grupos lembram áreas de ES
(construção de código, versionamento, UI/front-end); A01 reúne o fluxo de
trabalho do agente (planejar, executar, revisar planos); A04 reúne
ferramentas e integrações ("como operar a ferramenta X"); A02 junta guias
genéricos de "boas práticas" com segurança e operação, com a maior presença
de geradores em lote (33,6%); A00 e A07 tratam de negócio/pesquisa e de
ciência de dados. Se cada grupo é ou não "de ES", e quantos são, é decisão
taxonômica da dupla (protocolo §6); nenhuma fração "em ES / fora de ES"
deve ser citada como achado. A01, A04 e A00 têm coerência só 0,01–0,02
acima de partições aleatórias de mesmo tamanho (parecer 001, R2): podem ser
grupos de forma, não de assunto.

**Explicações alternativas.** (i) Os grupos podem refletir *forma* e não
*assunto*: A01 e A04 reúnem muitos assuntos sob vocabulário de procedimento
("run", "file", "step"); suas NPMI (0,15–0,16) são as menores. (ii) A02 pode
ser um grupo de *estilo de gerador* (templates "best practices ... step
step"), não de tema. (iii) `MikeCheng1208` aparece como maior dono em 7 dos 8
grupos com 5–9%: espalhado, não formando grupo, mas seu vocabulário entra em
todos os centróides. Distinguir (i) e (ii) exige leitura humana com a
pergunta "o que esta skill ensina?".

### 3.3 Tópicos da abordagem B (NMF, k = 12)

| Tópico | Rótulo provisório | n (dominante) | Maior dono (%) | % gerador em lote | NPMI |
| --- | --- | --- | --- | --- | --- |
| B00 | Fluxo de trabalho do agente | 1.624 | MikeCheng1208 (3,6) | 2,8 | 0,174 |
| B03 | Negócio, produto, análise e pesquisa | 1.571 | MikeCheng1208 (6,2) | 19,0 | 0,166 |
| B04 | APIs, servidores, CLI e configuração | 1.438 | MikeCheng1208 (7,2) | 16,4 | 0,169 |
| B01 | Código e testes | 1.343 | MikeCheng1208 (9,7) | 4,2 | 0,194 |
| B10 | Versionamento | 712 | MikeCheng1208 (5,3) | 3,4 | 0,330 |
| B05 | UI e design visual | 670 | MikeCheng1208 (6,3) | 4,9 | 0,319 |
| B07 | Boas práticas genéricas (template) [dono] | 132 | Sandeeprdy1729 (32,6) | 67,4 | 0,249 |
| B11 | Skills importadas com nota de proveniência [dono] | 82 | diegosouzapw (32,9) | 65,9 | 0,701 |
| B02 | Template de um dono (scoring, rollback) [dono] | 51 | zwright8 (82,4) | 82,4 | 0,742 |
| B06 | Template em lote (Composio / Rube MCP) | 47 | ComeOnOliver (12,8) | 53,2 | 0,673 |
| B08 | Template de um dono (texto profissional) [dono] | 29 | Winbda (69,0) | 3,4 | 0,675 |
| B09 | Template de um dono (Membrane CLI) [dono] | 26 | membranedev (80,8) | 88,5 | 0,733 |

- 54,0% dos conteúdos têm o tópico dominante com menos da metade do peso
  total: a maioria das skills mistura temas. A atribuição rígida é uma
  simplificação.
- **H4 confirmada para B, refutada para A (k = 8).** A NMF isola templates
  como tópicos; o K-Means os absorve em grupos temáticos.

### 3.4 Concordância A × B e coerência sem templates

- NMI 0,530 / ARI 0,455 entre A (k = 8) e B (k = 12); 0,492 / 0,407 com B
  também em k = 8. **H2 confirmada** (NMI ≥ 0,4; 7 de 8 grupos de A com
  ≥ 50% num tópico de B: A06→B05 98%, A05→B10 96%, A00→B03 96%, A03→B01
  84%, A01→B00 76%, A07→B03 73%, A04→B04 66%). A exceção é A02 (32% no
  tópico mais comum, B04): o grupo menos definido por tema.
- **Pós-hoc, exploratório** (hipótese surgida ao ver a tabela da NMF): sem
  os 6 tópicos-template (maior dono ≥ 30% ou ≥ 50% de geradores; 4,8% dos
  conteúdos), a NPMI média de B cai de 0,427 para 0,225, ainda acima da de A
  (0,204; diferença 0,021, o dobro da margem de empate de 0,01 do plano)
  [E4]. A maior parte da vantagem de B vem dos templates (frases de
  boilerplate idênticas coocorrem sempre), mas o pós-hoc enfraquece o
  critério sem invertê-lo.
- **Decisão sobre a abordagem preferida:** o critério do plano (maior
  coerência) escolheria B, e continua escolhendo B sem os templates.
  Recomendo A como partição de referência e B como detector de templates.
  A escolha **não** segue o critério pré-registrado; apoia-se na
  estabilidade (0,85 contra 0,66) e na ausência de grupo dominado por dono
  (consequência de H4), ambas fixadas no plano (dec. 010; parecer 001, R1)
  [E4].

### 3.5 Visão fina (exploratória): A com k = 20

Estabilidade 0,54 (abaixo do limiar): fronteiras instáveis, uso só como
material de leitura. Arquivo: `001_visao_fina_A20.csv`.

| Grupo | Rótulo provisório | % treino | Grupo de k = 8 |
| --- | --- | --- | --- |
| F00 | APIs, autenticação e endpoints | 7,6 | A04 (85%) |
| F03 | Execução passo a passo e verificações (gates) | 7,3 | A01 (68%) |
| F08 | CLI, instalação, ambiente, build e deploy | 7,1 | A04 (68%) |
| F19 | Padrões de código, tipos e banco de dados | 6,4 | A03 (77%) |
| F07 | Planejamento, especificação e requisitos | 6,0 | A01 (81%) |
| F05 | Arquivos, sessão, memória e docs do projeto | 6,0 | A01 (60%) |
| F06 | Regras de conduta do agente (evidência, preferências) | 5,8 | A01 (68%) |
| F17 | Meta: agentes, skills e ferramentas de IA | 5,8 | A01 (39%) |
| F09 | Produto, cliente e pesquisa (fora de ES) | 5,1 | A00 (99%) |
| F11 | Boas práticas genéricas (templates em lote) | 5,0 | A02 (96%) |
| F12 | Conteúdo textual, documentos e pesquisa | 4,8 | A00 (50%) |
| F14 | Ciência de dados e ML | 4,5 | A07 (96%) |
| F04 | Segurança (auditoria, ameaças, controles) | 4,4 | A02 (89%) |
| F13 | Versionamento: git, commits, PR, release | 4,2 | A05 (99%) |
| F10 | UI e design visual | 4,1 | A06 (100%) |
| F15 | Revisão de código, depuração e correção de bugs | 4,0 | A05 (29%) |
| F16 | Finanças, mercado e jurídico (fora de ES) | 3,4 | A00 (77%) |
| F02 | Front-end React e componentes | 3,4 | A03 (70%) |
| F01 | Testes (unitários, mocks, cobertura) | 2,7 | A03 (76%) |
| F18 | Mídia: imagem, vídeo, áudio | 2,4 | A04 (53%) |

- Áreas de ES que só aparecem nesta granularidade: requisitos/especificação
  (6,0%), segurança (4,4%), revisão e depuração (4,0%), testes (2,7%).
- Segundo leitura provisória do Minerador, não validada [E3], os grupos
  F03, F05, F06 e F17 tratam do próprio agente (~25% do treino). Essa
  fração não é achado.
- **Ausências (achado provisório):** manutenção/refatoração, arquitetura e
  projeto, gestão de dependências, documentação como prática, desempenho e
  acessibilidade não formam grupo próprio. **Não prova ausência**: podem
  estar diluídas sob vocabulário de procedimento. Verificar por leitura ou
  por busca dirigida numa rodada do objetivo 2.

## 4. Avaliação no conjunto separado (uso único)

| Abordagem | Conjunto | Silhueta | NPMI média |
| --- | --- | --- | --- |
| A | treino | 0,070 | 0,204 |
| A | avaliação | 0,081 | 0,201 |
| B | treino | 0,083 | 0,427 |
| B | avaliação | 0,096 | 0,422 |

Maior diferença de proporção de grupo (A) entre treino e avaliação: 1,9
ponto percentual. Isso vale para donos já vistos no treino; entre os donos
do conjunto separado que não aparecem no treino (1.064 conteúdos) a maior
diferença é de 9,0 pontos (A02 14,7% → 5,7%; parecer 001, R4 e rodada 002)
[E5].

**Uso do conjunto separado.** O notebook foi executado três vezes (a
primeira gerou os números; as duas seguintes só acrescentaram rótulos,
textos de leitura, a análise pós-hoc §3.4, a visão fina §3.5 e formatação).
Nenhum parâmetro, k ou critério foi alterado depois de ver o conjunto
separado; os números das três execuções são idênticos (sementes fixas). Dentro do critério do plano (≤ 0,02 silhueta, ≤ 0,03
NPMI). **Limitação:** separação por conteúdo; megadonos estão dos dois lados,
então isto não mede generalização para donos novos (dec. 011).

## 5. Sensibilidade (A, k = 8; ARI nos 7.725 do treino)

| Variação | Docs no ajuste | ARI | NMI |
| --- | --- | --- | --- |
| Outra semente (0), tudo igual — referência de acaso | 7.725 | 0,910 | 0,899 |
| Teto de 3 conteúdos por dono (LSA + K-Means reajustados) | 5.749 | 0,576 | 0,626 |
| `rec_sem_catalogo_e_massivo` (LSA + K-Means reajustados) | 5.754 | 0,389 | 0,520 |
| Representação curta (`name` + `description`) | 7.725 | 0,057 | 0,131 |
| Trabalho anterior (K-Means k = 20, LSA-150) | 7.721 | 0,288 | 0,476 |

- **Vocabulário dos controles [E6]:** nos reajustes por teto por dono e
  sem catálogo, o TF-IDF continua sendo o do treino inteiro (que inclui
  catálogos e megadonos); só LSA e K-Means são reajustados. A ARI 0,39 é
  portanto um controle parcial do efeito de catálogo.
- **H5 sustentada** (ARI ≥ 0,3 nos dois controles), com perda real em
  relação ao acaso (0,91), maior sem catálogos e geradores.
- **Representação curta:** partição quase independente da principal. A
  descrição não substitui o corpo como entrada barata para o conjunto
  completo. Hipótese exploratória: a descrição diz *quando usar*, o corpo
  *como fazer*.
- **Trabalho anterior:** NMI 0,48 em granularidade diferente; ARI baixo é
  esperado quando os k diferem.

### 5.1 Proporção dos grupos por recorte (partição A aplicada aos 9.657)

| Grupo | Todos | Sem catálogo | Sem catálogo e massivo | Estrito spec | 1 por dono | Maior desvio |
| --- | --- | --- | --- | --- | --- | --- |
| A01 Fluxo do agente | 22,2 | 23,4 | 26,4 | 25,0 | 27,8 | 5,6 |
| A04 Ferramentas/APIs | 18,6 | 18,3 | 18,0 | 17,7 | 17,9 | 0,8 |
| A02 Boas práticas/segurança | 14,4 | 13,6 | 9,3 | 11,5 | 8,1 | 6,3 |
| A03 Construção de código | 13,5 | 13,3 | 14,9 | 14,8 | 15,1 | 1,6 |
| A00 Negócio/produto | 12,0 | 11,8 | 11,5 | 10,9 | 11,0 | 1,0 |
| A05 Versionamento | 7,2 | 7,4 | 8,3 | 8,3 | 8,9 | 1,7 |
| A06 UI | 6,3 | 6,6 | 7,3 | 6,8 | 7,5 | 1,2 |
| A07 Ciência de dados | 5,8 | 5,8 | 4,3 | 4,9 | 3,6 | 2,1 |

(n: 9.657 / 8.400 / 7.206 / 6.891 / 5.946.) A02 e A07 encolhem quando se
removem catálogos, geradores e megadonos; A01 cresce. **A proporção de A02
na população principal (14,4%) está inflada por replicação**; numa leitura
"uma skill por autor" seria ~8%.

## 6. Cruzamento com reuso e localização (objetivos 3/4, exploratório)

Base: 9.657 em inglês, partição A. Dois testes, Bonferroni (α = 0,025 cada).
Sem hipótese direcional pré-registrada.

| Teste | χ² | gl | p | V de Cramér |
| --- | --- | --- | --- | --- |
| grupo × reuso fora de catálogo (`n_donos_fora_catalogo ≥ 2`) | 35,2 | 7 | 1,0 × 10⁻⁵ | 0,06 |
| grupo × classe de localização | 435,2 | 14 | 4,7 × 10⁻⁸⁴ | 0,15 |

| Grupo | n | Reuso fora de catálogo (IC 95%) | % canonical | % other |
| --- | --- | --- | --- | --- |
| A06 UI | 613 | 11,4% (9,1–14,2) | 16,6 | 23,8 |
| A03 Código | 1.306 | 8,3% (6,9–9,9) | 17,7 | 21,2 |
| A04 Ferramentas | 1.794 | 8,0% (6,9–9,4) | 10,9 | 31,3 |
| A02 Boas práticas | 1.386 | 7,3% (6,0–8,8) | 8,4 | 42,5 |
| A00 Negócio | 1.156 | 6,8% (5,5–8,4) | 11,3 | 34,2 |
| A07 Ciência de dados | 556 | 5,8% (4,1–8,0) | 10,4 | 38,7 |
| A01 Fluxo do agente | 2.146 | 5,5% (4,6–6,5) | 15,9 | 19,2 |
| A05 Versionamento | 700 | 5,4% (4,0–7,4) | 24,7 | 18,3 |

- Associações significativas, efeitos pequenos (V 0,06 e 0,15). Taxa global
  de reuso 7,1%. Pelos ICs de Wilson, A06 (9,1–14,2) não se sobrepõe a A01,
  A05, A00, A02 e A07; os demais se sobrepõem. São 28 comparações
  informais, sem correção: leitura descritiva [E7]. O teste com hipótese
  declarada está na rodada 002.
- **Leitura possível, a testar numa rodada do objetivo 3:** versionamento e
  fluxo do agente parecem mais ligados ao projeto (mais em pasta canônica do
  repositório, menos copiados), UI mais transferível.
- **Explicações alternativas:** (i) popularidade — UI pode ser copiada por
  vir de poucos repositórios populares (controlar por
  `max_stars_entre_repos`); (ii) pasta canônica pode refletir a ferramenta
  usada (Claude Code) e não especificidade; (iii) reuso é raro (7%): poucos
  templates copiados movem a taxa de um grupo. Nada aqui é confirmatório.

## 7. Comparações múltiplas

Testes de hipótese formais nesta rodada: 2 (§6), com Bonferroni. As demais
comparações (H1–H5) são critérios descritivos fixados no plano (limiares de
NPMI, NMI, ARI), não testes de significância; a varredura de 7 k × 2
abordagens é reportada inteira (§3.1). A análise pós-hoc (§3.4) e a visão
fina (§3.5) estão marcadas como exploratórias.

## 8. Fora da representação e amostra de anotação

- **Não ingleses:** 1.441 conteúdos, 967 donos; os 10 maiores donos somam
  311 (21,6%). zh 627, ja 177, de 174, ko 130, pt 103, es 62, fr 49.
  Sem grupo nesta rodada (`conjunto = fora_nao_ingles` nas atribuições).
- **Amostra de anotação (200 selecionados):** todos em inglês, todos os 8
  grupos de A representados: A01 46, A04 34, A02 33, A00 26, A03 25, A06
  16, A05 11, A07 9. A amostra é estratificada por reuso, então essas
  contagens não são proporções da população. Com 9–11 itens, A05 e A07
  terão pouca leitura humana se a dupla quiser validar grupo a grupo.

## 8b. Limitações gerais da rodada

- Uma só família de representação (frequência de termos). A concordância
  A × B não testa se outra representação (embeddings) encontraria os mesmos
  temas.
- Rótulos provisórios atribuídos por um único leitor (o Minerador), a partir
  de 12 termos e 6 exemplos por grupo; sem concordância.
- Atribuição rígida, quando 54% das skills são mistas na NMF.
- Amostra = 0,69% dos conteúdos, sorteada por hash; proporções por conteúdo
  generalizam. O erro amostral das proporções é pequeno (IC 95% de ±0,5
  ponto para um grupo de 6% com n = 9.657); a incerteza maior vem da
  instabilidade do modelo e dos recortes (§5, até 6 pontos em A02).
- Metadados de dono, catálogo e localização são do representante (dec. 001).

## 9. Hipóteses

| | Resultado |
| --- | --- |
| H1 coerência > acaso | confirmada (A 0,204, B 0,427 vs p95 nulo 0,065) |
| H2 temas independem do algoritmo | confirmada (NMI 0,53; 7/8) |
| H3 contínuo (silhueta < 0,1) | confirmada em 13 de 14 configurações; limítrofe em A k = 25 (0,101) [E2] |
| H4 grupos dominados por dono | refutada para A (k = 8), confirmada para B |
| H5 estrutura sobrevive a controles | sustentada (ARI 0,58 e 0,39) |
| H6 reuso varia entre grupos (exploratória) | p = 1,0 × 10⁻⁵, V = 0,06 |

## 10. O que isto permite e não permite afirmar

**Permite:** numa representação por frequência de termos, as skills em
inglês se organizam em ~8 grupos amplos, estáveis e reproduzidos por dois
algoritmos, um deles (A02) sustentado em parte por geradores. Quais desses
grupos são "de ES" não é afirmado aqui (leitura provisória, não validada;
nenhuma fração "em ES / fora de ES" é achado [E3]). A estrutura se mantém em conteúdo não visto e sob controle de
donos e catálogos, com perdas localizadas (A02, A07). A NMF serve como
detector de templates.

**Não permite:** dizer quais são os tipos de conhecimento de ES (decisão da
dupla, por leitura e concordância); estender a outros idiomas; afirmar
causalidade entre tema e reuso; afirmar ausência de áreas de ES (diluição
possível); afirmar que os grupos são de *assunto* e não de *forma* do texto.

## 11. Para a próxima iteração ou rodada

- Leitura dos exemplos de `001_exemplos_A.csv` e da visão fina pela dupla,
  como insumo do esquema de codificação (P5 em `PENDENCIAS_HUMANAS.md`).
- Se o Avaliador pedir: comparação com uma segunda família de representação
  (embeddings), que exige instalar pacote (decisão registrada).
- Objetivo 3 em rodada própria, com hipótese direcional e controle por
  popularidade (`max_stars_entre_repos`).
- Objetivo 2 (atividades) com busca dirigida de termos para checar as
  ausências da §3.5.
