# Dicionário — `data/analitico/arquivos_empacotados.parquet`

- **Granularidade:** uma linha por **entrada (arquivo ou diretório) na pasta
  da skill do representante**, chaveada por `(file_sha, entry_name)`.
  Auxiliar; agregue por `file_sha` para chegar à unidade de análise.
- **Linhas:** 47.816 = 47.829 de `artifact_siblings` − 13 entradas ligadas a
  ocorrências não representantes (auditoria §3.3). Cobre 4.460 conteúdos;
  3.810 deles na população principal (41.053 entradas).
- **Produzido por:** `codigo/scripts/s07_tabelas_auxiliares.py` com
  `codigo/sql/07_arquivos_empacotados.sql`.
- O **texto** dos arquivos empacotados (131 MB) **não** foi copiado; só o
  tamanho. Se for necessário, ler de `artifact_siblings.content` no banco.
- Conteúdos sem linha aqui têm pasta sem outros arquivos (`sibling_count = 0`)
  ou composição não coletada (10).
- **Composições truncadas** (`conteudos.composition_truncated = 1`, 1.755
  conteúdos): a listagem é parcial. Em 10 casos a diferença é grande (434 a
  3.218 arquivos declarados contra ~300–490 listados); em 5 deles o
  `SKILL.md` está na raiz do repositório, então a "pasta da skill" é o
  repositório inteiro. Para contagem total de arquivos, use `conteudos.sibling_count`.

| Coluna | Tipo | Significado | Origem | Tratamento |
| --- | --- | --- | --- | --- |
| `file_sha` | string | conteúdo cujo representante tem esta entrada na pasta | junção `artifact_siblings` × `artifacts` (`dedup_primary = 1`) | — |
| `entry_name` | string | caminho relativo à pasta da skill (ex.: `references/api.md`) | banco: `artifact_siblings.entry_name` | — |
| `entry_type` | string | `file` (39.034) ou `dir` (8.782) | banco | — |
| `entry_size` | int64 | tamanho declarado em bytes (0 para diretórios) | banco | — |
| `entry_sha` | string | SHA git do objeto | banco | permite detectar arquivos empacotados idênticos entre skills |
| `content_fetched` | int64 | 1 = texto coletado (22.338, só arquivos); 2 = não coletado (18.892: arquivos sem texto e ~2,2 mil diretórios); 0 = não tentado (6.586, só diretórios) | banco | o motivo do 2 não é registrado (`skipped_reason` sempre nulo); provável binário ou acima do limite de tamanho |
| `tem_texto` | bool | `artifact_siblings.content IS NOT NULL` | derivado em SQL | — |
| `n_chars_texto` | double | caracteres do texto coletado | `length(content)` | nulo quando não há texto; double por causa do nulo |
| `profundidade` | int64 | nº de `/` em `entry_name` (0 = na raiz da pasta) | derivado | — |
| `pasta_topo` | string | primeiro componente de `entry_name` quando há subpasta (`references`, `scripts`, `assets`, `templates`…) | derivado | nulo para entradas na raiz da pasta |
| `extensao` | string | extensão do último componente, minúscula (`.md`, `.py`, `.json`…) | regex `\.[^./]+$` | nulo sem extensão (inclui diretórios) |
| `eh_script` | bool | arquivo com extensão de script: `.py .sh .bash .js .mjs .cjs .ts .ps1 .rb .go .rs .pl .php` | derivado (`EXT_SCRIPT` no script) | critério próprio; **difere** de `has_scripts` do coletor, que não é documentado |
