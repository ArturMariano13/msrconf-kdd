# Dicionário — `data/analitico/conteudos.parquet`

- **Granularidade:** uma linha por conteúdo distinto (`file_sha`). Chave única.
- **Linhas:** 13.000 (todos os conteúdos da amostra, inclusive os fora da
  população principal). 102 colunas.
- **Produzido por:** `codigo/scripts/s06_populacao.py`, que junta
  `03_conteudos_base.parquet` (passo 3), `04_atributos_texto.parquet` (passo
  4), `05_copias_sem_catalogo.parquet` e `05_repos_metricas.parquet` (passo 5).
- **Uso:** tabela principal. Filtrar por `pop_principal` ou por um recorte
  `rec_*`. `populacao_principal.parquet` é esta tabela filtrada por
  `pop_principal = True` (ver `dicionario-populacao_principal.md`).
- **Texto:** não está aqui; junte com `conteudos_texto.parquet` por `file_sha`.

Convenções:

- **Tipo** é o tipo Arrow/Parquet. `int64` anulável aparece como `Int64` no
  pandas; `bool` anulável aparece como `boolean`.
- **Representante** = a ocorrência com `dedup_primary = 1` do conteúdo.
- **Origem** "banco: `artifacts.x`" = copiado do representante sem
  transformação, salvo o indicado em "Tratamento".
- Contagens "fora de catálogo" usam a sinalização `repo_catalogo` (dec. 004).

## 1. Identificação e localização (representante)

| Coluna | Tipo | Significado | Origem | Tratamento |
| --- | --- | --- | --- | --- |
| `file_sha` | string | SHA-1 git-blob do conteúdo; identifica o conteúdo distinto | banco: `artifacts.file_sha` | hash recalculado e conferido em 100% (auditoria §3.2) |
| `repo_full_name` | string | `dono/repositório` do representante | banco: `artifacts.repo_full_name` | — |
| `path` | string | caminho do arquivo no repositório do representante | banco: `artifacts.path` | — |
| `filename` | string | nome do arquivo do representante: `SKILL.md`, `skill.md`, `Skill.md`, `SKILL.MD` | banco: `artifacts.filename` | — |
| `location_class` | string | classe de localização do representante: `canonical` (pastas canônicas de agentes, ex. `.claude/skills/`), `skills-dir` (pasta `skills/` genérica), `other`. **Não é a classe típica do conteúdo: é a de maior prioridade entre as suas ocorrências** (ver alerta abaixo) | banco: `artifacts.location_class` (classificação dos organizadores) | — |
| `discovered_at` | timestamp UTC | instante do lote de coleta em que o representante foi descoberto | banco: `artifacts.discovered_at` | ISO 8601 → UTC. Só 8 valores distintos; **não é data da skill** |
| `owner` | string | dono do repositório do representante | banco: `repos.owner` | — |

**Alerta — regra de escolha do representante (revisão de 2026-10-19, dec.
001).** O coletor escolhe o representante por prioridade de classe de
localização: `canonical` > `skills-dir` > `other`. Nos 3.378 conteúdos com
mais de uma ocorrência, a classe do representante é a de maior prioridade
presente em 100%; nos 638 com alguma cópia `canonical`, o representante é
`canonical` em 638 (100%); nos 1.263 sem `canonical` e com cópias
`skills-dir` e `other`, é `skills-dir` em 1.263 (100%)
(`codigo/scripts/v01_verificacoes_parecer003.py`). Consequência: quanto mais
cópias, maior a chance de o representante estar em `canonical` por
construção. **Cruzar `location_class` (ou `rec_estrito_spec`, que depende
dela) com número de cópias, reuso, donos ou atributos correlacionados com
eles enviesa o resultado** (parecer 003: V 0,19 → 0,043 com uma ocorrência
sorteada). Nessas análises, use `n_ocorr_canonical`/`n_ocorr_skills_dir`/
`n_ocorr_other` (proporções) ou sorteie uma ocorrência em
`ocorrencias.parquet`. `path`, `filename` e `repo_full_name` vêm da mesma
ocorrência e herdam a mesma regra.

