# 010 — Algoritmos de agrupamento (K-Means e NMF) e regra de escolha de k

- **Data:** 2026-10-19
- **Agente:** Minerador
- **Etapa:** mineração
- **Status:** proposta

## Contexto
O objetivo 1 pede tipos de conhecimento e o 5 pede formas de agrupamento que
operem em escala (1,9 M conteúdos no conjunto completo). O protocolo exige ao
menos duas abordagens comparadas e k justificado com análise de
sensibilidade.

## Alternativas consideradas
1. **K-Means sobre LSA.** Partição rígida, escalável (`MiniBatchKMeans` no
   completo), rótulo único por skill; supõe grupos aproximadamente esféricos
   e exige k.
2. **NMF (tópicos) sobre TF-IDF.** Pertencimento misto (uma skill pode ser
   "git" e "testes"), tópicos interpretáveis por termos; exige k; mais lenta
   (≈ 30–130 s por ajuste em k = 15–25 na amostra).
3. **LDA.** Modelo probabilístico de tópicos; supõe contagens, não TF-IDF;
   sem métrica de coerência nativa no ambiente; semelhante em papel à NMF,
   com custo maior. Preterida pela simplicidade.
4. **Densidade (DBSCAN/OPTICS) ou HDBSCAN.** Não exige k e admite ruído;
   em TF-IDF/LSA de alta dimensão com silhueta ≤ 0,10 (contínuo, sem
   densidades separadas) tende a produzir um grupo gigante e ruído; HDBSCAN
   não está instalado.
5. **Aglomerativo.** Dá hierarquia útil para a taxonomia; custo O(n²) de
   memória inviável no conjunto completo sem amostragem.

Para k: cotovelo da inércia (sem cotovelo em texto), silhueta (cresce com k
sem pico), coerência NPMI, estabilidade por subamostragem, interpretabilidade.

## Decisão
- Abordagem A: K-Means (`n_init=10`, semente 42) sobre LSA-100 normalizada.
- Abordagem B: NMF (`init='nndsvda'`, Frobenius, `max_iter=1000`, semente
  42) sobre TF-IDF; atribuição pelo tópico dominante.
- Faixa k ∈ {6, 8, 10, 12, 15, 20, 25}.
- Regra (fixada no plano antes da execução): entre os k com estabilidade
  (ARI médio entre 5 ajustes em subamostras de 90%) ≥ 0,6, o de maior NPMI
  média dos 10 termos principais; empate < 0,01 → menor k.
- Resultado: **A k = 8**, **B k = 12**. A partição de referência
  recomendada é **A, k = 8**; B fica como detector de templates.

## Justificativa
- A e B são famílias diferentes (particional em espaço denso vs.
  fatoração), o que testa se os temas são do algoritmo ou dos dados:
  NMI 0,53 entre A (k = 8) e B (k = 12); 7 de 8 grupos de A com ≥ 50% num
  único tópico de B.
- Silhueta de 0,06 a 0,10 em toda a faixa: os dados são um contínuo; ela
  não serve para escolher k e foi só reportada.
- A em k = 8: estabilidade 0,85, NPMI 0,204 (k = 6: 0,857 / 0,194; k = 10:
  0,654 / 0,201; k ≥ 12: estabilidade ≤ 0,55). Nenhum grupo com maior dono
  ≥ 30%.
- B em k = 12: NPMI 0,427, estabilidade 0,66, mas 6 dos 12 tópicos são
  templates (maior dono ≥ 30% ou ≥ 50% de geradores em lote), com 4,8% dos
  conteúdos; sem eles a NPMI de B é 0,225, próxima à de A. Pelo critério
  pré-fixado ("maior coerência") B seria a preferida; a análise pós-hoc
  (exploratória) mostra que a vantagem vem dos templates. Recomendar A é
  portanto um desvio declarado do critério do plano, motivado por esse
  achado.
- A estabilidade cai abruptamente acima de k = 10 no K-Means: grupos finos
  (k = 20) são reportados como visão exploratória, não como resultado.

## Consequências e riscos
- k = 8 é grosso para codificação: testes (2,7%), segurança (4,4%) e revisão
  (4,0%) só aparecem em k = 20, instável (ARI 0,54).
- Os limiares 0,6 (estabilidade) e 0,01 (empate) são convenções; com 0,5,
  A iria para k = 25 (NPMI 0,249).
- A NPMI é calculada no próprio corpus de ajuste (coerência intrínseca);
  não há corpus externo de referência.
- Reverter/ajustar: `KS`, `LIMIAR_ESTAB` e `escolher_k` no notebook 001.
