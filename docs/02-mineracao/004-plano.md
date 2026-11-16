# 004 — Plano: contextos, áreas do SWEBOK, concentração do reuso e texto × reuso

- **Data:** 2026-10-31. Escrito antes de executar qualquer cruzamento desta
  rodada. Antes do plano só foram vistos: (i) as contagens marginais das
  colunas de contexto (`faixa_reuso` × `rep_repo_catalogo_nomeado` ×
  `rep_repo_gerador_massivo`), para definir categorias disjuntas; (ii) a
  distribuição marginal de `n_donos_fora_catalogo` e os 25 conteúdos mais
  copiados (nome e dono); (iii) 15 descrições sorteadas, para calibrar o
  formato do texto. Nada sobre áreas de ES foi medido antes de o dicionário
  ser congelado.
- **Agente:** Minerador
- **Contexto:** a dupla reorientou o trabalho para as perguntas do artigo do
  MSR 2027 Mining Challenge (GitSkills). Quatro perguntas de pesquisa (RQ),
  ligadas aos objetivos de mineração:

| RQ | Desafio | Objetivo de mineração | Iteração |
| --- | --- | --- | --- |
| RQ1 grupo × contexto de origem | 1b | 1 e 2 (com contexto) | 1 |
| RQ2 presença e ausência de áreas do SWEBOK | 1b | 1 e 2 (lacuna da síntese final) | 1 |
| RQ3 concentração do reuso | 3a | 3 | 1 |
| RQ4 características do texto × reuso | 4c, 2b, 5c | 4 (e 3) | 1 |

  Os objetivos 1–4 foram aceitos na primeira fase (síntese final). Esta é a
  iteração 1 **destas perguntas**; não é revisão das rodadas 001–003.
- **Escopo (dec. 012):** só inglês (`rec_ingles`, 9.657 conteúdos);
  partição K-Means k = 8 da rodada 001 sem reagrupamento; sem anotação, sem
  classificador, sem embeddings. Reuso = `n_donos_fora_catalogo` /
  `faixa_reuso`.
- **Nomes dos grupos:** os definitivos da ficha `nomeacao-grupos.md`
  (concluída pela dupla em 2026-10-31), com a coluna "Área de ES" da ficha.
  Esta rodada não reclassifica grupos.
- **Fora de escopo (declarado):** desafios temporais (1a, 1c, 2a, 5a),
  autoria por agentes e genealogia/supply chain (3b, 3c, 5b). O histórico
  de commits existe para 23% dos conteúdos e é enviesado para `canonical`
  (handoff §5). Entram só como limitação.
- **Notebook:** `codigo/notebooks/004_contextos_areas_reuso.ipynb`, gerado
  por `codigo/notebooks/geradores/gerar_004.py`.
- **Controles habituais:** 1 conteúdo por dono (200 sorteios, semente 42,
  mesmo mecanismo da dec. 013); `rec_estrito_spec`; exclusão de
  `so_catalogo`. **R9:** nenhuma análise desta rodada usa `location_class`
  do representante cruzada com reuso.

## Ressalvas herdadas

R1–R12 (síntese final). As mais relevantes: R2 (A00, A01, A04 podem ser
grupos de forma); R4 (proporções com faixa por conteúdo ↔ 1 por dono); R6
(conteúdos do mesmo dono não independentes); R7 (sem controle de
popularidade); R9 (representante); lição 3 (com n ≈ 9.600 o p não
discrimina; o critério é o efeito).

## Critério comum de relação

Igual à rodada 003 (dec. 014): **relação** = V de Cramér ou |ρ| ≥ 0,10
**e** Holm < 0,05; **robusta** se passa o critério em ≥ 80% dos 200
sorteios de 1 por dono. A correção de Holm é feita **por RQ** (famílias
separadas, declaradas abaixo). Abaixo de 0,10 = "abaixo do limiar", não
"sem relação" (lição 3). Para tabelas 2 × 2 com reuso (taxa base ≈ 8%),
o V pode ficar abaixo de 0,10 mesmo com razões de taxa grandes; por isso a
razão de taxas também é relatada, mas não muda a classificação.

## RQ1 — Grupo k = 8 × contexto de origem

- **Pergunta:** a mistura de grupos difere entre conteúdo de projetos,
  conteúdo de catálogos e conteúdo gerado em lote?
- **Contexto (categorias disjuntas, nível do conteúdo):**
  1. `catalogo` = `faixa_reuso == so_catalogo` (só existe em catálogos;
     1.257). Subdivisão descritiva pelo representante:
     `catalogo_nomeado` (`rep_repo_catalogo_nomeado`) vs. `catalogo_volume`
     (replicador massivo).
  2. `gerador` = `rep_repo_gerador_massivo` e não `catalogo` (1.144).
  3. `projeto_1dono` = demais com `faixa_reuso == 1_dono`.
  4. `projeto_2mais` = demais com 2+ donos fora de catálogo.

  Justificativa (dec. 018): `so_catalogo` é atributo do conteúdo (todas as
  ocorrências), enquanto `rep_repo_*` é do representante; usar o
  representante para "catálogo" puxaria 97 conteúdos que também existem em
  projetos.
