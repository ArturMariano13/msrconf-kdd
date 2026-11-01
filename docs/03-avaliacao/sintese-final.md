# Síntese final — primeira fase (objetivos de mineração 1–5)

- **Data:** 2026-10-19 · **Agente:** Avaliador
- **Base dos pareceres:**
  - `001-parecer.md`: objetivos 1 e 5, ACEITO com R1–R4.
  - `002-parecer.md`: objetivos 2 e 3, ACEITO com R5–R8.
  - `003-parecer.md`: objetivo 4, iteração 1, REVISAR.
  - `003-parecer-it2.md`: objetivo 4, iteração 2, ACEITO com R9–R12.
- **Uso:** base da Etapa 3 (artigo no formato do MSR 2027 Mining Challenge). Diz o que o trabalho mostrou, com que confiança, com que limitações e o que não foi possível concluir.

## Escopo do que foi mostrado

Todos os resultados abaixo valem dentro deste recorte, e só nele.

- **Dados:** amostra de 277 MB do GitSkills, com os 13.000 conteúdos de menor hash (0,69% dos conteúdos do conjunto completo).
- **População principal:** 11.098 conteúdos distintos (front matter válido, não symlink, corpo com 20 ou mais palavras). O estudo cobre só os 9.657 em inglês (dec. 012). Os 1.441 em outros idiomas (13%) aparecem só como contagem.
- **Unidade de análise:** conteúdo distinto (`file_sha`).
- **Partição de referência:** K-Means k = 8 sobre TF-IDF/LSA (rodada 001), escolhida pela dupla (P5).
- **Rótulos dos grupos:** provisórios, dados por um único leitor (o Minerador). **Os nomes dos grupos usados aqui não são categorias. A taxonomia é decisão da dupla, que ainda não nomeou os grupos.** Não há anotação manual nem medida de concordância (dec. 012). Essa ausência de validação entre avaliadores é ameaça à validade e deve ser declarada no artigo.
- **Processo:** o mais simples que respondesse a cada objetivo (dec. 012). Sem embeddings, sem representação multilíngue, sem classificador.
- **Conjunto completo (41 GB):** nada foi replicado nele (invariante 4).

**Graus de confiança usados nesta síntese:**
- **Alta:** reprodutível, com efeito acima do limiar declarado e resistente às ponderações e controles testados (1 por dono, recorte estrito, sem catálogos).
- **Média:** reprodutível, mas dependente de uma ponderação ou de um controle parcial, ou com explicação alternativa relevante não descartada.
- **Baixa:** exploratório, limítrofe ou dependente de leitura não validada.

## Objetivo 1 — Tipos de conhecimento de ES presentes nas skills

**O que foi mostrado.**
- **Grupos:** as skills em inglês se organizam em 8 grupos amplos. Rótulos provisórios: fluxo de trabalho do agente; ferramentas, APIs e CLI; boas práticas, segurança e operação; construção de código e testes; negócio, produto e pesquisa; versionamento; UI e design visual; ciência de dados.
- **Estabilidade:** os grupos são estáveis (0,85 por subamostragem) e reprodutíveis. A reexecução do Avaliador deu ARI 1,0.
- **Concordância entre algoritmos:** são reproduzidos por um segundo algoritmo (NMF): NMI 0,53, e 7 de 8 grupos com tópico correspondente.
- **Conteúdo não visto:** a estrutura se mantém (silhueta e NPMI dentro de ±0,013), inclusive entre donos que não aparecem no treino (NPMI 0,188 contra 0,204).
- **Contínuo:** o texto é um contínuo. A silhueta fica abaixo de 0,1 em 13 de 14 configurações, e não há fronteiras nítidas entre tipos.

**Confiança.**
- **Média:** existência de uma estrutura temática estável em ~8 grupos.
- **Baixa:** leitura desses grupos como "tipos de conhecimento de ES".

