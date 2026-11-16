# Relatório de preparação (Etapa I)

- **Data:** 2026-10-19
- **Agente:** Engenheiro de Dados
- **Escopo:** tudo o que foi feito entre o banco bruto e as tabelas em
  `data/analitico/`, e por quê. Com este documento e o código, a Etapa I
  pode ser reconstruída sem contato com quem a executou.

Relatórios complementares: `auditoria.md` (invariantes), `perfilamento.md`
(achados), `populacao.md` (funil e recortes), `amostra-anotacao.md`
(amostra), `dicionario-*.md` (colunas), `handoff.md` (o que o Minerador pode
assumir).

## 1. Como reproduzir

```bash
# da raiz do repositório
PYTHONIOENCODING=utf-8 python codigo/scripts/executar_etapa1.py            # amostra
PYTHONIOENCODING=utf-8 python codigo/scripts/executar_etapa1.py --db X.db  # outro banco
PYTHONIOENCODING=utf-8 python codigo/scripts/executar_etapa1.py --de 6 --ate 8  # só passos 6–8
```

- Python 3.11 com pandas, numpy, pyarrow, langdetect e **PyYAML** (usado em
  `s04` para reanalisar o front matter; vem instalado com o Python global da
  máquina, mas não estava na lista de dependências do projeto — registrar
  ao montar ambiente novo).
- O caminho do banco é parametrizável: `--db`, variável `GITSKILLS_DB`, ou o
  padrão `data/agent_skills_sample.db`. O banco é aberto com `mode=ro`; os
  passos que não criam tabela temporária ligam também `PRAGMA query_only`.
- Os passos 6, 8 e 9 leem só intermediários; não recebem `--db`.
- Tempo na amostra: ~4 min, dominado pelo passo 4 (idioma).
- Última execução completa: 2026-10-19, 09:26–09:29 (passos 2–9) e 09:29:46
  (passo 1, reexecutado após ajuste no script). Os arquivos em
  `data/intermediario/` e `data/analitico/` correspondem a essa execução.
- Aleatoriedade: `SEED = 42` (amostra, `numpy.random.default_rng`) e
  `SEED_LANGDETECT = 0` (`DetectorFactory.seed`). Ver dec. 005 e 008.

## 2. Passos, entradas e saídas

| Passo | Script / SQL | Granularidade | Saída inspecionável |
| --- | --- | --- | --- |
| 1 Auditoria | `s01_auditoria.py`, `01_invariantes.sql` | banco | `01_esquema.csv`, `01_invariantes.csv`, `01_hash_por_grupo.csv`, `01_mining_runs.csv`, `01_nao_representantes_com_campos.csv`, `01_duplicatas_sem_caixa.csv`, `01_sibling_count_vs_tabela.csv`, `01_auditoria.json` |
| 2 Perfil agregado | `s02_perfilamento.py`, `02_perfil.sql` | indicada em cada bloco SQL | `02_perfil_*.csv` (15 arquivos) |
| 3 Base por conteúdo | `s03_conteudos.py`, `03_copias_por_conteudo.sql`, `03_representantes.sql` | conteúdo | `03_conteudos_base.parquet` |
| 4 Atributos do texto | `s04_atributos_texto.py` | conteúdo | `04_atributos_texto.parquet`; `analitico/conteudos_texto.parquet` |
| 5 Catálogos | `s05_catalogos.py`, `05_metricas_repos.sql`, `05_copias_sem_catalogo.sql` | repositório; conteúdo | `05_repos_metricas.parquet`, `05_copias_sem_catalogo.parquet`, `05_catalogos_resumo.json` |
| 6 População | `s06_populacao.py` | conteúdo | `06_*.csv`, `06_descartes.parquet`; `analitico/conteudos.parquet`, `analitico/populacao_principal.parquet` |
| 7 Auxiliares | `s07_tabelas_auxiliares.py`, `07_ocorrencias.sql`, `07_arquivos_empacotados.sql` | ocorrência; repositório; entrada | `analitico/ocorrencias.parquet`, `repositorios.parquet`, `arquivos_empacotados.parquet` |
| 8 Amostra | `s08_amostra_anotacao.py [--n 200]` | conteúdo | `08_alocacao.csv`, `08_comparacao.csv`; `analitico/amostra_anotacao.parquet`, `.csv` |
| 9 Comparação | `s09_comparacao_anterior.py` | conteúdo | `09_comparacao_anterior.json`, `09_divergencias_populacao.csv` |

Agregações sobre ocorrências (cópias, métricas por repositório, reuso sem
catálogo) rodam em SQL dentro do SQLite; só o resultado agregado vai para o
pandas. O texto é lido em lotes (`--chunk`, padrão 5.000).

## 3. Tratamentos aplicados

### 3.1 Duplicatas

- **Conteúdo:** a deduplicação é a do próprio dataset (`file_sha` +
  `dedup_primary`). Verificado: exatamente um representante por grupo, hash
  conferido em 100% dos textos. Uma linha por `file_sha` nas tabelas de
  conteúdo. Ver dec. 001.
