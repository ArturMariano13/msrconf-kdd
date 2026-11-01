# 003 — Resultados: relações entre as características das skills

- **Data:** 2026-10-19 · **Agente:** Minerador
- **Objetivo de mineração:** 4 (padrões e relações entre as características
  das skills) · **Iteração:** 2 (resposta ao parecer 003, REVISAR).
- **Plano:** `docs/02-mineracao/003-plano.md`, escrito antes da execução da
  iteração 1. A iteração 2 não tem plano novo: muda só as medidas pedidas no
  parecer (pontos 1–5), sem atributos, cortes ou grades novos (ponto 8).
- **Notebook executado:** `codigo/notebooks/003_relacoes_atributos.ipynb`,
  gerado por `codigo/notebooks/geradores/gerar_003.py`; cerca de 2 min.
  - Iteração 2: três execuções. A 1.ª parou num erro de código (nome de
    coluna `loc` colidindo com `DataFrame.loc`) antes de qualquer resultado.
    A 2.ª rodou completa. A 3.ª acrescentou o diagnóstico da tabela de
    4 níveis (§2.3) e a referência à dec. 016 no cabeçalho; os números da
    2.ª não mudaram.
- **Saídas:** em `data/intermediario/mineracao/`:
  - `003_atributos.parquet`, `003_pares.csv`, `003_pares_sensibilidade.csv`,
    `003_residuos.csv`, `003_perfil_grupos.csv`, `003_regras.csv`,
    `003_regras_sensibilidade.csv`, `003_artefato_dens_titulos.csv`
    (recalculados);
  - novos: `003_h4d_localizacao_reuso.csv`, `003_localizacao_controle.csv`,
    `003_grupo_localizacao_1ocorr.csv`;
  - dicionário: `docs/01-dados/dicionario-mineracao-003.md`.
- **Figuras:** `docs/02-mineracao/figuras/003_matriz_associacao.png` e
  `003_perfil_grupos.png` (regeradas).
- **Decisões:** 012, 013, 014, 015 e **016** (medidas corrigidas na
  iteração 2, nova).
- **Base:** população principal ∩ `rec_ingles`, menos 10 conteúdos sem
  composição de pasta: 9.647 conteúdos e 5.938 donos. Unidade: conteúdo
  distinto. A partição é K-Means k = 8 da rodada 001, sem reagrupamento.

**Os rótulos dos grupos são provisórios** (um leitor, rodada 001). Continuam
valendo as ressalvas R1–R4 (parecer 001) e R5–R8 (parecer 002). A mais
importante aqui é a R2: A01, A04 e A00 podem ser grupos de forma do texto, e
por isso uma relação entre grupo e atributos de forma pode ser parcialmente
circular.

## 0. O que mudou em relação à iteração 1

| Ponto do parecer 003 | Mudança | Efeito |
| --- | --- | --- |
| 1 (bloqueante) H4d | Localização medida pela classe de **uma ocorrência sorteada** fora de catálogo (200 sorteios, semente 43), com sensibilidades (todas as ocorrências; + 1 por dono; fração de ocorrências; nº de ocorrências fixo em 2). Representante mantido só como demonstração do artefato | **H4d refutada.** V 3 × 2 cai de 0,149 para 0,017; resíduo de `canonical` em 2+ donos passa de +12,3 para −1,4. A explicação "ferramentas de instalação" e a proposta de variável de origem foram retiradas (§2.3, §5, §8, §10) |
| 1 regra `5+_donos → canonical` | Lift recalculado com a ocorrência sorteada | lift 3,62 → 0,91 (0,75 com 1 por dono). Marcada como artefato (§4.2) |
| 2 pares com `localizacao` | Repetidos na base de 6.982 conteúdos com **uma única ocorrência** (onde a regra não age), por conteúdo e 1 por dono (semente 44); atributos de conteúdo também com a ocorrência sorteada | grupo × localização, scripts × localização e referências × localização se mantêm; fm_estendido × localização e localização × gerador continuam dependentes de megadonos (§2.5) |
| 3 `dens_titulos` | Atributo principal passa a contar só títulos **fora** de blocos de código (V, ρ, resíduos, perfil, regras). Original vira errata (§2.4) | código × dens_titulos 0,350 → 0,281; tamanho × dens_titulos 0,299 → 0,357; gerador × dens_titulos passa a "relação" não robusta. Regras: 310 → 312; estáveis 157 → 150; estáveis com `dens_titulos` 83 → 76 |
| 4 grupo × reuso | Texto: "abaixo do limiar desta rodada", conciliado com a 002 | Resumo e §10 |
| 5 pares parciais | Listados no §2.1 | 4 pares desprezíveis na base passam em 6% a 57% dos sorteios |
| 6 variável de origem | Nenhuma pendência aberta | — |

A dec. 016 registra as duas medidas novas. A abordagem 2 (regras) foi
recalculada só porque `dens_titulos` mudou; nada mais nela foi alterado.

## Resumo

Os três grupos de achados abaixo estão em ordem decrescente de confiança.

| | Resultado | Limitação no mesmo lugar |
| --- | --- | --- |
| Pares com relação (V ou \|ρ\| ≥ 0,10, Holm) | 20 de 45 (4 fortes). **13 passam também em ≥ 80% dos sorteios de 1 por dono**, mas um deles (localização × reuso) é artefato do representante: ficam **12**. Outros 3 só aparecem com 1 por dono | n grande, p pouco informativo; o critério é o efeito (dec. 014) |
| Empacotamento | Scripts e referências andam juntos (ρ = +0,35; 68% das skills com scripts têm referências, contra 19% das sem scripts). Referências acompanham tamanho (ρ = +0,20) | `has_scripts`/`has_references` usam o critério do coletor |
| Localização × reuso (H4d) | **Refutada.** Com a localização de uma ocorrência sorteada fora de catálogo, a taxa de 2+ donos é 7,1% em `canonical`, 8,4% em `skills-dir` e 8,3% em `other` (V = 0,017; resíduo de `canonical` −1,4). O sinal da iteração 1 (16,8% contra 3,6%) vinha da regra de escolha do representante | a ocorrência sorteada é uma cópia qualquer, não a "origem"; nada se diz sobre onde o conteúdo foi escrito primeiro |
| Reuso × tamanho e empacotamento (H4b, H4c) | **Refutadas**: ρ = +0,03 (tamanho), +0,02 (scripts) e +0,06 (referências) | cópia idêntica é medida estreita de reuso |
| Grupo × atributos | Grupo se relaciona com tamanho (V 0,18), código (0,17), densidade de títulos (0,21), scripts (0,13) e localização (0,15), todos robustos a 1 por dono; grupo × localização se mantém nos conteúdos de uma única ocorrência (0,19). Grupo × reuso: V = 0,07, **abaixo do limiar desta rodada**; a associação pequena concentrada em A01, descrita na 002, não é contradita | relações com grupo herdam R2; grupo × gerador (V 0,34) cai para 0,13 com 1 por dono |
| `dens_titulos` × código/tamanho (ρ +0,43 / −0,58) | Com títulos fora de código, ainda em boa parte **mecânico** (denominador exclui código; efeito de razão com tamanho) | não ler como achado sobre estrutura |
| Regras de associação | 312 regras com suporte ≥ 1% e lift ≥ 1,5; 150 estáveis a 1 por dono. As estáveis repetem os pares da abordagem 1 | regras sem teste por regra; todas as que envolvem `gerador` ou `so_catalogo` caem com 1 por dono; itens de `localizacao` são do representante |