**Limitações que acompanham o achado.**
- **R1:** a escolha da partição K-Means **não** seguiu o critério pré-registrado (maior coerência). A NMF tem coerência maior mesmo sem os tópicos-template (0,225 contra 0,204). A escolha se apoia em estabilidade e na ausência de grupo dominado por um dono.
- **R2:** contra partições aleatórias com os mesmos tamanhos (NPMI 0,138, p95 0,141), três grupos ficam só 0,01–0,02 acima do acaso: fluxo do agente, ferramentas e negócio/produto, que somam 52,8% do treino. Podem ser grupos de *forma* do texto (vocabulário de procedimento), não de *assunto*. Só versionamento (0,296) e UI (0,364) são temáticos sem ambiguidade.
- **R3:** frações do tipo "4 de 8 grupos são de ES" ou "~18% fora de ES" **não são achado**. Classificar um grupo como de ES ou não cabe à dupla.
- **Atribuição rígida:** a atribuição é de um grupo por skill, embora 54% das skills sejam mistas na NMF.
- **Áreas finas:** testes, segurança, requisitos e revisão de código só aparecem na visão k = 20, que é instável (estabilidade 0,54) e ficou fora desta fase (P5).

**O que não foi possível concluir.**
- Quais são os tipos de conhecimento de ES. Isso depende da nomeação pela dupla.
- **Ausências:** manutenção e refatoração, arquitetura, gestão de dependências, documentação como prática, desempenho e acessibilidade não formam grupo próprio na visão k = 20. Isso **não prova ausência**, porque esses temas podem estar diluídos sob vocabulário de procedimento. A busca dirigida que verificaria isso não foi feita nesta fase. O objetivo de negócio dá peso às ausências, e por isso esta é a lacuna mais relevante para o artigo.

## Objetivo 2 — Atividades e práticas mais representadas

**O que foi mostrado.**
- **Faixas de proporção:** a proporção de cada grupo depende de quanto peso se dá a donos prolíficos, e por isso é dada como faixa entre "por conteúdo" e "1 conteúdo por dono".
- **Os dois maiores em qualquer ponderação:**
  - fluxo de trabalho do agente: 22,2–28,0%;
  - ferramentas, APIs e CLI: 17,8–18,6%.
- **Grupos sensíveis à ponderação:**
  - boas práticas, segurança e operação: 14,4% por conteúdo e 8,1% com 1 por dono. Em donos novos, 5,7%.
  - ciência de dados: 3,7–5,8%.
  - Os dois são sustentados por poucos donos e por geradores em lote. Boas práticas tem 33,6% de geradores; ciência de dados tem um dono com 14,6%.
- **Grupos com faixa estreita (≤ 1,7 ponto):** construção de código e testes (13,5–15,1%), negócio/produto (11,1–12,0%), versionamento (7,2–8,9%) e UI (6,3–7,3%).

**Confiança.**
- **Alta:** as faixas como descrição da partição.
- **Baixa:** a leitura como "atividades de ES mais frequentes".

**Limitações que acompanham o achado.**
- **R4:** toda proporção é citada com a faixa. Em donos não vistos, as proporções mudam até 9 pontos.
- **R2:** os dois maiores grupos são justamente os de coerência próxima do acaso. O tamanho deles pode medir forma, não tema.
- **Granularidade:** os grupos são grossos. Nada se afirma sobre atividades finas.

**O que não foi possível concluir.** Que alguma atividade de ES específica seja "a mais representada". A frase que os dados sustentam é: *"a maior parte das skills, por conteúdo e sobretudo por autor, descreve como o agente deve conduzir o trabalho e usar ferramentas, e não uma área técnica de ES delimitada"*. Ela vem com R2, porque esse padrão pode ser de forma.

## Objetivo 3 — Conhecimento geral vs. específico (operacionalizado por `faixa_reuso`)

**Operacionalização (dec. 012 e 013).**
- **Específico:** conteúdo presente em 1 dono.
- **Geral:** conteúdo idêntico em 2 ou mais donos fora de catálogos.
- **Fora do teste:** `so_catalogo`, porque replicação em massa não é reuso entre projetos.

**O que foi mostrado.**
- **Associação grupo × reuso:** pequena, com χ² = 39,1, gl 7, p = 1,8 × 10⁻⁶ e V = 0,068.
- **Teste sem dependência entre conteúdos do mesmo dono:** com 1 conteúdo por dono a associação se mantém (χ² médio 42,0; p máximo 2,8 × 10⁻⁵ em 200 sorteios).
- **Fluxo de trabalho do agente:** **sub-representado** entre conteúdos copiados por 2+ donos sob todas as ponderações testadas:
  - principal: r = −4,07;
  - recorte estrito: r = −5,49;
  - com 1 por dono: abaixo do corte em 200 de 200 sorteios, média −4,51.
- **Reuso não acompanha as características do conteúdo (rodada 003):**
  - tamanho: ρ +0,03;
  - presença de scripts: ρ +0,02;
  - presença de referências: ρ +0,06;
  - localização: V 0,017, com localização de uma ocorrência sorteada.

