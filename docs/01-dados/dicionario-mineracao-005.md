# Dicionário — saídas da rodada 005 (`data/intermediario/mineracao/005_*`)

Produzidas por `codigo/notebooks/005_guardrails_topicos.ipynb` e
`005b_guardrails_corpus_completo.ipynb` (os dois gerados por
`codigo/notebooks/geradores/gerar_005.py`; funções em
`codigo/scripts/topicos_comum.py`). Semente 42 em UMAP, LDA e nos 200
sorteios de 1 por dono (dec. 013). As sementes 43 e 44 entram só na
estabilidade. Decisões 020–023. **A partição de tópicos "A" é a do desvio D1**
(BERTopic sem `reduce_topics`, `min_cluster_size` 120, `n_neighbors` 15). A
execução planejada (redução a N = 10) está arquivada em
`data/intermediario/mineracao/005_planejado/` (mesmos nomes de arquivo,
gerados pelo notebook `codigo/notebooks/arquivo/005_execucao2_planejado.ipynb`).

Corpus principal = trechos com `fonte ∈ {I, S+I}` e `~eh_introducao` de
`data/analitico/guardrails_trechos.parquet` (19.059 trechos, 5.571 skills).
Documento dos modelos = texto distinto (`texto_limpo`). Treino = textos de
skills do conjunto `treino` da partição da rodada 001 (13.920). Separado =
textos que só aparecem em skills de `avaliacao` (3.162).

## Cache e configuração

| Arquivo | Conteúdo |
| --- | --- |
| `005_embeddings.npy` | float32, 48.001 × 384: embeddings `sentence-transformers/all-MiniLM-L6-v2` normalizados (norma 1), um por texto distinto do corpus completo |
| `005_embeddings_textos.parquet` | `texto`: os 48.001 textos, na mesma ordem das linhas do `.npy` (ordem alfabética) |
| `005_cache/*.npy` | projeções UMAP; os parâmetros estão no nome do arquivo (`principal_treino_*`, `principal_treino_2d_*`, `completo_treino_*`) |
| `005_config_final.json` | configuração D1 usada nos cruzamentos e no 005b (`n_neighbors`, `min_cluster_size`, `min_samples`, `reducao = null`) e a planejada |

## Grades e escolhas

| Arquivo | Colunas |
| --- | --- |
| `005_hdbscan_grade.csv` | `n_neighbors`, `min_cluster_size`, `n_topicos_brutos`, `frac_ruido`, `dbcv` (`relative_validity_`), `maior_topico_frac`, `mediana_tamanho`, `escolhido` (critério do plano), `escolhido_D1` |
| `005_reducao_grade.csv` | alvo `N` da redução (planejado): `n_topicos`, `npmi` (média e mínimo no treino), `cv`, `diversidade`, `maior_topico_frac`, `escolhido` |
| `005_desvio_D1.csv` | redução por embeddings (planejada) e por c-TF-IDF para cada N, e a configuração D1: `maior_topico_frac_membros`, `menor_topico` (nº de textos), `npmi`, `diversidade` |
| `005_lda_grade.csv` | `K`: `npmi`, `npmi_min`, `cv`, `diversidade`, `perplexidade` (no treino), `segundos`, `escolhido` |

## Tópicos e textos

| Arquivo | Colunas |
| --- | --- |
| `005_topicos_A.csv` | `topico` (T00…T21, em ordem de nº de membros), `rotulo` (**provisório**, de `geradores/005_rotulos.json`), `termos` (10 do c-TF-IDF), `npmi`, `cv`, `textos_membros` (HDBSCAN), `textos_treino_depois` (depois da atribuição do ruído), `trechos`, `skills`, `donos` (corpus principal inteiro, depois da atribuição), `maior_dono`, `frac_maior_dono` (sobre as skills), `frac_trechos_template` (trechos cujo texto está em 2+ donos), `marca_dono` (`[dono]` se ≥ 30%) |
| `005_exemplos_A.csv` | 5 textos por tópico com o maior cosseno com o centróide, entre os membros: `topico`, `ordem`, `cos`, `texto` |
| `005_topicos_B.csv` | LDA com K = 5 (planejado) e K = 20 (desvio D2): `K`, `topico` (`K{K}_L{t}`), `termos`, `npmi`, `cv`, `textos` (argmax θ), `theta_mediana` |
| `005_exemplos_B.csv` | 5 textos com maior θ por tópico B |
| `005_correspondencia_A_B.csv` | para cada tópico A, o tópico LDA K = 20 mais frequente entre seus textos (`frac`) |
| `005_textos_topicos.parquet` | um por texto distinto do corpus principal (17.082): `texto`, `conjunto` (`treino`/`so_avaliacao`), `topico_A_antes` (−1 = ruído; −2 = texto só da avaliação, sem rótulo do HDBSCAN), `topico_A` (depois da atribuição ao centróide), `cos_A` (cosseno com o centróide de maior similaridade), `topico_B` (LDA K = 5; −1 = sem termo do vocabulário), `topico_B_K20` |
| `005_trechos_topicos.parquet` | um por trecho do principal (19.059): `trecho_id`, `file_sha`, `owner`, `fonte`, `topico_A`, `topico_A_antes`, `topico_B` |
| `005_skills_topicos.parquet` | uma por skill com trecho do principal (5.571): `file_sha`, `owner`, `grupo_A`, `faixa_reuso`, `reuso2` (1 = 2+ donos fora de catálogo; vazio em `so_catalogo`), `dominante` (tópico com mais trechos; empate → menor número), `T00`…`T21` (presença, bool), `n_trechos_principal` |

