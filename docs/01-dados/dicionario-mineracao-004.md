# Dicionário — saídas da rodada 004 (`data/intermediario/mineracao/004_*`)

Produzidas por `codigo/notebooks/004_contextos_areas_reuso.ipynb` (gerado por
`codigo/notebooks/geradores/gerar_004.py`; funções de texto em
`codigo/scripts/texto_areas.py`). Semente 42 em todos os sorteios de 1 por
dono (200 sorteios: permutação, primeiro conteúdo de cada dono, dec. 013) e
na escolha dos trechos. Base: população principal ∩ `rec_ingles` (9.657);
RQ3 sem `so_catalogo` (8.400); RQ4 sem os 10 sem composição de pasta
(9.647). Decisões 017–019. Grupos com os nomes definitivos da dupla
(`docs/02-mineracao/nomeacao-grupos.md`).

## Dicionário de termos (entrada)

`docs/01-dados/dicionario-areas-swebok.csv` (`;`), versão 1.

| Coluna | Significado |
| --- | --- |
| `area_cod` | `REQ`, `ARQ`, `DES`, `CON`, `TST`, `OPS`, `MAN`, `SCM`, `GER`, `PRO`, `MOD`, `QUA`, `SEG`, `PRA` (14 áreas do SWEBOK v4) e `AGT`, `NEG` (contraste fora de ES) |
| `area` | nome da área |
| `subarea` | `interface` para os termos de UI/UX/acessibilidade de Design (relatados também como `DES_UI`); vazio nos demais |
| `tipo` | `especifico` ou `ambiguo` (dec. 017) |
| `padrao` | regex sobre o texto normalizado (`texto_areas.normalizar`), envolvido por fronteira de palavra `[a-z0-9+#]` |
| `nota` | justificativa do termo ambíguo ou da classificação |

## `004_rq1_grupo_contexto.csv` — grupo × contexto (32 linhas)

| Coluna | Significado |
| --- | --- |
| `grupo`, `nome` | grupo k = 8 e nome definitivo |
| `contexto` | `projeto_1dono`, `projeto_2mais`, `gerador`, `catalogo` (dec. 018) |
| `n` | conteúdos na célula |
| `pct_coluna` | % do contexto que está no grupo (por conteúdo) |
| `pct_coluna_1dono`, `_p025`, `_p975` | idem, média e quantis 2,5/97,5% de 200 sorteios de 1 por dono |
| `pct_coluna_estrito` | idem em `rec_estrito_spec` |
| `residuo`, `passa_corte` | resíduo ajustado; corte de Bonferroni sobre 32 células |

`004_rq1_testes.csv`: χ², gl, p, V, menor esperado e p de Holm (base e
estrito), V com 1 por dono (mediana e quantis) e fração dos sorteios que
passam o critério.

## `004_areas_por_skill.parquet` — uma linha por conteúdo (9.657)

| Coluna | Significado |
| --- | --- |
| `file_sha`, `grupo` | chave e grupo |
| `full_<A>_esp_n`, `full_<A>_esp_dist` | ocorrências e termos específicos distintos da área `A` no texto completo (`name` + `description` + corpo, sem blocos de código) |
| `full_<A>_amb_n`, `full_<A>_amb_dist` | idem, termos ambíguos (podem sobrepor os específicos) |
| `desc_<A>_*` | idem, só em `name` + `description` |
| `full_<A>_mencao` / `_foco` / `_teto` | ≥ 1 específico / ≥ 3 ocorrências de ≥ 2 específicos distintos / ≥ 1 específico ou ambíguo |
| `desc_<A>_mencao`, `corpo_<A>_mencao` | menção só na descrição / só no corpo |

`A` ∈ 16 categorias + `DES_UI`. Versão 1 do dicionário.

## `004_rq2_cobertura.csv` — uma linha por categoria (17)