## 2. Front matter e texto segundo o coletor (representante)

| Coluna | Tipo | Significado | Origem | Tratamento |
| --- | --- | --- | --- | --- |
| `frontmatter_valid` | int64 | 1 se o coletor parseou front matter YAML com `name` e `description`; 0 caso contrário | banco: `artifacts.frontmatter_valid` | nunca nulo no representante |
| `name` | string | campo `name` do front matter | banco: `artifacts.name` | `''` → nulo. Nulo em todos os `frontmatter_valid = 0` |
| `description` | string | campo `description` do front matter | banco: `artifacts.description` | `''` → nulo. Nulo em todos os `frontmatter_valid = 0` |
| `body_chars` | int64 | tamanho do corpo segundo o coletor | banco: `artifacts.body_chars` | **não usar**: 1 caso maior que o texto inteiro (auditoria §3.3); usar `n_chars_corpo` |
| `content_sha_ok` | int64 | código de verificação do hash do coletor: 1 (12.849) ou 2 (151) | banco: `artifacts.content_sha_ok` | semântica de 2 não documentada; o hash confere em ambos |

## 3. Composição da pasta da skill (representante)

| Coluna | Tipo | Significado | Origem | Tratamento |
| --- | --- | --- | --- | --- |
| `composition_fetched` | int64 | 1 se a listagem da pasta foi coletada | banco | 0 em 10 representantes |
| `composition_truncated` | int64 | 1 se a listagem foi truncada pelo coletor | banco | nulo quando `composition_fetched = 0` |
| `sibling_count` | int64 | nº de **arquivos** (não diretórios) na pasta, além do `SKILL.md` | banco | nulo nos 10 sem composição. Em composições truncadas, é o total real (maior que as entradas em `arquivos_empacotados`) |
| `sibling_bytes` | int64 | soma dos tamanhos desses arquivos, em bytes | banco | idem |
| `has_scripts` | int64 | 1 se há scripts na pasta (critério do coletor) | banco | nulo nos 10 sem composição |
| `has_references` | int64 | 1 se há material de referência na pasta (critério do coletor) | banco | idem |

## 4. Histórico de commits (representante)

Coletado para só 23,2% dos representantes, quase todos `canonical`
(perfilamento §4). Nulo = não coletado.

| Coluna | Tipo | Significado | Origem | Tratamento |
| --- | --- | --- | --- | --- |
| `history_fetched` | int64 | 1 se o histórico do arquivo foi coletado | banco | — |
| `first_commit_at` | timestamp UTC | data do primeiro commit do arquivo | banco | ISO 8601 → UTC |
| `last_commit_at` | timestamp UTC | data do último commit do arquivo | banco | idem |
| `commit_count` | int64 | nº de commits que tocaram o arquivo | banco | — |
| `first_commit_author_type` | string | tipo do autor do primeiro commit: `User`, `Bot`, `Organization` | banco | `''` → nulo (436 casos com histórico) |
| `last_commit_author_type` | string | idem, último commit | banco | idem |

## 5. Repositório do representante

| Coluna | Tipo | Significado | Origem | Tratamento |
| --- | --- | --- | --- | --- |
| `stars` | int64 | estrelas do repositório | banco: `repos.stars` | nulo em 5 conteúdos |
| `forks` | int64 | forks do repositório | banco: `repos.forks` | idem |
| `repo_language` | string | linguagem principal segundo o GitHub | banco: `repos.language` | `''` → nulo |
| `repo_license` | string | identificador SPDX da licença | banco: `repos.license` | `''` → nulo |
| `repo_description` | string | descrição do repositório | banco: `repos.description` | `''` → nulo |
| `repo_created_at` | timestamp UTC | criação do repositório | banco: `repos.created_at` | ISO 8601 → UTC. Não é data da skill |
| `repo_pushed_at` | timestamp UTC | último push no repositório | banco: `repos.pushed_at` | idem |

## 6. Reuso (todas as ocorrências do conteúdo)

