# 012 — Simplificação do processo após resposta da dupla às pendências P1–P5

- **Data:** 2026-10-19
- **Agente:** dupla (registrado pela sessão coordenadora)
- **Etapa:** preparação / mineração
- **Status:** aceita

## Contexto

As pendências P1–P5 (`docs/PENDENCIAS_HUMANAS.md`) foram respondidas pela
dupla, com uma diretriz geral: **nesta primeira fase, manter o menor grau de
complexidade possível**; refinamentos vêm depois, conforme houver tempo.

## Alternativas consideradas

- Manter o plano original (anotação manual de 200 skills com concordância,
  classificador supervisionado depois). Ganha validação humana formal; perde
  tempo que a dupla declarou não ter e depende de uma etapa considerada
  inviável.
- Seguir só com métodos não supervisionados e leitura informal dos grupos pela
  dupla. Ganha simplicidade e prazo; perde a medida de concordância e a
  validação formal dos rótulos.

## Decisão

1. **P1 — Sem anotação manual.** A anotação manual da amostra e o cálculo de
   concordância saem do plano. A amostra de anotação (dec. 008,
   `data/analitico/amostra_anotacao.*`) fica arquivada, sem uso. Não haverá
   classificador supervisionado nesta fase. As categorias saem do agrupamento
   (rodada 001) e são nomeadas pela dupla a partir dos termos e exemplos de
   cada grupo, sem protocolo formal de concordância.
2. **P2 — Só inglês.** O escopo do estudo é `rec_ingles` (9.657 conteúdos).
   Outros idiomas aparecem só como número descritivo (quanto existe).
3. **P3 — Estratos.** Sem anotação, a amostra estratificada perde a função.
   A estratificação que se mantém é **analítica, numa única variável**: a
   faixa de reuso fora de catálogo (`faixa_reuso`: 1 dono vs. 2+ donos). É a
   variável que conversa diretamente com o objetivo 3 (conhecimento geral,
   que se espalha entre projetos, vs. específico de um projeto) e já existe
   na tabela, sem custo adicional. Nenhuma outra estratificação nesta fase.
4. **P4 — (a).** População principal (11.098; em inglês, 9.657) mantida;
   `rec_estrito_spec` só como análise de sensibilidade.
5. **P5 — (a).** Partição de referência: K-Means k = 8. A visão k = 20 não é
   usada nesta fase.

## Justificativa

Decisão da dupla, motivada por prazo e viabilidade. Para P3, `faixa_reuso`
foi escolhida por ser a única variável já disponível que mede diretamente
"geral vs. específico" (objetivo 3), enquanto a classe de localização e a
popularidade adicionariam dimensões sem ligação tão direta com os objetivos.

## Consequências e riscos

- Altera o item 6 do `agents/PROTOCOLO_DO_TIME.md` e o passo 2 do plano em
  `docs/00-contexto-do-projeto.md`: os nomes dos grupos passam a ser leitura
  informal da dupla, sem concordância medida. Ameaça à validade a declarar no
  artigo: os rótulos não têm validação inter-avaliadores. Os dois documentos
  foram atualizados em 2026-10-19 para refletir esta decisão.
- Sem classificador, o objetivo 5 fica restrito ao agrupamento não
  supervisionado.
- Ressalvas do parecer 001 continuam valendo (R1–R4), em especial: as
  proporções de grupo vêm com a faixa "por conteúdo" vs. "1 por dono".
- Reversível: a amostra de anotação está preservada; se a dupla retomar a
  anotação, basta reabrir P1/P3.
