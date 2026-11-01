# Amostra para anotação manual

- **Data:** 2026-10-19
- **Agente:** Engenheiro de Dados
- **Código:** `codigo/scripts/s08_amostra_anotacao.py` (`--n`, padrão 200)
- **Semente:** `SEED = 42` (`numpy.random.default_rng`), em `config.py`
- **Saídas:** `data/analitico/amostra_anotacao.parquet` (400 linhas: amostra +
  reserva), `data/analitico/amostra_anotacao.csv` (200 linhas, planilha),
  `data/intermediario/08_alocacao.csv`, `08_comparacao.csv`
- **Decisão:** 008. **Tamanho final:** pendente com a dupla
  (`docs/PENDENCIAS_HUMANAS.md`).

## 1. Quadro amostral

População principal (11.098) restrita a `idioma ∈ {en, pt}`, os idiomas que
a dupla lê: **9.760 conteúdos**. Os 1.338 restantes (CJK, alemão, espanhol
etc.) não podem ser anotados pela dupla sem tradução.

## 2. Estratos

Estratificação por **faixa de reuso medida em donos distintos fora de
catálogos** (`faixa_reuso`), porque o reuso é o eixo em que a amostra
aleatória simples falha: 80% do quadro é de dono único.

| Estrato | Definição | N no quadro | N na pop. principal | Donos distintos | n alocado | Fração | Peso |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `1_dono` | 1 dono fora de catálogos | 7.804 | 8.975 | 5.491 | 90 | 1,15% | 86,71 |
| `2a4_donos` | 2 a 4 donos | 460 | 494 | 380 | 45 | 9,78% | 10,22 |
| `5+_donos` | 5 ou mais donos | 232 | 244 | 191 | 45 | 19,40% | 5,16 |
| `so_catalogo` | só existe em catálogos | 1.264 | 1.385 | 82 | 20 | 1,58% | 63,20 |
| **Total** | | 9.760 | 11.098 | | **200** | | |

Alocação: 45% / 22,5% / 22,5% / 10% do tamanho total, fixada em
`ALOCACAO` no script. Justificativa na dec. 008.

## 3. Procedimento

1. Em cada estrato, permutação aleatória com `rng = default_rng(42)`, na
   ordem fixa dos estratos `1_dono`, `2a4_donos`, `5+_donos`, `so_catalogo`.
2. **Teto de 1 conteúdo por dono do representante em cada estrato**, para que
   megadonos (`MikeCheng1208`, 663 conteúdos na população) não dominem.
   Na amostra final, 200 conteúdos vêm de 194 donos; nenhum dono tem mais de
   um conteúdo no mesmo estrato.
3. Lista ordenada com o dobro do alocado (`FATOR_RESERVA = 2`). Os primeiros
   `n_h` formam a amostra; os seguintes são **reserva**, para aumentar a
   amostra sem novo sorteio (basta descer na ordem de cada estrato).
4. Os primeiros ~25% de cada estrato formam o **piloto** (para calibrar o
   esquema de codificação e medir tempo de leitura).

| Estrato | piloto | principal | reserva |
| --- | --- | --- | --- |
| `1_dono` | 23 | 67 | 90 |
| `2a4_donos` | 12 | 33 | 45 |
| `5+_donos` | 12 | 33 | 45 |
| `so_catalogo` | 5 | 15 | 20 |
| **Total** | **52** | **148** | **200** |

## 4. Comparação com a população (`08_comparacao.csv`)

Percentuais; "ponderada" usa `peso_amostral` (= N_h / n_h).

