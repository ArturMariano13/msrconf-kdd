# 002 — Resultados: frequência dos grupos e reuso (geral vs. específico)

- **Data:** 2026-10-19 · **Agente:** Minerador
- **Objetivos de mineração:** 2 (atividades mais representadas) e 3 (geral
  vs. específico) · **Iteração:** 1 para ambos.
- **Plano:** `docs/02-mineracao/002-plano.md` (escrito antes da execução;
  nada foi alterado depois de ver os resultados).
- **Notebook executado:** `codigo/notebooks/002_frequencia_e_reuso.ipynb`
  (gerado por `codigo/notebooks/geradores/gerar_002.py`; < 1 min; três
  execuções, a segunda e a terceira só corrigiram avisos do pandas e a
  legenda da figura; os CSVs têm o mesmo hash nas três).
- **Saídas:** `data/intermediario/mineracao/002_frequencia_grupos.csv`,
  `002_reuso_contingencia.csv`, `002_testes.csv` (dicionário em
  `docs/01-dados/dicionario-mineracao-002.md`); figuras
  `docs/02-mineracao/figuras/002_frequencia_grupos.png` e
  `002_residuos_reuso.png`.
- **Decisões:** 012 (escopo simples), 013 (nova: `so_catalogo` fora do
  teste, 1 por dono por sorteio, corte dos resíduos).
- **Unidade:** conteúdo distinto (`file_sha`). Base: população principal ∩
  `rec_ingles` = 9.657 conteúdos, 5.946 donos. Partição: K-Means k = 8 da
  rodada 001, sem reagrupamento.

## Errata (pós-parecer 002, 2026-10-19)

Correções pedidas no `docs/03-avaliacao/002-parecer.md` (pontos 9–11, R5,
R6, R8), sem nova execução nem nova avaliação. Os números novos citados
abaixo são do Avaliador (checagens próprias, parecer 002), não deste
notebook.

- **F1 (ponto 9):** §1, "45,8% com 1 por dono" → **45,7%** (27,98 + 17,76).
- **F2 (ponto 10, R5):** §7 "Permite" passa a distinguir A01 (robusto:
  abaixo do corte em 200 de 200 sorteios com 1 por dono, média −4,51) de
  A06 (frágil: passa o corte em 46% dos sorteios com 1 por dono; cai para
  +2,67, abaixo do corte, sem o pacote Impeccable; só significativo no
  tercil baixo de estrelas, +3,72). Mesma distinção no Resumo e no §2.5.
- **F3 (ponto 11, R7):** §2.5 "O que distinguiria" deixa de sugerir
  "estratos de popularidade" com as colunas atuais: `max_stars_entre_repos`
  cresce com o número de cópias (mediana 1 em 1 dono vs. 49,5 em 2+) e é
  circular. O controle só é possível com uma variável de popularidade da
  origem, que hoje não existe (pergunta para o Engenheiro de Dados).
- **F4 (R6, R8):** onde A02 é citado (Resumo, §2.4, §7), acrescentado que
  o sinal de A02 aparece quando se retira o peso de catálogos e megadonos
  (+3,29 no recorte estrito; cerca de +3,4 com 1 por dono; +0,85 no
  principal) e que não deve ser citado nem como "associado" nem como "não
  associado" sem a ponderação. Limitação do χ² por não independência entre
  conteúdos do mesmo dono acrescentada ao §6 (H3a sobrevive com 1 por dono:
  χ² médio 42,0, p máximo 2,8 × 10⁻⁵ em 200 sorteios).

**Os rótulos dos grupos são provisórios (um leitor, rodada 001), sem
validação da dupla.** Ressalvas do parecer 001 que valem para tudo abaixo:
a partição A não foi escolhida pelo critério pré-registrado (R1; apoia-se em
estabilidade e ausência de grupo dominado por dono); A01, A04 e A00 têm
coerência temática só 0,01–0,02 acima de partições aleatórias e podem ser
grupos de forma do texto, não de assunto (R2); nenhuma fração "em ES / fora
de ES" é achado (R3).

