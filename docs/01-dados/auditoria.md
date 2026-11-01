# Auditoria do banco e teste de invariantes

- **Data:** 2026-10-19
- **Agente:** Engenheiro de Dados
- **Banco:** `data/agent_skills_sample.db` (aberto com `mode=ro` e `PRAGMA query_only`)
- **Código:** `codigo/scripts/s01_auditoria.py`, `codigo/sql/01_invariantes.sql`
- **Saídas:** `data/intermediario/01_*.csv`, `01_auditoria.json`

Todos os números abaixo vêm dos intermediários listados; nada foi contado à mão.

## 1. Esquema efetivo

Quatro tabelas, como documentado. Índices presentes: PK de cada tabela,
`idx_artifacts_sha (file_sha)`, `idx_artifacts_repo (repo_full_name)`,
`idx_repos_meta (metadata_fetched)`. Esquema completo, com nulos e
cardinalidade por coluna, em `data/intermediario/01_esquema.csv`.

| Tabela | Linhas | Chave | Observação |
| --- | --- | --- | --- |
| `artifacts` | 29.786 | `(repo_full_name, path)` | 30 colunas; uma linha por ocorrência de arquivo |
| `repos` | 11.841 | `full_name` | 11 colunas; `is_fork = 0` em todos; `metadata_fetched = 1` em todos |
| `artifact_siblings` | 47.829 | `(repo_full_name, artifact_path, entry_name)` | `skipped_reason` 100% nulo |
| `mining_runs` | 7 | `run_id` | 4 das 7 execuções foram "closed retroactively: process crashed" |

Colunas presentes no banco e não citadas no contexto do projeto: `content_fetched`,
`content_sha_ok`, `first_commit_author`, `first_commit_message`,
`last_commit_author`, `last_commit_message`. As colunas de autor/mensagem
(texto livre, dados pessoais) não foram levadas às tabelas analíticas; só o
tipo do autor (`*_author_type`).

## 2. Contagens contra os números publicados

| Contagem | Publicado | Obtido | Situação |
| --- | --- | --- | --- |
| Ocorrências (`artifacts`) | 29.786 | 29.786 | ok |
| Conteúdos distintos (`file_sha`) | 13.000 | 13.000 | ok |
| Repositórios em `artifacts` | 11.841 | 11.841 | ok |
| Repositórios em `repos` | 11.841 | 11.841 | ok |

O sorteio "13.000 menores hashes" é coerente com o maior `file_sha` da amostra,
`01b3e787…`: os conteúdos ocupam os primeiros ~0,69% do espaço de hashes, o
que bate com a fração 13.000 / 1.877.981 = 0,00692. Essa fração é usada no
pipeline para escalar limiares (dec. 004).

## 3. Invariantes testados

37 verificações; 27 passam, 10 falham. Resultado bruto em
`data/intermediario/01_invariantes.csv`. "doc" = invariante declarado pelos
organizadores ou pelo protocolo; "estrutural" = checagem nossa.

### 3.1 Passam (resumo)

- `file_sha` nunca nulo, sempre 40 hex; `dedup_primary` nunca nulo.
- **Exatamente um representante por grupo de conteúdo** (0 grupos violam).
- **Todo representante tem texto** (0 sem `content`).
- **Unicidade de `(repo_full_name, path)`** (0 duplicatas exatas).
- `path` sempre termina em `filename`; `lower(filename) = 'skill.md'` em 100%.
- **Integridade das junções:** 0 ocorrências sem repositório, 0 repositórios
  sem ocorrência, 0 entradas de `artifact_siblings` órfãs; `owner` sempre igual
  ao prefixo de `full_name`.
- Front matter válido implica `name` e `description` não vazios (0 exceções).
- Histórico consistente quando coletado (0 casos com `first > last`, datas
  nulas ou `commit_count < 1`).
- Todo `discovered_at` cai dentro da janela de alguma execução de `mining_runs`.
- Não há forks (`is_fork = 0` nos 11.841).

### 3.2 Hash do conteúdo

O SHA-1 no formato git-blob (`"blob <n>\0" + bytes UTF-8`) foi recalculado
para os 13.016 textos presentes (13.000 representantes + 16 não
representantes). **13.016 de 13.016 conferem com `file_sha`.** Isso confirma
que `file_sha` é o hash git do arquivo e que o texto armazenado é íntegro.

`content_sha_ok` assume dois valores: 1 (12.849 representantes + 16 não
representantes) e 2 (151 representantes). O significado do valor 2 não está
documentado; o hash confere também nesses 151, que não se distinguem por BOM
(1/151) nem CRLF (3/151). Tratamento: coluna mantida como veio, sem uso em
filtro.

### 3.3 Falham — o que são e o que foi feito