## 1. Base e atributos

São os 10 atributos do plano (dec. 014), com `dens_titulos` corrigido
(dec. 016), na base de 9.647 conteúdos:

| Atributo | Distribuição na base |
| --- | --- |
| `tamanho` | mediana 435 palavras fora de código; quartis 210 / 435 / 845 |
| `codigo` | fração do corpo dentro de blocos de código. 2.864 sem código; tercis dos positivos: até 0,154, até 0,351, acima |
| `dens_titulos` | títulos **fora de código** por 100 palavras; mediana 2,50 (original: 2,80); quartis 1,48 / 2,50 / 4,08 |
| `scripts` | 10,2% |
| `referencias` | 24,0% |
| `fm_estendido` | 54,5% |
| `localizacao` | classe do representante: `skills-dir` 57,8%, `other` 28,2%, `canonical` 13,9% |
| `reuso` | `1_dono` 79,9%, `so_catalogo` 13,0%, `2a4` 4,8%, `5+` 2,4% |
| `gerador` | 11,9% |

O plano dizia que a ausência dos atributos binários tinha suporte de 76% a
90%. Isso não vale para `fm_estendido`: a ausência dele tem suporte de 45%. A
regra de usar só o item de presença foi mantida mesmo assim.

**Regra do representante (verificada no notebook, §2.3).** Dos 2.665
conteúdos da base com mais de uma ocorrência, os 539 com alguma cópia
`canonical` têm representante `canonical` em 100%; os 1.119 sem `canonical`
e com cópias em `skills-dir` e `other` têm representante `skills-dir` em
100%. Conteúdos de 2+ donos têm mediana de 6 ocorrências; os de 1 dono,
mediana 1 (84,5% com uma só).

## 2. Abordagem 1 — associação par a par

- **Pergunta:** quais pares de características das skills variam juntos?
- **Medidas:**
  - V de Cramér nos 45 pares. Atributos numéricos em quartis; `codigo` com
    um nível "0" mais tercis dos positivos.
  - ρ de Spearman nos 28 pares que têm ordem. Nos pares com `reuso`, o ρ usa
    `n_donos_fora_catalogo` e exclui `so_catalogo` (n = 8.390).
- **Correção:** Holm sobre os 73 testes.
- **Critério de relação:** efeito ≥ 0,10 e Holm < 0,05. Efeito ≥ 0,30 conta
  como "forte".
- **Robustez:** um par é robusto se passa o critério em ≥ 80% de 200
  sorteios de 1 conteúdo por dono (semente 42).
- **Condição do χ²:** a menor contagem esperada entre os 45 pares é 13,1.

### 2.1 Os 45 pares

Resultado: 25 pares desprezíveis, 16 com relação e 4 com relação forte. Na
tabela, "1/dono" é a mediana de V nos 200 sorteios, "% sort." é a fração dos
sorteios em que o par passa o critério, e "estrito" é o V no recorte
`rec_estrito_spec` (6.882 conteúdos). Linhas com `dens_titulos` mudaram na
iteração 2; as demais são idênticas à iteração 1.

| Par | V | ρ | Classe | V 1/dono | % sort. | V estrito | Leitura |
| --- | --- | --- | --- | --- | --- | --- | --- |
| tamanho × dens_titulos | 0,357 | −0,58 | forte | 0,336 | 100% | 0,336 | efeito de razão em boa parte (§2.4) |
| scripts × referências | 0,348 | +0,35 | forte | 0,306 | 100% | 0,316 | **robusto** |
| grupo × gerador | 0,340 | — | forte | 0,130 | 99,5% | 0,278 | robusto, mas 2,6× menor com 1 por dono |
| código × dens_titulos | 0,281 | +0,43 | forte | 0,280 | 100% | 0,297 | mecânico em parte (§2.4) |
| localização × gerador | 0,248 | — | relação | 0,090 | 3% | 0,121 | depende de megadonos (também na base de 1 ocorrência, §2.5) |
| grupo × dens_titulos | 0,209 | — | relação | 0,194 | 100% | 0,194 | robusto |
| tamanho × código | 0,200 | +0,00 | relação | 0,201 | 100% | 0,207 | robusto, **não monotônico** |
| tamanho × referências | 0,190 | +0,20 | relação | 0,222 | 100% | 0,203 | **robusto** |
| localização × reuso | 0,190 | — | relação | 0,121 | 100% | 0,184 | **artefato do representante** (§2.3) |
| grupo × tamanho | 0,181 | — | relação | 0,169 | 100% | 0,160 | robusto |
| reuso × gerador | 0,177 | −0,11 | relação | 0,028 | 0% | 0,119 | depende de megadonos |
| grupo × código | 0,169 | — | relação | 0,176 | 100% | 0,174 | robusto |
| grupo × fm_estendido | 0,168 | — | relação | 0,087 | 0% | 0,158 | depende de megadonos |
| fm_estendido × gerador | 0,156 | +0,16 | relação | 0,066 | 0% | 0,120 | depende de megadonos |
| grupo × localização | 0,151 | — | relação | 0,118 | 100% | 0,105 | robusto (H4e); mantém-se em 1 ocorrência (§2.5) |
| referências × reuso | 0,148 | +0,06 | relação | 0,074 | 0% | 0,115 | vem do nível `so_catalogo`, não do grau de reuso |
| grupo × scripts | 0,126 | — | relação | 0,156 | 100% | 0,113 | robusto |
| fm_estendido × localização | 0,109 | — | relação | 0,071 | 0% | 0,019 | depende de megadonos (também em 1 ocorrência) |
| código × scripts | 0,102 | +0,05 | relação | 0,131 | 100% | 0,112 | robusto, no limite (tercis: 0,100) |
| dens_titulos × gerador | 0,093 | +0,10 | relação | 0,037 | 0% | 0,046 | **novo na iteração 2**; só pelo ρ, no limite; depende de megadonos |

