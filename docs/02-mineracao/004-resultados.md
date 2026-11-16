# 004 — Resultados: contextos, áreas do SWEBOK, concentração do reuso e texto × reuso

- **Data:** 2026-10-31 · **Agente:** Minerador
- **Perguntas e objetivos:** RQ1 (desafio 1b; objetivos 1–2 com contexto),
  RQ2 (1b; objetivos 1–2, lacuna da síntese final), RQ3 (3a; objetivo 3),
  RQ4 (4c, 2b, 5c; objetivo 4). **Iteração 1** para as quatro perguntas.
- **Plano:** `docs/02-mineracao/004-plano.md`, escrito antes da execução.
- **Notebook:** `codigo/notebooks/004_contextos_areas_reuso.ipynb`, gerado por
  `codigo/notebooks/geradores/gerar_004.py`; funções de texto em
  `codigo/scripts/texto_areas.py`. Cerca de 12 min.
  - Execuções: duas completas. A 1.ª produziu todos os números. A 2.ª
    acrescentou (a) a seção de precisão e o dicionário versão 2, previstos no
    plano mas que dependem da leitura dos trechos da 1.ª; (b) duas linhas
    pós-hoc em RQ3 (concentração só entre os copiados; nº de conteúdos que
    somam 50% e 80% das cópias); (c) correções de rótulo (mediana de
    `desc_palavras` com 1 por dono; aviso sobre o "top 10%" degenerado). Os
    números da 1.ª não mudaram (conferido: trechos idênticos, assert no
    notebook).
- **Saídas:** `data/intermediario/mineracao/004_*` (dicionário em
  `docs/01-dados/dicionario-mineracao-004.md`); dicionário de termos em
  `docs/01-dados/dicionario-areas-swebok.csv`.
- **Figuras:** `docs/02-mineracao/figuras/004_cobertura_areas.png`,
  `004_area_grupo.png`, `004_lorenz_reuso.png`.
- **Decisões:** 012–014 (herdadas), **017** (dicionário SWEBOK), **018**
  (contexto de origem e concentração), **019** (atributos da descrição e
  menção a agentes).
- **Base:** população principal ∩ `rec_ingles` = 9.657 conteúdos, 5.946
  donos. Unidade: conteúdo distinto. Partição K-Means k = 8 da rodada 001,
  sem reagrupamento.
- **Nomes dos grupos:** os definitivos da dupla (`nomeacao-grupos.md`,
  concluída em 2026-10-31), que coincidem com os provisórios. A coluna
  "Área de ES" é a da ficha. Nenhum grupo foi reclassificado.

**Fora de escopo (limitação, não análise).** Desafios temporais (1a, 1c, 2a,
5a), autoria por agentes e genealogia/supply chain (3b, 3c, 5b): o histórico
de commits existe para 23% dos conteúdos e é quase todo de representantes
`canonical` (99,6% contra ~11% nas outras classes), então qualquer análise
temporal estaria enviesada pela regra do representante (R9).

**Ressalvas herdadas que pesam aqui:** R2 (A00, A01, A04 podem ser grupos de
forma), R4 (proporções com faixa por conteúdo ↔ 1 por dono), R6 (conteúdos
do mesmo dono não independentes), R7 (sem controle de popularidade), R9
(nada aqui usa `location_class`), lição 3 (com n ≈ 9.600 o critério é o
efeito, não o p).

## Resumo