**Confiança.**
- **Média:** o resultado sobre fluxo do agente. É robusto às ponderações, mas a hipótese é exploratória, formada sobre os mesmos dados na rodada 001.
- **Alta:** as três hipóteses prévias refutadas (tamanho, empacotamento e localização não acompanham reuso).

**Limitações que acompanham o achado.**
- **R5:** a sobre-representação de UI e design visual (r +3,94) é **frágil**:
  - com 1 por dono, passa o corte em só 46% dos sorteios;
  - sem um pacote de skills de design, cai para +2,67, abaixo do corte;
  - por estrelas do repositório representante, só é significativa no tercil baixo.

  Não citar UI com o mesmo peso de fluxo do agente.
- **R6:** o χ² principal trata conteúdos do mesmo dono como independentes. O p é otimista, mas o resultado se mantém com 1 por dono.
- **R7:** não há controle de popularidade. `max_stars_entre_repos` é circular, porque cresce com o número de cópias (mediana 1 contra 49,5). Não existe variável de popularidade da origem.
- **R8:** o grupo boas práticas só aparece associado a reuso quando se retira o peso de catálogos e megadonos: +0,85 no principal, +3,29 no estrito e cerca de +3,4 com 1 por dono. Não citar sem a ponderação, nem como "associado" nem como "não associado".
- **Medida estreita:** reuso por cópia idêntica é medida estreita de generalidade. Conhecimento geral pode ser reescrito, e então não aparece como o mesmo `file_sha`. Reuso fora de catálogo é raro (8,2%).
- **Hipótese exploratória:** o resultado é exploratório e não confirmatório.

**O que não foi possível concluir.**
- Que fluxo do agente seja "conhecimento específico" e UI "conhecimento geral". Popularidade, templates e forma do texto (R2) não foram descartados.
- Nada sobre generalidade medida pelo conteúdo, que exigiria anotação.

## Objetivo 4 — Padrões e relações entre as características das skills

**O que foi mostrado.** São 10 atributos e 45 pares. Uma relação foi definida como efeito ≥ 0,10, Holm < 0,05 e robustez a 1 por dono em ≥ 80% dos sorteios. Os resultados se agrupam assim:
- **Relações de efeito pequeno a moderado que resistem à ponderação por dono:**
  - **empacotamento:** scripts e referências co-ocorrem (ρ = +0,35; 68% das skills com scripts têm referências, contra 19% das sem scripts);
  - **referências e tamanho:** referências acompanham o tamanho do texto (ρ = +0,20);
  - **grupos e atributos de forma:** os grupos provisórios diferem em tamanho, quantidade de código, presença de scripts e densidade de títulos (V 0,13–0,21);
  - **grupos e localização:** os grupos provisórios também diferem em localização. Versionamento tem cerca do dobro da média em caminhos canônicos de agente, e boas práticas tem mais em caminhos `other`. Isso se mantém nos conteúdos de uma única ocorrência (V 0,189).
- **Hipóteses refutadas:** H4b, H4c e H4d (ver objetivo 3).
- **Relações que dependem de megadonos e de geradores em lote, e caem com 1 por dono:**
  - grupo × gerador, que vai de 0,34 a 0,13;
  - localização × gerador;
  - grupo × front matter estendido;
  - front matter estendido × localização;
  - referências × reuso.
- **Regras de associação (segunda abordagem):** 312 regras e 150 estáveis. Não trouxeram relação nova. Servem para localizar em que níveis as relações se concentram.

**Confiança.**
- **Alta:** scripts × referências e referências × tamanho, e as hipóteses refutadas.
- **Média:** grupo × atributos, por R2 e R12.

**Limitações que acompanham o achado.**
- **R9:** a classe de localização do representante não serve para cruzar com nada ligado ao número de cópias. O coletor escolhe o representante por prioridade (`canonical` > `skills-dir` > `other`, 100% dos casos verificados). Na iteração 1 isso produziu um achado falso (V 0,149, resíduo +12,3), que desaparece com a localização de uma ocorrência sorteada (V 0,017, resíduo −1,4).
- **R10:** as regras com itens de localização usam o representante. As regras `5+_donos ↔ canonical` são artefato e não devem ser citadas. `A04 & scripts → other` é limítrofe. As outras 25 se mantêm com localização sorteada.
- **R11:** relações com densidade de títulos são em boa parte mecânicas, por efeito de razão com o tamanho e porque o denominador exclui código. A coluna `n_titulos` da base conta comentários dentro de blocos de código. A rodada recontou os títulos no notebook.
- **R12:** grupo × localização está mostrado para conteúdo não copiado. A explicação "tipo de repositório, não assunto" não foi testada.
- **Circularidade (R2):** relações entre grupo e atributos de forma podem ser parcialmente circulares. Grupo × scripts é a menos ameaçada, porque a pasta não está no texto.
- **Atributos do coletor:** os atributos de pasta e de repositório vêm do representante e seguem o critério do coletor (`has_scripts`, `has_references`), sem validação.
- **Causalidade:** nenhuma relação é causal.