Agregados em SQL sobre todas as ocorrências (`03_copias_por_conteudo.sql`).
Exatos na amostra, porque os grupos estão completos.

| Coluna | Tipo | Significado | Origem |
| --- | --- | --- | --- |
| `n_ocorrencias` | int64 | nº de ocorrências (repo + caminho) com este conteúdo | `COUNT(*)` por `file_sha` |
| `n_repos` | int64 | nº de repositórios distintos | `COUNT(DISTINCT repo_full_name)` |
| `n_donos` | int64 | nº de donos distintos | `COUNT(DISTINCT repos.owner)` |
| `n_ocorr_canonical` | int64 | ocorrências com `location_class = 'canonical'`. Junto com as duas seguintes, é a medida de localização que não depende da regra do representante (ver alerta na §1) | soma condicional |
| `n_ocorr_skills_dir` | int64 | ocorrências em `skills-dir` | idem |
| `n_ocorr_other` | int64 | ocorrências em `other` | idem |
| `n_ocorr_filename_exato` | int64 | ocorrências com nome exatamente `SKILL.md` | idem |
| `n_variantes_filename` | int64 | nº de grafias distintas do nome entre as ocorrências (1 a 3) | `COUNT(DISTINCT filename)` |
| `primeira_descoberta` | timestamp UTC | menor `discovered_at` entre as ocorrências | `MIN`; carimbo de lote |
| `ultima_descoberta` | timestamp UTC | maior `discovered_at` | `MAX`; carimbo de lote |
| `max_stars_entre_repos` | double | maior nº de estrelas entre os repositórios com o conteúdo | `MAX(repos.stars)`; nulo se todos nulos (3 casos); double por causa do nulo |
| `soma_stars_entre_repos` | int64 | soma das estrelas desses repositórios (nulo conta 0) | `SUM(COALESCE(stars,0))` |
| `reuso_por_terceiros` | bool | `n_donos ≥ 2` | derivado (passo 3) |
| `filename_exato` | bool | nome do **representante** é exatamente `SKILL.md` | derivado (passo 3) |

## 7. Reuso descontando catálogos

Agregados em SQL (`05_copias_sem_catalogo.sql`) com a sinalização por
repositório do passo 5 (dec. 004).

| Coluna | Tipo | Significado |
| --- | --- | --- |
| `n_ocorr_em_catalogo` | int64 | ocorrências em repositórios com `repo_catalogo = True` |
| `n_ocorr_fora_catalogo` | int64 | ocorrências fora deles |
| `n_repos_fora_catalogo` | int64 | repositórios distintos fora de catálogos |
| `n_donos_fora_catalogo` | int64 | donos distintos fora de catálogos. **Medida de reuso recomendada** |
| `n_catalogos` | int64 | nº de repositórios-catálogo distintos que contêm o conteúdo |
| `n_ocorr_fora_catalogo_e_massivo` | int64 | ocorrências fora de catálogos **e** fora de repositórios massivos |
| `so_em_catalogo` | bool | `n_ocorr_fora_catalogo = 0` (o conteúdo só existe em catálogos) |
| `so_em_catalogo_ou_massivo` | bool | `n_ocorr_fora_catalogo_e_massivo = 0` |
| `reuso_por_terceiros_fora_catalogo` | bool | `n_donos_fora_catalogo ≥ 2` |
| `faixa_reuso` | string | `so_catalogo` (0 donos fora de catálogo), `1_dono`, `2a4_donos`, `5+_donos`; cortes sobre `n_donos_fora_catalogo`. Estratos da amostra (dec. 008) |

## 8. Sinais do repositório do representante

Copiados de `05_repos_metricas.parquet` (definições em
`dicionario-repositorios.md`). Descrevem **o repositório do representante**,
não o conteúdo; para saber se o conteúdo existe fora de catálogos use §7.