**Pares que só aparecem com 1 por dono.** Três pares ficam abaixo de 0,10 na
base e passam em 100% dos sorteios. Os três envolvem atributos de pasta:

| Par | V na base | V com 1 por dono | V em 1 ocorrência (1 por dono) |
| --- | --- | --- | --- |
| scripts × localização | 0,097 | 0,150 | 0,106 (0,155; 100%) |
| grupo × referências | 0,094 | 0,119 | — (sem `localizacao`) |
| referências × localização | 0,042 | 0,134 | 0,088 (0,172; 100%) |

- **Leitura:** donos prolíficos com padrão próprio de pasta diluem essas
  relações na base. Os dois pares com localização se mantêm no controle de
  1 ocorrência (§2.5), então não vêm da regra do representante.
- No recorte estrito, os pares com localização caem (scripts × localização
  vai a 0,010). O recorte tira a classe `other`, e é nela que as skills com
  scripts se concentram (41% contra 27%).

**Pares parcialmente robustos** (ponto 5 do parecer). Ficam abaixo do limiar
na base, mas passam o critério numa parte dos sorteios de 1 por dono. Não
são relação robusta e não são desprezíveis em todas as versões:

| Par | V | ρ | V 1/dono | ρ 1/dono | % sort. | V estrito |
| --- | --- | --- | --- | --- | --- | --- |
| código × fm_estendido | 0,094 | +0,09 | 0,100 | +0,10 | 57% | 0,090 |
| fm_estendido × reuso | 0,070 | +0,05 | 0,099 | +0,08 | 40% | 0,098 |
| tamanho × scripts | 0,090 | +0,09 | 0,092 | +0,10 | 34% | 0,093 |
| dens_titulos × referências | 0,099 | −0,09 | 0,095 | −0,09 | 6% | 0,102 |

Os quatro estão na fronteira de 0,10 e não devem ser citados como relação.
Entre os pares com relação na base, localização × gerador também passa em
alguns sorteios (3%).

**Os outros 17 pares** são desprezíveis em todas as versões: base, 1 por
dono, estrito, tercis e quintis. Entre eles estão grupo × reuso (V 0,068),
tamanho × reuso (0,045), scripts × reuso (0,058), tamanho × localização
(0,024) e scripts × gerador (0,002). A lista completa está em
`003_pares_sensibilidade.csv`. O 45.º par, dens_titulos × reuso, é de
fronteira por discretização: passa com tercis (0,111), não com quartis
(0,093) nem quintis, e em 0% dos sorteios.

**Sensibilidade à discretização:**
- Com tercis e quintis, as classes se mantêm, com três casos de
  fronteira: código × scripts fica abaixo do limiar com tercis (0,100);
  dens_titulos × gerador tem V 0,083 com tercis e só passa pelo ρ (+0,10),
  que não depende da discretização; dens_titulos × reuso passa com tercis
  (0,111).
- Nenhum dos três deve ser citado como relação.

**Comparação com o recorte estrito:** os pares com relação continuam
≥ 0,10, exceto fm_estendido × localização (0,019), que perde o nível
`other`, e dens_titulos × gerador (0,046).

### 2.2 Onde está cada relação: resíduos

Resíduos ajustados, com corte de Bonferroni pelo número de células da
tabela; o arquivo é `003_residuos.csv` (303 de 536 células passam o corte).
Seleção:

- **Grupo × tamanho:**
  - A02 é curto: 42,7% no Q1, resíduo +16,3, mediana de 252 palavras.
  - A00 é longo: 43,5% no Q4 (+15,5), mediana de 734.
  - A01 e A06 também são longos (Q4 +10,1 e +6,4).
- **Grupo × código:**
  - A03 tem 36,6% no tercil alto de código (+12,1).
  - A04 tem o menor número de skills sem código: 17,4% (−12,6).
  - A00 tem 42,5% sem código (+10,1).
  - A01 fica pouco no tercil alto (−12,6).
- **Grupo × dens_titulos (corrigido):**
  - A02 é denso: 46,1% no Q4 (+19,6), mediana 3,89 títulos por 100
    palavras.
  - A01 e A00 são pouco densos: Q1 com 39,8% (+18,0) e 37,6% (+10,6);
    medianas 1,78 e 1,84.
  - A03 e A04 ficam no Q4 acima do esperado (+8,3 e +9,3).
- **Grupo × scripts:**
  - Mais scripts em A04 (15,7%, +8,5), A06 (15,2%, +4,2) e A07 (14,0%, +3,1).
  - Menos em A03 (4,3%, −7,6) e A00 (7,2%, −3,6).
  - Com 1 por dono, A04 fica com 18,7%, A07 com 20,7% e A03 com 4,5%.
- **Grupo × referências** (só passa com 1 por dono):
  - A06 tem mais referências: 34,3% por conteúdo, 37,6% com 1 por dono.
  - A05 tem menos: 13,2% e 14,5%.
- **Grupo × localização** (representante; controle de 1 ocorrência no §2.5):
  - A05 está mais em `canonical` (24,8%, +8,6), assim como A03 (17,6%, +4,1).
  - A02 está mais em `other` (42,6%, +12,8) e A07 também (38,7%, +5,6).
  - A01 está mais em `skills-dir` (64,9%, +7,5) e menos em `other` (−10,5).
- **Grupo × gerador:**
  - A02 (33,0% de gerador, +26,2) e A07 (30,0%, +13,7) concentram os
    geradores.
  - Com 1 por dono, a fração de gerador cai a 4,8% em A02, 2,6% em A07 e
    1,0% no total.
  - A relação continua acima do limiar (V 0,13), mas o tamanho dela vem de
    poucos donos que geram em lote.
- **Tamanho × código** (V 0,20, ρ 0,00): a relação não é monotônica.
  - As skills curtas não têm código: Q1 tem 46,6% em "zero" (+21,0).
  - As longas têm pouco código: Q4 tem 40,5% em "baixo" (+22,8).
  - As skills com mais código ficam no meio.
  - Parte é mecânica: `tamanho` conta palavras fora do código, então uma
    skill com muito código tem tamanho menor.