**O que não foi possível concluir.**
- Onde as skills são escritas primeiro em comparação com para onde são copiadas. Não há variável de origem, e a dec. 012 não justifica criá-la agora.
- Relações estruturais independentes do tamanho.

## Objetivo 5 — Representação e agrupamento em escala

**O que foi mostrado.**
- **Pipeline viável:** TF-IDF (1–2-gramas) com LSA-100 e K-Means, sobre o corpo limpo em inglês, produz partição estável, reprodutível e generalizável a conteúdo não visto. Roda em minutos na amostra.
- **Controles de replicação:** a estrutura sobrevive parcialmente:
  - teto de 3 conteúdos por dono: ARI 0,58;
  - sem catálogos e geradores: ARI 0,39;
  - referência de acaso: 0,91.
- **Restrição a inglês necessária:** na população inteira a representação agrupa por idioma (k = 10: 2 grupos com ≥ 98,9% de não inglês).
- **Representação curta não serve:** `name` + `description` produz uma partição quase independente da do corpo (ARI 0,06). Não é um atalho barato para o conjunto completo.
- **NMF como detector de templates:** 6 tópicos dominados por um dono ou por geradores, com 4,8% dos conteúdos.

**Confiança.**
- **Alta:** viabilidade e reprodutibilidade na amostra, necessidade de restringir idioma e inadequação da representação curta.
- **Média:** generalização para o conjunto completo, que não foi testada.

**Limitações que acompanham o achado.**
- **R1 e R2** valem aqui.
- **Controle parcial de catálogo:** nos controles, o vocabulário TF-IDF não foi reajustado, então o controle de catálogo é parcial.
- **Uma só família de representação:** a concordância entre dois algoritmos não testa se outra representação encontraria os mesmos grupos.
- **Sem classificador:** não houve classificação supervisionada (dec. 012).

**O que não foi possível concluir.** Desempenho e estabilidade nos 1.877.981 conteúdos do conjunto completo, e comparação com embeddings.

## Lições de método (transversais, úteis para o artigo)

1. **A unidade e a ponderação mudam as respostas.** Proporções e associações mudam de forma material entre "por conteúdo" e "1 por dono":
   - boas práticas vai de 14,4% para 8,1%;
   - grupo × gerador vai de 0,34 para 0,13.

   Neste dataset, conteúdos do mesmo dono não são independentes. A ponderação por dono deve ser a sensibilidade padrão.
2. **Ponderar por dono não protege contra vieses de construção do dataset.** O caso de localização × reuso passou na robustez por dono e nas duas abordagens, e estava errado. O mecanismo era a regra de escolha do representante pelo coletor. Atributos de ocorrência devem ser checados contra as ocorrências (`ocorrencias.parquet`), não só contra o representante.
3. **Com n ≈ 9.600, o p não discrimina.** Holm passa em 61 de 73 testes. O critério que separa relação de ruído é o efeito, declarado antes. Esse limiar (0,10) é conservador para tabelas com mais categorias: "abaixo do limiar" não quer dizer "sem relação".
4. **Atributos derivados podem carregar defeitos de extração.** O caso de `n_titulos` mostra isso. O defeito foi encontrado lendo o código, depois dos resultados.

## Ressalvas consolidadas

