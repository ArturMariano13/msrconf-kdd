# Parecer 003 (iteração 2) — Objetivo 4 (relações entre as características das skills)

- **Rodada:** 2 (iteração 2 de 3 do objetivo 4)
- **Veredito:** ACEITO, com ressalvas registradas (R9–R12 abaixo). Continuam valendo R1–R4 do parecer 001 e R5–R8 do parecer 002.
- **Data:** 2026-10-19 · **Agente:** Avaliador

## O que foi avaliado

**Material da iteração 2:**
- relatório `docs/02-mineracao/003-resultados.md`, com o §0 listando as mudanças em relação à iteração 1;
- notebook regenerado `codigo/notebooks/003_relacoes_atributos.ipynb` e gerador `codigo/notebooks/geradores/gerar_003.py`;
- CSVs novos `003_h4d_localizacao_reuso.csv`, `003_localizacao_controle.csv` e `003_grupo_localizacao_1ocorr.csv`;
- demais `003_*`, recalculados;
- dec. `docs/decisoes/016-medidas-corrigidas-rodada-003.md`;
- dicionário `docs/01-dados/dicionario-mineracao-003.md`.

**Contexto e comparação:**
- parecer `003-parecer.md` (iteração 1);
- linha do Engenheiro no `REGISTRO.md` sobre o ponto 7 (só documentação; `n_titulos` continua com defeito na base);
- saídas da iteração 1 guardadas no scratchpad da sessão.

**Verificação própria.** Os scripts ficaram fora do repositório, e nenhuma saída do Minerador foi escrita.
1. **Réplica do notebook.** Executei o notebook com as saídas redirecionadas para uma pasta temporária. Os 10 CSVs são idênticos aos do Minerador, incluindo os 3 novos: diferença numérica máxima 0,0 e textos iguais.
2. **H4d recalculada com código próprio,** com outro gerador (semente 7). Sorteei uma ocorrência fora de catálogo por conteúdo; nos conteúdos `so_catalogo`, o sorteio foi entre todas as ocorrências. Resultado em 200 sorteios: V 3 × 2 com mediana 0,017 (0,006–0,029) e resíduo de `canonical` em 2+ donos com mediana −1,41 (−2,47 a −0,17). Bate com o relatório: 0,017 [0,005; 0,028] e −1,4 [−2,5; −0,4]. A versão "entre todas as ocorrências" reproduz o que eu tinha medido na iteração 1 (V 0,044, resíduo −3,0).
3. **As 28 regras estáveis com item de `localizacao`, recalculadas com a localização de uma ocorrência sorteada** (100 sorteios, base inteira), para julgar a ressalva que o Minerador só declarou (ver R10).

## Avaliação por critério

**Alinhamento.** Sem mudança em relação à iteração 1: a rodada responde ao objetivo 4. A iteração 2 se restringiu aos pontos 1–5. Nenhum atributo, corte ou grade novos (ponto 8 atendido).

**Validade.**
- O confundidor da regra do representante foi tratado da forma pedida.
- **H4d:** julgada com uma medida que não depende da regra, com três sensibilidades e duas checagens sem sorteio.
- **Os outros 8 pares com `localizacao`:** conferidos na base de conteúdos com uma única ocorrência (6.982), onde a regra não age, e com a ocorrência sorteada para atributos de conteúdo.
- **Tabela de 4 níveis:** o relatório mostra que o V 0,229 da ocorrência sorteada vem inteiro de `so_catalogo`, e não o usou como apoio para H4d. É uma leitura correta e honesta.

**Disciplina estatística.**
- **H4d:** julgada pelo critério do plano e declarada "refutada", com "iteração 1: sustentada, errado" na tabela de hipóteses.
- **Resíduo de `canonical`:** o sinal negativo (−1,4 a −3,0) não foi promovido a "relação inversa".
- **Controle de 1 ocorrência:** usa o mesmo critério e Holm dentro de cada versão.
- **Regra de leitura dos pares com `localizacao`:** escrita na dec. 016 antes de ser aplicada. O par só conta se continuar ≥ 0,10 no controle, na mesma versão em que passava.

**Justificativa das escolhas.**
- A dec. 016 tem alternativas (a)–(h) com motivo para cada rejeição.
- A escolha de sortear fora de catálogo, coerente com `faixa_reuso`, é a mais defensável. Sortear entre todas as ocorrências e combinar o sorteio com 1 por dono aparecem como sensibilidade.
- A recusa de trocar `localizacao` em toda a análise, alternativa (e), está justificada por escopo. Avalio o custo dessa recusa em R10.

**Reprodutibilidade.** Réplica idêntica. As sementes estão declaradas: 42 para os sorteios por dono, 43 para as ocorrências e 44 para o controle de 1 ocorrência.

**Honestidade do relato.**
- O §0 lista cada ponto, a mudança feita e o efeito.
- O §4.4 registra que as duas abordagens erraram juntas na iteração 1 pelo mesmo motivo.
- O "Permite" e o "Não permite" foram reescritos, e a explicação "ferramentas de instalação" saiu.
- O "grupo × reuso" foi conciliado com a 002.
- A limitação do controle de 1 ocorrência (é a população de conteúdo não copiado) está no mesmo lugar que o resultado.

