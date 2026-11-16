# Parecer 005 — RQ5: tipos de guardrail por modelagem de tópicos (objetivos 1, 4 e 3)

- **Rodada:** 1 (iteração 1 de 3 da RQ5)
- **Veredito:** ACEITO, com ressalvas registradas (G1–G6 abaixo). Continuam valendo R1–R12 dos pareceres anteriores no que tocam grupo k = 8, reuso e 1 por dono.
- **Data:** 2026-11-11 · **Agente:** Avaliador

## O que foi avaliado

**Decisões:**
- 020 (aceita pela dupla: extrair guardrails; BERTopic como principal e LDA como comparação; libera embeddings só nesta rodada; o restante da 012 vale);
- 021 (regras de extração, Engenheiro, proposta);
- 022 e 023 (Minerador, propostas; a 022 tem a revisão pós-execução com D1, D2 e corpus completo).

**Material de dados:** `docs/01-dados/dicionario-guardrails.md`, `docs/01-dados/dicionario-mineracao-005.md` e handoff §7.

**Material da rodada:**
- `docs/02-mineracao/005-plano.md` e `docs/02-mineracao/005-resultados.md`;
- notebooks `codigo/notebooks/005_guardrails_topicos.ipynb` (27 células executadas, sem erro) e `005b_guardrails_corpus_completo.ipynb` (4 células, sem erro);
- gerador `codigo/notebooks/geradores/gerar_005.py`, funções em `codigo/scripts/topicos_comum.py`, rótulos em `005_rotulos.json`;
- execução planejada arquivada: `codigo/notebooks/arquivo/005_execucao2_planejado.ipynb` (26 células, sem erro) e `data/intermediario/mineracao/005_planejado/` (16 CSVs);
- saídas `data/intermediario/mineracao/005_*`;
- figuras `docs/02-mineracao/figuras/005_*`;
- `docs/PENDENCIAS_HUMANAS.md` P7.

**Verificação própria.** Sem reexecutar notebooks; scripts fora do repositório; nenhuma saída do Minerador foi escrita.
1. **Conferência dos números do relatório** contra 15 CSVs/JSON (`005_hdbscan_grade`, `005_reducao_grade`, `005_desvio_D1`, `005_lda_grade`, `005_comparacao`, `005_sensibilidade`, `005_sensibilidade_completo`, `005_completo_grade`, `005_completo_cobertura`, `005_config_final`, `005_f1_cobertura`, `005_f4_topico_reuso`, `005_testes`, `005_prevalencia`, `005_skills_topicos`). Batem. Houve uma divergência de contagem (ponto 7).
2. **Réplica do HDBSCAN** sobre a projeção UMAP em cache (`005_cache/…n_neighbors-15_random_state-42.npy`):
   - mcs 120: 22 tópicos, ruído 0,4410, DBCV 0,0934, **ARI 1,0** com `topico_A_antes`;
   - mcs 60: 47 tópicos, DBCV 0,1765.
   Os dois resultados são idênticos aos da grade.
3. **Atribuição do ruído,** recalculada a partir de `005_embeddings.npy`:
   - 6.139 de 13.920 textos (44,1%) são ruído;
   - 79,3% dos membros têm como centróide mais próximo o do próprio tópico;
   - o ruído vai para o tópico de maior cosseno em 100% dos casos;
   - cosseno mediano do ruído 0,396 (p10 0,274); textos só da avaliação 0,438.
   Medida nova: em **31%** dos textos de ruído, a diferença entre o 1.º e o 2.º centróide é < 0,02 (mediana 0,037; nos membros, 0,10).
4. **Dependência do nº de trechos** (`005_skills_topicos.parquet`):
   - Spearman entre `n_trechos_principal` e nº de tópicos presentes: **0,92**;
   - média de trechos por grupo: A01 4,1 e A06 4,2 contra A02 2,5 e A07 2,4.
   Recalculei o V de Cramér de presença × grupo dentro de três estratos de nº de trechos (1: 1.923 skills; 2–3: 1.920; 4+: 1.728). O mesmo foi feito para quatro pares de F3.

## Avaliação por critério

