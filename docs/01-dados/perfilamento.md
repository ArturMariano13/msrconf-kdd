# Perfilamento

- **Data:** 2026-10-19
- **Agente:** Engenheiro de Dados
- **Código:** `codigo/scripts/s02_perfilamento.py` + `codigo/sql/02_perfil.sql`
  (agregados em SQL); `s04_atributos_texto.py` (atributos do texto);
  `s05_catalogos.py` (repositórios)
- **Saídas:** `data/intermediario/02_perfil_*.csv`, `04_atributos_texto.parquet`,
  `05_repos_metricas.parquet`, `05_catalogos_resumo.json`

Só entram aqui os achados que afetam decisões adiante. A granularidade de cada
número está indicada: **ocorrência** (29.786), **conteúdo/representante**
(13.000) ou **repositório** (11.841).

## 1. Nulos medidos no universo certo

Texto, front matter e composição só existem nos representantes (desenho do
dataset). Nos 16.786 não representantes, `content` é nulo por desenho, não por
defeito. Medidos nos 13.000 representantes (`02_perfil_nulos_representantes.csv`):

| Campo | Nulos / vazios | Leitura |
| --- | --- | --- |
| `content` | 0 | completo |
| `frontmatter_valid` | 0 | completo |
| `name` | 1.661 | todos com `frontmatter_valid = 0`; 0 nulos entre os válidos |
| `description` | 1.565 | idem; 0 nulos entre os válidos |
| composição (`sibling_count` etc.) | 10 | os 10 sem `composition_fetched` (auditoria §3.3) |
| `composition_truncated = 1` | 1.755 (13,5%) | listagem de arquivos empacotados incompleta |
| histórico (`history_fetched = 1`) | 3.010 coletados (23,2%) | **ausência por desenho da coleta, enviesada** (§4) |
| `first_commit_author_type` vazio, com histórico | 436 de 3.010 | convertido para nulo |

Repositórios: `stars`, `forks`, `language`, `license`, `created_at`,
`pushed_at` nulos em 37 (0,3%); `language` vazia em 728 (6,1%); `license`
vazia em 6.331 (53,5%); `description` vazia em 4.752 (40,1%).

## 2. Nome do arquivo e classe de localização

Granularidade: ocorrência e conteúdo (`02_perfil_filename_por_classe.csv`).

Conteúdos distintos com ao menos uma ocorrência em cada combinação:

| filename | canonical | skills-dir | other |
| --- | --- | --- | --- |
| `SKILL.md` | 1.734 | 7.800 | 5.292 |
| `skill.md` | 27 | 71 | 218 |
| `Skill.md` | 1 | 4 | 17 |
| `SKILL.MD` | 0 | 1 | 4 |

Nos representantes: 12.763 `SKILL.md`, 225 `skill.md`, 7 `Skill.md`, 5
`SKILL.MD`. 120 conteúdos aparecem com mais de uma grafia do nome entre suas
cópias, de modo que o nome do arquivo é atributo da ocorrência e não do
conteúdo. Representantes por classe: `skills-dir` 7.416 (57,0%), `other`
3.822 (29,4%), `canonical` 1.762 (13,6%).

## 3. Front matter

Granularidade: representante (`02_perfil_frontmatter_por_classe.csv` e
reanálise própria em `04_atributos_texto.parquet`).

- `frontmatter_valid = 1`: 11.291 (86,9%). Por classe: `canonical` 89,6%,
  `skills-dir` 88,0%, `other` 83,4%.
- Reanálise do bloco YAML (`fm_motivo`) dos 1.709 inválidos:
  sem bloco de front matter 1.123; YAML que não parseia 315 (+3 com BOM);
  sem `name` 179; sem `description` 48; **bloco correto precedido de BOM 38**;
  3 que nosso parser aceita e o coletor recusou.
- 352 inválidos são "recuperáveis": têm linhas `name:` e `description:`
  reconhecíveis por expressão regular (306 deles com YAML que não parseia,
  tipicamente dois-pontos não escapados na descrição; 38 só com BOM).
- No sentido oposto, 10 conteúdos têm `frontmatter_valid = 1` e nosso parser
  não encontra bloco válido (7 sem bloco na 1ª linha, 3 YAML inválido).
  Divergência de 0,1% entre o parser do coletor e o nosso; prevalece o do
  coletor (dec. 003).

## 4. Datas e histórico de commits

- **Cobertura enviesada.** Histórico coletado em 99,6% dos representantes
  `canonical`, mas em só 11,0% dos `skills-dir` e 11,6% dos `other`
  (`02_perfil_historico_por_classe.csv`). Qualquer análise temporal sobre
  `first_commit_at` está dominada pela classe `canonical`.
- Entre os 3.010 com histórico, o primeiro commit vai de 2025-04 a 2026-07,
  com 2 casos antes de 2025-10 e crescimento mensal contínuo
  (12 em 2025-10, 131 em 2026-01, 633 em 2026-06).
- Tipo do autor do primeiro commit: `User` 2.545, vazio 436, `Bot` 25,
  `Organization` 4.
- `discovered_at` é carimbo de lote (8 valores distintos); não é data da skill.
- `repos.created_at` vai de 2009-02-24 a 2026-07-20: repositórios antigos
  passaram a conter skills recentemente; idade do repositório não é idade da
  skill.
