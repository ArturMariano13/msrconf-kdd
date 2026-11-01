# Parecer 001 — Objetivos 1 e 5 (agrupamento textual), com cruzamento exploratório 3/4

- **Rodada:** 1
- **Veredito:** ACEITO, com ressalvas registradas (R1–R4 abaixo acompanham o resultado nas rodadas seguintes e na síntese final)
- **Data:** 2026-10-19 · **Agente:** Avaliador

## O que foi avaliado

- Plano `docs/02-mineracao/001-plano.md` e relatório `docs/02-mineracao/001-resultados.md`.
- Notebook executado `codigo/notebooks/001_mineracao_agrupamento.ipynb` (24 células de código, execução 1–24 em ordem, sem erro, 12,8 min), gerador `codigo/notebooks/geradores/gerar_001.py` (+ `001_interp.json`, `001_rotulos.json`) e `codigo/scripts/mineracao_comum.py`.
- Saídas em `data/intermediario/mineracao/001_*` (13 arquivos) e figuras em `docs/02-mineracao/figuras/001_*.png`.
- Decisões `docs/decisoes/009`, `010`, `011`; contexto em `docs/01-dados/handoff.md` e `docs/PENDENCIAS_HUMANAS.md` (P1–P5).
- **Verificação própria** (script fora do repositório, sem escrever nas saídas do Minerador): reexecutei a separação, TF-IDF, LSA e K-Means k = 8 com o código de `mineracao_comum.py`.
  - A partição de avaliação é idêntica à salva em `001_particao.parquet`.
  - A partição de treino reexecutada tem ARI 1,000 com `001_atribuicoes.parquet`, e a NPMI média é 0,2042, igual à do relatório.
  - Calculei duas checagens adicionais, usadas nas ressalvas R2 e R4.

## Avaliação por critério

**Alinhamento.** O resultado responde ao objetivo 5 (uma representação e um agrupamento que operam em escala, comparados entre duas famílias e testados em conteúdo não visto). Ao objetivo 1 responde em parte, e o relatório reconhece isso: entrega candidatos a tipo de conhecimento para leitura da dupla, não os tipos. Não houve troca por uma pergunta mais fácil.

**Validade.** Os três confundidores do handoff foram tratados:
- **Replicação por catálogos:** o grupo foi reajustado em `rec_sem_catalogo_e_massivo`, com ARI 0,39.
- **Concentração por dono:** há teto de 3 conteúdos por dono (ARI 0,58), concentração e número efetivo de donos por grupo, e o recorte de 1 conteúdo por dono.
- **Geradores em lote:** a NMF os isola como tópicos-template.
- **Unidade de análise:** mantida em `file_sha` em todo o notebook.

A explicação alternativa mais forte, a de que os grupos refletem a *forma* do texto e não o *assunto*, é declarada pelo próprio relatório. A minha checagem com uma referência nula mais exigente (R2) mostra que essa alternativa pesa mais do que o relatório dá a entender para os três maiores grupos.

**Disciplina estatística.**
- O plano foi escrito antes da execução, e os três ajustes feitos antes de rodar estão declarados.
- A varredura completa (7 k × 2 abordagens) está reportada, inclusive o que não favorece a escolha (k = 25 com NPMI maior sob limiar 0,5).
- Os dois testes formais têm Bonferroni.
- O conjunto separado foi isolado antes do ajuste, estratificado por `faixa_reuso`. A reexecução tripla está declarada e não mudou nenhum número.
- O ponto fraco é o desvio no critério de abordagem preferida (R1).

**Justificativa das escolhas.**
- As decisões 009–011 têm alternativas e números.
- A sensibilidade ao limiar de estabilidade foi mostrada: com 0,5, A iria para k = 25.
- A dependência de k = 8 em relação ao limiar 0,6 está explícita no relatório e na decisão 010.

**Reprodutibilidade.**
- As sementes estão fixas.
- Reexecutei parcialmente e o resultado reproduz exatamente (ARI 1,0).
- O notebook regenerável a partir do gerador permite refazer tudo.
- Ressalva: nada do diretório `codigo/` nem de `docs/` está commitado no Git (todo o projeto aparece como não rastreado). É uma questão do projeto, não só desta rodada (ponto 7).