**Alinhamento.** A rodada responde à RQ5 como foi formulada na dec. 020 e no plano: tipos de restrição; cobertura e tópico por grupo, por área do SWEBOK e por reuso. Duas abordagens foram comparadas, conforme a orientação. A pergunta não foi trocada por outra mais fácil. O corpus principal (I e S+I) é mais estreito que "guardrails". A escolha está justificada pela precisão (dec. 021: S 52%), e o corpus completo é relatado como sensibilidade.

**Validade.**
- Os dois confundidores conhecidos foram tratados em etapas distintas: templates pelo ajuste em texto distinto e megadonos pelo 1 por dono nas medidas. Nenhum tópico tem maior dono ≥ 30% (máximo 7%), e a prevalência sem templates muda ≤ 1,8 ponto.
- A unidade de análise foi mantida: o trecho/texto entra no ajuste e a skill nos cruzamentos (dec. 023).
- Restam três fontes de fragilidade:
  - (i) 44% dos textos receberam o tópico por centróide (ponto 2);
  - (ii) a presença depende fortemente do nº de trechos (ponto 3);
  - (iii) F2 e F3 têm circularidade de vocabulário. O relatório declara (iii).
- A verificação 4 mostra que (ii) não derruba F2 nem F3 (ver G4), mas desloca um achado específico (T17).

**Disciplina estatística.**
- O plano foi escrito antes de qualquer modelo, com critérios de refutação. Os resultados incluem hipóteses refutadas: H5b na parte de coerência e H5c como formulada. Também incluem o pipeline planejado que falhou, arquivado com código e saídas, e todas as 424 provas listadas em quatro famílias de Holm.
- O conjunto separado foi usado uma única vez.
- Os desvios D1, D2 e a regra no corpus completo são pós-hoc e estão marcados como exploratórios em §0, §2, §6 e §7. Sobre D1, ver ponto 1.

**Justificativa das escolhas.** As decs. 022 e 023 trazem alternativas para corpus, documento, embeddings, critérios, atribuição do ruído e codificação por skill. A sensibilidade aparece em três frentes:
- grade de `min_cluster_size` × `n_neighbors`;
- sementes do UMAP (NMI 0,65–0,69 com D1);
- K do LDA, alvo da redução e corpus completo.
O que não está mostrado é a dependência do achado de prevalência e do "T17 transversal" em relação à atribuição e ao nº de trechos (pontos 2 e 3).

**Reprodutibilidade.**
- As sementes estão fixas, e as versões das bibliotecas, registradas.
- Embeddings e projeções ficam em cache com os parâmetros no nome do arquivo.
- A réplica do HDBSCAN reproduz a partição com ARI 1,0.
- Problema: o código da rodada (gerador, `topicos_comum.py`, `s05_extrair_guardrails.py`, notebooks) não está no Git (ponto 8).

**Honestidade do relato.**
- As limitações estão ao lado de cada linha do resumo e de cada frase do §7.
- Os rótulos são tratados como provisórios, e a nomeação foi enviada à dupla (P7). A leitura em seis famílias está marcada como "não é taxonomia".
- Há quatro excessos pontuais:
  - o número "20–25 tipos" (ponto 4);
  - a frase sobre c_v (ponto 5);
  - "T17 transversal" (ponto 3);
  - prevalências do §7 sem a coluna "antes da atribuição" (ponto 2).

**Proporcionalidade.**
- A técnica nova (embeddings, BERTopic, LDA, gensim só para c_v) foi pedida pela dupla na dec. 020.
- O LDA foi feito com sklearn, sem pipeline paralelo. A medida de cobertura por centróide no corpus completo reaproveita os mesmos embeddings.
- O notebook didático não acrescenta análise. Não há técnica além do autorizado.

## Pontos levantados

