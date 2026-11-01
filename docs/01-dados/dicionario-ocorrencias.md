# Dicionário — `data/analitico/ocorrencias.parquet`

- **Granularidade:** uma linha por **ocorrência** de arquivo
  (`repo_full_name` + `path`), chave única. **Não é a unidade de análise**;
  serve a cruzamentos por repositório e dono (ex.: quantos conteúdos da
  população um dono tem, em que classes de localização um conteúdo aparece).
- **Linhas:** 29.786 (todas as ocorrências; nenhuma removida).
- **Produzido por:** `codigo/scripts/s07_tabelas_auxiliares.py` com
  `codigo/sql/07_ocorrencias.sql`, junto com sinais de
  `repositorios.parquet`.
- **Junções:** `file_sha` → `conteudos.parquet`; `repo_full_name` →
  `repositorios.parquet`.

| Coluna | Tipo | Significado | Origem | Tratamento |
| --- | --- | --- | --- | --- |
| `file_sha` | string | conteúdo desta ocorrência | banco: `artifacts.file_sha` | — |
| `repo_full_name` | string | repositório | banco: `artifacts.repo_full_name` | — |
| `owner` | string | dono do repositório | banco: `repos.owner` | — |
| `path` | string | caminho do arquivo | banco: `artifacts.path` | — |
| `filename` | string | grafia do nome do arquivo nesta ocorrência | banco: `artifacts.filename` | — |
| `location_class` | string | `canonical`, `skills-dir`, `other` nesta ocorrência | banco: `artifacts.location_class` | — |
| `dedup_primary` | int64 | 1 se esta é a ocorrência representante do conteúdo | banco: `artifacts.dedup_primary` | 13.000 com 1 |
| `discovered_at` | timestamp UTC | lote de coleta em que foi descoberta | banco: `artifacts.discovered_at` | ISO 8601 → UTC; carimbo de lote |
| `repo_catalogo` | bool | o repositório é catálogo (dec. 004) | `repositorios.parquet` | 11.347 ocorrências |
| `repo_massivo` | bool | o repositório é massivo | `repositorios.parquet` | 13.741 ocorrências |
| `repo_gerador_massivo` | bool | massivo sem replicação | `repositorios.parquet` | — |

Para restringir às ocorrências da população principal, faça semijunção com
`populacao_principal.file_sha` (26.808 ocorrências).