## O que mudou em relação à rodada 001

- Errata no `001-resultados.md` (seção "Errata", marcas E1–E7): H3
  rebaixada (13 de 14 configurações; limítrofe em A k = 25), frase dos ICs
  em §6 corrigida, "próxima à de A" substituída (R1), frações "em ES / fora
  de ES" retiradas como achado (R3), nota sobre donos novos em §4 (R4) e
  sobre o vocabulário dos controles em §5 (ponto 9).
- Dicionário de `001_atribuicoes.parquet` criado em
  `docs/01-dados/dicionario-mineracao-001_atribuicoes.md`, com `rotulo_A` e
  `rotulo_B` marcados como provisórios (ponto 8).
- O cruzamento com reuso agora exclui `so_catalogo` (dec. 013), tem
  hipótese direcional declarada antes e resíduos por grupo com Bonferroni.

## Resumo

| | Resultado | Limitação no mesmo lugar |
| --- | --- | --- |
| Objetivo 2 | A01 (22,2–28,0%) e A04 (17,8–18,6%) são os maiores; A02 vai de 14,4% por conteúdo a 8,1% com 1 por dono | grupos grossos e de rótulo provisório; A01/A04 podem ser grupos de forma (R2) |
| Objetivo 3 | χ² = 39,1, gl 7, p = 1,8 × 10⁻⁶, V = 0,068 (efeito pequeno) | hipótese exploratória (mesmos dados da 001); sem controle de popularidade |
| Grupos associados a reuso | A01 (fluxo do agente) sub-representado em 2+ donos (r = −4,1; robusto a 1 por dono, parecer 002 R5); A06 (UI) sobre-representado por conteúdo (r = +3,9) | A06 é frágil: com 1 por dono passa o corte em só 46% dos sorteios e depende do pacote Impeccable (R5); só 690 conteúdos reutilizados |
| Sensibilidade (`rec_estrito_spec`) | A06 e A01 mantêm sinal e significância (r = +4,0 e −5,5); A02 passa a sobre-representado (+3,3) | recorte retira 2.134 conteúdos; o sinal de A02 aparece só quando se retira o peso de catálogos e megadonos (+0,85 principal; ≈ +3,4 com 1 por dono, R6/R8) |

## 1. Objetivo 2 — proporção de cada grupo

- **Pergunta:** que proporção dos conteúdos em inglês cai em cada um dos 8
  grupos, e quanto isso depende de donos prolíficos?
- **Técnica:** contagem descritiva. "Por conteúdo" sobre 9.657 com IC de
  Wilson 95%; "1 por dono" = média de 200 sorteios de um conteúdo por dono
  (semente 42, 5.946 donos), com intervalo 2,5–97,5% dos sorteios; faixa =
  [mín, máx] entre as duas. Coluna adicional (R4): conjunto separado da
  001 restrito a donos sem conteúdo no treino (1.064 conteúdos, 1.043
  donos). Sem teste de hipótese.

| Grupo | Rótulo provisório | n | % por conteúdo (IC 95%) | % 1 por dono (2,5–97,5%) | **Faixa** | Donos novos (n = 1.064) |
| --- | --- | --- | --- | --- | --- | --- |
| A01 | Fluxo de trabalho do agente | 2.146 | 22,2 (21,4–23,1) | 28,0 (27,7–28,2) | **22,2–28,0** | 29,9 |
| A04 | Ferramentas, APIs, CLI | 1.794 | 18,6 (17,8–19,4) | 17,8 (17,5–18,0) | **17,8–18,6** | 17,4 |
| A02 | Boas práticas, segurança e operação | 1.386 | 14,4 (13,7–15,1) | 8,1 (7,9–8,3) | **8,1–14,4** | 5,7 |
| A03 | Construção de código e testes | 1.306 | 13,5 (12,9–14,2) | 15,1 (14,9–15,3) | **13,5–15,1** | 17,8 |
| A00 | Negócio, produto e pesquisa | 1.156 | 12,0 (11,3–12,6) | 11,1 (10,9–11,3) | **11,1–12,0** | 10,2 |
| A05 | Versionamento (git, PR, release) | 700 | 7,2 (6,7–7,8) | 8,9 (8,8–9,1) | **7,2–8,9** | 9,0 |
| A06 | UI e design visual | 613 | 6,3 (5,9–6,9) | 7,3 (7,2–7,5) | **6,3–7,3** | 7,5 |
| A07 | Ciência de dados e domínios científicos | 556 | 5,8 (5,3–6,2) | 3,7 (3,5–3,8) | **3,7–5,8** | 2,4 |