- **Ocorrência:** `(repo_full_name, path)` é único. Há 1 par que só difere na
  caixa do caminho, no mesmo repositório e com o mesmo conteúdo; mantido como
  duas ocorrências (auditoria §3.3).
- **Não representantes com texto (16):** texto idêntico ao representante;
  não usados como fonte. 13 entradas de arquivos empacotados ligadas a eles
  ficam fora de `arquivos_empacotados`.

Nenhuma linha de `artifacts` foi removida das tabelas analíticas:
`ocorrencias.parquet` tem as 29.786 e `conteudos.parquet` os 13.000. A
exclusão da população é por coluna booleana, com motivo registrado.

### 3.2 Nulos

- Campos do representante (texto, front matter, composição, histórico) só
  existem em `dedup_primary = 1`; as tabelas de conteúdo leem só o
  representante, então não há nulo "por desenho" nelas.
- Inteiros anuláveis (`frontmatter_valid`, `sibling_count`, `commit_count`,
  `stars` etc.) usam `Int64` do pandas: nulo é nulo, não 0.
- Strings vazias em `repo_language`, `repo_license`, `repo_description`,
  `name`, `description`, `first_commit_author_type`,
  `last_commit_author_type` foram convertidas para nulo. Em
  `repositorios.parquet`, idem para `language` e `license` (`description`
  não passa por essa conversão, mas no banco ela já é NULL quando ausente).
- Histórico ausente (77% dos representantes) fica nulo; o indicador derivado
  `anterior_especificacao` é nulo quando não há histórico (desconhecido, não
  falso).

### 3.3 Datas

Texto ISO 8601 com sufixos `Z` e `+00:00` misturados → `timestamp[us, UTC]`
via `pd.to_datetime(..., utc=True, format="ISO8601")`. Nenhuma data falhou na
conversão (os nulos depois da conversão são os nulos de origem).

### 3.4 Codificação e texto

- O texto armazenado é UTF-8 válido (hash git-blob confere). Nada foi
  reescrito em `content`.
- Derivados em `conteudos_texto.parquet`:
  - `corpo`: `content` sem o bloco de front matter (BOM opcional antes do
    `---`). Se não há bloco, `corpo = content`.
  - `texto_limpo`: `name + description + corpo`, sem blocos de código
    cercados, código em linha, URLs e tags HTML; mantém letras (latinas e não
    latinas) e hífen; espaços colapsados; minúsculas. É a mesma regra do
    trabalho anterior, para permitir comparação.
- Contagens de palavras: `n_palavras_corpo` sobre `limpar(corpo)`;
  `n_palavras_texto` sobre `texto_limpo`.
- Front matter reanalisado com PyYAML para explicar **por que** é inválido
  (`fm_motivo`) e identificar casos recuperáveis. A população usa o
  `frontmatter_valid` do coletor (dec. 003).

### 3.5 Symlinks e fixtures

- Symlink: conteúdo de uma linha, ≤ 512 caracteres, que termina em `.md` ou
  não tem espaço e contém `/`. Marca 39 dos 47 conteúdos de linha única;
  conferida por leitura dos 47 (2026-10-19): os 39 marcados são todos caminhos
  relativos ou absolutos (vários `/Users/...` de máquinas locais, em geral do
  pacote `gstack`). Os 8 não marcados: 4 skills inteiras gravadas com `\n`
  literal em vez de quebra de linha (front matter inválido por isso), 2
  frases, 1 `Redirecting...` e 1 comando de shell — nenhum é caminho.
- Fixture de teste: diretório `tests/`, `__tests__/`, `spec/`, `fixtures/`,
  `testdata/`, `mocks/` (e variantes) **acima** da pasta da skill. 54
  conteúdos; só sinalizados.

### 3.6 Idioma

Regra por escrita para CJK seguida de `langdetect` com semente fixa; ver
dec. 005. Resultado em `idioma`, `idioma_prob`, `idioma_metodo`,
`idioma_confiavel`.

### 3.7 Catálogos e reuso descontado

Sinalização por repositório com limiares expressos em tamanho estimado no
conjunto completo; reuso recalculado sem catálogos (`n_donos_fora_catalogo`,
`faixa_reuso`). Ver dec. 004.

### 3.8 Tabelas analíticas

Ver dec. 007 para a granularidade e a separação do texto. Dicionários:
`dicionario-conteudos.md` (vale também para `populacao_principal`),
`dicionario-populacao_principal.md`, `dicionario-conteudos_texto.md`,
`dicionario-ocorrencias.md`, `dicionario-repositorios.md`,
`dicionario-arquivos_empacotados.md`, `dicionario-amostra_anotacao.md`.

## 4. Execução sobre o conjunto completo (41 GB)

