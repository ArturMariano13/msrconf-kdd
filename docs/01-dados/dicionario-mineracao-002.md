# Dicionário — saídas da rodada 002 (`data/intermediario/mineracao/002_*`)

Produzidas por `codigo/notebooks/002_frequencia_e_reuso.ipynb` (gerado por
`codigo/notebooks/geradores/gerar_002.py`; semente 42; dec. 012 e 013). Base:
população principal ∩ `rec_ingles` (9.657). Rótulos provisórios (ver
`dicionario-mineracao-001_atribuicoes.md`).

## `002_frequencia_grupos.csv` — uma linha por grupo A (8)

| Coluna | Tipo | Significado |
| --- | --- | --- |
| `grupo_A` | string | grupo da partição de referência |
| `rotulo_provisorio` | string | rótulo curto provisório (sem "em ES / fora de ES") |
| `n` | int | conteúdos em inglês no grupo |
| `pct_conteudo`, `ic95_lo`, `ic95_hi` | float | % sobre 9.657 e IC de Wilson 95% |
| `pct_1pordono_media`, `pct_1pordono_p025`, `pct_1pordono_p975` | float | % com 1 conteúdo sorteado por dono (5.946 donos): média e quantis 2,5/97,5% de 200 sorteios |
| `pct_1pordono_001` | float | % com o primeiro `file_sha` de cada dono (como na rodada 001, §5.1) |
| `faixa_min`, `faixa_max`, `largura_faixa` | float | mín/máx entre `pct_conteudo` e `pct_1pordono_media`, e a diferença |
| `pct_aval_donos_novos` | float | % no conjunto de avaliação restrito a donos sem conteúdo no treino (1.064 conteúdos) |

## `002_reuso_contingencia.csv` — uma linha por grupo × recorte (16)

| Coluna | Tipo | Significado |
| --- | --- | --- |
| `grupo_A`, `rotulo_provisorio` | string | grupo e rótulo provisório |
| `recorte` | string | `rec_ingles` (principal) ou `rec_ingles ∩ rec_estrito_spec` (sensibilidade) |
| `n_1_dono`, `n_2mais_donos`, `n_so_catalogo` | int | contagens por `faixa_reuso` (2+ = `2a4_donos` + `5+_donos`) |
| `pct_grupo_em_1_dono`, `pct_grupo_em_2mais`, `pct_grupo_em_so_catalogo` | float | % do grupo dentro de cada faixa (coluna soma 100) |
| `taxa_reuso_2mais_pct` | float | 2+ / (1 + 2+) dentro do grupo; `so_catalogo` excluído |
| `esperado_2mais` | float | contagem esperada em 2+ sob independência |
| `residuo_ajustado_2mais` | float | resíduo padronizado ajustado (Haberman) da célula 2+; o da célula 1 dono é o simétrico |
| `associa` | string | classificação pelo corte |r| > 2,73 (Bonferroni, 8 grupos) ou indício |r| > 1,96 |

## `002_testes.csv` — uma linha por recorte (2)

| Coluna | Tipo | Significado |
| --- | --- | --- |
| `recorte` | string | idem acima |
| `n`, `n_1_dono`, `n_2mais` | int | base do teste (sem `so_catalogo`) |
| `chi2`, `gl`, `p` | float/int | qui-quadrado de independência 8 × 2, sem correção de continuidade |
| `v_cramer` | float | V de Cramér |
| `menor_esperado` | float | menor contagem esperada (condição do teste: ≥ 5) |