1. **D1 (sem `reduce_topics`; mcs 120) — relevante, aceito como exploratório.**
   - *O que está errado:* a partição usada em todos os cruzamentos foi escolhida depois de ver a degeneração da execução planejada. O critério pós-hoc ("menor mcs da grade com 15–30 tópicos") tem uma só configuração elegível em `n_neighbors` 15. Essa configuração tem o **menor DBCV da grade** (0,093 contra 0,196 da escolha do plano e 0,177 de mcs 60). A faixa "15–30" também não é a do plano, que previa N ∈ {10…30}; as duas faixas levam a 120, então o número não muda.
   - *Por que não bloqueia:*
     - a degeneração do plano está documentada: o maior tópico tem 47% dos membros com redução por embeddings e 42–52% com redução por c-TF-IDF, e as saídas estão arquivadas;
     - o desvio não introduz hiperparâmetro novo;
     - os macrotemas se repetem entre sementes (NMI 0,65–0,69) e com mcs 60 (NMI 0,65; ARI 0,54);
     - a escolha da granularidade cabe à dupla (P7, com a opção mcs 60).
   - *O que acompanha o resultado:* ver G1. No artigo, a partição deve ser apresentada como "uma granularidade (mcs 120) entre as testadas". Não deve aparecer como saída de um critério de validade.

2. **Ruído de 44% atribuído por centróide — relevante.**
   - *O que está errado:* a atribuição é grosseira:
     - 21% dos próprios membros têm outro centróide como o mais próximo;
     - o cosseno mediano do ruído é 0,40;
     - em 31% dos textos de ruído, a diferença entre o 1.º e o 2.º centróide é < 0,02 (verificação 3).
   - Algumas prevalências do §7 dependem quase só da atribuição. Antes → depois da atribuição, em % das skills:

     | Tópico | Antes | Depois |
     | --- | --- | --- |
     | T17 | 3,6 | 13,3 |
     | T04 | 8,1 | 19,1 |
     | T06 | 6,1 | 15,8 |

     A ordem por prevalência tem Spearman 0,71 entre antes e depois. T01 e T02 continuam no topo nos dois casos (13,5 e 12,1 antes).
   - *Por que importa:* a frase "escopo de arquivos, segredos e escopo de código, cada um em ~1 de 5 skills" só vale depois da atribuição. Para T04, o número antes é 8%.
   - *O que fazer (errata, sem nova execução):* em §7 e no Resumo, dar a prevalência dos tópicos citados como intervalo "antes–depois da atribuição" (a coluna `pct_skills_antes` já existe). Também registrar em §3.1 a fração de ruído com diferença < 0,02 entre os dois centróides mais próximos.

3. **Presença dependente do nº de trechos; "T17 transversal" — relevante.**
   - *O que está errado:*
     - a dec. 023 e o §8 declaram a dependência como "não controlada", mas ela é forte: Spearman 0,92 entre nº de trechos e nº de tópicos presentes;
     - os grupos diferem no nº de trechos (A01 4,1 e A06 4,2 contra A02 2,5 e A07 2,4).
   - Na verificação 4, os achados principais se mantêm dentro dos estratos de nº de trechos:
     - dominante × grupo: V 0,33 / 0,39 / 0,41 nos estratos 1 / 2–3 / 4+, contra 0,36 na base;
     - T03 × SCM: 0,21 / 0,33 / 0,39;
     - T07 × TST: 0,22 / 0,25 / 0,29.
   - O achado "T17 é transversal" não se mantém. V é 0,088 na base, 0,106 sem a atribuição do ruído (já relatado) e **0,13 e 0,14** nos estratos 2–3 e 4+. Com uma variável que muda o resultado em duas direções, o valor da base fica abaixo do limiar por mistura de estratos.
   - Três tópicos ficam abaixo de 0,10 no estrato de 1 trecho: T08 0,074, T11 0,065 e T19 0,081.
   - *O que fazer:*
     - (a) retirar "T17 é transversal" do Resumo, do §5.3 e do §7, ou rebaixar a afirmação a "abaixo do limiar só na base agregada; não se mantém por estrato nem sem atribuição";
     - (b) acrescentar a §5.3 uma tabela de V por estrato de nº de trechos (1 / 2–3 / 4+) para o dominante e as 22 presenças. É o mesmo teste da dec. 014, sem técnica nova;
     - (c) trocar "não controlado" em §8 e na dec. 023 pela frase do resultado.

