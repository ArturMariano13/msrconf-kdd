# Dicionário — `data/analitico/populacao_principal.parquet`

- **Granularidade:** uma linha por conteúdo distinto (`file_sha`), chave única.
- **Linhas:** 11.098. **Colunas:** as mesmas 102 de `conteudos.parquet`,
  com os mesmos tipos e significados — ver `dicionario-conteudos.md`.
- **Produzido por:** `codigo/scripts/s06_populacao.py`, como
  `conteudos[conteudos.pop_principal]`.
- **Critério:** `frontmatter_valid = 1`, não symlink, corpo limpo com ≥ 20
  palavras (dec. 003; funil em `populacao.md`).

Colunas que, por construção, são constantes nesta tabela (não usar como
variável):

| Coluna | Valor constante |
| --- | --- |
| `frontmatter_valid` / `frontmatter_valido` | 1 / True |
| `fm_recuperavel` | False |
| `eh_symlink`, `linha_unica` | False |
| `tem_bom` | False (os 44 com BOM têm front matter inválido para o coletor) |
| `pop_principal`, `rec_amplo`, `rec_fm_recuperavel` | True |

Colunas com nulos nesta tabela: `composition_truncated`, `sibling_count`,
`sibling_bytes`, `has_scripts`, `has_references` (10); colunas de histórico
(8.498 sem histórico; `*_author_type` 8.819); `stars`, `forks`,
`repo_created_at`, `repo_pushed_at` (5); `repo_language` (890);
`repo_license` (5.788); `repo_description` (3.383); `idioma_prob` (934,
rotulados por escrita); `max_stars_entre_repos` (3); `anterior_especificacao`
(8.498). `name` e `description` não têm nulos.

Para recortes mais estritos (`rec_estrito_spec`, `rec_sem_catalogo`,
`rec_sem_catalogo_e_massivo`, `rec_ingles`), filtre esta tabela pela coluna
correspondente. Para recortes mais amplos (`rec_amplo`,
`rec_fm_recuperavel`), use `conteudos.parquet`.
