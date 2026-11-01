# 001 — Plano: agrupamento textual dos tipos de conhecimento de ES

- **Data:** 2026-10-19 (escrito antes de qualquer execução de mineração)
- **Agente:** Minerador
- **Objetivos de mineração:** 1 (tipos de conhecimento de ES) e 5
  (representação e agrupamento que operem em escala). Cruzamento leve com
  3/4 (reuso fora de catálogo e classe de localização por grupo).
- **Iteração:** 1 para os objetivos 1 e 5. Para 3/4 é só exploração
  descritiva, sem pretensão de iteração.
- **Notebook:** `codigo/notebooks/001_mineracao_agrupamento.ipynb`
- **Código reutilizável:** `codigo/scripts/mineracao_comum.py`
- **Entradas:** `data/analitico/populacao_principal.parquet` ⋈
  `data/analitico/conteudos_texto.parquet` (por `file_sha`, 1:1);
  `data/analitico/amostra_anotacao.parquet` (só para mostrar onde caem os
  itens a anotar).
- **Inspeção prévia feita antes deste plano** (contagens, sem modelagem):
  11.098 conteúdos na população, 9.657 em `rec_ingles`; mediana de 436
  palavras em `texto_limpo`; top dono `MikeCheng1208` com 611 conteúdos em
  inglês.

## Perguntas

- **Q1.** Uma representação por frequência de termos do texto das skills
  produz grupos que correspondem a temas reconhecíveis de ES (testes,
  versionamento, segurança, front-end, banco de dados etc.)?
- **Q2.** Os grupos são propriedade dos dados ou do algoritmo? Duas
  abordagens diferentes (K-Means sobre LSA e NMF de tópicos) recuperam os
  mesmos temas?
- **Q3.** Quantos grupos o material suporta, numa faixa útil para a dupla
  (6 a 25)?
- **Q4.** Os grupos refletem tipo de conhecimento ou estilo de dono /
  gerador em lote / catálogo?
- **Q5.** A estrutura muda com os recortes da população (sem catálogo e
  massivos, estrito à especificação, teto por dono)?
- **Q6 (leve, objetivos 3/4).** Os grupos diferem em reuso por terceiros
  fora de catálogo e em classe de localização?

## Hipóteses (declaradas antes)

- **H1.** Há estrutura temática além do acaso: os termos de maior peso de
  cada grupo têm coerência (NPMI por coocorrência em documentos) maior que
  a de conjuntos de termos sorteados com a mesma distribuição de frequência.
  *Confirma:* coerência média dos grupos > percentil 95 da referência
  sorteada. *Refuta:* coerência dentro da faixa da referência.
- **H2.** Os temas não são artefato do algoritmo: entre a partição do
  K-Means e o tópico dominante da NMF, no mesmo k, NMI ≥ 0,4 e a maioria
  dos grupos K-Means tem um tópico NMF correspondente (≥ 50% dos membros
  num mesmo tópico). *Refuta:* NMI < 0,2 ou a maioria dos grupos sem
  correspondente.
- **H3.** Texto de skills forma um contínuo, não grupos bem separados:
  silhueta (cosseno) baixa (< 0,1) em toda a faixa de k. Esta hipótese
  existe para que a silhueta baixa não seja lida depois como fracasso; a
  refutação seria silhueta ≥ 0,25 em algum k.
- **H4.** Parte dos grupos é dominada por um dono (efeito de template). Em
  pelo menos um grupo o maior dono responde por ≥ 30% dos membros.
  *Consequência:* grupos com ≥ 30% de um dono são marcados como "suspeitos
  de estilo de dono" e não entram na proposta de esquema sem ressalva.
- **H5.** A estrutura temática principal sobrevive ao controle de donos e
  catálogos: refazendo o ajuste (mesmo k) com teto de 3 conteúdos por dono
  e, separadamente, só em `rec_sem_catalogo_e_massivo`, a partição
  resultante tem ARI ≥ 0,3 com a principal nos documentos em comum.
  *Refuta:* ARI < 0,15.