| RQ | Resultado | Limitação no mesmo lugar |
| --- | --- | --- |
| RQ1 grupo × contexto | Relação na base (V 0,216), **não robusta**: com 1 por dono V 0,104 e passa em 74% dos sorteios (< 80%). Geradores em lote são 40% A02 e 15% A07 e quase não têm A01 (5%); catálogos têm menos A01 (14,5%) que projetos de 1 dono (27,2%) | geradores são 62 donos e catálogos 81; com 1 por dono cada contexto vira ~60–70 conteúdos e as faixas ficam largas (A02 em gerador: 30,5–46,7%) |
| RQ2 presença | Áreas com mais menção: gerência de configuração 29,6%, construção 29,2%, operações 28,4%, testes 25,9%, segurança 22,2%. Operação do agente (fora de ES) 38,1%. 21,5% das skills não mencionam nenhuma área do SWEBOK; 58,7% não têm nenhuma em foco | dicionário escrito e checado por um leitor; precisão estimada em 8 trechos por categoria (IC largos); recall desconhecido |
| RQ2 ausências | **Pouco representadas** pelo critério do plano, nas duas versões do dicionário: modelos e métodos (3,7%), processo (5,2%), prática profissional (7,3%) e gerência de engenharia (6,7%; **sem conclusão** formal porque a precisão estimada é 37,5%). Requisitos (6,6%) fica fora do critério por uma posição na abordagem 2. **Nenhuma área "quase ausente"**: o teto com termos ambíguos fica ≥ 13% em todas | "pouco representada **pelos termos do dicionário**"; textos longos mencionam 2–6× mais áreas |
| RQ2 concordância | Ranking das áreas quase igual nas duas abordagens (ρ 0,93; 0,96 com 1 por dono); por skill, corpo e descrição concordam pouco (κ 0,18–0,37) | a descrição tem mediana de 34 palavras; concordância de ranking não é concordância de classificação |
| RQ2 × grupo | 16 de 17 categorias se relacionam com o grupo (V 0,13–0,45, robustas); só modelos e métodos fica em 0,099. A área de maior lift bate com a "Área de ES" da dupla em 7 de 7 casos. Requisitos, processo, arquitetura e modelos têm o maior lift em A01 (fluxo de trabalho do agente) | a convergência é em parte circular: termos como `git`/`commit` estão nos dois lados |
| RQ3 concentração | 8,2% dos conteúdos têm cópia em outro dono. Gini das cópias excedentes 0,97; o top 1% (84 conteúdos, ≥ 11 donos) tem 59% das cópias; 55 conteúdos (0,65%) têm metade. Só entre os copiados, Gini 0,65. Os 20 mais copiados estão todos em algum catálogo, nenhum é de gerador, 3 têm scripts | amostra de 0,69%: a forma da distribuição generaliza, o top 20 não; replicação por instaladores de pacotes não descartada |
| RQ4 texto × reuso | Nenhum atributo do texto passa o limiar com reuso: gatilho (V 0,003), forma da 1.ª palavra (0,023), palavras da descrição (ρ −0,008), ferramenta nomeada (0,047; 10,2% vs 7,4% de 2+ donos), menção a agente no corpo (0,012) e na descrição (0,008). **H4a e H4b refutadas** | V ≥ 0,10 é exigente com taxa base de 8%; "abaixo do limiar" ≠ "sem relação" |
| RQ4 texto × grupo | Ferramenta nomeada (V 0,28), menção a agente no corpo (0,26) e na descrição (0,16) e tamanho da descrição (0,12) diferem entre grupos (robustos). A01 menciona agente em 43% | menção a "Claude" (21%) pode ser instrução de instalação |
| RQ4 scripts | % com scripts: base 10,9%, 2+ donos 12,4%, 5+ 13,6%, top 1% 17,9% (15 de 84; IC 11–27%). Com 1 por dono, top 1% 22,1% (n 59) | o "top 10%" do plano é degenerado (só 8,2% têm cópia); top 1% é n pequeno |

## 1. RQ1 — Grupo × contexto de origem

- **Pergunta:** a mistura de grupos difere entre conteúdo de projetos, de
  catálogos e de geradores em lote?
- **Técnica:** contexto com 4 categorias disjuntas no nível do conteúdo
  (dec. 018); χ² 8 × 4, V, resíduos ajustados (corte de Bonferroni sobre 32
  células, |r| > 3,2); 1 por dono (200 sorteios, semente 42); estrito.
  Família de Holm: 2 testes.

| Contexto | Conteúdos | Donos | Conteúdos com 1 por dono (média) |
| --- | --- | --- | --- |
| `projeto_1dono` | 6.575 | 5.366 | 5.310 |
| `projeto_2mais` | 681 | 553 | 506 |
| `gerador` | 1.144 | 62 | 60 |
| `catalogo` (560 nomeado, 697 por volume) | 1.257 | 81 | 69 |

**Testes** (`004_rq1_testes.csv`): base χ² = 1.348,5, gl 21, p (Holm)
2 × 10⁻²⁷², **V = 0,216**, menor esperado 39,2. Estrito (6.891): V = 0,193.
Com 1 por dono: V mediana **0,104** [0,093; 0,114], passa o critério em
**74%** dos sorteios.

**Composição de cada contexto** (% da coluna; por conteúdo ↔ 1 por dono; r
= resíduo ajustado na base quando passa o corte):

| Grupo | Área de ES (ficha) | projeto 1 dono | projeto 2+ donos | gerador | catálogo |
| --- | --- | --- | --- | --- | --- |
| A00 Negócio, produto e pesquisa | Fora de ES | 11,6 ↔ 11,0 | 11,6 ↔ 11,0 | 12,8 ↔ 20,2 | 13,4 ↔ 15,5 |
| A01 Fluxo de trabalho do agente | N/A (operação do agente) | 27,2 ↔ 29,2 (r +17,1) | 17,2 ↔ 19,7 (r −3,3) | 5,2 ↔ 5,8 (r −14,7) | 14,5 ↔ 15,7 (r −7,1) |
| A02 Boas práticas, segurança e operação | Prática profissional + Segurança | 8,9 ↔ 7,2 (r −22,3) | 14,5 ↔ 11,6 | 39,9 ↔ 38,9 (r +26,2) | 19,6 ↔ 25,6 (r +5,7) |
| A03 Construção de código e testes | Construção, Testes, Qualidade | 14,8 ↔ 15,1 (r +5,2) | 15,7 ↔ 17,3 | 3,2 ↔ 4,4 (r −10,8) | 15,2 ↔ 10,3 |
| A04 Ferramentas, APIs, CLI | Fora de ES (ferramentas) | 17,8 ↔ 17,6 | 20,7 ↔ 19,7 | 19,7 ↔ 14,7 | 20,6 ↔ 19,9 |
| A05 Versionamento (git, PR, release) | Gerência de configuração | 8,5 ↔ 9,4 (r +6,9) | 5,6 ↔ 6,0 | 2,3 ↔ 3,8 (r −6,9) | 6,1 ↔ 2,4 |
| A06 UI e design visual | Design de software | 7,0 ↔ 7,2 (r +3,5) | 10,3 ↔ 10,4 (r +4,4) | 2,3 ↔ 2,8 (r −6,0) | 4,8 ↔ 2,5 |
| A07 Ciência de dados e domínios científicos | Fora de ES (domínio científico) | 4,3 ↔ 3,5 (r −8,7) | 4,4 ↔ 4,2 | 14,6 ↔ 9,4 (r +13,7) | 5,8 ↔ 8,1 |