- **Técnica:** tabela grupo × contexto com % por coluna (composição de cada
  contexto) e % por linha; χ² 8 × 4, V, resíduos ajustados (corte
  Bonferroni pelo nº de células). Faixa: por conteúdo ↔ 1 por dono.
  Sensibilidade: `rec_estrito_spec`.
- **Hipótese H1 (parcialmente conhecida, não confirmatória):** a composição
  difere entre contextos (V ≥ 0,10), com geradores concentrados em A02 e A07
  (já visto na 003: 33% e 30% de gerador) e catálogo com menos A01 (visto
  na 002). O que é novo é a leitura conjunta e o efeito da ponderação.
- **Refuta:** V < 0,10 na base, ou V < 0,10 em < 80% dos sorteios de 1 por
  dono. Esperado: o V cai com 1 por dono, porque geradores e catálogos são
  poucos donos.
- **Família de Holm:** 2 testes (base e estrito).

## RQ2 — Presença e ausência de áreas do SWEBOK v4

- **Pergunta:** quais áreas de conhecimento do SWEBOK v4 aparecem nas
  skills, e quais quase não aparecem?
- **Dicionário (dec. 017):** `docs/01-dados/dicionario-areas-swebok.csv`,
  congelado antes da primeira contagem (versão 1). 14 áreas do SWEBOK v4
  (requisitos, arquitetura, design, construção, testes, operações,
  manutenção, gerência de configuração, gerência de engenharia, processo,
  modelos e métodos, qualidade, segurança, prática profissional) e 2
  categorias de contraste fora de ES (operação do agente; domínios fora de
  software). Economia de ES e os três fundamentos ficam fora (justificado
  na dec. 017). Cada termo é `especifico` ou `ambiguo`; design tem uma
  subárea `interface` (UI/UX/acessibilidade) relatada à parte.
- **Texto:** `name + description + corpo`, sem blocos de código cercados,
  URLs e tags HTML; código em linha mantido sem as crases; minúsculas;
  todo caractere fora de `[a-z0-9+#]` vira espaço. Casamento com fronteira
  de palavra.
- **Medidas por skill e área:** nº de ocorrências e nº de termos distintos.
  - **menção:** ≥ 1 ocorrência de termo específico (medida principal);
  - **foco:** ≥ 3 ocorrências de ≥ 2 termos específicos distintos (limiar
    exigente);
  - **teto:** ≥ 1 ocorrência contando também os termos ambíguos (limite
    superior).
- **Abordagem 1 (texto completo):** cobertura = fração de skills com
  menção / foco / teto, por conteúdo e 1 por dono (média e IC 2,5–97,5% dos
  sorteios). Sensibilidades: sem `so_catalogo`; `rec_estrito_spec`; por
  quartil de tamanho (texto longo menciona mais áreas).
- **Abordagem 2 (só `name` + `description`):** mesma regra de menção,
  aplicada só ao front matter. É o texto que o agente usa para decidir se
  carrega a skill, e é independente do corpo.
- **Concordância entre abordagens:** (i) ρ de Spearman entre as coberturas
  das 16 categorias nas duas abordagens; (ii) por área, κ de Cohen entre
  "menção no corpo (sem nome/descrição)" e "menção no nome/descrição",
  por skill. **H2c:** ρ ≥ 0,70. Refuta: ρ < 0,50.
- **Área × grupo:** cobertura (menção) por grupo, razão com a cobertura
  geral (lift); V de Cramér 2 × 8 por categoria. Família de Holm: 16
  testes. Robustez: 1 por dono.
- **H2a (validade convergente do dicionário):** a área com maior lift em
  cada grupo bate com a "Área de ES" que a dupla atribuiu: gerência de
  configuração → A05; segurança → A02; testes e construção → A03; design
  (interface) → A06; operação do agente → A01; domínios fora de software →
  A00. Refuta: o grupo mapeado não tem o maior lift da área em ≥ 3 desses
  6 casos.
- **H2b (expectativa prévia, da síntese final):** manutenção, arquitetura,
  modelos e métodos, processo, gerência de engenharia e requisitos ficam
  entre as áreas de menor cobertura; gerência de configuração, testes e
  construção entre as maiores. Refuta: ≥ 3 das 6 primeiras fora das 6
  menores na abordagem 1.
- **Critério de ausência (declarado antes):** uma área do SWEBOK é
  "**pouco representada**" se (i) menção na abordagem 1 < 10% por conteúdo
  **e** com 1 por dono, **e** (ii) está entre as 4 menores coberturas das
  14 áreas na abordagem 2. É "**quase ausente**" se, além disso, o **teto**
  (com ambíguos) < 10% e a menção na abordagem 2 < 1%. Uma área que não
  cumprir (i) e (ii) nas duas abordagens não é chamada de ausente. Áreas
  com precisão estimada < 50% na checagem (abaixo) ficam sem conclusão.