### 2.3 Localização × reuso (H4d) — refeita na iteração 2

**Por que foi refeita.** Na iteração 1 a localização era a do
representante. Como o coletor escolhe o representante por prioridade
`canonical` > `skills-dir` > `other` (§1), um conteúdo com mais cópias tem
mais chance de ter representante `canonical` por construção. O parecer 003
mostrou que esse mecanismo, e não a localização das cópias, produzia o
sinal.

**Medidas** (tabela 3 × 2 nos 8.390 conteúdos sem `so_catalogo`; 2+ =
`2a4_donos` + `5+_donos`; corte |r| > 2,39; `003_h4d_localizacao_reuso.csv`):

| Medida | Taxa 2+ em `canonical` | em `skills-dir` | em `other` | Resíduo de `canonical` (2+) | Resíduo de `other` (2+) | V 3 × 2 | Lift `5+ → canonical` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Representante (iteração 1; artefato) | 16,8% | 7,8% | 3,6% | **+12,3** | −8,7 | 0,149 | 3,62 |
| **Sorteada fora de catálogo (principal)** | **7,1%** | **8,4%** | **8,3%** | **−1,4** [−2,5; −0,4] | +0,1 [−0,9; +1,4] | **0,017** [0,005; 0,028] | **0,91** |
| Sorteada entre todas as ocorrências | 5,7% | 7,9% | 9,7% | −3,0 [−4,1; −1,9] | +3,3 [+2,1; +4,6] | 0,044 [0,031; 0,057] | 0,76 |
| Sorteada fora de catálogo + 1 por dono | 6,9% | 8,5% | 10,3% | −2,1 [−3,2; −0,9] | +2,3 [+1,0; +3,6] | 0,037 [0,023; 0,052] | 0,75 |

Entre colchetes, quantis 2,5% e 97,5% dos 200 sorteios (semente 43).

Duas verificações sem sorteio:
- **Fração das ocorrências fora de catálogo em cada classe**, média por
  conteúdo: `canonical` 13,1% (1 dono) contra 11,3% (2+ donos);
  `skills-dir` 59,0% contra 60,4%; `other` 27,9% contra 28,3%.
- **Número de ocorrências fixo em 2:** representante `canonical` em 25,9%
  dos conteúdos de 1 dono (n = 556) contra 11,0% dos de 2+ donos (n = 146).
  Com o mesmo número de cópias, a vantagem de `canonical` desaparece e se
  inverte; o sinal da iteração 1 vinha do número de cópias.

**Tabela de 4 níveis.** Com a ocorrência sorteada, o V de 4 níveis
(incluindo `so_catalogo`) é 0,229, mas vem inteiro do nível `so_catalogo`:
72,8% dos conteúdos `so_catalogo` caem em `other` (resíduo +31,4), contra
21,9% a 31,4% nos demais níveis. Entre `1_dono`, `2a4_donos` e `5+_donos`
a fração em `canonical` é 13,1%, 11,6% e 10,5% (resíduos de 2a4 e 5+ entre
−0,5 e +0,1). Com 1 por dono, onde `so_catalogo` quase some (1,2%), o V de
4 níveis cai para 0,076. O que sobra é um fato sobre catálogos (guardam
skills em caminhos `other`), não sobre grau de reuso.

**Resultado de H4d.** Pelo critério do plano (V ≥ 0,10 **e** resíduo de
`canonical` em 2+ donos > 0), H4d é **refutada**: na medida principal o V
3 × 2 é 0,017 e o resíduo de `canonical` é negativo em todas as medidas que
não dependem da regra do representante.

- **O que significa:** não há evidência de que conteúdo copiado por vários
  donos fique mais nos caminhos canônicos. A taxa de reuso é parecida nas
  três classes (7–10%).
- **O sinal negativo de `canonical`** (−1,4 a −3,0) é pequeno, só
  ultrapassa o corte em parte dos sorteios na medida principal, e o V fica
  muito abaixo do limiar. Não é reportado como relação inversa.
- **Explicação alternativa do resultado nulo:** a ocorrência sorteada é uma
  cópia qualquer; se as cópias se distribuíssem de forma diferente da
  origem, a média poderia diluir isso. Distinguir origem de destino exigiria
  datar as ocorrências, o que não se faz nesta fase (parecer 003, ponto 6).
- A explicação "ferramentas de instalação" e a proposta de variável de
  origem da iteração 1 foram **retiradas**: dependiam do sinal, que não
  existe.

### 2.4 Errata (iteração 1): o `dens_titulos` original tinha artefato de medida

**Verificação pós-hoc da iteração 1, não estava no plano.** Em
`s04_atributos_texto.py`:
- `n_palavras_corpo` exclui os blocos de código;
- `n_titulos` conta linhas `# ` também dentro dos blocos de código (são
  comentários de shell e Python).

Medição: 35,2% dos conteúdos têm alguma linha `# ` dentro de código; essas
linhas são 21,7% de todos os "títulos" contados. Na iteração 2 o atributo da
análise é a contagem fora de código (dec. 016). A comparação fica aqui como
errata (`003_artefato_dens_titulos.csv`):

| Par | V / ρ original | V / ρ corrigido (análise) | Classe corrigida |
| --- | --- | --- | --- |
| código × dens_titulos | 0,350 / +0,54 | 0,281 / +0,43 | forte, robusto |
| tamanho × dens_titulos | 0,299 / −0,50 | 0,357 / −0,58 | forte, robusto |
| grupo × dens_titulos | 0,196 | 0,209 | relação, robusto |
| gerador × dens_titulos | 0,079 / +0,08 | 0,093 / +0,10 | relação, não robusto (0%) |
| demais 5 pares | ≤ 0,098 | ≤ 0,099 | desprezíveis |

- **Leitura:** mesmo com a contagem corrigida, código × densidade é em
  parte mecânico: o denominador são as palavras fora do código, e uma skill
  com muito código tem poucas palavras.
- tamanho × densidade é sobretudo efeito de razão: o número de títulos
  cresce menos que o texto, e a densidade cai com o tamanho por construção.
- **Conclusão:** os dois pares fortes com `dens_titulos` **não são achado**
  sobre como as skills se estruturam. Grupo × dens_titulos (A02 denso, A01 e
  A00 pouco densos) pode refletir só o tamanho (A02 é o grupo mais curto;
  A00 e A01, dos mais longos).