| Coluna | Significado |
| --- | --- |
| `mencao`, `foco`, `teto`, `desc_mencao` | % das skills (por conteúdo) |
| `*_1dono`, `*_1dono_p025`, `*_1dono_p975` | média e quantis em 200 sorteios de 1 por dono |
| `mencao_sem_catalogo`, `mencao_estrito`, `desc_mencao_estrito` | sensibilidades de recorte |
| `mencao_tamanho_Q1`, `_Q4` | menção no quartil mais curto / mais longo do corpo |
| `kappa_corpo_desc` | κ de Cohen entre menção no corpo e menção em nome/descrição, por skill |
| `p_corpo_dado_desc` | fração das skills com menção na descrição que também têm menção no corpo |
| `rank_mencao`, `rank_desc` | posição entre as 14 áreas do SWEBOK (1 = maior) |
| `pouco_representada`, `quase_ausente` | critério do plano (§RQ2) |
| `precisao`, `precisao_ic_lo`, `precisao_ic_hi` | precisão estimada nos 8 trechos (um leitor), IC de Wilson |
| `mencao_v2`, `mencao_v2_1dono`, `foco_v2`, `rank_mencao_v2`, `pouco_representada_v2` | dicionário versão 2 (sensibilidade pós-hoc) |
| `sem_conclusao_precisao` | precisão < 50% (regra do plano) |

## Outras saídas de RQ2

- `004_rq2_area_grupo.csv`: por categoria, `pct_A00`…`pct_A07` (menção no
  grupo), `lift_A00`…`lift_A07`, V 2 × 8, p, p de Holm (17 testes), V com
  1 por dono, fração de sorteios, `grupo_max_lift`, `relacao`, `robusta`.
- `004_rq2_trechos_precisao.csv`: 8 trechos por categoria (`area`,
  `file_sha`, `grupo`, `name`, `termo`, `trecho` com o termo entre `[[ ]]`).
- `004_rq2_precisao_julgamento.csv`: **entrada manual** do Minerador (um
  leitor) para os mesmos trechos: `relevante` (1/0) e `comentario`. O
  notebook confere que os trechos coincidem antes de usar.
- `004_rq2_termos_principais.csv`: 8 termos mais frequentes por categoria,
  com `n_skills` e `pct_das_skills_com_mencao`.

## RQ3

- `004_rq3_concentracao.csv`: por medida e base, `n`, `total`, `gini`,
  `top1_pct`, `top10_pct` (fatia do total no top 1% / 10% dos conteúdos;
  empates por `file_sha`), `frac_conteudos_com_copia`, `k_top1`, `k_top10`.
- `004_rq3_top20.csv`: os 20 conteúdos com mais donos fora de catálogo
  (nome, dono do representante, grupo, contagens, `has_scripts`,
  `rep_repo_gerador_massivo`, tópico NMF da rodada 001, `topico_template`,
  início da descrição).

## RQ4

- `004_rq4_atributos.parquet` (9.647): `desc_palavras`, `gatilho`,
  `forma_inicio` (`imperativo`/`terceira_pessoa`/`outro`), `ferramenta_desc`,
  `agente_corpo`, `agente_desc`, `n_agentes_corpo`, `ag_<agente>` (menção no
  corpo ou na descrição), `scripts`, mais chave, dono, grupo, contexto e
  reuso (dec. 019).
- `004_rq4_frequencias.csv`: % por conteúdo e com 1 por dono (média e
  quantis).
- `004_rq4_testes.csv`: 12 testes (6 reuso × atributo, 6 grupo × atributo):
  `efeito` (V ou |ρ|), `sinal` (só ρ), `p`, `p_holm`, `passa`,
  `efeito_1dono_mediana`, `frac_sorteios`, `robusta`, `efeito_estrito`.
- `004_rq4_taxas_reuso.csv`: taxa de 2+ donos por nível de cada atributo,
  IC de Wilson e taxa com 1 por dono.
- `004_rq4_por_grupo.csv`: % de cada atributo por grupo, por conteúdo e
  com 1 por dono.
- `004_rq4_scripts_top.csv`: % com scripts na base, em 1 dono, 2+, 5+,
  top 10% (degenerado: ver resultados) e top 1%, por conteúdo e 1 por dono.

## Figuras

`docs/02-mineracao/figuras/004_area_grupo.png`,
`004_cobertura_areas.png`, `004_lorenz_reuso.png`.