| Coluna | Tipo | Significado |
| --- | --- | --- |
| `rep_repo_n_conteudos` | int64 | conteúdos distintos da amostra nesse repositório |
| `rep_repo_n_conteudos_estimado` | int64 | idem, estimado para o conjunto completo (`n / fração amostral`) |
| `rep_repo_frac_compartilhado` | double | fração dos conteúdos do repositório que também aparecem em outro dono |
| `rep_repo_massivo` | bool | repositório massivo |
| `rep_repo_catalogo` | bool | repositório-catálogo |
| `rep_repo_catalogo_nomeado` | bool | catálogo pelo critério de nome/descrição |
| `rep_repo_replicador_massivo` | bool | catálogo pelo critério de volume + replicação |
| `rep_repo_gerador_massivo` | bool | massivo sem replicação (gerado em lote) |
| `dono_n_conteudos_principal` | int64 | nº de conteúdos da população principal cujo representante é do mesmo dono (0 se nenhum). Útil para teto por dono |

## 9. Atributos do texto (passo 4, `s04_atributos_texto.py`)

Calculados sobre `content` do representante. Definições de `corpo` e
`texto_limpo` em `dicionario-conteudos_texto.md`.

| Coluna | Tipo | Significado | Cálculo |
| --- | --- | --- | --- |
| `n_chars_content` | int64 | caracteres do arquivo inteiro | `len(content)` |
| `n_bytes_content` | int64 | bytes UTF-8 do arquivo | `len(content.encode('utf-8'))` |
| `n_linhas_content` | int64 | linhas do arquivo | `len(content.splitlines())` |
| `tem_bom` | bool | começa com BOM (U+FEFF) | 44 conteúdos |
| `tem_crlf` | bool | usa `\r\n` | 334 conteúdos |
| `linha_unica` | bool | sem quebra de linha após `strip()` | 47 conteúdos |
| `eh_symlink` | bool | conteúdo é um caminho (symlink versionado): linha única, ≤ 512 caracteres, e termina em `.md` ou não tem espaço e contém `/` | 39 conteúdos; regra conferida nos 47 de linha única |
| `eh_fixture_teste` | bool | algum diretório **acima** da pasta da skill é `test(s)`, `__tests__`, `spec`, `fixture(s)`, `testdata`, `test-data`, `mock(s)` | 54 conteúdos |
| `fm_bloco` | bool | há bloco delimitado por `---` no início (BOM opcional) | regex |
| `fm_yaml_ok` | bool | o bloco parseia com `yaml.safe_load` e é um mapa | PyYAML |
| `fm_motivo` | string | `ok`, `sem_front_matter`, `bloco_vazio`, `yaml_invalido`, `yaml_nao_e_mapa`, `sem_name`, `sem_description`; sufixo `+bom` se há BOM antes do `---`. Na amostra ocorrem 7 valores (`bloco_vazio` e `yaml_nao_e_mapa` não aparecem) | reanálise própria; pode divergir de `frontmatter_valid` em 13 casos (perfilamento §3) |
| `fm_regex_name` | bool | o bloco tem linha `name: <valor>` | regex, independe do YAML parsear |
| `fm_regex_description` | bool | o bloco tem linha `description: <valor>` (inclui `>`/`\|` multilinha) | regex |
| `fm_chaves` | string | chaves do front matter, ordenadas, separadas por vírgula; `''` se YAML não parseia | PyYAML |
| `n_chars_corpo` | int64 | caracteres do corpo (sem front matter) | `len(corpo)` |
| `n_palavras_corpo` | int64 | palavras do corpo limpo | `len(limpar(corpo).split())`. Base do filtro de 20 palavras (dec. 003) |
| `n_palavras_texto` | int64 | palavras de `texto_limpo` (nome + descrição + corpo) | `len(texto_limpo.split())` |
| `n_blocos_codigo` | int64 | blocos de código cercados por ```` ``` ```` no corpo | regex |
| `frac_chars_codigo` | double | fração dos caracteres do corpo dentro de blocos de código | 0 se corpo vazio |
| `n_titulos` | int64 | linhas que começam com `#` a `######` seguido de espaço no corpo. **Limitação conhecida:** conta também linhas dentro de blocos de código cercados (ex. comentários `# ` de shell/Python), que não são títulos. Afeta 3.921 dos 11.098 conteúdos da população principal (35,3%); 41.837 das 196.393 linhas contadas (21,3%) estão em código; máximo 400 num conteúdo; mediana 12 (11 fora de código) (`codigo/scripts/v01_verificacoes_parecer003.py`). Não combinar com `n_palavras_corpo` (que exclui código) em densidades. Correção prevista na próxima revisão da preparação: excluir linhas dentro de cercas em `s04` (ver `preparacao.md` §6) | regex `\s{0,3}#{1,6}\s` por linha, sem excluir blocos de código |
| `n_itens_lista` | int64 | itens de lista (`-`, `*`, `+`, `1.`, `1)`) no corpo | regex |
| `n_links` | int64 | ocorrências de `http://` ou `https://` no corpo | regex |
| `frac_cjk` | double | fração de caracteres CJK em `texto_limpo` | regex sobre kana, CJK unificado e hangul |
| `desc_n_palavras` | int64 | palavras de `description` (0 se nula) | `split()` (passo 6) |