- A correção na tabela da base (`n_titulos`) é do Engenheiro de Dados
  (parecer 003, ponto 7b).

### 2.5 Pares com `localizacao` na base de uma única ocorrência

Nos 6.982 conteúdos com uma só ocorrência (4.819 donos; 6.507 `1_dono` e
475 `so_catalogo`) o representante é a própria ocorrência, e a regra de
prioridade não age. 1 por dono: 200 sorteios dentro dessa base (semente 44).
Para atributos do conteúdo, também o V com a ocorrência sorteada fora de
catálogo na base inteira (mediana de 200 sorteios).
Arquivo: `003_localizacao_controle.csv`.

| Par | Base (repr.): V / 1 por dono / % sort. | 1 ocorrência: V / passa | 1 ocorrência, 1 por dono: V / % sort. | V sorteada | Leitura |
| --- | --- | --- | --- | --- | --- |
| grupo × localização | 0,151 / 0,118 / 100% | 0,189 / sim | 0,132 / 100% | 0,155 | **mantém** |
| scripts × localização | 0,097 / 0,150 / 100% | 0,106 / sim | 0,155 / 100% | — (pasta) | **mantém** |
| referências × localização | 0,042 / 0,134 / 100% | 0,088 / não | 0,172 / 100% | — (pasta) | **mantém** com 1 por dono |
| fm_estendido × localização | 0,109 / 0,071 / 0% | 0,135 / sim | 0,076 / 0% | 0,120 | continua dependente de megadonos |
| localização × gerador | 0,248 / 0,090 / 3% | 0,261 / sim | 0,093 / 5% | — (repositório) | continua dependente de megadonos |
| dens_titulos × localização | 0,067 / 0,017 / 0% | 0,101 / sim | 0,032 / 0% | 0,094 | desprezível com 1 por dono |
| código × localização | 0,054 / 0,047 / 0% | 0,067 / não | 0,038 / 0% | 0,065 | desprezível |
| tamanho × localização | 0,024 / 0,035 / 0% | 0,031 / não | 0,035 / 0% | 0,030 | desprezível |
| localização × reuso | 0,190 / 0,121 / 100% | não se aplica | — | 0,229 (4 níveis) | ver §2.3 |

Na base de 1 ocorrência, `reuso` só tem `1_dono` e `so_catalogo`, então o
par localização × reuso não mede grau de reuso ali.

**Grupo × localização nos conteúdos de uma ocorrência**
(`003_grupo_localizacao_1ocorr.csv`):

| Grupo | `canonical` repr. → 1 ocorr. | `other` repr. → 1 ocorr. |
| --- | --- | --- |
| A05 Versionamento | 24,8% → 23,8% | 18,2% → 18,4% |
| A03 Código e testes | 17,6% → 15,0% | 21,2% → 24,5% |
| A01 Fluxo do agente | 15,9% → 13,6% | 19,2% → 20,8% |
| A02 Boas práticas | 8,5% → 4,2% | 42,6% → 53,7% |
| A07 Ciência de dados | 10,4% → 8,8% | 38,7% → 41,9% |
| Todos | 13,9% → 11,5% | 28,2% → 32,0% |

- A05 continua com a maior fração em `canonical` (o dobro da média), e A02
  com a maior em `other`. A diferença entre A01 e A05 em `canonical` não vem
  da diferença de reuso entre os grupos (parecer 003, ponto 2).
- **Limitação do controle:** a base de 1 ocorrência é a população de
  conteúdo não copiado. O controle mostra que a relação existe sem a regra
  do representante, não que ela tem o mesmo tamanho entre conteúdos
  copiados.

## 3. Perfil dos grupos

Arquivo `003_perfil_grupos.csv`; figura `003_perfil_grupos.png`. Os valores
estão em pares "por conteúdo / 1 por dono" (média de 200 sorteios).
Mediana de palavras: A02 tem a menor. Mediana de código: A00 tem a menor.
Fora `med_dens_titulos` (agora corrigido; ver §2.2), os números são os da
iteração 1. As colunas de localização são do representante; o controle está
no §2.5.

| Grupo (provisório) | Mediana de palavras | Mediana de código | % scripts | % referências | % fm_estendido | % gerador | % canonical | % other | % 2+ donos |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A00 Negócio, produto, pesquisa | 734 / 762 | 0,04 / 0,04 | 7 / 8 | 26 / 33 | 58 / 50 | 13 / 2 | 11 / 16 | 34 / 26 | 6,8 / 8,4 |
| A01 Fluxo do agente | 569 / 580 | 0,09 / 0,08 | 9 / 11 | 25 / 27 | 48 / 45 | 3 / 0 | 16 / 18 | 19 / 15 | 5,5 / 6,0 |
| A02 Boas práticas, seg., operação | 252 / 240 | 0,12 / 0,10 | 10 / 12 | 24 / 28 | 68 / 56 | 33 / 5 | 8 / 15 | 43 / 22 | 7,3 / 12,4 |
| A03 Código e testes | 365 / 364 | 0,22 / 0,20 | 4 / 5 | 23 / 26 | 45 / 42 | 3 / 0 | 18 / 23 | 21 / 14 | 8,2 / 9,7 |
| A04 Ferramentas, APIs, CLI | 359 / 367 | 0,23 / 0,21 | 16 / 19 | 23 / 27 | 56 / 50 | 13 / 1 | 11 / 16 | 31 / 24 | 7,9 / 9,4 |
| A05 Versionamento | 379 / 390 | 0,15 / 0,13 | 7 / 8 | 13 / 15 | 51 / 48 | 4 / 0 | 25 / 30 | 18 / 10 | 5,5 / 5,7 |
| A06 UI e design | 601 / 620 | 0,12 / 0,11 | 15 / 16 | 34 / 38 | 49 / 44 | 4 / 0 | 17 / 21 | 24 / 19 | 11,4 / 12,1 |
| A07 Ciência de dados | 501 / 499 | 0,18 / 0,23 | 14 / 21 | 24 / 36 | 70 / 58 | 30 / 3 | 10 / 18 | 39 / 31 | 5,8 / 9,9 |
| Todos | 435 / 469 | 0,13 / 0,12 | 10 / 11 | 24 / 28 | 55 / 48 | 12 / 1 | 14 / 19 | 28 / 19 | 7,1 / 8,5 |

A coluna "% 2+ donos" é `2a4` + `5+` sobre todos os níveis, incluindo
`so_catalogo`. Por isso difere da taxa da 002, que exclui `so_catalogo`.

