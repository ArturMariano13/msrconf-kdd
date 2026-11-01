# 011 — Conjunto de avaliação separado e controles de dono no agrupamento

- **Data:** 2026-10-19
- **Agente:** Minerador
- **Etapa:** mineração
- **Status:** proposta

## Contexto
O agrupamento é não supervisionado, mas o objetivo 5 pergunta se a estrutura
serve para rotular conteúdos não vistos (o conjunto completo tem 1,9 M
conteúdos, a amostra 0,69%). O protocolo exige conjunto de avaliação separado
antes de qualquer ajuste. Além disso, o handoff (item 4) aponta que 10 donos
somam 16,3% da população e que geradores em lote formam grupos homogêneos:
um grupo pode ser "estilo de um dono" e não tipo de conhecimento.

## Alternativas consideradas
1. **Ajustar em tudo, sem separação.** Mais dados no ajuste; nenhuma medida
   de generalização. Viola o invariante do protocolo.
2. **Separar 20% estratificado por `faixa_reuso`, usar só no fim.** Custa
   20% dos dados no ajuste; dá uma medida honesta de quanto silhueta,
   coerência e proporções mudam em conteúdo novo.
3. **Validação cruzada agrupada por dono.** Mais rigorosa contra vazamento de
   template, mas em agrupamento não há métrica supervisionada para agregar
   entre dobras; custo 5× sem ganho claro nesta rodada.

Para os donos:
a. **Excluir os megadonos.** Perde conteúdo legítimo; o corte seria arbitrário.
b. **Medir a concentração em cada grupo e reajustar com teto por dono como
   sensibilidade.** Mantém a população e mostra se a estrutura depende deles.
c. **Ajustar com teto por dono como análise principal.** Reduz o efeito, mas
   perde ~20% dos conteúdos em inglês e muda a população em relação à dos
   recortes do Engenheiro.

## Decisão
Alternativa 2 para a separação (semente 42, `train_test_split` estratificado
por `faixa_reuso`; partição salva em
`data/intermediario/mineracao/001_particao.parquet`). Alternativa b para os
donos: participação do maior dono e número efetivo de donos (1/HHI) por
grupo; grupo com maior dono ≥ 30% é marcado `[dono]`; reajuste com teto de 3
conteúdos por dono e com `rec_sem_catalogo_e_massivo` como sensibilidade
(ARI com a partição principal).

## Justificativa
- A separação estratificada mantém a proporção de `so_catalogo`, `1_dono`,
  `2a4_donos` e `5+_donos` igual nos dois conjuntos.
- O teto de 3 (e não 1) preserva donos com poucas skills temáticas
  distintas e ainda reduz `MikeCheng1208` de 611 para 3 conteúdos em
  inglês; o teto de 1 aparece como coluna descritiva no relatório.
- O limiar de 30% foi fixado no plano antes da execução: acima disso um
  único autor define quase um terço do vocabulário do grupo.
- Resultados (`docs/02-mineracao/001-resultados.md` §4 e §5): silhueta e NPMI no conjunto separado a ±0,013 do treino; teto de 3 por dono reduz o ajuste a 5.749 conteúdos e dá ARI 0,58 com a partição principal; sem catálogo e massivos, 5.754 e ARI 0,39 (acaso: 0,91). Nenhum grupo de K-Means k = 8 tem maior dono ≥ 30%; 5 tópicos da NMF têm.

## Consequências e riscos
- A separação é por conteúdo, não por dono: conteúdos do mesmo megadono
  caem nos dois conjuntos, então a avaliação separada **não** mede
  generalização para donos novos. Isso é declarado no relatório.
- O limiar de 30% e o teto de 3 não foram calibrados; são convenções.
- Reverter: mudar `LIMIAR_DONO` e o teto no notebook 001 e reexecutar.
