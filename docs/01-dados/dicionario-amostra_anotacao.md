# Dicionário — amostra de anotação

Duas tabelas, produzidas por `codigo/scripts/s08_amostra_anotacao.py`
(semente 42; dec. 008). Procedimento e caracterização em
`amostra-anotacao.md`.

## 1. `data/analitico/amostra_anotacao.parquet`

- **Granularidade:** uma linha por conteúdo distinto (`file_sha`), chave
  única.
- **Linhas:** 400 = 200 selecionados (`selecionada = True`: 52 piloto + 148
  principal) + 200 de reserva, em ordem de uso.
- **Colunas:** as 102 colunas de `conteudos.parquet` (mesmo significado; ver
  `dicionario-conteudos.md`) mais as 7 abaixo (109 no total).

| Coluna | Tipo | Significado |
| --- | --- | --- |
| `estrato` | string | `1_dono`, `2a4_donos`, `5+_donos`, `so_catalogo` (= `faixa_reuso`) |
| `ordem_no_estrato` | int64 | posição na lista aleatória do estrato, após o teto de 1 por dono (1 = primeiro a anotar) |
| `lote` | string | `piloto` (primeiros ~25% do alocado), `principal` (até o n alocado), `reserva` (além do n alocado) |
| `selecionada` | bool | `lote != 'reserva'` |
| `N_estrato` | int64 | tamanho do estrato no quadro amostral (população principal em `en`/`pt`) |
| `n_estrato` | int64 | tamanho alocado ao estrato (90, 45, 45, 20 com n = 200) |
| `peso_amostral` | double | `N_estrato / n_estrato`: peso de expansão para estimar proporções no quadro. Válido só para as linhas selecionadas; para a reserva, recalcular com o novo n |

Para ampliar a amostra: em cada estrato, incluir as próximas linhas por
`ordem_no_estrato` e recalcular `n_estrato` e `peso_amostral`. Ou reexecutar
com `--n` novo: como a permutação depende só da semente e da ordem dos
estratos, os primeiros elementos de cada estrato **se mantêm** desde que o
quadro não mude (a alocação por estrato muda com `--n`).

## 2. `data/analitico/amostra_anotacao.csv`

- Planilha para os anotadores. UTF-8 com BOM, separador vírgula.
- **Linhas:** 200 (só `selecionada = True`), ordenadas por lote (piloto
  primeiro), estrato e `ordem_no_estrato`.

| Coluna | Tipo | Significado | Origem |
| --- | --- | --- | --- |
| `id` | inteiro | número sequencial da linha na planilha (1–200) | gerado |
| `file_sha` | texto | chave do conteúdo | `conteudos.file_sha` |
| `lote` | texto | `piloto` ou `principal` | parquet acima |
| `estrato` | texto | estrato de reuso | parquet acima |
| `repo_full_name` | texto | repositório do representante | `conteudos` |
| `path` | texto | caminho do representante | `conteudos` |
| `url` | texto | `https://github.com/<repo>/blob/HEAD/<path>`; aponta para a versão atual, que pode ter mudado desde julho/2026 | gerado |
| `idioma` | texto | idioma detectado | `conteudos` |
| `name` | texto | nome no front matter | `conteudos` |
| `description` | texto | descrição no front matter | `conteudos` |
| `n_palavras_corpo` | inteiro | palavras do corpo limpo | `conteudos` |
| `corpo_truncado` | booleano | `True` se o corpo passou de 30.000 caracteres e foi cortado (8 linhas) | gerado |
| `corpo` | texto | corpo do `SKILL.md` sem front matter, cortado em 30.000 caracteres | `conteudos_texto.corpo` |
| `A1_codigo`, `A1_geral_ou_especifico`, `A1_observacao` | texto (vazio) | campos para o anotador 1 | marcadores de lugar; o esquema é da dupla |
| `A2_codigo`, `A2_geral_ou_especifico`, `A2_observacao` | texto (vazio) | campos para o anotador 2 | idem |