**O que muda com 1 por dono:**
- A fração de gerador cai em todos os grupos (12% → 1%), e `so_catalogo`
  também (13% → 1,2%).
- A02 e A07 são os grupos com a faixa mais larga em gerador, fm_estendido e
  `other`. Isso é coerente com a 002: o perfil deles é puxado por poucos
  donos que geram em lote.
- Com 1 por dono, A02 tem a maior fração de 5+ donos (5,5%). É coerente com
  R8: o sinal de reuso de A02 aparece quando se tira o peso de megadonos.

**O que fica estável nas duas ponderações:**
- A02 é o grupo mais curto e A00 o mais longo.
- A03 e A04 têm mais código; A00 tem menos.
- A04, A06 e A07 têm mais scripts; A03 tem menos.
- A06 tem mais referências e A05 menos.
- A05 tem a maior fração em `canonical`, também nos conteúdos de uma
  ocorrência (23,8%, §2.5).
- A02 tem a maior densidade de títulos (3,89 / 3,59) e A01 a menor
  (1,78 / 1,65).

## 4. Abordagem 2 — regras de associação

Parâmetros (dec. 015), sem mudança:
- 31 itens;
- antecedente de até 2 itens e consequente de 1;
- suporte ≥ 1% e lift ≥ 1,5;
- poda de redundância nas regras com 2 itens no antecedente;
- estabilidade = fração dos 200 sorteios de 1 por dono em que a regra se
  mantém.

Os itens de `dens_titulos` usam o atributo corrigido; os de `localizacao`
continuam do representante (dec. 016).

### 4.1 Sensibilidade aos cortes (`003_regras_sensibilidade.csv`)

| Suporte mín. | Lift mín. | Regras | De 1 item | Estáveis (≥ 80%) | Estáveis de 1 item |
| --- | --- | --- | --- | --- | --- |
| 0,5% | 1,3 | 701 | 100 | 404 | 76 |
| 0,5% | 1,5 | 481 | 52 | 249 | 32 |
| 0,5% | 2,0 | 195 | 16 | 94 | 12 |
| 1% | 1,3 | 443 | 92 | 250 | 62 |
| **1%** | **1,5** | **312** | **50** | **150** | **28** |
| 1% | 2,0 | 139 | 16 | 59 | 10 |
| 2% | 1,3 | 244 | 78 | 139 | 54 |
| 2% | 1,5 | 174 | 42 | 84 | 24 |
| 2% | 2,0 | 84 | 12 | 37 | 8 |

- O número de regras depende muito do corte: de 84 a 701.
- Em todos os cortes, cerca de metade das regras é estável (42% a 58%).
- Nenhum corte é "o certo". As regras servem para localizar combinações,
  não para contar padrões.

### 4.2 Regras estáveis de 1 item (14 pares de itens distintos)

| Regra | Suporte (n) | Confiança | Lift | Lift 1/dono |
| --- | --- | --- | --- | --- |
| reuso=5+_donos → localização=canonical | 115 | 0,50 | 3,62 | 2,67 |
| scripts → referências | 670 | 0,68 | 2,84 | 2,38 |
| tamanho=Q4 → dens_titulos=Q1 | 1.363 | 0,57 | 2,26 | 2,05 |
| dens_titulos=Q4 → tamanho=Q1 | 1.361 | 0,56 | 2,25 | 2,35 |
| código=alto → dens_titulos=Q4 | 1.268 | 0,56 | 2,24 | 2,55 |
| grupo=A02 → dens_titulos=Q4 | 638 | 0,46 | 1,84 | 2,11 |
| grupo=A05 → localização=canonical | 173 | 0,25 | 1,78 | 1,57 |
| grupo=A00 → tamanho=Q4 | 503 | 0,44 | 1,74 | 1,70 |
| código=baixo → tamanho=Q4 | 977 | 0,43 | 1,73 | 1,62 |
| grupo=A02 → tamanho=Q1 | 591 | 0,43 | 1,70 | 1,92 |
| código=baixo → dens_titulos=Q1 | 941 | 0,42 | 1,66 | 1,56 |
| tamanho=Q1 → código=zero | 1.128 | 0,47 | 1,57 | 1,65 |
| grupo=A03 → código=alto | 477 | 0,37 | 1,56 | 1,66 |
| scripts → grupo=A04 | 281 | 0,29 | 1,53 | 1,63 |

**A primeira regra é artefato do representante.** Com a localização de uma
ocorrência sorteada fora de catálogo, o lift de `reuso=5+_donos →
localização=canonical` é 0,91 (0,75 com 1 por dono; §2.3). A estabilidade
a 1 por dono não protege contra a regra de escolha. `grupo=A05 →
canonical` tem apoio no controle de 1 ocorrência (§2.5).

Regras estáveis com 2 itens no antecedente: 122. As de maior lift:

| Regra | Lift |
| --- | --- |
| grupo=A04 & referências → scripts | 3,97 |
| referências & localização=other → scripts | 3,80 |
| código=zero & dens_titulos=Q4 → tamanho=Q1 | 3,50 |
| tamanho=Q4 & scripts → referências | 3,30 |

Quase todas as outras combinam tamanho, código e dens_titulos, que são em
parte mecânicos (§2.4). 28 das 150 regras estáveis têm um item de
`localizacao` e herdam a ressalva do representante; as que ligam
localização a scripts e referências têm apoio no §2.5.

### 4.3 Regras que não resistem a 1 por dono

Todas as regras com `gerador=sim` caem com 1 por dono (estabilidade 0%).
Exemplos:
- `grupo=A02 → gerador` (lift 2,78);
- `localização=other → gerador` (2,03);
- `fm_estendido & localização=other → gerador` (2,52).

Também caem todas as regras com `reuso=so_catalogo`, por exemplo
`localização=other → so_catalogo` (1,78), e duas regras de grupo:
- `grupo=A02 → localização=other` (lift 1,51; com 1 por dono, 1,15);
- `grupo=A01 → dens_titulos=Q1` (1,59; com 1 por dono, 1,46).

Essas combinações existem na base, mas vêm de poucos donos.

### 4.4 Comparação entre as abordagens

- Das 150 regras estáveis, 114 envolvem só pares que a abordagem 1 marcou
  como relação. As outras 36 têm algum par desprezível na base.
