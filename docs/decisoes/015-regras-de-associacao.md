# 015 — Regras de associação como segunda abordagem (rodada 003, objetivo 4)

- **Data:** 2026-10-19
- **Agente:** Minerador
- **Etapa:** mineração (objetivo 4)
- **Status:** proposta

## Contexto

O papel do Minerador pede duas abordagens por objetivo; a dec. 012 limita a
técnicas simples. A abordagem 1 (dec. 014) diz se duas colunas se
relacionam, não quais valores se combinam. Não há `mlxtend` instalado e a
instalação seria decisão da dupla.

## Alternativas consideradas

1. **Não usar segunda abordagem.** Menos trabalho; fica sem referência
   contra a qual julgar a abordagem 1.
2. **Instalar `mlxtend` (Apriori/FP-Growth).** Implementação padrão;
   pacote novo, contra a dec. 012.
3. **Regras de tamanho ≤ 3 implementadas com pandas/numpy.** Com ~31 itens,
   suportes de pares e trincas saem por produto de matrizes booleanas; não
   precisa de Apriori.
4. Outra técnica simples de nível de valor (análise de correspondência).
   Exige implementação de SVD sobre a tabela de Burt e leitura de mapa;
   mais difícil de explicar à dupla do que regras.

## Decisão

Alternativa 3. Itens: um por nível de cada atributo nominal/discretizado e
só a presença dos binários. Regras X → y com |X| ∈ {1, 2}, |y| = 1, sem
dois itens do mesmo atributo. Corte: suporte ≥ 1%, lift ≥ 1,5. Regra de 2
itens só se lift ≥ 1,1 × maior lift das regras de 1 item com o mesmo
consequente. Estabilidade: fração de 200 sorteios de 1 por dono (semente
42) em que a regra mantém suporte ≥ 1% e lift ≥ 1,5; "estável" se ≥ 80%.
Sensibilidade: lift 1,3 e 2,0; suporte 0,5% e 2%.

## Justificativa

- Suporte 1% ≈ 97 conteúdos: abaixo disso uma regra pode ser uma família
  de cópias ou um dono. Lift 1,5 = o consequente é 50% mais frequente com o
  antecedente do que na base.
- A ausência de itens binários (76–90% de suporte) geraria regras com lift
  perto de 1 e sem leitura.
- A poda de redundância evita que toda regra de 1 item gere dezenas de
  regras de 2 itens com o mesmo lift.
- Estabilidade por dono substitui o teste por regra (R6): o que interessa é
  se a combinação depende de poucos autores.

## Consequências e riscos

- Sem teste de significância por regra nem correção; regras são
  descritivas, com a estabilidade como filtro.
- Só regras positivas (lift > 1); associações negativas ficam com a
  abordagem 1 (ρ negativo, resíduos negativos).
- Antecedentes de 3+ itens não são explorados.
- Reversível: a matriz de itens é reconstruível de `003_atributos.parquet`.
