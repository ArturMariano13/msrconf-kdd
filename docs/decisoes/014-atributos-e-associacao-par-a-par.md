# 014 — Atributos e medidas de associação par a par (rodada 003, objetivo 4)

- **Data:** 2026-10-19
- **Agente:** Minerador
- **Etapa:** mineração (objetivo 4)
- **Status:** proposta

## Contexto

O objetivo 4 pede relações entre características das skills. A tabela
analítica tem ~100 colunas; usar todas multiplicaria pares (e testes) sem
ganho de leitura, e várias medem a mesma coisa (tamanho em caracteres,
palavras e linhas; código em blocos e fração). A dec. 012 pede o processo
mais simples. Os atributos misturam tipos (nominal, binário, numérico), e
com n ≈ 9.600 quase todo teste dá p pequeno.

## Alternativas consideradas

1. **Muitos atributos (≈ 25) e matriz completa.** Mais cobertura; ~300
   pares, correção pesada, leitura difícil e redundâncias que aparecem como
   "relações" óbvias (palavras × caracteres).
2. **≈ 10 atributos, um por dimensão.** Cobre assunto, tamanho, forma,
   empacotamento, localização, reuso, replicação; 45 pares legíveis.
3. Medida de associação: (a) uma medida por par de tipos (Spearman,
   Kruskal–Wallis ε², V de Cramér), escalas diferentes; (b) V de Cramér
   para todos, com numéricos discretizados, mais Spearman com sinal onde há
   ordem; (c) informação mútua normalizada (outra escala, pouco familiar).
4. Correção: Bonferroni (conservadora), Holm (mesmo controle, mais poder),
   FDR (controla outra coisa). Ou nenhuma, justificando pelo limiar de efeito.

## Decisão

- Alternativa 2, com os 10 atributos do `003-plano.md`: `grupo`, `tamanho`
  (`n_palavras_corpo`), `codigo` (`frac_chars_codigo`), `dens_titulos`
  (`n_titulos` por 100 palavras), `scripts`, `referencias`, `fm_estendido`,
  `localizacao`, `reuso` (`faixa_reuso`), `gerador`
  (`rep_repo_gerador_massivo`).
- Medida 3(b): V de Cramér em todos os 45 pares (numéricos em quartis;
  `codigo` em 0 + tercis dos positivos), mais ρ de Spearman em 28 pares com
  ordem. Holm sobre os 73 testes.
- Limiar de relevância: V ou |ρ| ≥ 0,10 e Holm < 0,05; "forte" ≥ 0,30.
- Robustez: 1 por dono, 200 sorteios (semente 42), par robusto se passa em
  ≥ 80%; `rec_estrito_spec`; tercis e quintis como sensibilidade da
  discretização.
- Base 9.647 (10 sem composição de pasta excluídos de todos os pares, para
  que todos usem a mesma base).

## Justificativa

- Um V comum torna os 45 pares comparáveis entre si; o ρ devolve o sinal
  onde ele tem sentido. Quartis são o corte mais comum e o resultado é
  checado com tercis e quintis.
- `codigo` tem 25% de zeros exatos; quartis colapsariam. "0 + tercis dos
  positivos" separa "sem código" de "pouco código".
- `dens_titulos` em vez de `n_titulos`: a contagem bruta acompanha o tamanho
  e duplicaria o atributo 2.
- O limiar 0,10 é o ponto usual de "efeito pequeno" para V com gl = 1 e para
  ρ; com n grande é ele, não o p, que separa relação de ruído.
- Holm dá o mesmo controle de erro familiar de Bonferroni com mais poder.

## Consequências e riscos

- Discretizar perde informação de ordem dentro do V; o ρ compensa em parte.
- O limiar de V é o mesmo para tabelas de gl diferentes (grupo × reuso tem
  gl 21); V tende a ser menor com mais categorias, o que deixa o critério
  conservador para pares com `grupo`.
- Conteúdos do mesmo dono não são independentes (R6); o p do par na base
  completa é otimista, por isso o critério de robustez é o 1 por dono.
- Reversível: a base com os 10 atributos fica em `003_atributos.parquet`.
