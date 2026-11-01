# 002 — Plano: frequência dos grupos e reuso (geral vs. específico)

- **Data:** 2026-10-19 (escrito antes de executar qualquer análise desta rodada)
- **Agente:** Minerador
- **Objetivos de mineração:** 2 (atividades e práticas mais representadas)
  e 3 (conhecimento geral vs. específico de contexto ou projeto).
- **Iteração:** 1 para os objetivos 2 e 3. O cruzamento grupo × reuso da
  rodada 001 (§6) foi exploratório e não conta como iteração.
- **Escopo:** versão simples, conforme a dec. 012 (sem anotação manual, sem
  classificador, só inglês, partição K-Means k = 8 da rodada 001). Nenhum
  reagrupamento, nenhum algoritmo novo, nenhum k novo, sem embeddings.
- **Notebook:** `codigo/notebooks/002_frequencia_e_reuso.ipynb`
- **Entradas:** `data/intermediario/mineracao/001_atribuicoes.parquet`
  (coluna `grupo_A`; os rótulos são provisórios), `data/analitico/populacao_principal.parquet`
  (`owner`, `faixa_reuso`, `rec_ingles`, `rec_estrito_spec`), junção 1:1 por
  `file_sha`.
- **Base:** população principal ∩ `rec_ingles` = 9.657 conteúdos
  (treino + avaliação da rodada 001; a partição foi ajustada só no treino e
  aplicada ao conjunto separado).

## O que muda em relação à rodada 001

- Antes da análise nova: correções menores do parecer 001 (pontos 5, 6, 8,
  9 e as frases apontadas em R1 e R3), registradas numa errata no próprio
  `001-resultados.md`, e dicionário de `001_atribuicoes.parquet`.
- O cruzamento com reuso deixa de misturar `so_catalogo` com "1 dono" (ver
  decisão 013) e passa a ter hipótese direcional declarada e resíduos por
  grupo.
- Proporções de grupo vêm sempre com a faixa "por conteúdo" vs. "1 conteúdo
  por dono" (R4), e com a coluna de donos não vistos no treino.

## Ressalvas do parecer 001 que esta rodada carrega

- **R1.** A partição A não foi escolhida pelo critério pré-registrado; B
  tinha NPMI maior mesmo sem templates. A escolha se apoia em estabilidade
  (0,85) e ausência de grupo dominado por dono.
- **R2.** A01, A04 e A00 têm coerência só 0,01–0,02 acima de partições
  aleatórias do mesmo tamanho: podem ser grupos de forma, não de assunto.
- **R3.** Nenhuma fração "em ES / fora de ES" é achado.
- **R4.** Proporções dependem do peso dado a donos prolíficos.

## Objetivo 2 — frequência dos grupos

- **Pergunta.** Que proporção dos conteúdos em inglês cai em cada um dos 8
  grupos, e quanto isso depende de donos prolíficos e geradores?
- **Técnica.** Contagem descritiva, sem teste.
  - "Por conteúdo": proporção sobre os 9.657, com IC de Wilson 95%.
  - "1 conteúdo por dono": 200 sorteios de um conteúdo por dono (semente
    42); reporto a média e o intervalo 2,5–97,5% dos sorteios. Também
    reporto a versão determinística da rodada 001 (primeiro `file_sha` de
    cada dono), para conferir que os números batem com o §5.1 de 001.
  - Faixa = [mín, máx] entre "por conteúdo" e a média "1 por dono".
  - Coluna adicional (R4): proporção no conjunto separado restrita a donos
    que não aparecem no treino (esperado ~1.064 conteúdos).
- **Expectativa (descritiva, não hipótese testada).** Pela 001 §5.1, A01 e
  A04 devem ser os maiores e A02 o grupo de faixa mais larga (~14% → ~8%).
- **O que não se pode concluir:** os grupos são grossos e de rótulo
  provisório; a frequência de um grupo não é a frequência de uma
  "atividade de ES" validada. Ausências finas (testes, requisitos,
  segurança) não aparecem em k = 8 e não são tratadas aqui.

## Objetivo 3 — geral vs. específico por `faixa_reuso`