- **Concordância:** os pares robustos da abordagem 1 são os que mais geram
  regras estáveis:

  | Par | Regras estáveis |
  | --- | --- |
  | código × dens_titulos | 39 |
  | tamanho × código | 32 |
  | tamanho × dens_titulos | 31 |
  | grupo × código | 29 |
  | grupo × tamanho | 25 |
  | grupo × dens_titulos | 23 |

- 76 das 150 regras estáveis envolvem `dens_titulos` (83 de 157 na
  iteração 1), e 94 envolvem `dens_titulos` ou o par tamanho × código. A
  correção de medida tirou o comentário de código da conta, mas não o
  efeito de razão: essas regras continuam sendo, em boa parte, mecânicas.
- **O que as regras acrescentam:** localizam relações que o V médio dilui.
  - `scripts → referências` dentro de `localização=other` (lift 3,8). Esse
    padrão é o mesmo que faz scripts × localização aparecer com 1 por dono,
    e se mantém no controle de 1 ocorrência.
  - `fm_estendido & reuso=2a4_donos → código=alto` (lift 1,77) é estável
    (100%), mas os pares código × reuso e fm_estendido × código são
    desprezíveis: a relação existe num nível só e não sustenta "reuso se
    relaciona com código". (Na iteração 1 o exemplo era
    `dens_titulos=Q4 & reuso=2a4_donos → código=alto`, que deixou de ser
    estável com a medida corrigida.)
- **Discordância:** pares que são relação na abordagem 1 mas não têm
  nenhuma regra estável:
  - grupo × gerador, localização × gerador, reuso × gerador,
    fm_estendido × gerador e dens_titulos × gerador;
  - referências × reuso, fm_estendido × localização.

  São justamente os pares que dependem de megadonos. As duas abordagens
  concordam que eles não resistem à ponderação por dono, exceto grupo ×
  gerador, que a abordagem 1 mantém com V reduzido (0,13).
- **Onde as duas falham juntas:** localização × reuso passa nas duas
  (V robusto; regra estável), e as duas estão erradas pelo mesmo motivo. A
  ponderação por dono não substitui o controle da regra do representante.
- **Balanço:** a abordagem 2 não trouxe nenhuma relação forte nova. Ela
  serve para localizar em que níveis as relações da abordagem 1 se
  concentram e confirma, por outro caminho, quais dependem de donos
  prolíficos.

## 5. Hipóteses

| | Tipo | Previsto | Observado | Resultado |
| --- | --- | --- | --- | --- |
| H4a | prévia | ρ(scripts, referências) ≥ 0,10, robusto | ρ = +0,35; 100% dos sorteios | sustentada |
| H4b | prévia | ρ(tamanho, reuso) ≥ +0,10 | ρ = +0,03 (1 por dono +0,04) | **refutada** |
| H4c | prévia | ρ(reuso, scripts) ou ρ(reuso, referências) ≥ +0,10 | +0,02 e +0,06 | **refutada** |
| H4d | prévia | V(localização, reuso) ≥ 0,10 e resíduo de canonical em 2+ > 0 | ocorrência sorteada: V 3 × 2 = 0,017, resíduo de canonical −1,4 (−3,0 entre todas as ocorrências; −2,1 com 1 por dono). V de 4 níveis 0,229 vem só de `so_catalogo` (0,076 com 1 por dono). Representante (artefato): V 0,19, resíduo +12,3 | **refutada** (iteração 1: "sustentada", errado) |
| H4e | exploratória | V(grupo, localização) ≈ 0,15 | 0,151 (1 por dono 0,118); 1 ocorrência 0,189 (1 por dono 0,132) | replica a 001 (mesmos dados); não depende da regra do representante |
| H4f | exploratória | A02 o mais curto; A00 e A06 entre os 3 mais longos | A02 252; A00 734, A06 601, A01 569 | sustentada (mesmos dados) |
| H4g | exploratória | resíduo de A02 × gerador acima do corte | +26,2 (corte 2,96) | sustentada, mas cai com 1 por dono |
| H4h | exploratória | mediana de código de A03 e A04 > A00, A01, A02 | 0,22 e 0,23 contra 0,04, 0,09, 0,12 | sustentada (pode ser circular, R2) |

As hipóteses exploratórias não são confirmação: as direções vieram de 001 e
002, sobre os mesmos dados.

## 6. Comparações múltiplas

- **Abordagem 1:** 73 testes (45 χ² + 28 ρ) com Holm, α = 0,05.
  - Com n = 9.647, 61 dos 73 testes têm Holm < 0,05 (40 dos 45 χ² e 21
    dos 28 ρ).
  - Por isso o critério de relação é o efeito ≥ 0,10, declarado no plano.
  - Nos 200 sorteios, Holm foi aplicado de novo dentro de cada sorteio.
  - **O limiar é conservador para tabelas grandes.** O mesmo 0,10 vale para
    tabelas 2 × 2 e para 8 × 4. Para grupo × reuso, V = 0,068 com
    min(k) − 1 = 3 equivale a w ≈ 0,12, que pela convenção de Cohen já é
    efeito pequeno. "Abaixo do limiar" não quer dizer "sem relação".
- **Resíduos:** Bonferroni pelo número de células de cada tabela. Os 536
  resíduos estão salvos; 303 passam o corte, e nenhum foi escolhido por
  passar.
- **H4d:** tabelas 3 × 2 e de 4 níveis adicionais, fora dos 73 testes. Na
  medida principal o V está muito abaixo do limiar, e nenhuma correção
  mudaria a conclusão.
- **Controle de 1 ocorrência (§2.5):** 73 testes por versão, com Holm
  dentro da versão (e dentro de cada sorteio), mesmo critério da base.
- **Regras:** sem teste por regra (dec. 015). O filtro é a estabilidade por
  dono, e o número de regras depende do corte (§4.1).
- **§2.4:** errata, sem teste novo.

## 7. Análises executadas

Todas estão reportadas acima:
1. V e ρ nos 45/28 pares;
2. 200 sorteios de 1 por dono;
3. recorte estrito;
4. tercis e quintis;
5. resíduos dos 45 pares;
6. localização × reuso: representante, ocorrência sorteada (fora de
   catálogo, todas, + 1 por dono), fração de ocorrências, nº de ocorrências
   fixo em 2, tabela de 4 níveis (iteração 2);
7. pares com localização na base de 1 ocorrência, por conteúdo e 1 por dono,
   e com ocorrência sorteada (iteração 2);
