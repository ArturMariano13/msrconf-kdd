# Delimitação da população

- **Data:** 2026-10-19
- **Agente:** Engenheiro de Dados
- **Código:** `codigo/scripts/s06_populacao.py` (parâmetros em `config.py`)
- **Saídas:** `data/intermediario/06_funil_principal.csv`,
  `06_filtros_isolados.csv`, `06_sensibilidade_min_palavras.csv`,
  `06_recortes.csv`, `06_descartes.parquet`;
  `data/analitico/conteudos.parquet` (todos os 13.000, com as colunas de
  recorte) e `data/analitico/populacao_principal.parquet` (só o principal)
- **Decisões:** 003 (critério), 004 (catálogos), 005 (idioma), 006 (recortes
  alternativos)

Unidade: conteúdo distinto (`file_sha`). Todos os filtros são avaliados sobre
o **representante** do conteúdo (texto e front matter só existem nele).

## 1. População principal: funil

Filtros aplicados em sequência; cada conteúdo descartado é atribuído ao
primeiro filtro em que cai (`06_descartes.parquet`, coluna `motivo`).

| Passo | Conteúdos mantidos | Descartados no passo | % do total | Ocorrências mantidas |
| --- | --- | --- | --- | --- |
| Todos os conteúdos distintos | 13.000 | — | 100,00 | 29.786 |
| 1. Arquivo `skill.md` em qualquer caixa | 13.000 | 0 | 100,00 | 29.786 |
| 2. Front matter válido (`frontmatter_valid = 1`) | 11.291 | 1.709 | 86,85 | 27.101 |
| 3. Não é symlink/caminho | 11.291 | 0 | 86,85 | 27.101 |
| 4. Corpo limpo com ≥ 20 palavras | **11.098** | 193 | **85,37** | **26.808** |

População principal: **11.098 conteúdos, 26.808 ocorrências, 10.849
repositórios, 9.893 donos** (repositórios e donos contados sobre todas as
ocorrências dos conteúdos mantidos). Os representantes estão em 7.090
repositórios de 6.821 donos.

Os passos 1 e 3 não descartam nada **nesta ordem**, por razões diferentes:

- Passo 1: a consulta da coleta já restringe a `filename:SKILL.md`, e a busca
  do GitHub ignora a caixa; 100% dos arquivos são `skill.md` em alguma grafia.
  O filtro fica no código para o caso de o conjunto completo trazer outros
  nomes.
- Passo 3: os 39 symlinks já caem no passo 2 (nenhum tem front matter). O
  filtro é mantido explicitamente porque, aplicado sozinho, descarta 39, e
  porque o recorte amplo (que ignora front matter) depende dele.

### Efeito de cada filtro aplicado sozinho (`06_filtros_isolados.csv`)

| Filtro | Mantém | Descarta |
| --- | --- | --- |
| `skill.md` em qualquer caixa | 13.000 | 0 |
| Front matter válido | 11.291 | 1.709 |
| Não é symlink | 12.961 | 39 |
| Corpo ≥ 20 palavras | 12.724 | 276 |

### Composição dos 1.709 descartados por front matter

Pela reanálise própria (`fm_motivo`): sem bloco 1.123; YAML inválido 315;
sem `name` 179; sem `description` 48; bloco válido precedido de BOM 38; YAML
inválido com BOM 3; aceito pelo nosso parser 3. Desses, 352 têm `name` e
`description` reconhecíveis por expressão regular — é o recorte
`rec_fm_recuperavel` (§3).

### Os 193 descartados por tamanho

Têm front matter válido, mas corpo limpo de 0 a 19 palavras (mediana 10):
skills cujo conteúdo é só o front matter, um título, ou um bloco de código.
Sem instrução textual, não há conhecimento de ES a caracterizar.

## 2. Sensibilidade ao limiar de palavras

Front matter válido e não symlink, variando o mínimo de palavras no corpo
(`06_sensibilidade_min_palavras.csv`):

| Mínimo de palavras | 0 | 5 | 10 | **20** | 30 | 50 | 100 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Conteúdos | 11.291 | 11.245 | 11.196 | **11.098** | 10.997 | 10.737 | 9.899 |
| Perda em relação a 0 | — | 0,4% | 0,8% | 1,7% | 2,6% | 4,9% | 12,3% |

Entre 0 e 30 palavras a população muda menos de 3%; o resultado não é
sensível à escolha exata nessa faixa. Acima de 50 a perda acelera. O limiar
20 está no percentil 1 do corpo da população resultante (percentil 1 = 31
palavras, percentil 5 = 63).

## 3. Recortes alternativos materializados

Cada recorte é uma coluna booleana em `conteudos.parquet`; o Minerador filtra
sem reprocessar. Contagens em `06_recortes.csv`; repositórios e donos
calculados sobre todas as ocorrências.