- **H6 (exploratória, objetivo 3/4).** A taxa de reuso por terceiros fora
  de catálogo (`n_donos_fora_catalogo ≥ 2`) varia entre grupos (qui-
  quadrado de independência, α = 0,05). Sem hipótese direcional
  pré-registrada; qualquer leitura de quais grupos são mais reutilizados é
  exploratória.

## Decisão de idioma (a justificar com dados)

A população principal tem 13% não inglês (934 CJK). TF-IDF com tokenização
por espaços não segmenta chinês/japonês e não conecta "test" a "prueba".
Previsão: ajustando sobre a população inteira, aparecerão grupos definidos
por idioma, não por tema. Teste declarado: K-Means no mesmo pipeline sobre
toda a população, com k = 10 e k = 20 (fixados agora, pois o k da rodada
ainda não existe neste ponto); medir a fração de não inglês em cada grupo. Se ≥ 1 grupo
tiver ≥ 80% de não inglês, a representação fica restrita a `rec_ingles` e
os 1.441 não ingleses são reportados à parte como atributo (quantos, de
quais donos, de quais idiomas), alinhado à opção (c) de P2, sem decidir P2.

## Separação de dados

Não há etapa supervisionada nesta rodada. Mesmo assim, para avaliar se a
estrutura generaliza (o que importa para aplicar em escala, objetivo 5),
20% de `rec_ingles` (semente 42, estratificado por `faixa_reuso`) são
separados **antes** de qualquer ajuste. Vocabulário, SVD, K-Means, NMF e a
escolha de k usam só os 80% de treino. O conjunto separado é usado uma
única vez, no fim: atribuição pelos modelos ajustados, silhueta e coerência
calculadas nele e comparadas às do treino. A previsão é que não difiram mais
que 0,02 (silhueta) e 0,03 (NPMI).

## Representação

- Texto: `texto_limpo` (nome + descrição + corpo, sem código, minúsculas).
  Sensibilidade: representação só com `name` + `description` (texto curto,
  mais barato no conjunto completo), comparando a partição pela ARI.
- TF-IDF: `stop_words='english'`, unigramas e bigramas, `min_df=5`,
  `max_df=0.5`, `sublinear_tf=True`, norma L2, `max_features=40000`,
  `token_pattern` padrão (≥ 2 caracteres alfanuméricos). Justificativas no
  registro de decisão 009.
- Para o K-Means: LSA (`TruncatedSVD`, 100 componentes, semente 42) seguida
  de normalização L2, para que a distância euclidiana equivalha ao cosseno.

## Técnicas e parâmetros

| | Abordagem A | Abordagem B |
| --- | --- | --- |
| Família | particional sobre espaço denso | fatoração / tópicos |
| Algoritmo | K-Means (`n_init=10`, semente 42) sobre LSA-100 normalizada | NMF (`init='nndsvda'`, `beta_loss='frobenius'`, `max_iter=1000`, semente 42; 400 não convergiu em k=25 num teste de tempo) sobre TF-IDF |
| Atribuição | grupo do centróide mais próximo | tópico de maior peso (dominante); pertencimento misto reportado |
| Descrição | 12 termos de maior peso no centróide (no espaço TF-IDF, média dos membros) | 12 termos de maior peso no tópico |

- Faixa de k: {6, 8, 10, 12, 15, 20, 25}. Abaixo de 6 não há resolução
  útil; acima de 25 a lista de candidatos fica grande demais para leitura
  humana na Etapa II.