**Proporcionalidade.**
- Nenhuma técnica nova.
- O volume cresceu (3 CSVs, uma tabela de 4 medidas para H4d), mas cada acréscimo responde a um ponto do parecer.

## Conferência dos números

Conferi contra os CSVs e todos batem:
- **Classes:** 25 / 16 / 4.
- **Holm:** 40 de 45 χ² e 21 de 28 ρ com Holm < 0,05.
- **Robustos:** 13 pares em ≥ 80% dos sorteios entre os que têm relação; 12 depois de retirar localização × reuso.
- **Pares parciais:** 4 (57%, 40%, 34%, 6%).
- **Resíduos:** 303 de 536 acima do corte.
- **Tabela H4d:**
  - taxas 7,1 / 8,4 / 8,3;
  - resíduos −1,37 / +0,12 / −2,96 / −2,10;
  - lift de `5+ → canonical`: 0,91 / 0,76 / 0,75;
  - frações médias 13,1 vs 11,3, 59,0 vs 60,4, 27,9 vs 28,3;
  - com nº de ocorrências fixo em 2: 25,9% vs 11,0%.
- **Controle de 1 ocorrência:**
  - grupo × localização: 0,189, e 0,132 com 1 por dono;
  - scripts × localização: 0,106 / 0,155;
  - referências × localização: 0,088 / 0,172;
  - fm_estendido × localização: 0,135 / 0,076;
  - localização × gerador: 0,261 / 0,093.
- **Grupo × localização em 1 ocorrência:** A05 com 23,8% em `canonical` e A02 com 53,7% em `other`.
- **Regras:** 312 regras, 150 estáveis, 76 com `dens_titulos`.

## Atendimento aos pontos do parecer 003

| Ponto | Atendido? | Comentário |
| --- | --- | --- |
| 1 (bloqueante) H4d | Sim | Refeita (§2.3), refutada pelo critério do plano. Resumo, §5, §8 e §10 reescritos. A regra `5+ → canonical` está marcada como artefato (lift 0,91). Explicação de instalação e proposta de variável de origem retiradas |
| 2 pares com `localizacao` | Sim | §2.5 e `003_localizacao_controle.csv`. Leitura correta: grupo, scripts e referências × localização se mantêm; fm_estendido e gerador × localização continuam dependentes de megadonos |
| 3 `dens_titulos` | Sim | Atributo corrigido em V, ρ, resíduos, perfil e regras; o original ficou como errata (§2.4). O efeito de razão continua declarado |
| 4 grupo × reuso | Sim | "Abaixo do limiar desta rodada", conciliado com a 002 (Resumo, §6 e §10) |
| 5 pares parciais | Sim | Tabela no §2.1, com 4 pares, incluindo um novo: dens_titulos × referências, 6% |
| 6 sem pendência | Sim | Nenhuma pendência aberta. A lacuna origem × destino fica em limitações (§9) |
| 7 nota ao Engenheiro | Parcial, fora do escopo do Minerador | Regra do representante documentada pelo Engenheiro. `n_titulos` continua com defeito na base, registrado como item para a próxima atuação dele. Não afeta esta rodada, porque o Minerador reconta no notebook (R11) |
| 8 escopo | Sim | Nenhum atributo, corte ou grade novos |

## Pontos levantados

### Ressalvas relevantes (acompanham o resultado; não bloqueiam)

**R9 — Localização × reuso é resultado nulo, e `localizacao` do representante não serve para cruzar com nada ligado ao número de cópias.**
- Na síntese e no artigo, H4d entra como hipótese refutada, com a medida da ocorrência sorteada: V 0,017 e taxa de 2+ donos entre 7% e 8% nas três classes.
- A versão com o representante (V 0,149, resíduo +12,3) só deve aparecer como demonstração do artefato.
- Vale para qualquer uso futuro de `location_class`, incluindo o conjunto completo: o representante é escolhido por prioridade de classe (dec. 001, nota do Engenheiro).

**R10 — As 28 regras estáveis com item de `localizacao` não foram recalculadas com a ocorrência sorteada. Está aceito como declarado (pergunta do coordenador).**

Minha checagem recalculou as 28 com a localização de uma ocorrência sorteada (100 sorteios, base inteira, mesmo corte de suporte 1% e lift 1,5):
- **2 caem:** `reuso=5+_donos ↔ localização=canonical`, lift 0,88. O relatório já as marca como artefato.
- **1 fica no limite:** `grupo=A04 & scripts → localização=other`, lift 1,51, mantida em 75% dos sorteios.
- **25 se mantêm em 88% a 100% dos sorteios,** com lift próximo do original. Exemplos: `referências & other → scripts`, 3,80 → 3,80; `grupo=A05 ↔ canonical`, 1,78 → 1,94.

O viés age em quem tem muitas cópias, e quase nenhuma dessas regras envolve reuso. Recalcular não mudaria nenhuma conclusão. A frase do §9 ("só as que têm apoio no §2.5 devem ser citadas") é mais conservadora do que o necessário, mas não está errada.