4. **"Cerca de 20–25 tipos" — relevante (relato).**
   - *O que está errado:* o §7 ("Permite") diz que os guardrails "formam cerca de 20–25 tipos legíveis". O nº de tópicos é fixado pelo `min_cluster_size`: a grade dá 172, 97, 47 e 22. As sementes só confirmam 22–25 com o mcs fixo em 120.
   - *Por que importa:* o leitor entende que os dados indicam ~22 tipos, mas foi a configuração escolhida após ver os resultados (D1) que produziu esse número.
   - *O que fazer:* reformular como "na granularidade de tópicos com ≥ 120 textos, 22 tópicos legíveis (22–25 entre sementes); com granularidade mais fina, 47–172".

5. **c_v e a comparação A × B — menor (relato), com ressalva sobre a escolha de A.**
   - *O que está errado:* §3.3 diz que "o c_v coloca A à frente (0,395 contra 0,389 e 0,358)". Na grade do LDA, porém, K = 10 tem c_v 0,425 e K = 15 tem 0,401, os dois acima de A. A redução planejada (N = 10) tem 0,406. A diferença 0,395 × 0,389 é desprezível.
   - *Sobre a escolha de A:* ela se sustenta pela regra do plano, declarada antes da execução (B precisaria superar A em NPMI no separado **e** em estabilidade). Ela se apoia em uma única medida: estabilidade (ARI 0,61 contra 0,06–0,07). Em coerência, NPMI e c_v não decidem. A concordância entre os métodos é baixa (NMI 0,09). Isso já está no §7 ("Não permite: dizer qual modelo é mais coerente").
   - *O que fazer:* corrigir a frase do c_v para citar a grade inteira. Na comparação, deixar explícito que a vantagem de A é de estabilidade, não de coerência.

6. **Corpus completo com grade dobrada (480) — menor.**
   - *Situação:* a dobra da grade é pós-hoc e o valor 120 deu um resultado patológico (3 tópicos, um com 98,9%). A regra D1 aplicada à grade nova é a única forma consistente de ter uma partição comparável. A conclusão está escrita com a cautela adequada ("os tópicos mudam em parte"; 64% dos textos de uma fonte com 52% de precisão).
   - A medida que não depende do agrupamento é a que mais informa: 29,4% dos textos só de fora do principal ficam abaixo do p10 do cosseno, contra 10% esperado.
   - *O que fazer:* nada além de manter o rótulo "sensibilidade exploratória". No artigo, citar a medida de cobertura antes do NMI 0,46.

7. **Contagem de F2 no Resumo — menor.**
   - *O que está errado:* o Resumo diz "21 de 22 tópicos com relação robusta". Em `005_testes.csv`, F2 tem 22 relações e 21 robustas entre os **23 testes**, dominante incluído. Por tópico, são 21 relações e **20** robustas, como diz o §5.3.
   - *O que fazer:* corrigir para "20 de 22 tópicos (robustas); dominante robusto".

8. **Versionamento — menor (para a dupla).**
   - *O que está errado:* `gerar_005.py`, `topicos_comum.py`, `s05_extrair_guardrails.py`, os três notebooks 005 e as saídas estão fora do Git (`git status`: não rastreados).
   - *O que fazer:* commit pela dupla, como nos pareceres 001–003.

9. **H5f — menor (relato).**
   - *O que está errado:* a H5f foi declarada no plano como "só descritiva quanto à correspondência" (circular: os termos `commit`, `test` e `secret` estão no tópico e no dicionário). O §5.4 e o Resumo usam "sustentada".
   - *O que fazer:* escrever "convergência descritiva (circular)", como o próprio §5.4 explica, e não "sustentada".

## O que está bem resolvido

- **O plano antes da execução e o arquivo do pipeline que falhou.** O relatório mostra o que o plano previa, por que não funcionou (NPMI cai com N em todas as variantes; encadeamento na ligação média) e onde estão as saídas. Não houve substituição silenciosa.
- **A lição de método sobre o NPMI** (cai monotonamente com N/K em textos de ~11 palavras) está registrada na dec. 022 e é útil para o artigo.
- **O tratamento de confundidores:**
  - texto distinto no ajuste e 1 por dono na medida;
  - concentração por tópico (nenhum tópico com dono ≥ 30%);
  - prevalência sem templates;
  - T18 identificado como dependente de template (passa em 25% dos sorteios).