Figura: `docs/02-mineracao/figuras/002_frequencia_grupos.png`. Arquivo:
`002_frequencia_grupos.csv`.

- **Conferência com a 001:** a versão determinística (primeiro `file_sha`
  por dono) reproduz o §5.1 da 001 (A01 27,8; A02 8,1; A07 3,6). Os 200
  sorteios ficam a ≤ 0,2 ponto dela: a escolha do representante por dono
  não importa.
- **Encontrado:**
  - A01 e A04 são os dois maiores em qualquer ponderação (juntos 40,8% por
    conteúdo, 45,7% com 1 por dono).
  - Três grupos têm faixa larga: A01 (5,8 pontos), A02 (6,3) e A07 (2,1).
    A02 e A07 encolhem quando cada dono pesa 1; A01 cresce. A coluna de
    donos novos vai na mesma direção e um pouco além (A02 5,7%, A07 2,4%,
    A01 29,9%).
  - Os demais (A04, A00, A03, A05, A06) variam ≤ 1,7 ponto entre as
    ponderações.
  - A ordem muda entre ponderações: por conteúdo A02 é o 3.º grupo; com 1
    por dono é o 6.º, abaixo de A00 e A05.
- **O que significa:** o tamanho de A02 e A07 é sustentado por poucos
  donos que escrevem muitas skills (A02 tem 33,6% de geradores em lote e A07
  tem um dono com 14,6%, rodada 001 §3.2). Em termos de "quantos autores
  escrevem sobre isso", A01 (fluxo do agente) é o maior grupo com folga.
- **Explicações alternativas:** (i) A01 e A04 são grandes porque reúnem
  vocabulário de procedimento ("run", "file", "step") comum a muitos
  assuntos (R2); o tamanho pode medir forma, não tema. (ii) A faixa de
  donos novos tem n = 1.064 e IC de ±2–3 pontos; diferenças de 1–2 pontos
  em relação à coluna "1 por dono" não se distinguem de ruído.
- **Não permite afirmar:** que alguma atividade de ES é "a mais
  representada" (os grupos são grossos e não validados); nada sobre
  atividades finas (testes, requisitos, segurança, revisão), que só
  aparecem na visão k = 20 da 001, fora do escopo desta fase; nada sobre
  outros idiomas.

## 2. Objetivo 3 — grupo × faixa de reuso

- **Pergunta:** a distribuição dos grupos difere entre conteúdos de 1 dono
  ("específico") e conteúdos idênticos em 2+ donos fora de catálogo
  ("geral")?
- **Hipótese (exploratória, declarada no plano; formada a partir do §6 da
  001, mesmos dados):** H3a há associação; H3b A06 e A03
  sobre-representados em 2+, A01 e A05 sub-representados.
- **Técnica:** tabela 8 × 2, um qui-quadrado de independência (sem
  correção de continuidade), V de Cramér, resíduos padronizados ajustados
  da célula "2+". Corte |r| > 2,73 (Bonferroni, 8 grupos, α = 0,05
  bilateral). `so_catalogo` (1.257) fora do teste, mostrado à parte
  (dec. 013). Base: 8.400 = 7.710 de 1 dono + 690 de 2+ donos. Menor
  contagem esperada: 39,7.