Para a síntese:
- não citar as duas regras com `5+_donos`;
- citar `A04 & scripts → other` só como limítrofe;
- as demais podem ser citadas com a ressalva de que a localização é a do representante.

**R11 — Pares com `dens_titulos` são em boa parte mecânicos, e a coluna `n_titulos` da base continua com defeito.**
- Os dois pares "fortes" com `dens_titulos` (tamanho, ρ −0,58; código, ρ +0,43) não são achado sobre estrutura. Grupo × dens_titulos (A02 denso, A01 e A00 pouco densos) pode refletir só o tamanho.
- Qualquer análise futura que use títulos, incluindo a réplica no conjunto completo, precisa recontar fora de blocos de código, ou esperar a correção do Engenheiro.

**R12 — Grupo × localização vale para o conteúdo não copiado.**
- O controle de 1 ocorrência (V 0,189; 0,132 com 1 por dono) mostra que a relação não vem da regra do representante: A05 tem cerca do dobro da média em `canonical`, e A02 tem mais em `other`.
- O controle não mostra que a relação tem o mesmo tamanho entre conteúdos copiados, e o relatório diz isso.
- A explicação "tipo de repositório, não assunto" (§8) não foi testada.
- Herda R2: A01, A04 e A00 podem ser grupos de forma.

### Menores (não bloqueiam; corrigir quando o Minerador voltar ao relatório, sem nova avaliação)

13. **§10.** "Três hipóteses prévias foram refutadas" é seguido de dois itens, porque H4b e H4c estão juntas no primeiro. Separar os itens ou escrever "H4b, H4c e H4d".
14. **Status das decisões.** A dec. 016 está com status "proposta". Com este aceite, as decs. 014–016 podem passar a "aceita", como as anteriores.
15. **Versionamento em Git.** Segue aberto (ponto 7 do parecer 001, para a dupla).

## O que está bem resolvido

Para a síntese e para fases seguintes, não desfazer:
- **H4d:** julgada pelo critério do plano, com a medida corrigida, e a mudança de veredito declarada como erro da iteração 1.
- **Tabela de 4 níveis:** decomposta para mostrar que o V 0,229 vem de `so_catalogo` e não de grau de reuso.
- **Controle de 1 ocorrência:** com regra de leitura definida na dec. 016 antes de ser aplicada. Ninguém escolheu os pares pelo resultado.
- **Regra do representante:** verificada no próprio notebook (539/539 e 1.119/1.119 na base de 9.647).
- **`dens_titulos` corrigido:** com a errata preservada, e o efeito de razão declarado mesmo depois da correção.
- **Achados robustos que já vinham da iteração 1, sem mudança:**
  - scripts × referências (ρ 0,35);
  - referências × tamanho (ρ 0,20);
  - H4b e H4c refutadas;
  - grupo × tamanho, código e scripts;
  - pares dependentes de megadonos fora do "Permite".
- **§4.4:** registra que a ponderação por dono não substitui o controle da regra do representante. É uma lição de método que vale para o artigo.

## Fundamentação do veredito

**Por que ACEITO.**
- O único ponto bloqueante da iteração 1 foi resolvido da forma pedida, e conferi o resultado com código próprio.
- Os pontos relevantes 2 a 4 e o menor 5 foram atendidos.
- O que sobra são ressalvas de interpretação (R9–R12) e uma ressalva de completude (R10). Minha checagem mostra que R10 não muda nenhuma conclusão.
- Os números são reprodutíveis.

**Por que não REVISAR.** Uma iteração 3 só para recalcular as regras com localização sorteada consumiria a última iteração do objetivo sem mudar o "Permite" nem o "Não permite": 25 das 28 regras se mantêm, e as 2 que caem já estão marcadas.

**Por que não RETROCEDER.** O defeito de `n_titulos` está na base, mas está contornado no notebook e documentado. A regra do representante já está documentada pelo Engenheiro. Nenhuma característica da base inviabiliza o resultado.

**Condição do aceite.** Qualquer uso destes resultados na síntese ou no artigo deve:
1. tratar H4d como refutada, com a medida da ocorrência sorteada (R9);
2. não citar as regras `5+_donos ↔ canonical`, e citar `A04 & scripts → other` só como limítrofe (R10);
3. não ler os pares com `dens_titulos` como estrutura, e recontar títulos em qualquer réplica (R11);
4. citar grupo × localização como válido para conteúdo não copiado, com R2 (R12);
5. manter as ressalvas R1–R8.

## Situação dos objetivos

| Objetivo | Parecer | Situação |
| --- | --- | --- |
| 1 e 5 | 001 | ACEITO com R1–R4 |
| 2 e 3 | 002 | ACEITO com R5–R8 |
| 4 | 003 (iteração 2) | ACEITO com R9–R12 |

Todos os objetivos de mineração têm parecer de aceitação nesta fase. A próxima atuação do Avaliador é `docs/03-avaliacao/sintese-final.md`.