- **Encontrado:**
  - Geradores em lote produzem sobretudo A02 (40% nas duas ponderações) e
    A07, e quase nada de A01, A03, A05 e A06. Com 1 por dono a composição
    do gerador se mantém (A02 38,9%, faixa 30,5–46,7%), então não é só
    efeito de um megadono.
  - Catálogos têm a mesma ordem de grandeza que projetos para A00, A03 e
    A04, mas menos A01 (14,5% contra 27,2%) e mais A02 (19,6%). Catálogos
    nomeados e por volume têm composição quase igual (diferença ≤ 1,9
    ponto por grupo).
  - Entre projetos, a diferença 1 dono × 2+ donos repete a rodada 002 (A01
    menor, A06 maior em 2+).
  - **De onde vem cada grupo (% por linha):** 32,9% de A02 e 30,0% de A07
    vêm de geradores, contra 2,8% de A01 e A03. Com 1 por dono, os
    geradores contribuem com ≤ 4,8% de qualquer grupo.
- **Não encontrado:** relação robusta. O V cai à metade com 1 por dono e
  fica na fronteira (74% dos sorteios).
- **Hipótese H1:** sustentada na base, **não robusta** pelo critério da
  dec. 014. O resultado era parcialmente conhecido (rodadas 002 e 003), e
  não é confirmatório.
- **Explicações alternativas:** (a) geradores e catálogos são poucos donos
  (62 e 81); a diferença de composição pode ser estilo de 5–10 donos e não
  de "contexto"; (b) a sinalização de catálogo é heurística (dec. 004);
  (c) A02 e A07 têm muitos geradores por construção da partição (geradores
  de template formam grupos homogêneos, rodada 001). Distinguir (a) de um
  efeito de contexto exigiria mais donos de cada tipo, o que só o conjunto
  completo daria.
- **Permite afirmar:** "conteúdo gerado em lote concentra-se em boas
  práticas/segurança e ciência de dados, e quase não descreve fluxo de
  trabalho do agente; conteúdo que só existe em catálogos também tem menos
  fluxo do agente". Sempre com o número de donos ao lado.
- **Não permite:** dizer que o contexto *determina* o tipo de skill, nem
  usar o V da base como tamanho de efeito sem a ponderação.

## 2. RQ2 — Presença e ausência de áreas do SWEBOK v4

- **Pergunta:** quais áreas do SWEBOK aparecem nas skills, e quais quase não
  aparecem?
- **Técnica:** dicionário de termos (dec. 017; 111 linhas de padrões, 16
  categorias), casado no texto normalizado. Abordagem 1 = texto completo
  (mediana 531 palavras); abordagem 2 = só `name` + `description` (mediana
  34 palavras). Medidas: menção, foco (≥ 3 ocorrências de ≥ 2 termos), teto
  (com ambíguos). Família de Holm de área × grupo: 17 testes.

### 2.1 Cobertura

`004_rq2_cobertura.csv`; figura `004_cobertura_areas.png`. "1/dono" = média de
200 sorteios (os IC 95% têm amplitude ≤ 0,6 ponto e não são repetidos).