8. grupo × localização na base de 1 ocorrência (iteração 2);
9. perfil dos grupos (por conteúdo e 1 por dono);
10. regras na grade de 9 cortes;
11. estabilidade das regras;
12. comparação entre as abordagens;
13. comparação do `dens_titulos` original com o corrigido (errata).

Nenhuma outra análise foi rodada.

## 8. Explicações alternativas, por achado

- **Scripts × referências:**
  - O coletor pode classificar a mesma pasta "rica" pelos dois critérios.
  - Templates de pacote com pastas `scripts/` e `references/` podem ser
    copiados como estrutura.
  - A robustez a 1 por dono enfraquece a segunda explicação, mas não a
    primeira.
- **Localização × reuso:** o sinal da iteração 1 era produzido pela regra
  de escolha do representante (§2.3). Com uma medida que não depende dela,
  não há relação acima do limiar. O resultado nulo pode, em tese, esconder
  uma diferença entre a localização da origem e a das cópias; isso não foi
  testado e fica como limitação (§9), sem pedido de coluna nova.
- **Grupo × localização (A05 mais em `canonical`, A02 mais em `other`):**
  - Não vem da regra do representante (mantém-se em 1 ocorrência).
  - Pode refletir o tipo de projeto que cada grupo frequenta (repositórios
    de configuração de agente contra repositórios de aplicação), e não o
    assunto da skill. Distinguir exigiria atributos do repositório que esta
    rodada não usa.
  - A02 em `other` coincide com geradores em lote (§4.3), mas se mantém na
    base de 1 ocorrência por conteúdo; com 1 por dono a diferença de A02
    diminui (§3).
- **Grupo × tamanho, código e scripts:**
  - Se os grupos forem de forma (R2), a relação com atributos de forma é
    esperada por construção.
  - O TF-IDF não viu os blocos de código (`texto_limpo` os remove), mas viu
    o vocabulário em volta deles.
  - Grupo × scripts e grupo × referências não têm essa circularidade: são
    atributos da pasta, que o texto não contém. São as relações de grupo
    menos ameaçadas por R2.
- **Grupo × gerador:** geradores em lote produzem muitos conteúdos de um
  assunto só. É replicação, não preferência temática da população.
- **Reuso não acompanha tamanho, empacotamento nem localização:**
  - Cópia idêntica é uma medida estreita (R7, 002 §2.5).
  - Skills grandes e empacotadas podem ser copiadas com modificações e por
    isso não aparecem como o mesmo `file_sha`.

## 9. Limitações

- Rótulos provisórios; grupos de k = 8 grossos; R2 vale para todo par com
  `grupo`.
- `localizacao`, `gerador` e os atributos de pasta são do representante
  (dec. 001), escolhido por prioridade de classe. Os pares com
  `localizacao` foram conferidos (§2.3, §2.5); as regras com itens de
  `localizacao` não foram recalculadas com a ocorrência sorteada, e só as
  que têm apoio no §2.5 devem ser citadas.
- O controle de 1 ocorrência muda a população (conteúdo não copiado).
- A ocorrência sorteada é uma cópia qualquer; não há variável de origem
  (primeira ocorrência), e a pergunta "onde o conteúdo nasce × para onde é
  copiado" fica sem resposta nesta fase.
- `has_scripts`/`has_references` usam o critério do coletor, sem validação.
- `dens_titulos` foi recontado no notebook; a coluna `n_titulos` da base
  continua com o defeito até o Engenheiro corrigi-la.
- `tamanho` exclui código, o que torna tamanho × código e os pares com
  `dens_titulos` em parte mecânicos.
- V depende da discretização (testada com tercis e quintis) e é
  conservador para tabelas com muitas categorias, como as que envolvem
  `grupo` (§6).
- Conteúdos do mesmo dono não são independentes (R6). Por isso a robustez a
  1 por dono é o critério; os p da base são otimistas.
- Sem controle de popularidade, e sem variável adequada para isso (R7).
- Só inglês: 9.647 dos 11.098 da população principal. As proporções por
  conteúdo generalizam para o conjunto completo; as contagens por dono não.

## 10. O que isto permite e não permite afirmar

**Permite:** nas skills em inglês da amostra, estas relações de efeito
pequeno a moderado resistem à ponderação por dono:
- scripts e referências co-ocorrem (ρ = 0,35);
- referências acompanham tamanho (ρ = 0,20);
- os grupos provisórios diferem em tamanho, quantidade de código,
  empacotamento com scripts e localização (V 0,13–0,21); a diferença de
  localização (A05 mais em `canonical`, A02 mais em `other`) se mantém nos
  conteúdos de uma única ocorrência;
- a classe de localização se relaciona com a presença de scripts e de
  referências quando se pondera por dono, também sem a regra do
  representante;
- grupo × reuso fica **abaixo do limiar desta rodada** (V 0,07, com 4
  níveis e `so_catalogo`); a associação pequena concentrada em A01, descrita
  na 002 (2 faixas, sem `so_catalogo`), não é contradita.

Três hipóteses prévias foram refutadas:
- reuso não acompanha tamanho nem empacotamento (ρ ≤ 0,06);
- com uma localização que não depende da regra do representante, conteúdo
  copiado por 2+ donos não está mais nos caminhos canônicos (taxa de reuso
  de 7–8% nas três classes; V 0,017).

**Não permite:**
- dizer que conteúdo reutilizado fica nos caminhos canônicos (era artefato
  da regra do representante);
- usar `localizacao` do representante em qualquer cruzamento com número de
  cópias ou reuso sem um controle como o do §2.3;
- ler as relações com `dens_titulos` como achado sobre estrutura (são em
  parte mecânicas);
- citar grupo × gerador, localização × gerador, grupo × fm_estendido,
  fm_estendido × localização, dens_titulos × gerador ou referências × reuso
  como características da população, porque dependem de megadonos ou do
  nível `so_catalogo`;
- citar os pares parcialmente robustos ou de fronteira (§2.1) como relação;
- tratar as regras como padrões contados, porque o número depende do corte;
- afirmar causalidade;
- usar rótulos provisórios como tipos de conhecimento validados.

## 11. Pronto para avaliação

- Plano escrito antes (iteração 1); a iteração 2 se limita aos pontos 1–5
  do parecer 003, listados no §0.
- Decisões 014, 015 e 016 registradas.
- Duas abordagens comparadas (§4.4).
- Todas as análises reportadas, inclusive as hipóteses refutadas, os pares
  desprezíveis e os parciais.
- Cada resultado vem com limitação e explicações alternativas.
