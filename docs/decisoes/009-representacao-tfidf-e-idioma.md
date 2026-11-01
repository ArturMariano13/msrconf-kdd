# 009 — Representação textual: TF-IDF/LSA sobre `texto_limpo`, só inglês

- **Data:** 2026-10-19
- **Agente:** Minerador
- **Etapa:** mineração
- **Status:** proposta

## Contexto
A rodada 001 (objetivos 1 e 5) precisa de uma representação vetorial das
skills para agrupamento. A dupla pediu um processo simples. A população
principal tem 11.098 conteúdos, 13% fora do inglês (627 zh, 177 ja, 174 de,
130 ko, 103 pt…). O ambiente não tem `sentence-transformers`.

## Alternativas consideradas
1. **Frequência de termos (TF-IDF) sobre toda a população.** Simples e
   escalável; mas tokenização por espaço não segmenta CJK e não liga termos
   equivalentes entre línguas.
2. **TF-IDF só sobre `rec_ingles` (9.657).** Mesma simplicidade; perde 13%
   da população, que passa a ser só descrita.
3. **Embeddings multilíngues.** Tratariam idiomas e sinônimos; exigem
   instalar pacote e baixar modelo (decisão com registro), custam mais no
   conjunto completo e fogem do pedido de simplicidade.
4. **Texto de entrada:** `texto_limpo` (nome + descrição + corpo sem código)
   × só `name` + `description` × `corpo` com código.

## Decisão
- TF-IDF sobre `texto_limpo` de `rec_ingles`, com `stop_words='english'`,
  `ngram_range=(1,2)`, `min_df=5`, `max_df=0.5`, `sublinear_tf=True`,
  `max_features=40000`, norma L2; vocabulário ajustado só no treino (80%).
- LSA com 100 componentes (`TruncatedSVD`, semente 42) e normalização L2
  para o K-Means; a NMF trabalha sobre o TF-IDF direto.
- `name` + `description` só como sensibilidade.
- Código em `codigo/scripts/mineracao_comum.py` (`TFIDF_PARAMS`,
  `N_COMP_LSA`).

## Justificativa
- **Idioma, testado:** TF-IDF + LSA + K-Means sobre a população inteira gera
  grupos de idioma: com k = 10, 2 grupos têm ≥ 80% de não inglês e reúnem
  673 dos 1.441 não ingleses; com k = 20, 4 grupos e 950 (critério fixado
  no plano 001). Esses grupos não dizem nada sobre tipo de conhecimento.
- **Bigramas:** termos do domínio são compostos (`pull request`, `unit
  test`, `best practices`, `root cause`), e aparecem entre os termos
  característicos dos grupos.
- **`max_df=0.5`:** remove termos presentes em mais da metade das skills
  (`use` 90%, `when` 86%, `skill` 63%, `user` 56% dos documentos do treino),
  que não discriminam temas.
- **`min_df=5`:** com 7.725 documentos de treino, termos em < 5 são nomes
  próprios e erros; o vocabulário satura no limite de 40.000.
- **`sublinear_tf`:** a mediana de `texto_limpo` é 436 palavras e o máximo
  14.149; sem log, skills longas dominam os centróides.
- **LSA-100:** 13,5% da variância do TF-IDF. Valor baixo e usual para texto;
  a variância descartada é majoritariamente de termos raros. O K-Means em
  40.000 dimensões esparsas com distância euclidiana é instável; LSA
  normalizada equivale a cosseno.
- **`texto_limpo` e não `name` + `description`:** a partição da descrição
  curta tem ARI 0,06 com a do texto inteiro; são representações quase
  independentes. Como o conhecimento está no corpo, a principal usa o corpo.
- **Sem embeddings agora:** pedido de simplicidade e nenhuma dependência
  nova. Fica como alternativa para iteração seguinte.

## Consequências e riscos
- Nenhum resultado de agrupamento cobre os 1.441 não ingleses; alinhado à
  opção (c) da pendência P2, mas sem decidi-la. Se a dupla optar por (b),
  esta decisão precisa ser revista (embeddings multilíngues).
- `idioma_confiavel = False` em parte de `rec_ingles` (110 na população):
  podem ser bilíngues e entrar com vocabulário parcial.
- `texto_limpo` remove código: skills cujo conhecimento está em exemplos de
  código ficam representadas só pela prosa.
- Bag-of-words não distingue "faça testes" de "não faça testes" nem captura
  estrutura; grupos podem refletir vocabulário de procedimento (`run`,
  `file`, `step`) e não assunto.
- Reverter: mudar `TFIDF_PARAMS` / `N_COMP_LSA` e reexecutar o notebook 001.
