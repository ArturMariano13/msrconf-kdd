# Parecer 002 — Objetivos 2 (frequência dos grupos) e 3 (geral vs. específico por `faixa_reuso`)

- **Rodada:** 1 (iteração 1 para os objetivos 2 e 3)
- **Veredito:** ACEITO, com ressalvas registradas (R5–R8 abaixo; R1–R4 do parecer 001 continuam valendo)
- **Data:** 2026-10-19 · **Agente:** Avaliador

## O que foi avaliado

- Plano `docs/02-mineracao/002-plano.md` e relatório `docs/02-mineracao/002-resultados.md`.
- Notebook `codigo/notebooks/002_frequencia_e_reuso.ipynb`: 9 células de código, executadas de 1 a 9 em ordem, sem erro. Gerador `codigo/notebooks/geradores/gerar_002.py`.
- Saídas `data/intermediario/mineracao/002_frequencia_grupos.csv`, `002_reuso_contingencia.csv` e `002_testes.csv`; figuras `docs/02-mineracao/figuras/002_*.png`.
- Decisões `docs/decisoes/012-*` e `013-*`. Dicionários `docs/01-dados/dicionario-mineracao-002.md` e `dicionario-mineracao-001_atribuicoes.md`.
- Errata (E1–E7) em `docs/02-mineracao/001-resultados.md`, conferida contra o parecer 001.
- **Verificação própria.** Usei dois scripts fora do repositório, sem escrever nas saídas do Minerador. Eles juntam `001_atribuicoes.parquet` com `populacao_principal.parquet` e:
  - recalculam o teste principal;
  - repetem o teste com 1 conteúdo por dono (200 sorteios, semente 0);
  - examinam a composição dos 70 conteúdos de A06 em 2+ donos;
  - estratificam pelo número de estrelas do repositório do representante;
  - separam `2a4_donos` de `5+_donos`.

  Os números dessas checagens aparecem nas ressalvas R5 a R7.

## Avaliação por critério

**Alinhamento.**
- **Objetivo 2:** a rodada responde com a distribuição dos 8 grupos sob três ponderações. O relatório diz que a frequência de um grupo grosso, com rótulo provisório, não é a frequência de uma "atividade de ES" validada. Isso é uma resposta parcial, e declarada como parcial.
- **Objetivo 3:** a rodada responde com a operacionalização fixada pela dupla na dec. 012 (`faixa_reuso`). Não trocou a pergunta por outra mais fácil.

**Validade.**
- **Unidade de análise:** mantida em `file_sha`.
- **Catálogos:** tratados de duas formas. `so_catalogo` ficou fora do teste (dec. 013) e o recorte estrito foi usado como sensibilidade.
- **Dono e popularidade:** não foram controlados no teste do objetivo 3. A falta está declarada. Minha checagem mostra que ela importa para A06 e não importa para A01 (R5, R6).

**Disciplina estatística.**
- A hipótese foi declarada no plano antes da execução. Também foi marcada como exploratória no plano, no relatório (§2.3, §6, §7) e no notebook, com o motivo correto: foi formada a partir do §6 da rodada 001, sobre os mesmos dados (ponto b do pedido).
- Há um teste por recorte e o corte dos resíduos usa Bonferroni sobre 8 grupos (|r| > 2,734).
- Previsões que não passaram o corte foram reportadas como "não sustentadas": A03 (+1,92) e A05 (−2,00).
- O relatório não tem só resultados favoráveis.
- **Ponto fraco:** o χ² trata os 8.400 conteúdos como independentes, mas conteúdos do mesmo dono não são (R6).

**Justificativa das escolhas.**
- A dec. 013 tem três alternativas para `so_catalogo`. A escolhida, tirar do teste, é a única coerente com o handoff, que trata catálogo como replicação em massa e não como reuso entre projetos (ponto c).
- O cálculo do corte de Bonferroni está correto. Como há 2 colunas, os resíduos são simétricos, e 8 comparações é a contagem certa.

**Reprodutibilidade.**
- Reproduzi χ² = 39,139, p = 1,84 × 10⁻⁶ e os 8 resíduos, que batem com `002_testes.csv` e `002_reuso_contingencia.csv`.
- A semente está fixa.
- Ponto 7 do parecer 001 continua aberto: `codigo/` e `docs/` ainda não estão no Git.

**Honestidade do relato.**
- Os rótulos aparecem como provisórios em todas as tabelas.
- As ressalvas R1–R3 estão no topo do relatório.
- O "Não permite" (§7) bloqueia a leitura "UI = geral".
- O "Permite" apresenta a sobre-representação de A06 com o mesmo peso da sub-representação de A01. Pela minha checagem, A06 é bem mais frágil (R5).

**Proporcionalidade (ponto d).**
- Nenhuma técnica nova foi usada: nem reagrupamento, nem k novo, nem embeddings.
- A rodada compara ponderações e recortes, não duas técnicas, e o próprio relatório pede que isso seja julgado (§5).
- À luz da dec. 012 isso é adequado. Para o objetivo 2, que é uma contagem, e para o objetivo 3, que é uma tabela 8 × 2, uma segunda "técnica de mineração" não acrescentaria nada à pergunta. As ponderações alternativas são a sensibilidade relevante.
- Não exijo segunda técnica.

