# Dicionário — `data/analitico/repositorios.parquet`

- **Granularidade:** uma linha por **repositório**, chave `repo_full_name`.
  Auxiliar; não é unidade de análise.
- **Linhas:** 11.841 (todos os repositórios de `repos`).
- **Produzido por:** `codigo/scripts/s05_catalogos.py` (métricas e sinais,
  `codigo/sql/05_metricas_repos.sql`) → `05_repos_metricas.parquet`; o passo
  7 (`s07_tabelas_auxiliares.py`) converte datas e strings vazias e grava
  aqui.
- **Fração amostral** usada nas estimativas: 13.000 / 1.877.981 = 0,006922
  (no conjunto completo, 1).

## Métricas (todas as ocorrências da amostra no repositório)

| Coluna | Tipo | Significado | Origem |
| --- | --- | --- | --- |
| `repo_full_name` | string | `dono/repositório` | banco: `repos.full_name` |
| `owner` | string | dono | banco: `repos.owner` |
| `n_ocorrencias` | int64 | ocorrências de `SKILL.md` no repositório | `COUNT(*)` |
| `n_conteudos` | int64 | conteúdos distintos no repositório | `COUNT(DISTINCT file_sha)` |
| `n_representantes` | int64 | ocorrências do repositório que são representantes | `SUM(dedup_primary = 1)` |
| `n_conteudos_compartilhados` | int64 | conteúdos do repositório que também aparecem em repositório de **outro dono** | sinal de replicação, sem direção (não diz quem copiou de quem) |
| `n_ocorr_canonical`, `n_ocorr_skills_dir`, `n_ocorr_other` | int64 | ocorrências por classe de localização | somas condicionais |
| `n_conteudos_estimado` | int64 | `n_conteudos` estimado para o conjunto completo | `round(n_conteudos / fração amostral)`; mínimo 144 na amostra. Estimativa com alta variância para repositórios pequenos |
| `frac_compartilhado` | double | `n_conteudos_compartilhados / n_conteudos` | 4 casas |
| `dono_n_repos` | int64 | nº de repositórios do mesmo dono na amostra | `groupby(owner).size()` |

## Metadados do GitHub

| Coluna | Tipo | Significado | Tratamento |
| --- | --- | --- | --- |
| `stars` | double | estrelas | nulo em 37; double por causa do nulo |
| `forks` | double | forks | idem |
| `language` | string | linguagem principal | `''` → nulo; 728 nulos no total (inclui os 37 sem metadados) |
| `license` | string | licença SPDX | `''` → nulo; 6.331 nulos (inclui os 37) |
| `description` | string | descrição | mantida como veio; 4.752 nulos (no banco já são NULL, não string vazia) |
| `created_at` | timestamp UTC | criação do repositório | ISO 8601 → UTC; nulo em 37 |
| `pushed_at` | timestamp UTC | último push | idem |

## Sinais de catálogo (dec. 004)

Limiares expressos em tamanho estimado no conjunto completo; na amostra,
"massivo" = ≥ 7 conteúdos e o mínimo para catálogo nomeado = ≥ 3.

| Coluna | Tipo | Definição | Na amostra |
| --- | --- | --- | --- |
| `repo_nome_catalogo` | bool | nome do repositório ou descrição casa a expressão de catálogo (`registry`, `mirror`, `awesome`, `collection`, `marketplace`, `catalog`, `hub`, `library`, `archive`, `backup`, `store`, `curated`, `index`, `vault`, `skills-hub` etc.; lista completa em `config.RE_PALAVRA_CATALOGO`) | 1.054 |
| `repo_massivo` | bool | `n_conteudos_estimado ≥ 1.000` | 267 |
| `repo_catalogo_nomeado` | bool | `frac_compartilhado ≥ 0,5` e `repo_nome_catalogo` e `n_conteudos_estimado ≥ 400` | 120 |
| `repo_replicador_massivo` | bool | `frac_compartilhado ≥ 0,5` e `repo_massivo` | 192 |
| `repo_catalogo` | bool | `repo_catalogo_nomeado` ou `repo_replicador_massivo` | 260 |
| `repo_gerador_massivo` | bool | `repo_massivo` e `frac_compartilhado < 0,5` | 75 |