**Honestidade do relato.**
- As limitações estão ao lado de cada resultado (tabela-resumo com coluna de limitação, "explicações alternativas" por seção).
- Os rótulos aparecem marcados como provisórios no topo e nas tabelas.
- Dois trechos fazem mais do que os números sustentam: (i) "próxima à de A" para a NPMI de B sem templates (R1); (ii) "4 são áreas de ES reconhecíveis" e "~18% fora de ES" na seção "Permite" (R3), que contradiz a frase "Não permite afirmar que os grupos são de assunto e não de forma" da mesma seção.

## Conferência dos números (ponto b do pedido)

Conferi as tabelas §1, §2, §3.1, §3.2, §3.3, §3.4, §3.5, §4, §5, §5.1, §6 e §8 contra as saídas do notebook e os CSVs. Todos os números batem, dentro do arredondamento. Há três diferenças, nenhuma material:

- §3.1 diz "k = 6 fica 0,0102 abaixo do máximo"; o valor é 0,2042 − 0,1940 = 0,0101. A conclusão não muda.
- §9, H3 é dada como "confirmada (máx 0,101 em A k = 25)". O critério do plano era silhueta < 0,1 em **toda** a faixa, e 0,1009 não é < 0,1 (ponto 5).
- §6 diz "Só A06 se separa (ICs) de A01 e A05". Pelos ICs de Wilson do próprio CSV, A06 (9,1–14,2) também não se sobrepõe a A00 (5,5–8,4), A02 (6,0–8,8) e A07 (4,1–8,0) (ponto 6).

## Pontos levantados

### Ressalvas relevantes (acompanham o resultado; não bloqueiam)

**R1 — Desvio do critério de abordagem preferida (relevante).**
- **O que está errado:** o plano fixou "maior coerência média no k escolhido", e por esse critério B vence (0,427 contra 0,204). A análise pós-hoc mostra que a maior parte da vantagem vem dos 6 tópicos-template, o que é um achado legítimo e corretamente marcado como exploratório. Mesmo sem os templates, porém, B continua acima de A (0,225 contra 0,204, diferença 0,021, o dobro da margem de empate 0,01 do próprio plano). O pós-hoc enfraquece o critério, mas não o inverte, e o relatório diz "próxima à de A", que esconde isso. Há ainda um problema de construção: os termos de A são os de maior TF-IDF médio dos membros e os de B são os de maior peso no componente. A NPMI compara listas escolhidas por mecanismos diferentes, o que já tornava o critério pouco adequado para escolher entre A e B.
- **Julgamento:** o desvio é aceitável, por três razões. Foi declarado no relatório e na decisão 010. A recomendação tem apoio em elementos fixados antes da execução: a consequência de H4 ("grupos com ≥ 30% de um dono não entram na proposta de esquema sem ressalva") e a estabilidade, que o plano punha como desempate (0,85 em A contra 0,66 em B). E o efeito prático é limitado, porque a partição serve de material de leitura para a dupla (P5), não de resultado final.
- **O que precisa acompanhar o resultado adiante:** onde a escolha de A for citada (rodadas 2/3, síntese, artigo), dizer que a escolha **não** segue o critério pré-registrado e que, mesmo sem templates, B tem NPMI maior. A justificativa deve se apoiar em estabilidade e concentração por dono, não em coerência. Na próxima rodada que escolher entre abordagens, fixar antes um critério que não dependa de listas de termos escolhidas de forma diferente em cada abordagem.

**R2 — A referência nula de H1 é fraca e superestima a estrutura temática (relevante).**
- **O que está errado:** a referência sorteia 10 termos do vocabulário ao acaso (NPMI −0,101, p95 0,065). Mas os termos de qualquer partição, inclusive uma aleatória, são escolhidos pelo TF-IDF médio, que favorece termos frequentes que coocorrem. A referência adequada é a de partições aleatórias com os mesmos tamanhos de grupo.
- **Minha checagem:** 30 permutações dos rótulos de A k = 8, semente 0, com o mesmo `termos_por_grupo` e a mesma `Coerencia`. A NPMI média ficou em 0,138, com p95 de 0,141 e máximo de 0,143.
  - H1 continua confirmada, com A em 0,204, acima do p95. A margem, porém, é de 0,06, e não de 0,14 como sugere a comparação com o p95 nulo de 0,065.
  - Três grupos ficam só 0,01 a 0,02 acima do que partições aleatórias produzem: A04 (0,150), A00 (0,156) e A01 (0,160). Juntos somam 52,8% do treino.
  - A05 (0,296) e A06 (0,364) ficam claramente acima.