- **A escolha do corpus principal** pela precisão medida, com o completo como sensibilidade e o efeito descrito: entram desempenho, erros e tipos, e os tópicos de controle humano se fundem.
- **H5c e H5b relatadas como refutadas** nas partes em que falharam. O "A02 alto" da H5e também é relatado como refutado, com explicação alternativa testada pelo 1 por dono.
- **F4 (0 de 23) com a limitação de poder** (taxa base de 8%) ao lado.
- **O "Não permite" do §7:** taxonomia, ausências de requisitos/arquitetura, coerência relativa, generalização à fonte S, intenção do autor.

## Ressalvas que acompanham a RQ5 adiante

- **G1 — Partição exploratória.** Os 22 tópicos vêm de D1, escolhido após ver a degeneração do plano. É a configuração de menor DBCV da grade. A granularidade e os nomes são da dupla (P7). Macrotemas estáveis: segredos, git, testes, arquivos, estilo, confirmação. Fronteiras entre T13/T14/T17/T20 e T04/T09 não estáveis.
- **G2 — Atribuição do ruído.** 44% dos textos do treino têm tópico por centróide, 31% deles com diferença < 0,02 entre os dois centróides mais próximos. As prevalências devem ser dadas como intervalo antes–depois. T17, T04 e T06 dependem da atribuição para mais da metade da prevalência.
- **G3 — A × B decidido por estabilidade.** BERTopic reproduz a partição entre sementes (ARI 0,61) e o LDA não (0,06–0,07). Coerência sem vencedor (NPMI e c_v discordam; LDA K = 10 tem c_v maior). NMI A × B 0,09: os métodos não descrevem a mesma estrutura.
- **G4 — Nº de trechos.** A presença de tópico acompanha o nº de trechos da skill (Spearman 0,92), e os grupos diferem nesse número. F2 (dominante) e as principais correspondências de F3 se mantêm por estrato. "T17 transversal" não se mantém.
- **G5 — Circularidade.** F2 (tópico × grupo) e F3 (tópico × área) relacionam instrumentos que leem o mesmo texto. Mostram coerência entre medidas, não validade externa.
- **G6 — Extração.** O corpus principal tem precisão por um leitor de 84% (I, n = 25) e 10/10 (S+I). O recall não foi medido. "Sem guardrail" significa "nenhum trecho casou as regras". As taxas baixas de A02 e A07 podem refletir escrita descritiva, não ausência de restrição. Os tópicos não se estendem à fonte S (NMI 0,46; 29% dos textos só de S longe dos centróides).

## Fundamentação do veredito

ACEITO, e não REVISAR, porque nenhum ponto compromete a validade do que a rodada afirma depois das correções de texto:

- o desvio central (D1) é transparente, está arquivado, tem sensibilidade e depende de uma decisão que cabe à dupla (P7);
- as relações principais (F1 × grupo, F2 dominante, git → SCM, testes → TST, segredos → SEG) se mantêm sob 1 por dono, sem atribuição do ruído e, pela verificação deste parecer, por estrato de nº de trechos;
- os números conferem com os CSVs, e a partição se reproduz (ARI 1,0).

Os pontos 2–4 enfraquecem frases específicas (prevalência sem a coluna "antes", "T17 transversal", "20–25 tipos"). Pela regra de proporcionalidade, viram as ressalvas G2, G4 e G1.

**Encaminhamento:**
- **Minerador:** errata em `005-resultados.md` com os pontos 2–5, 7 e 9, sem nova avaliação. A tabela por estrato do ponto 3(b) reaproveita `005_skills_topicos.parquet` e o teste da dec. 014. Atualizar o status das decs. 022/023, se a dupla concordar.
- **Dupla:** P7 (nomes e granularidade) e ponto 8 (Git). Se a dupla escolher outra granularidade em P7 (por exemplo, mcs 60), a rodada precisa ser reexecutada. Nesse caso, uma nova avaliação limitada aos números que mudarem conta como iteração 2 da RQ5.

RQ5 aceita na iteração 1. A `sintese-final.md` deve ser atualizada para incluir a RQ5 depois da errata e de P7.
