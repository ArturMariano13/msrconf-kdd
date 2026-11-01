# Dicionário — `data/intermediario/mineracao/001_atribuicoes.parquet`

Produzida pela rodada 001 da mineração
(`codigo/notebooks/001_mineracao_agrupamento.ipynb`, gerado por
`codigo/notebooks/geradores/gerar_001.py`, §12; semente 42; dec. 009–011).
Entrada das rodadas seguintes (a partição de referência é `grupo_A`,
K-Means k = 8; dec. 012).

- **Granularidade:** uma linha por conteúdo distinto (`file_sha`) da
  população principal; chave única.
- **Linhas:** 11.098 = 7.725 `treino` + 1.932 `avaliacao` + 1.441
  `fora_nao_ingles`.
- **Junção:** 1:1 com `data/analitico/populacao_principal.parquet` por
  `file_sha`.

**Os rótulos (`rotulo_A`, `rotulo_B`) são rótulos provisórios da mineração,
dados a partir de 12 termos e 6 exemplos por grupo, por um único leitor. Não
são categorias, nem taxonomia, nem anotação validada.** O sufixo "(fora de
ES)" no rótulo de A00 é parte desse texto provisório, não julgamento
validado (parecer 001, R3).

| Coluna | Tipo | Significado | Origem |
| --- | --- | --- | --- |
| `file_sha` | string | hash git-blob do conteúdo; chave | `populacao_principal` |
| `idioma` | string | idioma detectado (langdetect, semente 0) | `populacao_principal` (dec. 005) |
| `grupo_A` | string | grupo K-Means k = 8 sobre LSA-100 do TF-IDF (`A00`–`A07`); nulo para não inglês. Ajustado só no treino; o conjunto de avaliação recebeu o grupo por `predict` | rodada 001, abordagem A (dec. 010) |
| `topico_B` | string | tópico NMF k = 12 dominante (`B00`–`B11`), argmax dos pesos; nulo para não inglês | rodada 001, abordagem B (dec. 010) |
| `conjunto` | string | `treino`, `avaliacao` (20% separados antes do ajuste, estratificado por `faixa_reuso`, semente 42) ou `fora_nao_ingles` | dec. 011 |
| `rotulo_A` | string | **rótulo provisório** de `grupo_A` (texto livre da mineração; ver aviso acima) | `001_rotulos.json` |
| `rotulo_B` | string | **rótulo provisório** de `topico_B` (idem) | `001_rotulos.json` |
| `peso_topico_B` | float32 | fração do peso NMF total do conteúdo que está no tópico dominante (0–1); < 0,5 indica skill mista | rodada 001 |
| `dist_centroide_A` | float32 | distância euclidiana (espaço LSA normalizado) ao centróide do próprio grupo A; menor = mais típico | rodada 001 |
