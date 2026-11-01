# 013 — Operacionalização de "geral vs. específico" e da faixa "1 por dono" (rodada 002)

- **Data:** 2026-10-19
- **Agente:** Minerador
- **Etapa:** mineração (objetivos 2 e 3)
- **Status:** proposta

## Contexto

A dec. 012 fixou `faixa_reuso` (1 dono vs. 2+ donos fora de catálogo) como a
variável de "geral vs. específico". A coluna tem um quarto nível,
`so_catalogo` (conteúdo que só aparece em repositórios-catálogo; 1.257 dos
9.657 em inglês). A rodada 001 juntou esse nível ao "não reusado" ao testar
`n_donos_fora_catalogo ≥ 2`. Além disso, a faixa "1 conteúdo por dono"
(ressalva R4) dependia de qual conteúdo de cada dono era escolhido.

## Alternativas consideradas

1. **`so_catalogo` junto de "1 dono"** (como na 001). Mantém os 9.657; mistura
   conteúdos sem nenhum dono fora de catálogo com conteúdos de um dono, o que
   não é "específico de projeto".
2. **`so_catalogo` junto de "2+ donos"** (catálogo como sinal de
   generalidade). Contradiz o handoff, que trata catálogo como replicação em
   massa, não reuso.
3. **`so_catalogo` fora do teste, mostrado à parte.** Teste sobre 8.400
   conteúdos (7.710 de 1 dono, 690 de 2+); sem ambiguidade de definição.

Para "1 por dono": (a) primeiro `file_sha` de cada dono (determinístico, como
na 001); (b) 200 sorteios com semente 42, média e intervalo 2,5–97,5%.

## Decisão

- Alternativa 3 para `so_catalogo`.
- Para "1 por dono", (b) como valor principal e (a) como conferência com a
  rodada 001.
- Resíduos padronizados ajustados com corte |r| > 2,73 (Bonferroni sobre 8
  grupos, α = 0,05 bilateral).

## Justificativa

A pergunta do objetivo 3 é sobre conteúdo que se espalha entre projetos
independentes. `so_catalogo` não informa isso em nenhuma das direções. Com
sorteios repetidos, a faixa "1 por dono" deixa de depender de uma escolha
arbitrária de representante.

## Consequências e riscos

- O teste da 002 não é diretamente comparável ao χ² da 001 (35,2; base
  9.657). Os dois aparecem lado a lado no relatório.
- O que vale para "específico" não vale para conteúdo exclusivo de catálogos.
- Reversível: a coluna `so_catalogo` está na tabela de contingência salva.