| Verificação | Valor | Diagnóstico | Tratamento |
| --- | --- | --- | --- |
| `nao_representantes_com_texto` | 16 | 16 ocorrências com `dedup_primary = 0` têm `content`, `frontmatter_valid` e composição. São exatamente os 16 grupos em que o representante **não** é a ocorrência descoberta primeiro (`representante_nao_e_o_mais_antigo` = 16): o coletor buscou o texto da primeira ocorrência e depois elegeu outra como representante. O hash dessas 16 confere e é igual ao do representante. | Ignoradas como fonte de texto: o texto é idêntico ao do representante. A tabela principal usa só `dedup_primary = 1`. Lista em `01_nao_representantes_com_campos.csv`. |
| `nao_representantes_com_frontmatter_avaliado` | 16 | Mesmas 16 ocorrências. | Idem. |
| `nao_representantes_com_composicao` | 16 | Mesmas 16. | Idem. |
| `siblings_de_nao_representante` | 13 | 13 entradas de `artifact_siblings` pertencem a 4 dessas ocorrências não representantes. | Excluídas de `arquivos_empacotados` (47.829 − 13 = 47.816 entradas). |
| `representantes_sem_composicao` | 10 | 10 representantes com `composition_fetched = 0`; `sibling_count`, `has_scripts`, `has_references`, `composition_truncated` nulos. | Mantidos; esses campos ficam nulos (não zero) na tabela principal. |
| `sibling_count_diverge_da_tabela` | 3.042 | `sibling_count` conta só entradas `file`; a tabela também lista `dir`. Não é defeito. | Documentado; ver próxima linha. |
| `sibling_count_diverge_dos_arquivos` | 10 | Contando só `file`, restam 10 divergências. Todas têm `composition_truncated = 1`: `sibling_count` traz o total real (434 a 3.218) e a tabela só lista as primeiras ~300–490 entradas. | Para composições truncadas, `sibling_count` é mais completo que `artifact_siblings`. Documentado no dicionário de `arquivos_empacotados`. |
| `sibling_bytes_diverge_dos_arquivos` | 10 | Mesmos 10 casos truncados. | Idem. |
| `duplicatas_repo_path_sem_caixa` | 1 | `gabrielmoreira/agent-skills-mirror` tem o mesmo conteúdo em dois caminhos que só diferem na caixa (`GD-Agentic-Skills` vs `gd-agentic-skills`). Em sistemas de arquivos insensíveis à caixa, seriam o mesmo arquivo. | Mantido: conta como 2 ocorrências do mesmo conteúdo no mesmo repositório; não altera `n_repos` nem `n_donos`. |
| `body_chars_maior_que_content` | 1 | Conteúdo `019ef727…`: `body_chars` = 7.312, mas o texto tem 2.227 caracteres (7.937 bytes). Nos outros 12.999, `body_chars ≤ length(content)`. | `body_chars` mantido como veio, mas **não usado**; o pipeline recalcula `n_chars_corpo` a partir do texto. |

### 3.4 Verificações descritivas relevantes

- `historico_anterior_especificacao` = **2**. Só 2 representantes com histórico
  têm primeiro commit antes de 2025-10-01 (2025-04-14 e 2025-08-13). O contexto
  menciona "commits de 2014"; **nesta amostra não aparecem**. Datas de 2009 em
  diante existem, mas em `repos.created_at` (criação do repositório), não no
  arquivo. Ver dec. 003 e `perfilamento.md` §4 sobre a cobertura do histórico.
- `frontmatter_invalido_com_name_e_description` = 0: quando o front matter é
  inválido, o coletor não preenche `name` nem `description`.
- `discovered_at` tem só 8 valores distintos em 29.786 linhas; 7 coincidem com
  instantes de início de execução. É carimbo de lote, não momento de descoberta
  do arquivo. Não serve como data de criação da skill.

## 4. Proveniência da coleta (`mining_runs`)

Sete execuções entre 2026-07-09 e 2026-07-20, todas com consulta
`filename:SKILL.md`. As execuções 3, 4, 6 e 7 foram encerradas
retroativamente após queda do processo (`discovered = 0`). Ocorrências por
lote de descoberta: 07-09 (9.799), 07-12 (4.156), 07-13 (2.321), 07-14
(12.360), 07-20 (1.150). A consulta usa a busca de código do GitHub, que é
insensível à caixa do nome do arquivo — por isso aparecem `skill.md`,
`Skill.md` e `SKILL.MD`.

## 5. Consequências para as etapas seguintes

1. `file_sha` é confiável como chave de conteúdo (hash verificado em 100%).
2. Texto, front matter e composição devem ser lidos **apenas** do
   representante; as 16 exceções não acrescentam informação.
3. Contagens de cópias por `file_sha` são exatas na amostra (grupos completos,
   junções íntegras).
4. `body_chars`, `discovered_at` e `content_sha_ok` não devem ser usados como
   variáveis de análise sem ressalva.