- **Operacionalização (dec. 012, item 3).** Conhecimento "geral" = conteúdo
  idêntico encontrado em 2 ou mais donos fora de catálogo
  (`faixa_reuso` ∈ {`2a4_donos`, `5+_donos`}); "específico" = 1 dono
  (`faixa_reuso = 1_dono`). `so_catalogo` (0 donos fora de catálogo, 1.257
  em inglês) fica fora do teste e aparece só como coluna descritiva
  (dec. 013).
- **Pergunta.** A distribuição dos 8 grupos difere entre conteúdos de 1
  dono e conteúdos reutilizados por 2+ donos? Quais grupos se associam a
  reuso?
- **Hipótese (exploratória, formada depois de ver a tabela §6 da rodada
  001, que usou os mesmos dados).** H3a: há associação entre grupo e faixa
  de reuso. H3b (direcional): A06 (UI) e A03 (código) estão
  sobre-representados em 2+ donos; A01 (fluxo do agente) e A05
  (versionamento) estão sub-representados. Racional de ES: regras de
  design visual e padrões de linguagem transferem-se entre projetos; o
  fluxo do agente e as convenções de commit/PR tendem a ser escritos para
  o processo de um projeto.
  - **Como isso não é confirmatório:** não há dado novo; a 001 já mostrou
    a direção com outra agregação (`so_catalogo` junto de "não reusado").
    O que este teste acrescenta é a medida limpa (sem `so_catalogo`) e os
    resíduos por grupo. O resultado é descritivo-exploratório.
- **Técnica.** Tabela 8 × 2 (grupo × faixa). Um único teste qui-quadrado de
  independência (α = 0,05), V de Cramér, resíduos padronizados ajustados
  (Haberman) por célula. Com 2 colunas, os resíduos das duas colunas de um
  grupo são simétricos, então há 8 comparações: um grupo "se associa" à
  faixa se |r| > 2,73 (Bonferroni, 0,05/8 bilateral). Resíduos entre 1,96
  e 2,73 são reportados como "indício, sem correção".
- **Escala de efeito.** Para tabela com 2 colunas (gl* = 1): V < 0,1
  desprezível/pequeno, 0,1–0,3 pequeno a médio (Cohen).
- **Esperado se H3a/H3b verdadeiras:** p < 0,05; resíduos > +2,73 para A06
  e A03 na coluna 2+; < −2,73 para A01 e A05.
- **Refuta:** p ≥ 0,05; ou resíduos com sinal oposto ao previsto. Se p <
  0,05 mas V < 0,05, registro como associação desprezível (com n grande o
  teste detecta qualquer diferença).
- **Sensibilidade (única, P4).** O mesmo teste em `rec_estrito_spec` ∩
  inglês. Critério: os grupos com |r| > 2,73 mantêm o sinal. Não há outra
  sensibilidade nesta rodada (decisão da dupla: complexidade mínima).
- **Comparações múltiplas.** Testes formais nesta rodada: 2 (principal e
  sensibilidade). A sensibilidade não é um teste independente de
  hipótese; o principal usa α = 0,05 e os resíduos usam Bonferroni sobre
  8 grupos.

## Explicações alternativas a declarar (sem análise nova nesta rodada)

- Popularidade: um tema pode ser copiado por vir de repositórios
  populares, não por ser geral (`max_stars_entre_repos` não é controlado).
- Template: poucos conteúdos idênticos copiados podem mover um grupo
  pequeno (2+ donos tem ~690 conteúdos em inglês).
- Megadonos: a faixa "1 dono" inclui donos prolíficos; o "específico" pode
  ser "estilo de um dono".
- Forma vs. assunto (R2): A01/A04/A00 podem ser grupos de forma.

## Saídas

- `data/intermediario/mineracao/002_frequencia_grupos.csv`
- `data/intermediario/mineracao/002_reuso_contingencia.csv`
  (contagens, %, resíduos, principal e sensibilidade)
- `data/intermediario/mineracao/002_testes.csv`
- `docs/02-mineracao/figuras/002_frequencia_grupos.png`,
  `002_residuos_reuso.png`