| | Origem | Ressalva | Afeta |
| --- | --- | --- | --- |
| R1 | parecer 001 | Escolha da partição fora do critério pré-registrado; justificar por estabilidade e concentração por dono | obj. 1, 5 |
| R2 | parecer 001 | Três maiores grupos com coerência próxima do acaso (+0,01–0,02 contra partições aleatórias); podem ser de forma | obj. 1, 2, 3, 4 |
| R3 | parecer 001 | Nenhuma fração "em ES / fora de ES" é achado | obj. 1, 2 |
| R4 | parecer 001 | Proporções sempre com a faixa por conteúdo ↔ 1 por dono; donos novos mudam até 9 pontos | obj. 1, 2 |
| R5 | parecer 002 | Fluxo do agente sub-representado em 2+ donos é robusto; UI sobre-representado é frágil | obj. 3 |
| R6 | parecer 002 | χ² com conteúdos do mesmo dono não independentes; resultado mantido com 1 por dono | obj. 3 |
| R7 | parecer 002 | Sem controle de popularidade; `max_stars_entre_repos` é circular | obj. 3, 4 |
| R8 | parecer 002 | Boas práticas × reuso só com a ponderação | obj. 3 |
| R9 | parecer 003-it2 | Localização do representante não cruza com nº de cópias; H4d refutada | obj. 3, 4 |
| R10 | parecer 003-it2 | Regras com localização: não citar `5+_donos ↔ canonical`; uma limítrofe | obj. 4 |
| R11 | parecer 003-it2 | Pares com densidade de títulos mecânicos; `n_titulos` com defeito na base | obj. 4 |
| R12 | parecer 003-it2 | Grupo × localização mostrado para conteúdo não copiado | obj. 4 |

**Ameaças à validade que valem para todo o trabalho:**
- rótulos sem validação entre avaliadores;
- só inglês;
- amostra de 0,69%: proporções por conteúdo generalizam, contagens por dono não;
- metadados do representante;
- reuso como cópia idêntica;
- sinalização de catálogo heurística (dec. 004).

## Pendências que ficam abertas

| Pendência | Com quem | Bloqueia o artigo? |
| --- | --- | --- |
| Nomeação dos 8 grupos (taxonomia preliminar) a partir de termos e exemplos (`001_exemplos_A.csv`) | dupla | Sim, para qualquer frase sobre "tipos de conhecimento de ES" |
| Commit de `codigo/` e `docs/` no Git (ponto 7 do parecer 001; invariante 5) | dupla | Sim, para reprodutibilidade declarada |
| Corrigir `n_titulos` na base (contar fora de blocos de código) ou o dicionário | Engenheiro de Dados | Não; contornado no notebook |
| Relatório 003, §10: "três hipóteses refutadas" com dois itens | Minerador | Não |
| Status das decs. 014–016 de "proposta" para "aceita" | Minerador | Não |

## Trabalho futuro

Nenhum item é exigido nesta fase. Cada um precisa de pedido da dupla, pela dec. 012.

1. **Busca dirigida das ausências** (manutenção, arquitetura, dependências, documentação, desempenho, acessibilidade), por termos ou leitura. É a lacuna mais próxima do objetivo de negócio.
2. **Visão fina k = 20 como subcategorias candidatas,** com a instabilidade declarada, se a dupla quiser áreas como testes, segurança, requisitos e revisão.
3. **Validação dos rótulos por dois leitores com concordância,** mesmo numa amostra pequena. A amostra de anotação (dec. 008) está preservada.
4. **Réplica no conjunto completo,** com DuckDB/Parquet, sem a representação curta (ARI 0,06). Na réplica:
   - recontar títulos;
   - usar a localização das ocorrências, não a do representante.
5. **Variável de origem (primeira ocorrência datada)** para popularidade da origem (R7) e para comparar origem com destino (R9). Exige o Engenheiro de Dados.
6. **Representação alternativa (embeddings)** para testar se os grupos de forma (R2) se separam por assunto, e para incluir os 13% em outros idiomas.

## O que o artigo pode afirmar

Formulação sugerida, dentro do que os dados sustentam:

> Numa amostra de 9.657 skills distintas em inglês, a representação por frequência de termos produz cerca de 8 grupos estáveis e reprodutíveis, sem fronteiras nítidas. Os dois maiores, que somam 40–46% conforme a ponderação, descrevem a condução do trabalho pelo agente e o uso de ferramentas, mais do que áreas técnicas de ES delimitadas. Esses grupos têm coerência temática próxima do acaso. O reuso idêntico entre projetos independentes é raro (8%) e pouco associado ao grupo (V 0,07). O grupo de fluxo do agente é consistentemente menos copiado. Reuso não acompanha tamanho, empacotamento nem localização. A ponderação por autor e a regra de escolha do representante do dataset alteram materialmente as conclusões, e estudos com o GitSkills devem controlá-las.

Cada número deve vir com a ressalva correspondente da tabela acima. Os nomes dos grupos devem ser os definidos pela dupla, ou marcados como provisórios.