- **Checagem manual da precisão:** 8 trechos por categoria (±80
  caracteres em torno do termo; 1 por dono, semente 42; só menções de
  termos específicos), salvos em CSV e lidos pelo Minerador (um leitor, sem
  validação). Precisão = trechos em que o termo se refere à área. Se um
  termo tiver precisão claramente baixa, ele é rebaixado a `ambiguo` numa
  **versão 2** do dicionário, relatada como sensibilidade pós-hoc; a
  versão 1 continua sendo a principal.

## RQ3 — Concentração do reuso

- **Pergunta:** o reuso entre projetos está concentrado em poucos
  conteúdos?
- **Base:** `rec_ingles` sem `so_catalogo` (8.400). Medida principal:
  `n_donos_fora_catalogo`; "cópias excedentes" = `n_donos_fora_catalogo − 1`
  (donos além do primeiro). Sensibilidade: `n_ocorrencias` (todas as
  ocorrências, inclui catálogos) na base `rec_ingles` inteira, e
  `pop_principal` (todos os idiomas).
- **Técnica:** curva de Lorenz e Gini; fatia das cópias excedentes no top
  1% e top 10% dos conteúdos; os 20 conteúdos mais copiados com grupo,
  scripts, gerador, tópico NMF de template (rodada 001) e descrição.
- **H3 (descritiva, parcialmente vista):** Gini das cópias excedentes
  ≥ 0,80 e top 1% com ≥ 30% delas. Já se sabe que 91,8% têm 1 dono; o que
  se mede é a forma da cauda. Refuta: Gini < 0,60 ou top 1% < 15%.
- **Contexto, sem refazer:** grupo × reuso da rodada 002 (V 0,068; A01
  sub-representado em 2+ donos; A06 frágil) é citado como está.
- **Limitação prevista:** a amostra é por conteúdo; a distribuição de
  cópias por conteúdo generaliza, mas o top 20 da amostra não é o top 20 do
  conjunto completo.
- **Sem teste de hipótese** (descritivo); nenhuma família de Holm.

## RQ4 — Características do texto × reuso

- **Base:** `rec_ingles` sem os 10 sem composição de pasta (9.647, como na
  003). Reuso: 1 dono vs. 2+ donos, sem `so_catalogo` (8.390); para ρ,
  `n_donos_fora_catalogo`.
- **Atributos (dec. 019):**
  - (a) `description`: `desc_palavras` (contagem); `gatilho` (regex
    `use (this skill|this|it)? when|whenever|if`, `use this skill`,
    `when (the)? user`, `trigger(s|ed)`, `invoke(d)? when`,
    `activate(s|d)? when`); `forma_inicio` (primeira palavra:
    `imperativo` se está numa lista de verbos na forma base;
    `terceira_pessoa` se é verbo da lista + s/es; `outro`); `ferramenta_desc`
    (menciona tecnologia nomeada de uma lista fixa).
  - (b) `agente_corpo`, `agente_desc`: menciona agente ou ferramenta de IA
    específica (Claude/Claude Code/Anthropic, Cursor, Codex, Copilot,
    Gemini, Windsurf, Cline/Roo, Aider, OpenCode, Kiro). No corpo **com**
    blocos de código (caminhos como `.claude/skills/` contam); "Cursor"
    só com maiúscula ou em `.cursor`/`cursorrules`, porque "cursor" é
    palavra comum. Também: nº de agentes distintos (≥ 2 = texto que se
    declara portável).
  - (c) `has_scripts` (retomado da 003 sem refazer o par; acrescenta só a
    fração com scripts entre os mais copiados: top 1%, top 10%, 5+ donos,
    2+ donos, contra a base).
- **Testes (família de Holm de RQ4):** reuso × {desc_palavras (ρ),
  gatilho, forma_inicio, ferramenta_desc, agente_corpo, agente_desc}
  (6) e grupo × os mesmos 6 (V; `desc_palavras` em quartis) = 12 testes.
- **H4a:** descrições com gatilho são mais copiadas (o formato recomendado
  pela especificação indica autor experiente ou ferramenta oficial).
  Refuta: V < 0,10 ou não robusto.
- **H4b:** texto que menciona agente específico é **menos** copiado
  (portabilidade). Refuta: V < 0,10, ou sinal oposto.
- **H4c:** `has_scripts` não distingue os mais copiados (esperado pela
  003, ρ +0,02): a fração com scripts no top 10% fica a ±5 pontos da base.
  Refuta: diferença > 5 pontos que se mantém com 1 por dono.
- **Expectativa sobre os grupos:** atributos de forma da descrição
  diferem entre grupos (V ≥ 0,10), em especial menção a agente em A01.
  Exploratória.

## O que não será feito

Nada temporal; nada com autoria por agentes; nenhum reagrupamento; nenhum
modelo supervisionado; nenhum uso de `location_class` do representante
cruzado com reuso; nada no conjunto completo.