## Conferência dos números (ponto a)

Conferi as tabelas §1, §2.1, §2.2 e §2.4 e as frases do texto contra os CSVs. Todos os números batem dentro do arredondamento, com estas verificações pontuais:
- Larguras de faixa: 5,8; 6,3; 2,1.
- "≤ 1,7 ponto": o maior é A05, com 1,69.
- Ordem de A02: 3.º por conteúdo e 6.º com 1 por dono.
- "≤ 0,2 ponto" entre os sorteios e a versão determinística: o maior é A06, com 0,16.
- Conjunto separado: 1.064 conteúdos e 1.043 donos.
- 2.134 conteúdos retirados pelo recorte estrito.
- A06: esperado 45,4, observado 70.
- A02: 246 conteúdos em `so_catalogo` (19,6%).

A única divergência é "45,8% com 1 por dono" para A01 + A04: 27,98 + 17,76 = 45,7 (ponto 9).

`faixa_reuso` é consistente com `n_donos_fora_catalogo`: 0 → `so_catalogo`, 1 → `1_dono`, 2–4 → `2a4_donos` e 5+ → `5+_donos`, sem exceções.

## Errata da rodada 001

| Item do parecer 001 | Atendido? | Onde |
| --- | --- | --- |
| Ponto 5 (H3) | Sim | E2, §3.1 e §9: "13 de 14; limítrofe em A k = 25" |
| Ponto 6 (ICs) | Sim | E7, §6: A06 não se sobrepõe a A01, A05, A00, A02 e A07, marcado como descritivo |
| Ponto 8 (dicionário) | Sim | `dicionario-mineracao-001_atribuicoes.md`, com `rotulo_A`/`rotulo_B` marcados como provisórios e o sufixo "(fora de ES)" de A00 explicado |
| R1 | Sim | E4, §3.4: "ainda acima de A (diferença 0,021)"; a escolha está declarada como fora do critério pré-registrado |
| R3 | Sim | E3, §3.2, §3.5 e §10: as frações viram "leitura provisória, não validada" |

O sufixo "(fora de ES)" continua gravado em `001_atribuicoes.parquet` e em `001_rotulos.json`. A decisão de não regravar uma entrada já avaliada está declarada e é aceitável. A errata também cobre E1, E5 e E6.

## Pontos levantados

### Ressalvas relevantes (acompanham o resultado; não bloqueiam)

**R5 — A sobre-representação de A06 (UI) em 2+ donos é frágil. A sub-representação de A01 é robusta (relevante; ponto e).**

O que encontrei para A06:
- **Com 1 conteúdo por dono** (200 sorteios, base de 5.898 conteúdos e cerca de 512 em 2+), o resíduo de A06 tem média +2,69 (intervalo 2,19–3,20). Passa o corte de Bonferroni em só 46% dos sorteios.
- **Pacote Impeccable:** 11 dos 70 conteúdos de A06 em 2+ têm nomes desse pacote de design (impeccable, colorize, critique, delight, normalize, frontend-design). Retirando os conteúdos com esses nomes, o resíduo de A06 cai para +2,67, abaixo do corte.
- **Por faixa de reuso:** A06 tem +3,00 só com `2a4_donos` e +2,79 só com `5+_donos`, ambos no limite.
- **Por tercil de estrelas do repositório representante:** A06 é +3,72 no tercil baixo e +0,74 e +1,45 nos tercis médio e alto.

O que encontrei para A01:
- Fica abaixo de −2,73 em 200 de 200 sorteios com 1 por dono (média −4,51).
- Fica em −3,86 sem o pacote, −3,09 só com `2a4_donos` e −2,79 só com `5+_donos`.

Os 70 de A06 não vêm de uma família única: são 61 donos, 64 nomes e o maior dono tem 7. A explicação "um único template" fica fraca, mas a de "um pacote" não.

- **Por que importa:** o "Permite" (§7) e o resumo apresentam A06 e A01 como achados de mesmo peso. Só A01 resiste à ponderação por dono, que o parecer 001 (R4) tornou obrigatória para proporções.
- **O que precisa acompanhar o resultado adiante:** na síntese e no artigo, citar A01 como "sub-representado em 2+ donos sob todas as ponderações testadas". A06 deve ser citado como "sobre-representado por conteúdo e no recorte estrito, mas no limite do corte com 1 por dono e dependente de um pacote de skills de design". Os números acima podem ser usados, com atribuição a este parecer.