| Área | Menção | 1/dono | Foco | Teto | Só descrição | Q1 → Q4 de tamanho | Menção v2 | Precisão (8 trechos) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AGT Operação do agente (fora de ES) | 38,1 | 41,8 | 15,0 | 88,6 | 9,9 | 19,8 → 57,7 | 36,3 | 7/8 |
| SCM Gerência de configuração | 29,6 | 32,8 | 13,3 | 66,8 | 6,6 | 18,1 → 46,6 | 28,8 | 6/8 |
| CON Construção | 29,2 | 29,1 | 7,5 | 46,7 | 5,3 | 16,9 → 42,7 | 23,4 | 6/8 |
| OPS Operações | 28,4 | 26,4 | 12,0 | 54,9 | 8,2 | 16,4 → 41,9 | 25,8 | 6/8 |
| TST Testes | 25,9 | 26,1 | 8,6 | 45,3 | 5,9 | 15,2 → 38,3 | 16,0 | 7/8 |
| SEG Segurança | 22,2 | 19,6 | 8,4 | 41,1 | 5,3 | 12,9 → 33,3 | 12,5 | 7/8 |
| DES Design | 18,3 | 19,6 | 5,9 | 35,9 | 4,8 | 6,7 → 32,6 | 16,3 | 6/8 |
| MAN Manutenção | 18,3 | 20,2 | 5,5 | 38,7 | 4,0 | 8,2 → 29,8 | 18,3 | 7/8 |
| NEG Domínios fora de software | 17,8 | 17,3 | 6,3 | 54,5 | 5,3 | 5,0 → 35,9 | 15,4 | **2/8** |
| QUA Qualidade | 12,4 | 13,1 | 2,7 | 50,5 | 3,5 | 5,1 → 21,4 | 11,7 | 6/8 |
| DES_UI Design: interface | 12,2 | 13,0 | 3,8 | 12,2 | 3,1 | 4,0 → 23,1 | 10,0 | 6/8 |
| ARQ Arquitetura | 11,6 | 12,7 | 2,9 | 26,2 | 2,6 | 5,0 → 20,1 | 11,6 | 8/8 |
| PRA Prática profissional | 7,3 | 6,5 | 0,9 | 50,0 | 1,1 | 1,9 → 14,7 | 3,6 | 5/8 |
| GER Gerência de engenharia | 6,7 | 6,1 | 1,1 | 29,3 | 1,3 | 2,4 → 13,1 | 4,3 | **3/8** |
| REQ Requisitos | 6,6 | 7,2 | 1,7 | 35,8 | 1,5 | 2,4 → 12,4 | 6,6 | 7/8 |
| PRO Processo | 5,2 | 5,4 | 0,9 | 28,4 | 1,2 | 1,7 → 10,4 | 5,2 | 5/8 |
| MOD Modelos e métodos | 3,7 | 3,9 | 0,5 | 13,3 | 0,6 | 1,1 → 7,3 | 3,7 | 6/8 |

Sensibilidades de recorte: sem `so_catalogo` e no estrito, todas as
coberturas mudam ≤ 1,8 ponto. Com 1 por dono, ≤ 3,7 pontos (AGT +3,7; SEG
−2,6; OPS −2,0).

**Termos que mais pesam** (`004_rq2_termos_principais.csv`, % das skills com
menção da área): SEG `security` 82%; TST `testing` 67%; SCM `git` 48% e
`commit` 48%; CON `error handling` 37% e `debugging` 32%; OPS `deployment`
30% e `monitoring` 25%; MAN `refactor` 31%; ARQ `architectural` 38%; REQ
`acceptance criteria` 53% e `prd` 26%; QUA `code review` 35%; MOD `state
machine` 41%; PRO `sprint` 29%; GER `milestone(s)` 51%; PRA `privacy` 40%;
AGT `mcp` 30%.

**Quantas áreas por skill:** mediana 2 áreas do SWEBOK mencionadas (média
2,25); **21,5%** não mencionam nenhuma (20,9% com 1 por dono); em foco,
58,7% nenhuma, 24,2% uma, 17,1% duas ou mais. Sem nenhuma menção: A07 37,8%,
A04 34,9%, A00 28,3%; A05 1,6%.

### 2.2 Precisão (checagem manual) e versão 2

`004_rq2_trechos_precisao.csv` (8 trechos por categoria, 1 por dono,
semente 42) e `004_rq2_precisao_julgamento.csv` (julgamento do Minerador,
**um leitor, sem validação**). Precisão = trechos em que o termo se refere à
área. Com 8 trechos, o IC de Wilson de 6/8 é 41–93%: a checagem detecta
termos ruins, não mede precisão.

Erros típicos, por área (comentários no CSV):
- GER (3/8): `milestone` de venda e de pesquisa, alocação de custo, gestão
  de risco em topografia, relatório de status do agente.
