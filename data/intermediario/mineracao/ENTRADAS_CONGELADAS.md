# Entradas congeladas de rodadas anteriores

A branch `guardrails` mantém só o trabalho sobre guardrails. A rodada 005
cruza os tópicos com resultados de duas rodadas que **não estão nesta branch**.
Os arquivos abaixo ficam como entradas fixas; o código que os gera está no
`main` (commit `c71e318`).

| Arquivo | Origem | Uso na rodada 005 |
| --- | --- | --- |
| `001_atribuicoes.parquet` | rodada 001 (`codigo/notebooks/001_mineracao_agrupamento.ipynb`, dec. 009–011) | `grupo_A` (grupo de propósito, k = 8; nomes em `docs/02-mineracao/nomeacao-grupos.md`) e `conjunto` (treino/avaliação, dec. 011) |
| `004_areas_por_skill.parquet` | rodada 004 (`codigo/notebooks/004_contextos_areas_reuso.ipynb`, dec. 017) | menção às áreas do SWEBOK por skill (dicionário em `docs/01-dados/dicionario-areas-swebok.csv`; colunas em `docs/01-dados/dicionario-mineracao-004.md`) |

Se a população (Etapa I) mudar, estes arquivos ficam desatualizados e precisam
ser regenerados no `main`.