| Recorte (coluna) | Definição | Conteúdos | Ocorrências | Repos | Donos | Relação com o principal |
| --- | --- | --- | --- | --- | --- | --- |
| `pop_principal` | front matter válido, não symlink, ≥ 20 palavras | 11.098 | 26.808 | 10.849 | 9.893 | — |
| `rec_amplo` | não symlink, ≥ 20 palavras (ignora front matter) | 12.724 | 29.320 | 11.660 | 10.629 | contém o principal + 1.626 |
| `rec_fm_recuperavel` | principal + front matter "recuperável" | 11.444 | 27.346 | 11.057 | 10.092 | contém o principal + 346 |
| `rec_estrito_spec` | principal + `filename = 'SKILL.md'` exato + classe `canonical` ou `skills-dir` | 7.920 | 22.195 | 9.409 | 8.584 | subconjunto; perde 3.178 |
| `rec_sem_catalogo` | principal, sem conteúdos que só existem em catálogos | 9.713 | 22.926 | 10.833 | 9.879 | subconjunto; perde 1.385 |
| `rec_sem_catalogo_e_massivo` | principal, sem conteúdos que só existem em catálogos ou repositórios massivos | 8.283 | 20.862 | 10.783 | 9.836 | subconjunto; perde 2.815 |
| `rec_ingles` | principal + `idioma = 'en'` | 9.657 | 24.440 | 9.832 | 8.962 | subconjunto; perde 1.441 |

Notas:

- `rec_estrito_spec` perde 3.121 conteúdos por classe `other` e 91 por grafia
  do nome diferente de `SKILL.md` (34 nas duas condições). Usa a classe e o
  nome **do representante**; um conteúdo pode ter outras cópias em
  `canonical` (colunas `n_ocorr_canonical`, `n_ocorr_skills_dir`).
- `rec_amplo` e `rec_fm_recuperavel` incluem conteúdos sem `name` e
  `description` confiáveis no banco: para eles, `name` e `description` vêm
  nulos e é preciso extrair do texto.
- Recortes podem ser combinados (ex.: `rec_ingles & rec_sem_catalogo`).

## 4. Filtros considerados e não aplicados

| Filtro | Por que não | Onde está a informação |
| --- | --- | --- |
| Data anterior à especificação (out/2025) | Histórico só existe para 23,4% da população principal (2.600 de 11.098), quase todo `canonical`; entre esses, só 2 são anteriores a 2025-10-01. Filtrar pelos conhecidos descartaria 2 e deixaria 8.498 sem informação; filtrar exigindo histórico descartaria 77% da população de forma enviesada por classe. | `anterior_especificacao` (nulo = desconhecido) |
| Nome exato `SKILL.md` | A busca é insensível à caixa e 120 conteúdos têm cópias com grafias diferentes; o nome é atributo da ocorrência, não do conteúdo. Mantido como recorte (`rec_estrito_spec`). | `filename_exato`, `n_ocorr_filename_exato`, `n_variantes_filename` |
| Idioma | Remover não inglês tiraria 13% e todo o conhecimento em chinês, japonês, coreano e alemão; a escolha depende da técnica (Minerador) e do escopo (dupla). Mantido como recorte. | `idioma`, `idioma_confiavel`, `rec_ingles` |
| Catálogos | Catálogo distorce contagem de cópias, não a existência do conteúdo. Mantidos e sinalizados; reuso recalculado sem eles. | `so_em_catalogo`, `n_donos_fora_catalogo`, `rec_sem_catalogo` |
| Fixtures de teste | 19 conteúdos na população principal (0,2%); a heurística de caminho é frágil. Sinalizados. | `eh_fixture_teste` |

## 5. Comparação com o trabalho anterior

`dados_derivados/tabela_analitica.parquet` (anterior ao protocolo) tinha
10.422 conteúdos; a população principal atual tem 11.098
(`09_comparacao_anterior.json`, `09_divergencias_populacao.csv`).

- Em ambas: 10.380.
- Só na anterior: 42, todos com corpo limpo < 20 palavras (o critério anterior
  media palavras no texto com nome e descrição, ≥ 30).
- Só na atual: 718. 711 por idioma (a anterior exigia inglês; 177 `zh`, 174
  `de`, 103 `pt`, 62 `es`, 49 `fr`, 43 `ja`, …) e 7 por diferença de critério
  de tamanho.
- Contagens de cópias (`copy_count`, repositórios distintos, donos distintos)
  coincidem nos 13.000 conteúdos.
- Symlinks: a heurística anterior (< 300 caracteres, linha única) marcava 46;
  a atual marca 39. Os 7 a mais eram textos curtos de uma linha que não são
  caminhos.
- O recorte atual mais próximo do anterior é `rec_ingles` (9.657): 772 da
  população anterior não estão nele, a maioria por estar agora rotulada como
  CJK (ver `perfilamento.md` §8).
