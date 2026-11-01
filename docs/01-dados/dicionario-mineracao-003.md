# Dicionário — saídas da rodada 003 (`data/intermediario/mineracao/003_*`)

Produzidas por `codigo/notebooks/003_relacoes_atributos.ipynb` (gerado por
`codigo/notebooks/geradores/gerar_003.py`; semente 42 nos sorteios de 1 por
dono, 43 nos sorteios de ocorrência, 44 nos sorteios de 1 por dono da base de
1 ocorrência; dec. 012–016). Versão da **iteração 2** (parecer 003). Base:
população principal ∩ `rec_ingles` sem os 10 conteúdos sem composição de
pasta = 9.647 conteúdos (5.938 donos). Rótulos de grupo provisórios (ver
`dicionario-mineracao-001_atribuicoes.md`).

## `003_atributos.parquet` — uma linha por conteúdo (9.647)

| Coluna | Tipo | Significado | Origem |
| --- | --- | --- | --- |
| `file_sha` | string | chave do conteúdo | `populacao_principal` |
| `owner` | string | dono do repositório do representante | idem |
| `rec_estrito_spec` | bool | no recorte estrito à especificação | idem |
| `grupo` | string | grupo K-Means k = 8 (`A00`–`A07`) | `001_atribuicoes.grupo_A` |
| `tamanho` | float | palavras do corpo fora de blocos de código | `n_palavras_corpo` |
| `codigo` | float | fração dos caracteres do corpo em blocos de código | `frac_chars_codigo` |
| `dens_titulos` | float | linhas de título Markdown **fora de blocos de código** por 100 palavras do corpo (fora de código); atributo da análise desde a iteração 2 (dec. 016) | títulos recontados de `conteudos_texto.corpo` (regex de `s04_atributos_texto.py`) / `n_palavras_corpo` × 100 |
| `dens_titulos_original` | float | errata: `100 × n_titulos / n_palavras_corpo`; o numerador conta `# ` dentro de blocos de código (resultados §2.4). Fora da análise | `n_titulos`, `n_palavras_corpo` |
| `scripts`, `referencias` | int (0/1) | pasta com scripts / material de referência (critério do coletor) | `has_scripts`, `has_references` |
| `fm_estendido` | int (0/1) | front matter com alguma chave além de `name`/`description` | `fm_chaves` |
| `localizacao` | string | `canonical`, `skills-dir`, `other` (do representante). **Enviesada por construção quando cruzada com reuso/cópias:** o coletor põe o representante na classe de maior prioridade entre as ocorrências (`canonical` > `skills-dir` > `other`; dec. 001, nota de revisão; parecer 003, ponto 1) | `location_class` |
| `reuso` | string | `so_catalogo`, `1_dono`, `2a4_donos`, `5+_donos` | `faixa_reuso` |
| `reuso_ord` | float | `n_donos_fora_catalogo`; nulo para `so_catalogo` (usado no ρ) | idem |
| `gerador` | int (0/1) | repositório do representante gerado em lote | `rep_repo_gerador_massivo` |
| `n_ocorrencias` | int | nº de ocorrências do conteúdo; usado só para a base de 1 ocorrência (resultados §2.5) | `n_ocorrencias` |
| `*_nivel` | string | versão discretizada de cada atributo usada no V e nas regras: `tamanho`/`dens_titulos` em quartis `Q1`–`Q4`; `codigo` em `zero`/`baixo`/`medio`/`alto` (0 + tercis dos positivos); binários `nao`/`sim` | dec. 014 |

## `003_pares.csv` — uma linha por par de atributos (45)

| Coluna | Tipo | Significado |
| --- | --- | --- |
| `a`, `b` | string | atributos do par |
| `n_v`, `V`, `chi2`, `gl`, `p_V`, `menor_esperado` | int/float | χ² de independência (sem correção de continuidade) e V de Cramér sobre os níveis discretizados |
| `rho`, `p_rho`, `n_rho` | float | Spearman sobre os valores originais; só nos 28 pares com ordem (nulo nos demais); pares com `reuso` excluem `so_catalogo` |
| `holm_V`, `holm_rho` | float | p ajustado por Holm sobre os 73 testes |
| `passa` | bool | (V ≥ 0,10 e Holm < 0,05) ou (\|ρ\| ≥ 0,10 e Holm < 0,05) |
| `classe` | string | `desprezível`, `relação` ou `forte` (efeito ≥ 0,30) |

## `003_pares_sensibilidade.csv` — uma linha por par (45)

| Coluna | Significado |
| --- | --- |
| `V`, `rho`, `classe` | valores da base (cópia de `003_pares.csv`) |
| `V_1pordono_mediana`, `rho_1pordono_mediana` | mediana em 200 sorteios de 1 conteúdo por dono (5.938 por sorteio) |
| `frac_passa_1pordono` | fração dos sorteios em que o par passa o critério (Holm refeito dentro do sorteio) |
| `robusto_1pordono` | `frac_passa_1pordono ≥ 0,80` |
| `V_estrito`, `rho_estrito`, `passa_estrito` | mesmo cálculo em `rec_estrito_spec` (6.882) |
| `V_q3`, `V_q5`, `passa_q3`, `passa_q5` | V e critério com tercis e quintis em vez de quartis |

## `003_residuos.csv` — uma linha por célula das 45 tabelas (536)

`a`, `nivel_a`, `b`, `nivel_b`, `observado`, `esperado`, `pct_linha` (% da
linha `nivel_a` que cai em `nivel_b`), `residuo` (resíduo padronizado ajustado
de Haberman), `corte` (Bonferroni pelo nº de células da tabela, α = 0,05
bilateral), `passa` (\|residuo\| > corte).

