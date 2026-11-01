# Dicionário — `data/analitico/conteudos_texto.parquet`

- **Granularidade:** uma linha por conteúdo distinto (`file_sha`), chave única.
- **Linhas:** 13.000 (todos os conteúdos; filtre juntando com
  `conteudos.parquet` ou `populacao_principal.parquet`).
- **Tamanho:** 102 MB em disco (zstd); ~250 MB em memória no pandas.
- **Produzido por:** `codigo/scripts/s04_atributos_texto.py`, escrito em
  lotes de 5.000 (`pyarrow.parquet.ParquetWriter`), ordenado por `file_sha`.
- **Por que separado:** o texto é ~95% do volume; mantê-lo fora da tabela
  principal deixa os cruzamentos leves (dec. 007).

| Coluna | Tipo | Significado | Origem / cálculo |
| --- | --- | --- | --- |
| `file_sha` | string | chave do conteúdo | banco: `artifacts.file_sha` do representante |
| `content` | string | texto integral do `SKILL.md`, como está no banco | banco: `artifacts.content` do representante (`dedup_primary = 1`). Sem alteração; hash conferido. Pode conter BOM e CRLF |
| `corpo` | string | `content` sem o bloco de front matter | remove `---\n…\n---` do início (BOM opcional). Se não há bloco, `corpo = content` (1.130 casos). Vazio em 18 casos (só front matter) |
| `texto_limpo` | string | texto normalizado para representações bag-of-words | `limpar(name + '. ' + description + '. ' + corpo)`: remove blocos de código cercados, código em linha, URLs, tags HTML; troca por espaço todo caractere que não seja letra (faixas latinas e não latinas, inclusive CJK), espaço ou hífen; colapsa espaços; minúsculas. Vazio em 1 caso |

Observações para uso:

- `texto_limpo` inclui `name` e `description`; quando o front matter é
  inválido no coletor, `name`/`description` são nulos e entram como string
  vazia. Para conteúdos fora da população principal, o front matter
  (inválido) permanece dentro de `corpo` se o parser não reconheceu o bloco.
- `texto_limpo` remove código. Para técnicas que dependem de código ou de
  estrutura Markdown, partir de `corpo`.
- A limpeza é a mesma do trabalho anterior (`dados_derivados/`), para manter
  comparabilidade; não há remoção de stopwords nem lematização.