- Métricas por k, nas duas abordagens:
  1. **Coerência NPMI** dos 10 termos principais de cada grupo/tópico,
     calculada por coocorrência em documentos no treino (mesma métrica nas
     duas abordagens). Pares em que um termo contém o outro (ex.: `unit` e
     `unit test`) são excluídos, porque coocorrem por construção. Referência nula: 200 conjuntos de 10 termos
     sorteados do vocabulário com probabilidade proporcional à frequência
     documental (semente 42).
  2. **Estabilidade:** ARI médio entre pares de 5 ajustes, cada um feito
     sobre uma subamostra de 90% do treino sorteada com semente 0–4 (e o
     modelo com a mesma semente), com todos aplicados ao treino inteiro.
     (Ajuste feito antes da execução: com `init='nndsvda'` a NMF é
     determinística, então variar só a semente não mediria nada; a
     subamostragem perturba os dados nas duas abordagens de forma igual.)
  3. **Silhueta** (cosseno, no espaço LSA) da partição; para a NMF, do
     tópico dominante no mesmo espaço.
  4. **Concentração por dono:** participação do maior dono e número efetivo
     de donos (1/HHI) por grupo.
- **Regra de escolha de k (fixada agora):** entre os k com estabilidade
  média ≥ 0,6 na abordagem, escolher o de maior coerência NPMI média; empate
  (diferença < 0,01) → o menor k. Se nenhum k atingir 0,6, escolher o mais
  estável e declarar. O k é escolhido por abordagem; a comparação A × B é
  feita no k escolhido para A (e também no k de B, se diferir).
- **Comparação A × B:** NMI e ARI entre partições; tabela de
  correspondência (para cada grupo de A, o tópico de B com mais membros e
  a fração).
- **Abordagem preferida (critério fixado agora):** maior coerência média no
  k escolhido; desempate por estabilidade e depois por menor número de
  grupos com maior dono ≥ 30%.

## Sensibilidade e confundidores

1. Idioma: população inteira × `rec_ingles` (acima).
2. Teto por dono: no treino, no máximo 3 conteúdos por dono (sorteio com
   semente 42); reajuste de A no k escolhido; ARI com a partição principal
   nos documentos comuns.
3. Catálogo e geradores: reajuste só em `rec_sem_catalogo_e_massivo`; ARI.
4. `rec_estrito_spec`: distribuição dos grupos dentro e fora do recorte
   (sem reajuste).
5. Representação curta (`name` + `description`): ARI com a principal.
6. Trabalho anterior (`dados_derivados/tabela_analitica.parquet`, K-Means
   k=20 sobre LSA-150): NMI com a partição desta rodada, se as chaves
   casarem. Serve só como referência, não como verdade.

## Cruzamento leve (Q6, objetivos 3/4)

- Por grupo: taxa de `n_donos_fora_catalogo ≥ 2` (IC de Wilson 95%),
  distribuição de `location_class`, fração em `rep_repo_catalogo` e
  `rep_repo_gerador_massivo`.
- Dois testes globais qui-quadrado (grupo × reuso; grupo × classe). Como
  são dois testes, uso Bonferroni (α = 0,025 cada). Resíduos padronizados
  por célula são descritivos, sem teste.

## O que será entregue

- Atribuições por conteúdo (A e B, peso do tópico):
  `data/intermediario/mineracao/001_atribuicoes.parquet`.
- Métricas por k, perfis dos grupos, exemplos:
  `data/intermediario/mineracao/001_*.csv`.
- Figuras: `docs/02-mineracao/figuras/001_*.png`.
- Relatório: `docs/02-mineracao/001-resultados.md`, com todas as análises,
  inclusive as sem resultado.
- Registros de decisão 009 (representação e idioma), 010 (algoritmos e
  escolha de k), 011 (separação de avaliação e controles de dono).

## Limites assumidos

- Os grupos são **rótulos descritivos provisórios**, candidatos para a
  construção do esquema de codificação pela dupla. Não são taxonomia.
- Nenhum embedding nesta rodada (pedido de processo simples; não há
  `sentence-transformers` instalado). A comparação com embeddings fica como
  possível iteração seguinte.
- Os rótulos provisórios são dados por mim a partir de termos e de nomes
  de exemplo; não são anotação validada.