## `003_perfil_grupos.csv` — uma linha por grupo × indicador (9 × 14 = 126)

| Coluna | Significado |
| --- | --- |
| `grupo`, `rotulo_provisorio` | grupo (`Todos` = base inteira) e rótulo provisório |
| `indicador` | `med_tamanho`, `med_codigo`, `med_dens_titulos` (medianas); `pct_scripts`, `pct_referencias`, `pct_fm_estendido`, `pct_gerador`, `pct_localizacao_<nível>`, `pct_reuso_<nível>` (% do grupo) |
| `por_conteudo` | valor na base inteira |
| `um_por_dono_media`, `um_por_dono_p025`, `um_por_dono_p975` | média e quantis 2,5/97,5% em 200 sorteios de 1 conteúdo por dono |
| `faixa_min`, `faixa_max` | mín./máx. entre `por_conteudo` e `um_por_dono_media` |

## `003_regras.csv` — uma linha por regra com suporte ≥ 1% e lift ≥ 1,5 (312; itens de `localizacao` são do representante)

| Coluna | Significado |
| --- | --- |
| `antecedente`, `consequente` | itens `atributo=nível` (antecedente com 1 ou 2 itens, `&`) |
| `tamanho_regra` | nº total de itens (2 ou 3) |
| `suporte`, `suporte_n` | fração e nº de conteúdos com todos os itens |
| `confianca`, `lift` | P(consequente \| antecedente) e confiança / suporte do consequente |
| `lift_1pordono_mediana` | mediana do lift em 200 sorteios de 1 por dono |
| `estabilidade_1pordono`, `estavel` | fração dos sorteios com suporte ≥ 1% e lift ≥ 1,5; estável se ≥ 0,80 |
| `classe_pares_abord1`, `todos_pares_com_relacao` | classe, na abordagem 1, de cada par (antecedente, consequente) de atributos da regra; se todos são `relação`/`forte` |

## `003_regras_sensibilidade.csv` — uma linha por corte (9)

`suporte_min`, `lift_min`, `n_regras`, `n_regras_1item`, `n_regras_2itens`,
`n_estaveis`, `n_estaveis_1item` (estabilidade medida com o mesmo corte).

## `003_artefato_dens_titulos.csv` — pares com `dens_titulos` (9), errata

`V_original`, `rho_original`, `classe_original`: calculados com
`dens_titulos_original` (iteração 1). `V_corrigido`, `rho_corrigido`,
`classe_corrigido`: com o atributo da análise (títulos fora de código; iguais
a `003_pares.csv`). `robusto_1pordono_corrigido`: como em
`003_pares_sensibilidade.csv`.

## `003_h4d_localizacao_reuso.csv` — H4d (localização × reuso), iteração 2

Tabela 3 × 2 nos 8.390 conteúdos sem `so_catalogo` (2+ = `2a4_donos` +
`5+_donos`). Uma linha por medida × classe de localização.

| Coluna | Significado |
| --- | --- |
| `medida` | `representante` (classe do representante; artefato), `sorteada_fora_catalogo` (classe de uma ocorrência sorteada fora de catálogo por conteúdo; para `so_catalogo`, entre todas; principal), `sorteada_todas` (sorteio entre todas as ocorrências), `sorteada_fora_catalogo_1pordono` (mesmo sorteio + 1 conteúdo por dono), `fracao_media_ocorrencias_fora_catalogo` (sem sorteio) |
| `localizacao` | `canonical`, `skills-dir`, `other` |
| `n_1dono`, `n_2mais` | contagens (média dos 200 sorteios nas medidas sorteadas) |
| `taxa_2mais_pct` | % de 2+ donos na classe |
| `residuo_2mais`, `residuo_2mais_p025`, `residuo_2mais_p975` | resíduo ajustado da célula 2+ donos (mediana e quantis 2,5/97,5% dos sorteios); corte 2,39 |
| `V_3x2`, `V_3x2_p025`, `V_3x2_p975`, `p_3x2` | V de Cramér e p (mediana) da tabela 3 × 2 |
| `V_4niveis` | V com os 4 níveis de `reuso` (inclui `so_catalogo`; na versão 1 por dono, só os conteúdos sorteados) |
| `lift_5mais_canonical` | lift da regra `reuso=5+_donos → localizacao=canonical` (base 9.647; 1 por dono na última medida sorteada) |
| `frac_media_1dono_pct`, `frac_media_2mais_pct` | só em `fracao_media_...`: % média das ocorrências fora de catálogo do conteúdo que estão na classe |

## `003_localizacao_controle.csv` — pares com `localizacao` (9), controle da regra do representante

| Coluna | Significado |
| --- | --- |
| `a`, `b` | par |
| `V`, `classe`, `V_1pordono_mediana`, `frac_passa_1pordono` | base (como em `003_pares_sensibilidade.csv`) |
| `V_1ocorr`, `passa_1ocorr` | V e critério (Holm sobre 73 testes) nos 6.982 conteúdos com uma única ocorrência |
| `V_1ocorr_1pordono_mediana`, `frac_passa_1ocorr_1pordono` | 200 sorteios de 1 por dono dentro da base de 1 ocorrência (4.819 donos) |
| `V_sorteada_mediana` | V com a classe de uma ocorrência sorteada fora de catálogo, base inteira (só atributos do conteúdo; nulo para `scripts`, `referencias`, `gerador`) |

## `003_grupo_localizacao_1ocorr.csv` — grupo × localização (9 linhas: 8 grupos + `Todos`)

`base_representante_<classe>`: % do grupo em cada classe na base inteira;
`1_ocorrencia_<classe>`: idem nos conteúdos com uma única ocorrência;
`n_1_ocorrencia_`: nº de conteúdos do grupo nessa base.