### 2.1 Teste

| Recorte | n | 1 dono | 2+ donos | χ² | gl | p | V de Cramér |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `rec_ingles` (principal) | 8.400 | 7.710 | 690 | 39,1 | 7 | 1,8 × 10⁻⁶ | 0,068 |
| ∩ `rec_estrito_spec` (sensibilidade) | 6.266 | 5.659 | 607 | 56,7 | 7 | 7,0 × 10⁻¹⁰ | 0,095 |

Para referência: o χ² exploratório da 001 (`so_catalogo` junto do "não
reusado", base 9.657) deu 35,2 e V = 0,06. Excluir `so_catalogo` muda pouco.

### 2.2 Distribuição e resíduos (principal)

| Grupo | Rótulo provisório | % entre 1 dono | % entre 2+ donos | % entre só catálogo | Taxa de reuso (2+) | Resíduo ajustado (2+) | Leitura |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A06 | UI e design visual | 6,3 | 10,1 | 4,8 | 12,7% | **+3,94** | sobre-representado (Bonferroni) |
| A03 | Construção de código e testes | 13,1 | 15,7 | 15,2 | 9,7% | +1,92 | não |
| A04 | Ferramentas, APIs, CLI | 18,0 | 20,9 | 20,6 | 9,4% | +1,84 | não |
| A02 | Boas práticas, segurança e operação | 13,5 | 14,6 | 19,6 | 8,9% | +0,85 | não |
| A00 | Negócio, produto e pesquisa | 11,8 | 11,4 | 13,4 | 8,0% | −0,26 | não |
| A07 | Ciência de dados e domínios científicos | 5,8 | 4,6 | 5,8 | 6,6% | −1,31 | não |
| A05 | Versionamento (git, PR, release) | 7,6 | 5,5 | 6,1 | 6,1% | −2,00 | indício, não passa Bonferroni |
| A01 | Fluxo de trabalho do agente | 23,9 | 17,1 | 14,5 | 6,0% | **−4,07** | sub-representado (Bonferroni) |

Taxa global de reuso na base do teste: 690 / 8.400 = 8,2%. Figura:
`docs/02-mineracao/figuras/002_residuos_reuso.png`. Arquivos:
`002_reuso_contingencia.csv`, `002_testes.csv`.

### 2.3 Hipóteses

| | Previsto | Observado | Resultado |
| --- | --- | --- | --- |
| H3a | associação | p = 1,8 × 10⁻⁶, V = 0,068 | sustentada, efeito pequeno (V < 0,1) |
| H3b A06 | + | +3,94 | sustentada |
| H3b A01 | − | −4,07 | sustentada |
| H3b A03 | + | +1,92 | sinal certo, não passa o corte: não sustentada |
| H3b A05 | − | −2,00 | sinal certo, não passa o corte: não sustentada |

As quatro previsões de sinal se cumprem, mas só duas passam o corte.
Nenhum resultado aqui é confirmatório: a direção vinha da 001, com os
mesmos dados.

### 2.4 Sensibilidade: `rec_estrito_spec` (P4)

| Grupo | r principal | r estrito | Taxa principal | Taxa estrito |
| --- | --- | --- | --- | --- |
| A06 | +3,94 | +4,03 | 12,7% | 15,2% |
| A02 | +0,85 | **+3,29** | 8,9% | 13,3% |
| A03 | +1,92 | +1,30 | 9,7% | 10,8% |
| A04 | +1,84 | +1,26 | 9,4% | 10,7% |
| A00 | −0,26 | +0,91 | 8,0% | 10,7% |
| A07 | −1,31 | −0,65 | 6,6% | 8,6% |
| A05 | −2,00 | −2,50 | 6,1% | 6,7% |
| A01 | −4,07 | **−5,49** | 6,0% | 6,2% |

- **Critério do plano cumprido:** A06 e A01 mantêm sinal e passam o corte
  no recorte estrito.
- **Muda:** A02 passa a sobre-representado em 2+ donos (+3,29). No
  principal, 246 dos 1.386 conteúdos de A02 estão em `so_catalogo` (a maior
  fração entre os grupos, 19,6% da coluna); no recorte estrito o grupo fica
  com 568 de 1 dono, e a taxa sobe de 8,9% para 13,3%. Leitura possível,
  não testada: os conteúdos de A02 que ficam em pasta canônica são mais os
  templates de "boas práticas" copiados entre projetos. O achado sobre A02
  depende do recorte e não deve ser citado sem ele. Com 1 conteúdo por
  dono (parecer 002, R6) A02 também sobe, para cerca de +3,4 (2,62–4,12):
  o sinal de A02 aparece quando se retira o peso de catálogos e megadonos,
  e não deve ser citado nem como "associado" nem como "não associado" sem a
  ponderação (R8).
- A00 troca de sinal (−0,26 → +0,91), sem significância nos dois.

### 2.5 O que significa em ES, e explicações alternativas

- **Leitura possível:** conteúdo do grupo de UI e design visual (A06) se
  repete entre projetos independentes com mais frequência que a média
  (12,7% contra 8,2%), o que é coerente com conhecimento geral,
  transferível (regras de cor, layout, componentes). O grupo de fluxo de
  trabalho do agente (A01: planejar, executar, gerir contexto) se repete
  menos (6,0%) e é o que mais cresce quando cada dono pesa 1 (§1), o que é
  coerente com instruções escritas para o processo de um projeto ou de um
  autor.
- **Explicações alternativas:**
  1. **Popularidade:** um pacote de skills de UI popular, copiado em bloco,
     produziria o mesmo padrão sem que UI seja "mais geral". Não há
     controle de `max_stars_entre_repos` nesta rodada.
  2. **Template:** com 70 conteúdos de A06 em 2+ donos, uma única família
     de skills copiadas pode responder por boa parte do excesso (esperado
     45,4; observado 70).
  3. **Megadonos na faixa "1 dono":** A01 é o grupo que mais cresce no "1
     por dono", mas a faixa de 1 dono também contém donos prolíficos; o
     "específico" pode ser estilo de autor.
  4. **Forma vs. assunto (R2):** A01 pode ser um grupo de vocabulário de
     procedimento; nesse caso o resultado diz "texto procedimental é menos
     copiado", não "conhecimento de processo é específico".
  5. **Reuso ≠ generalidade:** cópia idêntica é uma medida estreita;
     conhecimento geral pode ser reescrito em vez de copiado e não aparece
     como 2+ donos.
- **O que distinguiria:** contar quantas famílias de conteúdo (ou
  repositórios de origem) respondem pelos 70 de A06 em 2+ donos e repetir
  o teste com teto de 1 conteúdo por dono. O Avaliador fez as duas
  checagens (parecer 002, R5/R6): A01 resiste; A06 não (61 donos, mas 11
  dos 70 de um pacote de design; sem ele, r = +2,67). Um controle de
  popularidade **não** é possível com as colunas atuais:
  `max_stars_entre_repos` cresce com o número de cópias e seria circular, e
  as estrelas do repositório representante não medem a origem (R7). Só com
  uma variável de popularidade da origem, a pedir ao Engenheiro de Dados se
  a dupla quiser esse controle (fora do escopo da dec. 012).

## 3. Comparações múltiplas

Testes formais: 2 (principal e sensibilidade). Dentro de cada teste, 8
resíduos avaliados com Bonferroni (|r| > 2,73). A sensibilidade repete a
mesma hipótese num subconjunto (6.266 de 8.400), não é teste independente.
A tabela do objetivo 2 é descritiva, sem teste.

## 4. Análises executadas

Todas reportadas acima: (1) frequência por conteúdo; (2) 1 por dono por
sorteio; (3) 1 por dono determinístico (conferência); (4) donos novos;
(5) χ² principal; (6) χ² em `rec_estrito_spec`. Nenhuma outra análise foi
rodada.

## 5. Abordagens alternativas

O escopo desta fase (dec. 012) exclui novos algoritmos e representações.
As alternativas comparadas aqui são de ponderação e de operacionalização,
não de algoritmo: por conteúdo vs. 1 por dono vs. donos novos (objetivo 2);
`so_catalogo` dentro vs. fora do teste (001 §6 vs. 002 §2.1) e população
principal vs. recorte estrito (objetivo 3). Esta rodada não atende ao item
"pelo menos duas abordagens diferentes" do papel do Minerador no sentido de
técnica de mineração. A restrição é da dupla, e o Avaliador deve julgar
isso à luz dela.

## 6. Limitações gerais

- Grupos de k = 8, grossos, com rótulo provisório de um leitor; sem
  anotação nem concordância (dec. 012). A01, A04 e A00 com coerência
  próxima do acaso (R2).
- Só inglês (9.657 de 11.098); nada se estende aos 1.441 em outros idiomas.
- Reuso fora de catálogo é raro (8,2% na base do teste) e mede só cópia
  idêntica; a sinalização de catálogo é heurística (dec. 004).
- Sem controle de popularidade no teste do objetivo 3 (e sem variável
  adequada para isso, R7).
- O χ² trata os 8.400 conteúdos como independentes, mas conteúdos do mesmo
  dono não são (top-5 donos: 33% de A07 e 22% de A02 na faixa 1 dono); o
  p = 1,8 × 10⁻⁶ é otimista. Com 1 conteúdo por dono (parecer 002, R6),
  H3a se mantém (χ² médio 42,0; p máximo 2,8 × 10⁻⁵ em 200 sorteios).
- Hipótese do objetivo 3 formada sobre os mesmos dados (001 §6): o
  resultado é exploratório.
- Metadados de dono e reuso são do representante (dec. 001).
- Proporções por conteúdo generalizam para o conjunto completo (amostra por
  hash); contagens por dono não, porque a amostra tem ~0,7% dos conteúdos
  de cada dono, e a coluna "1 por dono" na amostra não é a mesma no
  completo.

## 7. O que isto permite e não permite afirmar

**Permite:** nas skills em inglês, com a partição k = 8 de rótulo
provisório, o grupo de fluxo de trabalho do agente é o maior (22–28%,
conforme a ponderação), e o de "boas práticas" vai de 14% a 8% quando cada
dono pesa 1. Há associação pequena (V = 0,07) entre grupo e reuso fora de
catálogo, que se mantém com 1 conteúdo por dono. O grupo de fluxo do agente
(A01) aparece menos entre conteúdos copiados por 2+ donos sob todas as
ponderações testadas (principal −4,07; estrito −5,49; 1 por dono abaixo do
corte em 200/200 sorteios, parecer 002 R5). O grupo de UI (A06) aparece mais
por conteúdo e no recorte estrito, mas o achado é frágil: com 1 por dono
passa o corte em só 46% dos sorteios, cai abaixo do corte sem o pacote de
design Impeccable (+2,67) e só é significativo no tercil baixo de estrelas
do repositório representante (+3,72 contra +0,74 e +1,45).

**Não permite:** dizer que UI é "conhecimento geral" e fluxo do agente
"específico" (popularidade e template não foram controlados; reuso mede só
cópia); afirmar causalidade; apresentar a direção como confirmada (mesmos
dados da 001); usar as proporções como frequência de "tipos de conhecimento
de ES" validados; citar o achado sobre A02 sem a ponderação (o sinal aparece só quando se
retira o peso de catálogos e megadonos; R8); citar A06 com o mesmo peso de
A01 (R5).

## 8. Pronto para avaliação

Plano escrito antes; dec. 013 registrada; todas as análises reportadas;
cada resultado com limitação e explicações alternativas. A comparação entre
abordagens está limitada a ponderações e recortes, por decisão da dupla
(§5).
