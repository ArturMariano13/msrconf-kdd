# 007 — Estrutura das tabelas analíticas (granularidade, texto separado, escalabilidade)

- **Data:** 2026-10-19
- **Agente:** Engenheiro de Dados
- **Etapa:** preparação
- **Status:** aceita

## Contexto
O Minerador precisa de uma tabela por conteúdo distinto com atributos e
reuso, do texto para representação, e de tabelas auxiliares para
cruzamentos por repositório e por arquivos empacotados. O texto é ~95% do
volume (102 MB comprimidos na amostra; ~15 GB estimados no completo). O
pipeline deve rodar sem alteração no banco de 41 GB.

## Alternativas consideradas
1. **Tabela única com texto e atributos.** Simples; cada leitura carrega o
   texto, inviável no completo.
2. **Atributos e texto em tabelas separadas, ambas por `file_sha`.** Leitura
   leve dos atributos; junção explícita quando o texto é necessário.
3. **Texto lido sob demanda do SQLite.** Evita duplicar, mas amarra a
   mineração ao banco e à sua lentidão em leitura aleatória.

## Decisão
Alternativa 2. Tabelas em `data/analitico/`:

| Tabela | Granularidade | Linhas |
| --- | --- | --- |
| `conteudos.parquet` | conteúdo | 13.000 |
| `populacao_principal.parquet` | conteúdo | 11.098 |
| `conteudos_texto.parquet` | conteúdo | 13.000 |
| `ocorrencias.parquet` | ocorrência (auxiliar) | 29.786 |
| `repositorios.parquet` | repositório (auxiliar) | 11.841 |
| `arquivos_empacotados.parquet` | entrada da pasta da skill (auxiliar) | 47.816 |
| `amostra_anotacao.parquet` / `.csv` | conteúdo | 400 / 200 |

Agregações sobre ocorrências em SQL; texto lido do banco em lotes e escrito
em lotes. Caminho do banco parametrizável (`--db`, `GITSKILLS_DB`). Datas em
`timestamp[UTC]`; inteiros anuláveis como `Int64`.

## Justificativa
Mantém a unidade de análise explícita (três tabelas por `file_sha`) e as
auxiliares em granularidade declarada. A tabela de atributos tem 4,8 MB na
amostra; a de texto só é carregada quando a técnica precisa dele.

## Consequências e riscos
- No completo, os passos 8 e 9 leem `conteudos_texto` inteiro e precisariam
  ser adaptados para leitura por colunas/lotes; o passo 4 (idioma) levaria
  ~7–8 h sem paralelização (estimativa linear). Ver `preparacao.md` §4.
- O texto dos arquivos empacotados (131 MB) não foi levado ao Parquet; se
  for necessário, ler do banco.