O pipeline foi escrito para rodar sem alteração com `--db` apontando para o
banco completo. Os limiares de catálogo se ajustam pela fração amostral
(= 1 no completo). Pontos que **não foram testados** e devem ser observados:

| Ponto | Risco | Alternativa |
| --- | --- | --- |
| Passo 4: `langdetect` em ~1,88 M textos | ~3 min por 13 mil na amostra → estimativa de 7–8 h em um processo | paralelizar por faixa de `file_sha`; o resultado não depende da ordem (semente por chamada) — **verificar** antes |
| `conteudos_texto.parquet` | ~100 MB por 13 mil → ~15 GB no completo | já é escrito em lotes; os passos 8 e 9 o leem inteiro em memória e precisariam ler por colunas/lotes |
| Passo 1: subconsultas correlacionadas em `sibling_count_diverge_*` | lentas em 3,8 M linhas, apesar da PK | trocar pela versão agregada já usada em `01_sibling_count_vs_tabela.csv` |
| Passo 9 | compara com `dados_derivados/`, que só existe para a amostra | não rodar no completo (`--ate 8`) |
| Limiar de catálogo na amostra | na amostra, "massivo" = ≥ 7 conteúdos; a variância da estimativa por repositório é alta (dec. 004) | no completo o limiar é aplicado sobre contagens exatas |

## 5. Divergências em relação ao trabalho anterior

Registradas em `populacao.md` §5. Em resumo: mesmas contagens de cópias;
população atual inclui não inglês (decisão de escopo adiada, dec. 005/006);
detector de idioma corrigido para CJK (914 conteúdos rerrotulados); heurística
de symlink mais estrita (46 → 39); amostra de anotação anterior era
aleatória simples (156 de 200 de dono único) e foi substituída por amostra
estratificada (dec. 008), com 3 conteúdos em comum.

## 6. Limitações declaradas

- O histórico de commits cobre 23% dos conteúdos e é enviesado para a classe
  `canonical`; análises temporais não generalizam.
- A sinalização de catálogo é heurística (lista de palavras + replicação +
  volume); não houve validação manual sistemática.
- O rótulo de idioma é do texto como um todo; skills bilíngues recebem o
  idioma predominante.
- Metadados de repositório e caminho são do representante, escolhido pelo
  coletor; em 441 conteúdos da população principal o representante está em
  um catálogo, embora o conteúdo também exista fora dele (dec. 001).
- `body_chars`, `discovered_at` e `content_sha_ok` têm problemas ou semântica
  não documentada (auditoria §3).
- (Revisão de 2026-10-19, parecer 003, ponto 7a.) O representante do coletor
  está sempre na classe de localização de maior prioridade entre as
  ocorrências (`canonical` > `skills-dir` > `other`): 638/638 com cópia
  `canonical`, 1.263/1.263 sem `canonical` com `skills-dir` e `other`,
  3.378/3.378 no total de conteúdos com várias ocorrências
  (`codigo/scripts/v01_verificacoes_parecer003.py`). `location_class` e
  `rec_estrito_spec` herdam essa regra (dec. 001, nota de revisão).
- (Revisão de 2026-10-19, parecer 003, ponto 7b.) `n_titulos` (passo 4,
  `s04_atributos_texto.py`) conta linhas `#`–`######` + espaço sem excluir
  blocos de código cercados. Na população principal, 41.837 das 196.393
  linhas contadas (21,3%) estão dentro de código, em 3.921 conteúdos (35,3%).
  Documentado no dicionário; dado não alterado nesta revisão porque o
  Minerador usa as tabelas em paralelo.

### Itens para a próxima atuação do Engenheiro

1. Corrigir `n_titulos` em `s04_atributos_texto.py` para ignorar linhas
   dentro de cercas ```` ``` ````/`~~~` (lógica de referência em
   `titulos_fora_de_codigo`, `v01_verificacoes_parecer003.py`); regenerar os
   passos 4–8, conferir que só `n_titulos` muda, atualizar dicionário e
   avisar o Minerador (afeta `dens_titulos` da rodada 003).
2. Avaliar acrescentar à tabela principal a classe de uma ocorrência
   sorteada com semente fixa (ou proporções `n_ocorr_*`/`n_ocorrencias`) como
   coluna pronta, para que análises de localização não dependam do
   representante.

## 7. Extração de trechos de guardrail (2026-11-11, rodada 005)

Passo posterior à Etapa I, sem acesso ao banco: `codigo/scripts/s05_extrair_guardrails.py`
lê `conteudos_texto.parquet` (em lotes) e `populacao_principal.parquet` e
grava `data/analitico/guardrails_trechos.parquet` e `guardrails_por_skill.parquet`
(e `data/intermediario/05g_*`). Regras, listas, cortes, contagens e precisão
por leitura em `docs/01-dados/dicionario-guardrails.md`; escolhas em dec. 020
e 021. No conjunto completo roda igual após `executar_etapa1.py` (memória
proporcional ao nº de trechos, ~50 mil na amostra).
