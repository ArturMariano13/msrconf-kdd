# Pendências humanas

Diretriz da dupla (2026-10-19): nesta primeira fase, manter o menor grau de complexidade possível.

Decisões que dependem da dupla. Cada item: pergunta objetiva, opções em jogo, consequência de cada uma, agente que registrou, data e status (aberta | resolvida).

## P1 — Tamanho da amostra de anotação

- **Registrado por:** Engenheiro de Dados, 2026-10-19 · **Status:** resolvida (2026-10-19): **sem anotação manual** — inviável pelo volume; ver dec. 012
- **Pergunta:** quantos conteúdos cada um de vocês consegue ler e codificar
  até a Etapa II (06/11 ou 13/11)?
- **Contexto:** mediana de 568 palavras por conteúdo amostrado (máximo
  ~6.800; 8 com mais de 30.000 caracteres). Proposta atual: 200 (52 piloto
  + 148), com reserva ordenada de mais 200 sem novo sorteio (dec. 008,
  `docs/01-dados/amostra-anotacao.md`).
- **Opções:**
  - (a) 100 — cabe em menos tempo; estratos de reuso alto ficam com ~22
    casos cada, pouco para comparar proporções.
  - (b) **200 (proposta)** — 45 casos por estrato de reuso alto.
  - (c) 300–400 — usa a reserva; mais poder para comparar estratos e para
    treinar/avaliar classificador depois.
- **Sugestão:** anotar o piloto (52) primeiro, cronometrar, e decidir o
  total com base no tempo medido.

## P2 — Idiomas no escopo do estudo

- **Registrado por:** Engenheiro de Dados, 2026-10-19 · **Status:** resolvida (2026-10-19): **(a) só inglês** (`rec_ingles`, 9.657); ver dec. 012
- **Pergunta:** a caracterização vale só para skills em inglês ou para todos
  os idiomas?
- **Contexto:** população principal: 87,0% inglês, 5,6% chinês, 1,6%
  japonês, 1,6% alemão, 1,2% coreano, 0,9% português; 13% no total fora do
  inglês (1.441 conteúdos). A amostra de anotação só inclui `en`/`pt`
  (nenhum `pt` saiu no sorteio). Dec. 005 e 006.
- **Opções:**
  - (a) Só inglês (`rec_ingles`, 9.657): técnicas monolíngues simples;
    resultado não fala de skills em outras línguas.
  - (b) Todos os idiomas: exige representação multilíngue (embeddings) ou
    tradução, e a anotação manual não cobre 13% da população.
  - (c) Inglês na anotação e na taxonomia; idiomas restantes só como
    atributo descritivo (quanto existe, de que repositórios).
  - Em qualquer opção: querem garantir casos em português na amostra
    (estrato próprio, ~10)?

## P3 — Alocação dos estratos da amostra

- **Registrado por:** Engenheiro de Dados, 2026-10-19 · **Status:** resolvida (2026-10-19): sem amostra de anotação, estratificação só analítica por `faixa_reuso` (1 dono vs. 2+ donos fora de catálogo); ver dec. 012
- **Pergunta:** a alocação 45% dono único / 22,5% 2–4 donos / 22,5% 5+
  donos / 10% só-catálogo atende ao objetivo da anotação?
- **Contexto:** a proposta sobre-representa reuso alto (2,4% do quadro →
  22,5% da amostra) para que templates copiados apareçam; pesos permitem
  estimar proporções da população. Teto de 1 conteúdo por dono por estrato.
- **Opções:** (a) manter; (b) mais peso em dono único se o foco for a
  skill "típica"; (c) estratificar também por classe de localização (exige
  amostra maior); (d) retirar o estrato só-catálogo.

## P4 — Confirmação de critérios que divergem da proposta original

- **Registrado por:** Engenheiro de Dados, 2026-10-19 · **Status:** resolvida (2026-10-19): **(a)** população principal, `rec_estrito_spec` como sensibilidade; ver dec. 012
- **Pergunta:** vocês aceitam que a população principal **não** filtre por
  data (anterior a out/2025) nem por nome exato `SKILL.md` / classe de
  localização, como previa o relatório de proposta?
- **Contexto (dec. 003):** histórico só existe para 23% dos conteúdos, quase
  todos `canonical`; entre eles, só 2 são anteriores a out/2025 (não há
  commits de 2014 nesta amostra). Filtrar por data exigiria descartar 77%
  sem histórico. Nome exato + classe canônica cortaria 28,6% (recorte
  `rec_estrito_spec`, 7.920, disponível).
- **Opções:** (a) aceitar a população principal (11.098) e reportar
  `rec_estrito_spec` como sensibilidade; (b) adotar `rec_estrito_spec` como
  população principal; (c) outra combinação.

## P5 — Granularidade dos grupos como ponto de partida do esquema de codificação

- **Registrado por:** Minerador, 2026-10-19 · **Status:** resolvida (2026-10-19): **(a) k = 8**; ver dec. 012
- **Pergunta:** qual partição vocês querem ler como insumo para o esquema de
  codificação: os 8 grupos estáveis (k = 8) ou os 20 grupos finos (k = 20,
  instáveis)?
- **Contexto:** `docs/02-mineracao/001-resultados.md` §3.2 e §3.5. Em k = 8
  (estabilidade 0,85) testes, segurança e revisão de código ficam diluídos;
  em k = 20 aparecem (2,7%, 4,4%, 4,0%), mas as fronteiras mudam com os
  dados (estabilidade 0,54). Exemplos por grupo em
  `data/intermediario/mineracao/001_exemplos_A.csv` e
  `001_visao_fina_A20.csv`.
- **Opções:**
  - (a) k = 8: menos categorias candidatas, todas reprodutíveis; risco de
    esquema grosso, com áreas de ES escondidas em grupos de procedimento.
  - (b) k = 20: mais próximo de áreas de ES; risco de tratar fronteira
    instável como categoria.
  - (c) Ler os dois: k = 8 como nível superior e k = 20 como subcategorias
    candidatas (a hierarquia é aproximada: alguns grupos finos se dividem
    entre pais, ex. revisão/depuração só 29% num pai).
- **Não bloqueia:** as próximas rodadas (objetivos 2 e 3) podem seguir com
  k = 8 como partição de referência.