**R6 — Independência das observações no χ² (relevante).**
- **O que está errado:** a faixa "1 dono" contém donos que contribuem com muitos conteúdos (top-5 donos: 33% de A07 e 22% de A02 nessa faixa). Isso infla o n efetivo, e o p = 1,8 × 10⁻⁶ é otimista.
- **Minha checagem:** H3a sobrevive. Com 1 por dono, o χ² médio é 42,0 e o maior p entre os 200 sorteios é 2,8 × 10⁻⁵.
- **Mudança de resultado com 1 por dono:** A02 passa a +3,38 em média (intervalo 2,62–4,12), acima do corte na maior parte dos sorteios. No principal, A02 tem +0,85. A02 só "aparece" quando se tira o peso de megadonos ou de catálogos, o que é coerente com o §2.4 do relatório.
- **O que fazer adiante:** declarar a não independência por dono como limitação do teste. Se o objetivo 3 for retomado, usar 1 por dono como sensibilidade padrão, pelo mesmo mecanismo de sorteio da dec. 013, sem técnica nova.

**R7 — `max_stars_entre_repos` não serve como controle de popularidade neste desenho (relevante; ponto e).**
- **O que está errado:** a mediana de `max_stars_entre_repos` é 1 em "1 dono" e 49,5 em "2+". É o máximo sobre os repositórios onde o conteúdo aparece, e cresce mecanicamente com o número de cópias.
- **Por que importa:** o controle sugerido no §11 da 001 e no §2.5 da 002 ("estratos de popularidade") seria circular com essa coluna. As estrelas do repositório do representante também não medem a popularidade da origem: a mediana é 0 entre os conteúdos 2+.
- **Por que não bloqueia:** a dec. 012 tirou a popularidade das estratificações desta fase, e eu não exijo esse controle agora.
- **O que fazer adiante:** se a dupla pedir esse controle, ele precisa de uma variável de popularidade da origem, como o repositório de primeira descoberta. Isso é pergunta para o Engenheiro de Dados, não para o Minerador. Até lá, a explicação "popularidade" fica sem descarte.

**R8 — O achado sobre A02 depende da ponderação (relevante).**
- **Valores:** não significativo no principal (+0,85), +3,29 no recorte estrito e cerca de +3,4 com 1 por dono.
- **Como o relatório trata:** já diz que A02 não deve ser citado sem o recorte.
- **O que acrescento:** também não deve ser citado como "não associado". O que se pode dizer é que "o sinal de A02 aparece quando se retira o peso de catálogos e megadonos".

### Pontos menores (não bloqueiam; corrigir quando o Minerador voltar ao relatório)

9. **§1, "45,8% com 1 por dono".** O valor é 45,7.
10. **§7 "Permite".** Acrescentar ao lado de A06 a fragilidade de R5, uma frase, para que a seção não pareça mais forte que o "Não permite".
11. **§2.5 "O que distinguiria".** Retirar "estratos de popularidade" como sugestão direta, ou condicioná-la à variável certa (R7).
12. **Versionamento.** Ponto 7 do parecer 001, ainda aberto (para a dupla).

## O que está bem resolvido

Para a próxima rodada não desfazer:
- Hipótese exploratória declarada no plano, antes da execução, com o motivo. O relatório não promove a direção a confirmação, mesmo com as 4 previsões de sinal cumpridas.
- `so_catalogo` fora do teste, mostrado à parte, e o χ² da 001 ao lado para comparação (39,1 contra 35,2).
- Resíduos ajustados com Bonferroni e a faixa "indício" separada. A03 e A05 foram reportados como não sustentados.
- Faixa "por conteúdo ↔ 1 por dono" com 200 sorteios e conferência determinística, que reproduz o §5.1 da 001. A coluna de donos novos atende R4.
- Explicações alternativas listadas por achado (popularidade, template, megadonos, forma vs. assunto, reuso ≠ generalidade).
- O §7 "Não permite" está correto.
- Escopo contido segundo a dec. 012.
- Errata da 001 completa e rastreável, com as marcas E1–E7.

## Fundamentação do veredito

**Por que ACEITO e não REVISAR:**
- Os números são reprodutíveis e o tratamento de `so_catalogo` e Bonferroni está correto.
- A hipótese está corretamente marcada como exploratória.
- As conclusões que o relatório autoriza ("associação pequena, V = 0,07"; A01 sub-representado; nada de "UI é geral") sobrevivem às checagens que fiz.
- O único ponto em que o relato excede os dados é o peso dado a A06. Isso se resolve com uma ressalva que acompanha o resultado (R5), com números já calculados. Uma iteração só para rodar essas checagens consumiria uma das três sem mudar nenhuma conclusão do "Não permite".

**Por que não RETROCEDER:** a base se comportou como o handoff descreve, inclusive na consistência entre `faixa_reuso` e `n_donos_fora_catalogo`. R7 aponta uma variável que falta para um controle futuro, não um defeito que invalide esta rodada.

**Condição do aceite.** Qualquer uso destes resultados na síntese ou no artigo deve:
1. tratar A01 como o achado robusto e A06 como frágil (R5);
2. declarar a não independência por dono e o resultado com 1 por dono (R6);
3. não usar `max_stars_entre_repos` como controle de popularidade (R7);
4. citar A02 sempre com a ponderação (R8);
5. manter o resultado do objetivo 3 como exploratório, junto com R1–R4 do parecer 001.