- **Por que importa:** reforça a explicação alternativa (i) do próprio relatório (forma, não assunto) para mais da metade dos conteúdos. Também enfraquece a leitura "8 temas amplos".
- **O que fazer adiante:** reportar a referência por permutação de rótulos junto de H1. Tratar A01, A04 e A00 como grupos de coerência temática próxima do acaso até a leitura humana dizer o contrário. Isso pode ser feito como primeiro passo da próxima rodada que usar a partição, sem refazer a 001.

**R3 — Afirmações de classificação de ES na seção "Permite" e em "O que significa em ES" (relevante).**
- **O que está errado:**
  - "4 são áreas de ES reconhecíveis", "~18% estão fora de ES ou na fronteira" e "1 é de ferramentas" são julgamentos de categoria feitos por um único leitor, com 12 termos e 6 exemplos por grupo.
  - Incluir A07 (ciência de dados e ML: treino, avaliação de modelos) em "fora de ES" é uma decisão taxonômica que cabe à dupla (protocolo §6).
  - Contar A01 (fluxo do agente) como área de ES ("se aproxima de processo de desenvolvimento") também é. Pela R2, A01 está ainda entre os grupos de menor coerência.
- **O que está bem:** os rótulos em si estão marcados como provisórios (ponto d do pedido).
- **O que precisa acompanhar o resultado adiante:** as frações "4 de 8 em ES", "~18% fora de ES" e "~25% sobre o próprio agente" (k = 20) não podem ir para a síntese nem para o artigo como achado. No máximo entram como "segundo leitura provisória do Minerador, não validada", até haver anotação com concordância.

**R4 — A avaliação separada por conteúdo não mede o que acontece com donos novos, e as proporções dos grupos dependem disso (relevante).**
- **Julgamento:** a separação por conteúdo está justificada. A etapa é não supervisionada, a alternativa por dono foi considerada na decisão 011, e a limitação está declarada no relatório. Não exijo refazer (ponto c do pedido).
- **Minha checagem, no subconjunto do conjunto separado cujos donos não aparecem no treino (1.064 de 1.932):**
  - silhueta 0,086 (todos: 0,081);
  - NPMI 0,188 (treino: 0,204; dentro da tolerância 0,03 do plano). A estrutura generaliza para donos novos.
  - **Proporções:** a maior diferença em relação ao treino é de 9,0 pontos, não de 1,9.

  | Grupo | Treino | Donos novos |
  | --- | --- | --- |
  | A02 | 14,7% | 5,7% |
  | A01 | 22,1% | 29,9% |
  | A03 | 13,1% | 17,8% |
  | A07 | 5,9% | 2,4% |

- **Por que importa:** o objetivo 1 inclui "como se distribuem". O número "A02 = 14,4% da população" depende de quanto peso se dá a donos prolíficos e geradores. O relatório já mostra a direção (§5.1, coluna "1 por dono": A02 8,1%), mas a frase "Maior diferença de proporção de grupo entre treino e avaliação: 1,9 ponto" pode ser lida como estabilidade das proporções, e ela vale só para donos já vistos.
- **O que fazer adiante:** proporções de grupo citadas fora deste relatório devem vir sempre com a faixa entre "por conteúdo" e "1 por dono" (§5.1). A avaliação com donos novos deve ser incluída quando a partição for usada para estimar distribuição.

### Pontos menores (apontados, não bloqueiam)

5. **H3 dada como "confirmada" com 0,101 em A, k = 25.** O critério era < 0,1 em toda a faixa e o refutador era ≥ 0,25. O correto é "confirmada em 13 de 14 configurações; limítrofe em A, k = 25 (0,101)". A interpretação, de que o texto é um contínuo, não muda.
6. **Frase sobre os ICs em §6.** "Só A06 se separa (ICs) de A01 e A05" está incorreta. A06 também não se sobrepõe a A00, A02 e A07. Comparar ICs dois a dois são 28 comparações informais. Basta registrar que é descritivo.
7. **Versionamento.** `codigo/` e `docs/` não estão commitados (todo o trabalho dos agentes aparece como `??` no Git). O invariante 5 pede "código versionado". Não é falha específica do Minerador, e os agentes não commitam por conta própria. Registro para a dupla fazer o commit antes de citar resultados.
8. **Dicionário das saídas.** `001_atribuicoes.parquet` (11.098 × 9) vai ser a entrada das próximas rodadas e não tem dicionário em `docs/` (invariante 6). As colunas estão descritas só em markdown no notebook (§12). A coluna se chama `rotulo_A`, sem indicação de que é provisória. Ao criar o dicionário, marcar `rotulo_A`/`rotulo_B` como "rótulo provisório do Minerador, não categoria".
9. **Vocabulário dos controles de sensibilidade.** Nos reajustes de §5 (teto por dono e sem catálogo), o TF-IDF continua sendo o do treino inteiro, que inclui catálogos e megadonos. Só LSA e K-Means são reajustados. Isso está dito no notebook, mas não no relatório. A ARI 0,39 é portanto um controle parcial do efeito de catálogo, e o relatório deve dizer isso numa linha.

