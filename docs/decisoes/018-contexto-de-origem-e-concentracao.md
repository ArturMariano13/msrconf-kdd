# 018 — Contexto de origem (RQ1) e medidas de concentração do reuso (RQ3)

- **Data:** 2026-10-31
- **Agente:** Minerador
- **Etapa:** mineração (rodada 004, RQ1 e RQ3)
- **Status:** proposta

## Contexto

RQ1 pede o cruzamento grupo × contexto de origem (projeto, catálogo,
gerador em lote). As colunas disponíveis misturam dois níveis: `faixa_reuso`
(e `so_em_catalogo`) é calculada sobre **todas** as ocorrências do conteúdo;
`rep_repo_catalogo_nomeado`, `rep_repo_replicador_massivo` e
`rep_repo_gerador_massivo` descrevem o repositório do **representante**,
que o coletor escolhe por classe de localização (dec. 001, R9). Em
`rec_ingles`: 1.257 conteúdos `so_catalogo` (560 com representante em
catálogo nomeado, 697 em replicador por volume); 1.144 com representante
gerador (todos fora de `so_catalogo`; 9 com 2+ donos); 97 com representante
em catálogo nomeado que também existem fora de catálogos.

RQ3 pede Lorenz/Gini do reuso.

## Alternativas consideradas

Contexto:
1. **Categorias pelo representante** (`rep_repo_catalogo` / `gerador` /
   resto). Simples, mas classifica como "catálogo" 97 conteúdos que existem
   em projetos, só porque o coletor escolheu a cópia do catálogo.
2. **Categorias no nível do conteúdo, com gerador pelo representante**
   (escolhida): `catalogo` = só existe em catálogos; `gerador` =
   representante em repositório gerado em lote (o conteúdo de gerador quase
   nunca é copiado, então o representante é a única ocorrência em 99%);
   `projeto_1dono` e `projeto_2mais` = o resto, separado por
   `n_donos_fora_catalogo`.
3. **Três categorias sem separar reuso no projeto.** Perde a ligação com o
   objetivo 3 sem ganho.

Concentração:
1. **Gini sobre `n_donos_fora_catalogo`** (≥ 1 fora de `so_catalogo`). O
   piso 1 de todo conteúdo comprime o Gini: mede desigualdade de
   "presença", não de cópia.
2. **Gini sobre cópias excedentes** (`n_donos_fora_catalogo − 1`; escolhida
   como principal): conta só os donos além do primeiro, isto é, o reuso
   propriamente. As duas são relatadas.
3. **`n_ocorrencias`** (inclui catálogos e cópias no mesmo dono):
   sensibilidade pedida, mistura replicação em massa com reuso.

## Decisão

- Contexto = alternativa 2; a subdivisão do catálogo (nomeado × volume)
  pelo representante é só descritiva.
- Concentração: Gini e fatias top 1% / top 10% sobre cópias excedentes
  (principal), sobre `n_donos_fora_catalogo`, sobre `n_ocorrencias`
  (sensibilidade) e na população principal com todos os idiomas. Empates
  no corte do top-k resolvidos por `file_sha` (determinístico).
- Proporções de RQ1 com a faixa por conteúdo ↔ 1 por dono (R4) e
  `rec_estrito_spec` como sensibilidade.

## Justificativa

`so_catalogo` é a única medida de "catálogo" que não herda a regra do
representante. Para gerador, não há medida no nível do conteúdo, mas o
problema do representante é desprezível porque esse conteúdo quase não tem
cópias. Cópias excedentes evitam que o piso de 1 dono, comum a 91,8% dos
conteúdos, domine o índice.

## Consequências e riscos

- Sob 1 por dono, `gerador` e `catalogo` encolhem a poucos donos; o V de
  RQ1 tende a cair por construção. É o efeito esperado da ponderação, e é
  relatado.
- Gini numa amostra de 0,69% dos conteúdos: a distribuição de cópias por
  conteúdo generaliza (amostra por hash, grupos completos), mas o top 20 da
  amostra não é o top 20 do conjunto completo.
- A sinalização de catálogo continua heurística (dec. 004).