## Comparação e sensibilidade

| Arquivo | Conteúdo |
| --- | --- |
| `005_comparacao.csv` | uma linha por medida (nº de tópicos, % sem tópico, NPMI treino média/mínimo, tópicos acima do p95 da nula, NPMI no conjunto separado, c_v, diversidade, estabilidade ARI, variação total treino × separado, NMI com A, referência nula) e uma coluna por modelo: A (BERTopic D1), B (LDA K = 5, planejado), B (LDA K = 20, D2) |
| `005_sensibilidade.csv` | partições alternativas de A comparadas com a principal: `n_neighbors`, `min_cluster_size`, `n_topicos`, `nmi_com_principal`, `ari_com_principal`, `frac_ruido`, `nota` (`sem redução`, `planejado`, `semente`), `semente` |
| `005_completo_topicos.csv` | (005b) tópicos do corpus completo `C00…`: `termos`, `textos`, `frac_textos`, `frac_so_fora_do_principal` (textos que só existem em S sozinho ou em introduções), `textos_em_comum`, `topico_A_mais_comum`, `rotulo_A`, `frac_sobreposicao` |
| `005_completo_destino_A.csv` | (005b) para cada tópico A, o tópico do completo que recebe mais de seus textos e a fração |
| `005_completo_grade.csv` | (005b) grade de `min_cluster_size` {120, 240, 480, 960} no completo: `n_topicos`, `frac_ruido`, `maior_topico_frac`. A regra D1 (menor valor com 15–30 tópicos) escolheu 480 |
| `005_completo_cobertura.csv` | (005b) cosseno com o centróide A mais próximo: `grupo` (textos do principal / só fora dele), `n`, `cos_mediana`, `frac_abaixo_p10` (fração abaixo do p10 dos textos do principal) |
| `005_sensibilidade_completo.csv` | (005b) nº de textos, tópicos, ruído, NMI/ARI com A nos textos em comum, fração de textos fora do principal |

## Prevalência e cruzamentos (unidade = skill; dec. 023)

| Arquivo | Conteúdo |
| --- | --- |
| `005_prevalencia.csv` | por tópico: `pct_trechos`, `pct_textos`, `pct_skills` (presença entre as 5.571), `pct_skills_1dono` (média, `_p025`, `_p975` de 200 sorteios), `pct_skills_dominante`, `pct_skills_sem_template` (só trechos de texto em 1 dono; denominador 5.156 skills com algum desses trechos), `pct_skills_antes` (só membros do HDBSCAN) |
| `005_f1_cobertura.csv` | % de skills com ≥ 1 trecho (`corpus` principal ou completo) por `variavel` (grupo ou reuso) e `categoria`: `n`, `pct`, `pct_1dono` |
| `005_f2_topico_grupo.csv` | tópico × grupo: `pct` e `pct_1dono` (skills do grupo com o tópico), `lift` (pct no grupo / pct geral), `residuo` (resíduo ajustado da célula "presente"; |r| > 3 ≈ Bonferroni) |
| `005_f3_topico_area.csv` | tópico × categoria do SWEBOK (`full_<área>_mencao` da rodada 004): `V` (= abs(phi)), `phi`, `p`, `p_holm` (família de 374), `pct_area_com_topico`, `pct_area_base`, `lift`, `V_1dono_mediana`, `frac_sorteios_passa`, `relacao`, `robusta` |
| `005_f4_topico_reuso.csv` | tópico × reuso (sem `so_catalogo`, 4.953 skills): `pct_1dono`/`pct_2mais` (presença em cada faixa; `_pond` = média com 1 por dono), `razao`, `taxa_2mais_com_topico`/`_sem_topico`, `phi` |
| `005_errata_estratos.csv` | (errata pós-parecer, `codigo/scripts/v02_errata_005.py`) `estrato` (`base`, `1`, `2-3`, `4+` trechos do principal), `n`, `teste` (`dominante`, `T00`…`T21` presença × grupo; `T03 × SCM` etc. para F3), `V`, `p_holm` (família de 23 por estrato; vazio em F3), `relacao` |
| `005_errata_margem.csv` | (errata) diferença de cosseno entre o 1.º e o 2.º centróide mais próximos: `grupo` (`ruido`/`membros`), `n`, `margem_mediana`, `frac_margem_menor_002` |
| `005_testes.csv` | todos os testes: `familia` (F1–F4), `teste`, `n`, `chi2`, `gl`, `p`, `V`, `menor_esperado`, `p_holm` (por família), `V_1dono_mediana`/`_p025`/`_p975`, `frac_sorteios_passa` (V ≥ 0,10 e p × m < 0,05 no sorteio), `relacao` (V ≥ 0,10 e Holm < 0,05), `robusta` (relação e ≥ 80% dos sorteios), `topico`, `V_antes_atribuicao` |

## Figuras (`docs/02-mineracao/figuras/`)

`005_grades.png` (HDBSCAN, NPMI por N/K, diversidade e c_v),
`005_mapa_2d.png` (UMAP 2D dos 13.920 textos do treino, cor = tópico A),
`005_topicos_barras.png` (prevalência por skill, por conteúdo e 1 por
dono), `005_topico_grupo.png` (heatmap tópico × grupo, % e lift),
`005_topico_area.png` (heatmap tópico × área, lift, * = robusta). As figuras
da execução planejada estão em `figuras/005_planejado/`.
