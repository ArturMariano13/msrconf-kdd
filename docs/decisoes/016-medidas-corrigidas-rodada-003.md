# 016 — Medidas corrigidas na iteração 2 da rodada 003 (localização e densidade de títulos)

- **Data:** 2026-10-19
- **Agente:** Minerador
- **Etapa:** mineração (objetivo 4, iteração 2)
- **Status:** proposta
- **Altera:** dec. 014 (definição de `dens_titulos`; leitura de pares com
  `localizacao`). Não altera a dec. 001.

## Contexto

O parecer 003 (REVISAR) apontou dois problemas de medida na iteração 1:

1. `localizacao` é a classe do representante, e o coletor escolhe o
   representante por prioridade `canonical` > `skills-dir` > `other`. Na
   base de 9.647: dos 2.665 conteúdos com mais de uma ocorrência, os 539
   com alguma cópia `canonical` têm representante `canonical` em 100%; os
   1.119 sem `canonical` e com `skills-dir` e `other` têm representante
   `skills-dir` em 100%. Conteúdo com mais cópias tem mais chance de ter
   representante `canonical` por construção, o que contamina qualquer par
   entre `localizacao` e um atributo ligado ao número de cópias.
2. `n_titulos` (base) conta linhas `# ` também dentro de blocos de código,
   enquanto o denominador de `dens_titulos` (`n_palavras_corpo`) exclui
   código.

## Alternativas consideradas

Para a localização:
- (a) Manter o representante e declarar o viés. Rejeitada: o parecer
  mostrou que o sinal de H4d se inverte com outra medida.
- (b) Classe de **uma ocorrência sorteada** por conteúdo (200 sorteios),
  entre as ocorrências fora de catálogo (coerente com `faixa_reuso`, que
  conta donos fora de catálogo); para `so_catalogo`, entre todas as
  ocorrências. Sensibilidade: sorteio entre todas as ocorrências e sorteio
  combinado com 1 por dono.
- (c) Fração das ocorrências em cada classe (média por conteúdo). Sem
  sorteio, mas não cabe na tabela de contingência do V.
- (d) Restringir a base aos conteúdos com uma única ocorrência, onde a regra
  não age. Muda a população (quase só `1_dono`).
- (e) Trocar `localizacao` por (b) em toda a análise, inclusive regras.
  Rejeitada por escopo (parecer 003, ponto 8): mudaria todas as regras e o
  perfil, sem pedido.

Para a densidade de títulos:
- (f) Manter o atributo e declarar (iteração 1).
- (g) Recontar títulos fora de blocos de código a partir de
  `conteudos_texto.corpo`, com a mesma regex de `s04_atributos_texto.py`.
- (h) Outra medida de estrutura (títulos por 1.000 caracteres do corpo
  inteiro). Rejeitada: atributo novo, fora do escopo.

## Decisão

- H4d (localização × reuso) é julgada com (b), sorteio fora de catálogo,
  semente 43 (gerador próprio). (b-todas), (b + 1 por dono) e (c) são
  sensibilidades; o representante fica só como demonstração do artefato.
- Os demais pares com `localizacao` continuam com o representante na tabela
  principal, mas cada um é conferido em (d), por conteúdo e com 1 por dono
  (200 sorteios, semente 44), e, para os atributos do conteúdo (não da
  pasta), também em (b). Um par com `localizacao` só é lido como relação se
  continuar ≥ 0,10 no controle (d) na mesma versão (por conteúdo ou 1 por
  dono) em que passava.
- `dens_titulos` passa a ser (g) em todos os cálculos (V, ρ, resíduos,
  perfil, regras). O original fica só como errata.

## Justificativa

- (b) não depende da regra de escolha e mantém o conteúdo como unidade
  (uma classe por conteúdo). (d) é o controle mais simples para os pares
  com atributos de pasta (`scripts`, `referencias`), que são medidos na
  pasta do representante e não podem ser combinados com outra ocorrência.
- (g) é a contagem que o dicionário descreve ("linhas de título Markdown") e
  já estava calculada no notebook; nenhuma técnica nova.

## Consequências

- H4d passa de "sustentada" a "refutada" (relatório 003, §2.3).
- As regras com itens de `localizacao` continuam calculadas com o
  representante; as que envolvem `reuso` ficam marcadas como artefato.
- A correção de `n_titulos` na base e a documentação da regra do
  representante na dec. 001 ficam com o Engenheiro de Dados (parecer 003,
  ponto 7).