## 10. Idioma (dec. 005)

| Coluna | Tipo | Significado | Cálculo |
| --- | --- | --- | --- |
| `idioma` | string | código ISO 639-1 do idioma predominante (`en`, `zh`, `ja`, …) ou `indeterminado` | sobre `texto_limpo`: < 20 letras → `indeterminado`; CJK ≥ 15% → `ja`/`ko`/`zh` por escrita; senão `langdetect` (semente 0) nos primeiros 1.500 caracteres; `zh-cn`/`zh-tw` → `zh` |
| `idioma_prob` | double | probabilidade do `langdetect` para o idioma escolhido | nulo quando o método não é `langdetect` |
| `idioma_metodo` | string | `langdetect`, `escrita` ou `curto` | — |
| `idioma_confiavel` | bool | `escrita`, ou `langdetect` com prob ≥ 0,9 e ≥ 20 palavras | 289 não confiáveis no total, 110 na população principal |

## 11. Indicadores de população e recortes (passo 6; dec. 003 e 006)

| Coluna | Tipo | Significado | Definição |
| --- | --- | --- | --- |
| `frontmatter_valido` | bool | `frontmatter_valid == 1` | — |
| `fm_recuperavel` | bool | front matter inválido no coletor, mas com `name` e `description` reconhecíveis por regex | `~frontmatter_valido & fm_regex_name & fm_regex_description`; 352 |
| `anterior_especificacao` | bool (anulável) | primeiro commit antes de 2025-10-01 | **nulo = sem histórico (desconhecido)**; True em 2 |
| `pop_principal` | bool | população principal | `frontmatter_valido & ~eh_symlink & n_palavras_corpo ≥ 20`; 11.098 |
| `rec_amplo` | bool | ignora front matter | `~eh_symlink & n_palavras_corpo ≥ 20`; 12.724 |
| `rec_fm_recuperavel` | bool | principal + recuperáveis | `rec_amplo & (frontmatter_valido \| fm_recuperavel)`; 11.444 |
| `rec_estrito_spec` | bool | principal com nome exato e classe canônica/skills-dir | `pop_principal & filename_exato & location_class ∈ {canonical, skills-dir}`; 7.920 |
| `rec_sem_catalogo` | bool | principal sem conteúdos só em catálogo | `pop_principal & ~so_em_catalogo`; 9.713 |
| `rec_sem_catalogo_e_massivo` | bool | principal sem conteúdos só em catálogo/massivo | `pop_principal & ~so_em_catalogo_ou_massivo`; 8.283 |
| `rec_ingles` | bool | principal em inglês | `pop_principal & idioma == 'en'`; 9.657 |

Colunas do banco **não** trazidas: `content` (está em
`conteudos_texto.parquet`), `content_fetched`, `dedup_primary` (sempre 1
aqui), `first/last_commit_author`, `first/last_commit_message` (texto livre
com dados pessoais, fora do escopo), `repos.is_fork` (sempre 0),
`repos.metadata_fetched` (sempre 1).