- NEG (2/8): `recipe` ("scoring recipe"), `marketing` ("sem soar como
  marketing"), exemplos de aplicativo.
- PRO (5/8): `kanban` de produção (SAP) e de negócio; `product owner` como
  papel de negócio.
- PRA (5/8): `privacy` como nome de endpoint; documentação de concorrente.
- CON (6/8): `error handling` como seção de falhas da própria skill, não
  prática de codificação.
- SCM (6/8): `committed` no sentido de compromisso.
- OPS (6/8): `monitoring` de portfólio financeiro; `health check` de código.
- SEG (7/8): `security` como área de compras numa negociação.
- TST (7/8): `testing` de laboratório.

**Versão 2** (regra do plano, aplicada pelo código): rebaixa a ambíguo todo
termo que errou na checagem e responde por ≥ 10% das menções da área. Foram
rebaixados: `accessible`, `error handling`, `testing`, `monitoring`,
`committed`, `milestone(s)`, `quality gate`, `security`, `api documentation`,
`privacy`, `llm`, `marketing`, `recipe`. Efeito: TST 25,9 → 16,0; SEG 22,2 →
12,5; CON 29,2 → 23,4; PRA 7,3 → 3,6; GER 6,7 → 4,3; demais ≤ 2,6 pontos.
ρ entre as coberturas v1 e v2 nas 14 áreas: 0,90. A regra é dura (um erro em
8 basta) e é sensibilidade, não correção: rebaixar `security` tira também
os ~85% de usos corretos.

### 2.3 Concordância entre as abordagens

- **Ranking:** ρ de Spearman entre as coberturas no texto completo e só na
  descrição = **0,93** nas 14 áreas (0,92 nas 16 categorias; 0,96 com 1 por
  dono). **H2c sustentada** (≥ 0,70).
- **Por skill:** κ de Cohen entre menção no corpo e menção em nome/descrição
  vai de 0,18 (CON) a 0,37 (NEG). Quando a descrição menciona a área, o
  corpo também menciona em 75–96% dos casos; o inverso é raro, porque a
  descrição é curta.
- **Leitura:** as duas abordagens concordam sobre **quais áreas são mais e
  menos frequentes**, não sobre **quais skills** tratam de cada área. Para
  ranking de áreas, a descrição é um atalho aceitável; para classificar
  skills, não (coerente com a rodada 001, em que `name` + `description`
  deu ARI 0,06 com a partição do corpo).

### 2.4 Ausências pelo critério do plano

Critério declarado: menção < 10% por conteúdo **e** com 1 por dono, **e**
entre as 4 menores das 14 áreas só na descrição (posição ≥ 11).

| Área | Menção (1/dono) | Posição na descrição | Pouco representada v1 / v2 | Quase ausente | Observação |
| --- | --- | --- | --- | --- | --- |
| MOD Modelos e métodos | 3,7 (3,9) | 14 | sim / sim | não (teto 13,3%) | `state machine` é 56% das menções |
| PRO Processo | 5,2 (5,4) | 12 | sim / sim | não (teto 28,4%) | |
| PRA Prática profissional | 7,3 (6,5) | 13 | sim / sim | não (teto 50,0%) | teto inflado por `documentation` |
| GER Gerência de engenharia | 6,7 (6,1) | 11 | sim / sim | não (teto 29,3%) | **sem conclusão formal**: precisão 3/8 < 50% (regra do plano). Precisão baixa infla a cobertura, então o valor real tende a ser menor |
| REQ Requisitos | 6,6 (7,2) | 10 | **não** / não | não | falha (ii) por uma posição; cobertura tão baixa quanto PRO e GER |

- **Nenhuma área é "quase ausente":** o teto (com ambíguos) é ≥ 13,3% em
  todas, e só na descrição só MOD fica abaixo de 1% (0,6%).
- **H2b** (expectativa da síntese final): das 6 áreas esperadas entre as
  menores (manutenção, arquitetura, modelos, processo, gerência de
  engenharia, requisitos), 5 estão entre as 6 menores. **Manutenção não:**
  18,3% (7.º lugar), sustentada por `refactor`, `deprecated`, `breaking
  changes`, `bug fix`. **H2b sustentada pelo critério** (só 1 fora), com
  a correção de que manutenção é mencionada em ~1 de cada 5 skills.
  Gerência de configuração, construção e testes estão entre as 4 maiores,
  como esperado.
- **Explicações alternativas para a baixa cobertura:** (a) recall: essas
  áreas podem ser escritas com vocabulário fora do dicionário (ex.:
  "plan the work" em vez de `project plan`); (b) a área está presente como
  prática implícita (um fluxo de spec → plano → tarefas é processo, mesmo
  sem a palavra); (c) comprimento: no quartil mais longo, PRO chega a
  10,4% e REQ a 12,4%. Distinguir (a)/(b) de ausência real exige leitura,
  que a dec. 012 excluiu.
- **Permite afirmar:** "medida por termos específicos, a menção a modelos e
  métodos, processo, prática profissional e requisitos fica abaixo de 8% das
  skills em qualquer ponderação, enquanto gerência de configuração,
  construção, operações e testes ficam entre 26% e 33%". **Não permite**:
  "o conhecimento X está ausente".

### 2.5 Área × grupo

`004_rq2_area_grupo.csv`; figura `004_area_grupo.png`.

- **Relação:** 16 de 17 categorias têm V ≥ 0,10 (Holm < 0,05) e passam em
  100% dos sorteios de 1 por dono. A exceção é MOD (V 0,099; 0,111 com 1 por
  dono). Maiores: SCM 0,454, NEG 0,379, DES_UI 0,344, MAN 0,316, DES 0,302,
  AGT 0,292.
- **Validade convergente (H2a):** a área de maior lift está no grupo que a
  dupla mapeou em **7 de 7** casos: SCM → A05 (93,3% das skills de A05
  mencionam; lift 3,15), SEG → A02 (46,5%; 2,10), TST → A03 (49,1%; 1,89),
  CON → A03 (55,7%; 1,91), DES_UI → A06 (54,6%; 4,47), AGT → A01 (62,2%;
  1,63), NEG → A00 (53,0%; 2,97). **H2a sustentada.** É em parte circular:
  `git`, `commit`, `security`, `test` estão entre os termos que definem os
  grupos na rodada 001. Vale como checagem de consistência entre o
  dicionário e a nomeação, não como validação independente.
- **Achado exploratório (não previsto no plano):** requisitos (lift 2,57),
  processo (1,94), arquitetura (1,62) e modelos e métodos (1,53) têm o
  maior lift em **A01, fluxo de trabalho do agente**. Os trechos mostram
  fluxos de especificação → PRD → tarefas, critérios de aceitação e
  retrospectivas. Gerência de engenharia e prática profissional têm o
  maior lift em A00 (negócio). Manutenção tem o maior lift em A05 (2,45) e
  A03 (1,85).
  - **Leitura:** o conhecimento de requisitos e processo que existe nas
    skills está embutido em procedimentos de condução do agente, não em
    skills dedicadas. Isso conversa com R2: A01 pode ser grupo de forma,
    mas carrega vocabulário de requisitos e processo acima da média.
  - **Alternativa:** A01 tem textos longos (mediana 569 palavras, rodada
    003), e textos longos mencionam mais áreas. O lift de A01 em REQ (2,57)
    é maior que o efeito de tamanho sozinho explicaria (Q4/média = 1,9 para
    REQ), mas o controle formal por tamanho não foi feito.

## 3. RQ3 — Concentração do reuso

- **Pergunta:** o reuso entre projetos está concentrado em poucos conteúdos?
- **Técnica:** Lorenz/Gini e fatias top 1% / top 10% (dec. 018).
  `004_rq3_concentracao.csv`; figura `004_lorenz_reuso.png`.

| Medida | Base | n | Total | Gini | Top 1% | Com cópia |
| --- | --- | --- | --- | --- | --- | --- |
| **Cópias excedentes** (donos fora de catálogo − 1) | rec_ingles sem so_catalogo | 8.400 | 3.748 | **0,971** | **59,4%** (84 conteúdos, ≥ 11 donos) | 8,2% |
| Donos fora de catálogo (piso 1) | idem | 8.400 | 12.148 | 0,300 | 19,0% | 100% |
| Ocorrências excedentes (inclui catálogos) | rec_ingles | 9.657 | 14.783 | 0,903 | 38,6% | 27,6% |
| Ocorrências | rec_ingles | 9.657 | 24.440 | 0,546 | 23,7% | 100% |
| Donos − 1 (com catálogos) | rec_ingles | 9.657 | 8.325 | 0,915 | 41,7% | 21,4% |
| Cópias excedentes, todos os idiomas | pop_principal sem so_catalogo | 9.713 | 3.926 | 0,973 | 61,0% | 7,6% |
| Cópias excedentes **só entre os copiados** (pós-hoc) | 2+ donos | 690 | 3.748 | 0,650 | top 10% (69): 54,9% | 100% |

- **Encontrado:** o reuso está concentrado em dois níveis. Primeiro, 91,8%
  dos conteúdos não têm cópia em outro dono. Segundo, entre os 690 que têm,
  a distribuição também é desigual (Gini 0,65): **55 conteúdos (0,65% da
  base) somam metade das cópias excedentes e 206 (2,45%) somam 80%**.
  Contando catálogos (ocorrências), a concentração cai (top 1% com 39%),
  porque catálogos replicam muitos conteúdos uma ou duas vezes.
- **"Top 10%" degenerado:** como só 8,2% têm cópia, o top 10% inclui todos
  os copiados e 150 conteúdos de 1 dono escolhidos por `file_sha`. A fatia
  (100%) não informa nada. O plano previa a medida sem antecipar isso.
- **H3 sustentada** (Gini ≥ 0,80 e top 1% ≥ 30%). Descritiva e
  parcialmente vista antes do plano.
- **Os 20 mais copiados** (`004_rq3_top20.csv`): de 32 a 116 donos fora de
  catálogo. Todos os 20 também estão em pelo menos 1 catálogo (1 a 19); 0
  vêm de gerador; 3 têm scripts; 1 cai num tópico-template da rodada 001
  (`monday-automation`, Composio/Rube MCP). Grupos: A04 5, A03 4, A01 3,
  A00 2, A05 2, A06 2, A02 1, A07 1. Vários nomes são de pacotes
  distribuídos por ferramenta (OpenSpec, BMAD, regras do Hookify, Vercel
  React best practices, shadcn) — leitura do Minerador pelos nomes, não
  verificada.
- **Composição do top 1% (84) vs. base:** A01 9,5% contra 23,4%; A03 20,2%
  contra 13,3%; A06 14,3% contra 6,6%. Sem teste (n pequeno); na mesma
  direção da rodada 002.
- **Contexto da rodada 002, sem refazer:** grupo × reuso V 0,068; A01
  sub-representado em 2+ donos (robusto, R5); A06 sobre-representado
  (frágil, R5).
- **Explicações alternativas:** (a) **instaladores e scaffolding**: um
  pacote instalado por CLI em muitos repositórios gera cópias idênticas
  sem decisão independente de reuso (ex.: `openspec-verify-change`, 55
  donos e 1 catálogo); (b) **popularidade da origem** (R7) não é
  controlada; (c) a sinalização de catálogo é heurística: se um replicador
  não foi sinalizado, suas cópias contam como reuso. Distinguir (a) de
  adoção exigiria a data das ocorrências ou o mecanismo de instalação,
  fora do escopo.
- **Permite afirmar:** "o reuso idêntico entre projetos é raro e muito
  concentrado: menos de 1% dos conteúdos responde por metade das cópias".
  **Não permite:** dizer que os mais copiados são os "melhores", nem que
  foram escolhidos de forma independente por quem copiou.
- **Limitação de amostra:** a amostra é por conteúdo (0,69%), com grupos de
  cópias completos; a forma da distribuição generaliza para o conjunto
  completo, mas o top 20 da amostra não é o top 20 do conjunto.

## 4. RQ4 — Características do texto × reuso

- **Técnica:** atributos por regra (dec. 019) na base de 9.647; reuso 1 vs.
  2+ donos fora de catálogo (8.390); V de Cramér (ρ para palavras da
  descrição); Holm sobre 12 testes; robustez com 1 por dono (200
  sorteios); estrito como sensibilidade. **Uma única abordagem** (regras),
  com a razão de taxas como segunda leitura dos mesmos números; não há
  segunda técnica independente.

### 4.1 Frequências (`004_rq4_frequencias.csv`; por conteúdo / 1 por dono)

| Atributo | % |
| --- | --- |
| descrição com gatilho ("Use when…", "when the user…", "trigger") | 56,4 / 59,1 |
| 1.ª palavra imperativa / 3.ª pessoa / outra | 47,3 / 7,2 / 45,4 (1 por dono 49,3 / 6,8 / 43,8). 1.362 descrições começam com "Use" |
| nome ou descrição cita tecnologia nomeada | 27,5 / 29,2 |
| corpo cita agente de IA específico | 25,5 / 27,7 |
| descrição cita agente específico | 6,1 / 7,0 |
| Claude/Anthropic · Codex · Gemini · Cursor · Copilot · OpenCode | 20,9 · 6,0 · 2,6 · 2,2 · 1,9 · 0,9 |
| Windsurf · Cline/Roo · Aider · Kiro | ≤ 0,5 cada |
| 2+ agentes no corpo (texto que se declara portável) | 6,0 / 6,4 |
| palavras da descrição | mediana 29 (quartis 18–47); 1 por dono 32 |

### 4.2 Testes (`004_rq4_testes.csv`, `004_rq4_taxas_reuso.csv`)

| Teste | Efeito | Holm | 1/dono (mediana; % sorteios) | Estrito | Taxa de 2+ donos por nível | Classe |
| --- | --- | --- | --- | --- | --- | --- |
| reuso × palavras da descrição | ρ −0,008 | 1,0 | 0,016; 0% | 0,013 | quartis: 8,3 / 8,9 / 7,6 / 8,0% | abaixo do limiar |
| reuso × gatilho | V 0,003 | 1,0 | 0,003; 0% | 0,015 | sem 8,3% / com 8,1% | abaixo |
| reuso × forma da 1.ª palavra | V 0,023 | 0,52 | 0,021; 0% | 0,022 | imperativo 7,5% / 3.ª pessoa 8,6% / outra 8,8% | abaixo |
| reuso × tecnologia nomeada | V 0,047 | 1 × 10⁻⁴ | 0,037; 0% | 0,056 | sem 7,4% / com **10,2%** (1/dono 8,0 / 10,2) | abaixo; único significativo |
| reuso × agente no corpo | V 0,012 | 1,0 | 0,025; 0% | 0,024 | sem 8,4% / com 7,6% | abaixo |
| reuso × agente na descrição | V 0,008 | 1,0 | 0,021; 0% | 0,015 | sem 8,2% / com 7,3% | abaixo |
| grupo × palavras da descrição | V 0,117 | < 10⁻¹⁰ | 0,113; 100% | 0,109 | — | **relação robusta** |
| grupo × gatilho | V 0,099 | < 10⁻¹⁰ | 0,092; 2% | 0,067 | — | abaixo (fronteira) |
| grupo × forma da 1.ª palavra | V 0,088 | < 10⁻¹⁰ | 0,087; 0% | 0,085 | — | abaixo |
| grupo × tecnologia nomeada | V 0,277 | < 10⁻¹⁰ | 0,276; 100% | 0,279 | — | **relação robusta** |
| grupo × agente no corpo | V 0,261 | < 10⁻¹⁰ | 0,251; 100% | 0,249 | — | **relação robusta** |
| grupo × agente na descrição | V 0,160 | < 10⁻¹⁰ | 0,160; 100% | 0,156 | — | **relação robusta** |

- **H4a (gatilho → mais reuso): refutada.** Taxas iguais (8,1% e 8,3%).
- **H4b (menção a agente → menos reuso): refutada pelo critério.** A
  direção é a prevista (7,6% contra 8,4% no corpo; 7,3% contra 8,2% na
  descrição), mas o efeito é desprezível e não significativo após Holm.
- **Tecnologia nomeada:** única associação significativa com reuso (razão
  de taxas 1,39; 1,28 com 1 por dono), mas V 0,047, abaixo do limiar.
  Exploratória. Alternativa: skills de uma tecnologia popular (React,
  Next.js, shadcn, GitHub Actions) têm mais público potencial; não é
  propriedade da escrita.
- **Por grupo** (`004_rq4_por_grupo.csv`, por conteúdo / 1 por dono):
  - tecnologia nomeada: A05 50,3/49,7%, A03 44,6/45,2%; A00 8,7/9,7%, A07
    16,5/23,8%;
  - agente no corpo: A01 43,0/42,2%, A05 35,0/36,2%; A07 9,7/11,4%, A03
    14,2/13,0%;
  - palavras da descrição (mediana): A00 36, A06 35; A02 23.
  - Coerente com a nomeação: A01 (fluxo do agente) é o grupo mais amarrado
    a ferramentas de agente; A03 e A05 citam tecnologias.
- **Limitações:** regras sem medida de precisão para `forma_inicio` e
  `ferramenta_desc` (dec. 019); "Claude" domina a menção a agente (21% de
  25,5%) e muitas menções são caminhos de instalação (`.claude/skills/`);
  com taxa base de 8%, o V de uma tabela 2 × 2 só chega a 0,10 com
  diferenças de taxa grandes, então "abaixo do limiar" quer dizer "sem
  diferença de tamanho relevante pelo critério da dec. 014", não ausência
  de qualquer diferença.

### 4.3 Scripts entre os mais copiados (`004_rq4_scripts_top.csv`)

A rodada 003 já mostrou scripts × reuso desprezível (ρ +0,02; V 0,058),
H4c da 003 refutada. Acréscimo desta rodada:

| Faixa | % com scripts, por conteúdo | 1 por dono (média [IC]) |
| --- | --- | --- |
| base (sem so_catalogo, 8.390) | 10,9 | 11,4 |
| 1 dono | 10,7 | 11,2 |
| 2+ donos | 12,4 | 12,9 [12,1; 13,7] |
| 5+ donos (228; 1/dono 175) | 13,6 | 13,9 [12,6; 15,1] |
| top 1% (84 conteúdos, 15 com scripts; 1/dono 59) | 17,9 (Wilson 11–27) | 22,1 [20,3; 23,7] |

- **H4c (scripts não distinguem os mais copiados):** sustentada para 2+ e
  5+ donos (≤ 2,7 pontos acima da base). O "top 10%" do plano é
  degenerado (§3). No **top 1%** a fração sobe 7 pontos (11 com 1 por
  dono), mas são 15 skills e o IC de Wilson inclui valores perto da base.
  Indício exploratório, não achado. Nos 20 mais copiados, 3 têm scripts
  (15%).

## 5. Todas as análises executadas

| # | Análise | Família de Holm | Resultado |
| --- | --- | --- | --- |
| 1–2 | grupo × contexto (base, estrito) | RQ1, 2 testes | relação na base; não robusta |
| 3–19 | área × grupo, 17 categorias | RQ2, 17 testes | 16 relações robustas; MOD abaixo |
| 20–31 | 6 × reuso, 6 × grupo | RQ4, 12 testes | 0 de 6 com reuso; 4 de 6 com grupo |
| — | cobertura por área (2 abordagens, 3 medidas, 4 recortes, 2 versões do dicionário), concordância, precisão | descritivo | §2 |
| — | concentração (7 medidas/bases), top 20, composição do top 1%, scripts no topo | descritivo | §3, §4.3 |

Pós-hoc (não planejado, marcado no texto): concentração só entre os
copiados; nº de conteúdos que somam 50% e 80% das cópias; leitura de A01
como portador de requisitos/processo (§2.5).

## 6. O que esta rodada permite e não permite afirmar

**Permite** (cada frase com a limitação ao lado):
- Áreas de construção, operações, testes e gerência de configuração são as
  mais mencionadas (26–33%); modelos e métodos, processo, prática
  profissional e requisitos são as menos (4–8%), nas duas abordagens e com
  1 por dono — medido por termos de um dicionário escrito e checado por um
  leitor.
- 1 em cada 5 skills em inglês não menciona nenhuma área do SWEBOK pelos
  termos do dicionário; a categoria mais frequente é operação do agente
  (38%), fora de ES.
- Requisitos e processo aparecem mais dentro de skills de condução do
  agente (A01) do que em skills dedicadas.
- O reuso idêntico entre projetos é raro (8,2%) e muito concentrado (Gini
  0,97; 0,65% dos conteúdos com metade das cópias).
- Nenhuma propriedade da descrição testada (tamanho, gatilho, forma,
  menção a agente) acompanha o reuso.

**Não permite:**
- Afirmar ausência de qualquer área (recall desconhecido; teto ≥ 13% em
  todas).
- Dizer qualquer coisa sobre gerência de engenharia além de "menção baixa
  com precisão baixa" (regra do plano).
- Atribuir o reuso concentrado a qualidade ou adoção independente
  (instaladores, popularidade e catálogos não sinalizados não descartados).
- Usar o V de grupo × contexto como efeito de contexto sem a ponderação
  por dono.
- Qualquer conclusão temporal, de autoria ou de genealogia.

## 7. Pendências

- **P6** (dupla, não bloqueia): revisão do dicionário SWEBOK e, se
  quiserem, checagem da precisão por dois leitores nos 136 trechos já
  sorteados (`docs/PENDENCIAS_HUMANAS.md`).
- Status das decs. 017–019: "proposta" até o parecer.