| Atributo | Pop. principal | Quadro | Amostra | Amostra ponderada |
| --- | --- | --- | --- | --- |
| `faixa_reuso = 1_dono` | 80,9 | 80,0 | 45,0 | 80,0 |
| `faixa_reuso = 2a4_donos` | 4,5 | 4,7 | 22,5 | 4,7 |
| `faixa_reuso = 5+_donos` | 2,2 | 2,4 | 22,5 | 2,4 |
| `faixa_reuso = so_catalogo` | 12,5 | 13,0 | 10,0 | 13,0 |
| `location_class = canonical` | 14,1 | 14,0 | 26,0 | 19,1 |
| `location_class = skills-dir` | 57,8 | 57,8 | 56,5 | 56,4 |
| `location_class = other` | 28,1 | 28,2 | 17,5 | 24,5 |
| `idioma = en` | 87,0 | 98,9 | 100,0 | 100,0 |
| `idioma = pt` | 0,9 | 1,1 | 0,0 | 0,0 |
| representante em repo-catálogo | 16,5 | 17,2 | 13,0 | 14,2 |
| representante em repo massivo | 28,4 | 28,5 | 19,5 | 24,7 |
| representante em gerador massivo | 12,4 | 11,8 | 7,5 | 11,8 |
| `has_scripts = 1` | 10,7 | 10,2 | 11,0 | 10,7 |
| `has_references = 1` | 24,4 | 23,9 | 28,5 | 25,4 |
| `history_fetched = 1` | 23,4 | 23,3 | 30,0 | 23,0 |
| fixture de teste | 0,2 | 0,2 | 0,5 | 0,1 |

| Mediana | Pop. principal | Quadro | Amostra |
| --- | --- | --- | --- |
| palavras no corpo | 402 | 435 | 568,5 |
| blocos de código | 2 | 2 | 3 |
| palavras na descrição | 28 | 29 | 28 |
| donos (todas as cópias) | 1 | 1 | 2 |
| estrelas do repo do representante | 1 | 1 | 1 |

Leitura:

- A ponderação recupera a distribuição de reuso exatamente (por construção).
- Mesmo ponderada, a amostra sub-representa repositórios massivos e
  catálogos (24,7% vs 28,5%) e `other` (24,5% vs 28,2%): efeito do teto por
  dono, que corta os megadonos. É intencional (diversidade de autores), mas
  estimativas de proporção feitas a partir da amostra **não** devem ser lidas
  como estimativas da população inteira sem esse ajuste.
- Os conteúdos amostrados são mais longos (mediana 568 vs 435 palavras),
  porque o reuso alto está associado a textos mais longos e esses estratos
  foram sobre-representados.
- Nenhum conteúdo em português foi sorteado (1,1% do quadro; esperado ≈ 2 em
  200). Se a dupla quiser garantir português, precisa de um estrato próprio.

## 5. Planilha para anotação (`amostra_anotacao.csv`)

UTF-8 com BOM (abre direto no Excel). 200 linhas, ordenadas por lote
(piloto primeiro), estrato e ordem. Colunas: `id`, `file_sha`, `lote`,
`estrato`, `repo_full_name`, `path`, `url` (link `blob/HEAD`), `idioma`,
`name`, `description`, `n_palavras_corpo`, `corpo_truncado`, `corpo`, e
colunas vazias para os dois anotadores: `A1_codigo`,
`A1_geral_ou_especifico`, `A1_observacao`, `A2_*`.

- `corpo` truncado em 30.000 caracteres (limite de célula do Excel é 32.767);
  8 das 200 linhas estão truncadas e devem ser lidas pela `url` ou pelo
  `file_sha` em `conteudos_texto.parquet`.
- As colunas de anotação são marcadores de lugar. O esquema de codificação é
  da dupla; os nomes das colunas podem mudar sem afetar o sorteio.

## 6. Comparação com a amostra anterior

`dados_derivados/amostra_anotacao.csv` (200, aleatória simples) tinha 156 de
dono único, 25 só em catálogo, 12 com 2–4 donos e 7 com 5+ donos; 8 delas não
são inglês pelo detector atual e 1 está fora da população principal. A
interseção com a amostra atual é de 3 conteúdos.