## O que está bem resolvido

Para a próxima rodada não desfazer:

- **Restrição a inglês (ponto c):** o teste foi pré-registrado, com critério objetivo (≥ 80% não inglês num grupo), e o resultado é inequívoco: com k = 10 há grupos com 100% e 98,9% de não inglês, e com k = 20 os grupos de idioma reúnem 950 dos 1.441 não ingleses. Os não ingleses são descritos à parte, P2 não foi decidida, e a limitação fica junto do resultado.
- **Conjunto separado antes de qualquer ajuste:** estratificado, salvo em arquivo, com a reexecução declarada. Silhueta e NPMI se mantêm (±0,013).
- **Duas famílias de algoritmo com comparação de partições:** NMI 0,53, 7 de 8 grupos com correspondente, e também no mesmo k (NMI 0,49).
- **Estabilidade por subamostragem**, em vez de só variar a semente, porque a NMF com `nndsvda` é determinística. O ajuste foi feito antes de rodar e declarado.
- **Referência de variação por semente** (ARI 0,91) para dar escala às ARIs de sensibilidade.
- **A NMF como detector de templates**, com concentração por dono e geradores por tópico, e a marca `[dono]` aplicada por limiar fixado antes.
- **Visão fina k = 20** apresentada como material de leitura instável (estabilidade 0,54), não como resultado. As ausências estão marcadas como "não prova ausência".
- **Representação curta** reportada mesmo sem dar em nada (ARI 0,06): um resultado negativo com consequência prática para a escala.
- **Cruzamento 3/4** marcado como exploratório, com efeito pequeno (V 0,06 e 0,15) declarado e explicações alternativas (popularidade, ferramenta) listadas.
- **Granularidade** levada para a dupla (P5), em vez de decidida pelo Minerador.

## Fundamentação do veredito

**Por que ACEITO e não REVISAR:**
- Nenhum dos pontos compromete a validade do que a rodada efetivamente afirma como resultado. Uma representação TF-IDF/LSA em inglês produz uma partição k = 8 reprodutível (ARI 1,0 na minha reexecução) e estável (0,85). Essa partição concorda com uma segunda família de algoritmo (NMI 0,53), mantém as métricas em conteúdo não visto, inclusive de donos novos, e sobrevive parcialmente aos controles de dono e catálogo (ARI 0,58 e 0,39).
- O que está fraco é a interpretação desses grupos como tipos de conhecimento de ES (R2, R3) e as proporções (R4). O próprio relatório já sinaliza isso em boa parte, e a interpretação é, por protocolo, da dupla.
- O desvio no critério de abordagem (R1) está declarado e tem apoio em elementos pré-registrados. Pedir nova rodada para reescrever justificativas e acrescentar duas checagens que eu já fiz consumiria uma das três iterações sem mudar nenhuma decisão.

**Por que não RETROCEDER:** nada nesta rodada aponta defeito na base. Junções 1:1, contagens e recortes se comportam como o handoff descreve.

**Condição do aceite:** as ressalvas R1–R4 acompanham este resultado. Qualquer uso da partição A k = 8 em rodadas seguintes, na síntese final ou no artigo deve:

1. não apresentar a escolha de A como decorrente do critério pré-registrado;
2. reportar a referência nula por permutação ao falar de coerência;
3. não citar frações "em ES / fora de ES" como achado antes da anotação da dupla;
4. dar proporções de grupo com a faixa "por conteúdo" a "1 por dono".

Os pontos 5–9 podem ser corrigidos pelo Minerador quando ele voltar ao relatório, sem nova avaliação.