- Formato: datas em texto ISO 8601 com dois sufixos coexistentes (`Z` e
  `+00:00`); normalizadas para `timestamp[UTC]` nas tabelas analíticas.

## 5. Reuso (cópias)

Granularidade: conteúdo (`02_perfil_copias_distribuicao.csv`).

- 9.622 conteúdos (74,0%) têm uma única ocorrência; 1.376 têm 2; o máximo é
  188 ocorrências (`vercel-react-best-practices`).
- Medido em donos distintos: 2.391 conteúdos (18,4%) aparecem em ≥ 2 donos;
  descontando repositórios-catálogo, só **799 (6,1%)**. A diferença vem quase
  toda de catálogos (§6).
- Consequência: amostra aleatória simples teria ~80% de conteúdos de dono
  único e ~2% de conteúdos com reuso em ≥ 5 donos (dec. 008).

## 6. Concentração por repositório e catálogos

Granularidade: repositório (`02_perfil_repos_por_conteudos.csv`, `05_*`).

- 9.905 repositórios (83,7%) contribuem com um só conteúdo; 3 repositórios
  concentram 19,0% das ocorrências: `majiayu000/claude-skill-registry-data`
  (1.300 conteúdos, 2.952 ocorrências), `diegosouzapw/awesome-omni-skill`
  (1.071), `MikeCheng1208/BattleTree` (813).
- Como a amostra é ~0,69% dos conteúdos, 1.300 conteúdos na amostra
  correspondem a ~188 mil no conjunto completo.
- Critério de catálogo (dec. 004): 260 repositórios sinalizados como
  catálogo (120 "nomeados", 192 "replicadores massivos", com sobreposição),
  contendo **11.347 ocorrências (38,1%)**. 1.517 conteúdos existem só em
  catálogos; 2.760 têm ao menos uma ocorrência em catálogo.
- 75 repositórios são "geradores massivos": volume alto sem replicação em
  outros donos (ex.: `NeuralBlitz/ncx`, 287 conteúdos, 0% compartilhado).
  Não inflam cópias, mas pesam na distribuição temática.
- Por dono do representante, na população principal: `MikeCheng1208` 663,
  `majiayu000` 300, `diegosouzapw` 148, `Klotzkette` 145, `dvcrn` 138.

## 7. Texto

Granularidade: representante (`04_atributos_texto.parquet`).

- Tamanho: mediana 4.885 caracteres, 117 linhas; mínimo 7 caracteres; máximo
  211.535.
- 47 conteúdos são de linha única; 39 deles são **symlinks versionados** (o
  texto é um caminho, como `../../shared/SKILL.md`). Todos os 39 já têm
  `frontmatter_valid = 0`.
- Codificação: tudo é UTF-8 válido (o hash git-blob confere sobre os bytes
  UTF-8). 44 conteúdos começam com BOM; 334 usam CRLF. Nada foi reescrito; o
  BOM só afeta o parser de front matter (§3).
- Corpo limpo (sem front matter, blocos de código, código em linha, URLs e
  HTML): mediana 377 palavras; 276 conteúdos com menos de 20 palavras.
- 54 conteúdos estão sob diretórios de teste/fixture (`tests/`, `fixtures/`
  etc. acima da pasta da skill); sinalizados, não removidos.

## 8. Idioma

Granularidade: representante. Método em dec. 005.

- Inglês 11.282 (86,8%); chinês 726; japonês 204; alemão 177; coreano 139;
  português 122; espanhol 91; francês 59; 23 outros idiomas com < 40 cada;
  13 indeterminados (texto curto demais).
- 1.069 rotulados por escrita (CJK ≥ 15% dos caracteres), 11.918 por
  `langdetect`. 289 rótulos não confiáveis (`idioma_confiavel = False`).
- O trabalho anterior (só `langdetect`) rotulou como inglês 914 conteúdos que
  agora são `zh` (572), `ja` (168), `ko` (118), `ru` (31) etc.; concordância
  global de 91,3% (`09_comparacao_anterior.json`).

## 9. Arquivos empacotados

Granularidade: entrada da pasta da skill (`02_perfil_siblings_resumo.csv`).

- 47.829 entradas: 39.046 arquivos e 8.783 diretórios, ligadas a 4.460
  representantes e a 4 ocorrências não representantes (13 entradas).
- Texto coletado de 22.349 arquivos (131 MB de texto); 16.697 arquivos não
  tiveram texto coletado (`content_fetched = 2`, provavelmente binários ou
  grandes; `skipped_reason` está sempre nulo, então o motivo não é conhecido).
- Pastas mais comuns: `references/`, `scripts/`, `assets/`, `templates/`.
- 13,5% das composições estão truncadas (§1).

## 10. O que isto implica

| Achado | Decisão afetada |
| --- | --- |
| 13% sem front matter válido, 39 symlinks, 276 corpos quase vazios | delimitação da população (dec. 003) |
| Histórico só em 23%, quase todo `canonical`; 2 casos pré-especificação | não filtrar por data (dec. 003) |
| 38% das ocorrências em catálogos | sinalização de catálogos e reuso descontado (dec. 004) |
| 13% não inglês, com erro sistemático do `langdetect` em CJK | detecção de idioma por escrita + `langdetect` (dec. 005) |
| 74% de cópia única | estratificação da amostra por reuso (dec. 008) |
