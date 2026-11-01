# 003 — Plano: relações entre as características das skills

- **Data:** 2026-10-19 (escrito antes de executar qualquer cruzamento desta
  rodada; antes do plano só foram vistas as distribuições marginais dos
  atributos candidatos em `rec_ingles`, para checar nulos e escalas)
- **Agente:** Minerador
- **Objetivo de mineração:** 4 (padrões e relações entre as características
  das skills).
- **Iteração:** 1 para o objetivo 4. Os cruzamentos grupo × localização e
  grupo × reuso da rodada 001 (§6) e da 002 foram exploratórios ou de outro
  objetivo e não contam como iteração do objetivo 4.
- **Escopo:** versão simples (dec. 012): só inglês, partição K-Means k = 8
  da rodada 001, sem reagrupamento, sem k novo, sem embeddings, sem
  anotação nem classificador. Só atributos que já existem nas tabelas
  analíticas.
- **Notebook:** `codigo/notebooks/003_relacoes_atributos.ipynb` (gerado por
  `codigo/notebooks/geradores/gerar_003.py`).
- **Entradas:** `data/intermediario/mineracao/001_atribuicoes.parquet`
  (`grupo_A`), `data/analitico/populacao_principal.parquet`; junção 1:1 por
  `file_sha`.
- **Base:** população principal ∩ `rec_ingles` = 9.657 conteúdos, menos os
  10 sem composição de pasta (`has_scripts` nulo) = **9.647**. Unidade:
  conteúdo distinto.

## Ressalvas que esta rodada carrega

R1–R4 (parecer 001) e R5–R8 (parecer 002). Em especial: rótulos dos grupos
provisórios; A01, A04 e A00 podem ser grupos de forma (R2); proporções sempre
com a faixa "por conteúdo" ↔ "1 por dono" (R4); conteúdos do mesmo dono não
são independentes, e "1 por dono" por sorteio é a sensibilidade padrão (R6);
`max_stars_entre_repos` não entra como atributo nem como controle (R7).

## Atributos (10)

Critério de escolha: (i) já existe e está documentado em
`docs/01-dados/dicionario-conteudos.md`; (ii) cobre uma das dimensões
pedidas (assunto, tamanho, forma, empacotamento, localização, reuso,
replicação em massa); (iii) sem duas colunas que meçam a mesma coisa. Ver
dec. 014.

| # | Atributo | Tipo | Coluna(s) de origem | Por que entra |
| --- | --- | --- | --- | --- |
| 1 | `grupo` | nominal (8) | `grupo_A` | assunto (partição de referência) |
| 2 | `tamanho` | numérico | `n_palavras_corpo` | tamanho do corpo |
| 3 | `codigo` | numérico | `frac_chars_codigo` | peso de código no corpo (0 em 25%) |
| 4 | `dens_titulos` | numérico | `n_titulos / n_palavras_corpo × 100` | estrutura independente do tamanho (a contagem bruta repetiria `tamanho`) |
| 5 | `scripts` | binário | `has_scripts` | pasta traz scripts executáveis |
| 6 | `referencias` | binário | `has_references` | pasta traz material de referência |
| 7 | `fm_estendido` | binário | `fm_chaves` com alguma chave além de `name`/`description` | metadados além do mínimo da especificação (ex. `allowed-tools`, `version`) |
| 8 | `localizacao` | nominal (3) | `location_class` | `canonical`, `skills-dir`, `other` |
| 9 | `reuso` | nominal (4) / ordinal | `faixa_reuso`; `n_donos_fora_catalogo` para o ρ | inclui `so_catalogo` como nível (sinal de catálogo) |
| 10 | `gerador` | binário | `rep_repo_gerador_massivo` | repositório gerado em lote |

Ficam fora, com motivo: `sibling_count` (redundante com 5–6 e truncado em
13,5%); `n_blocos_codigo` (redundante com 3); `n_itens_lista`, `n_links`
(estrutura já representada por 4; evitar inflar o número de pares);
`stars`/`max_stars_entre_repos` (R7); `rep_repo_catalogo` (reuso já tem o
nível `so_catalogo`; o catálogo do representante é outra coisa, dec. 001);
histórico de commits (23% de cobertura).

## Abordagem 1 — associação par a par (45 pares)

- **V de Cramér para todos os 45 pares**, uma escala comum. Numéricos
  discretizados: `tamanho` e `dens_titulos` em quartis; `codigo` em 4 níveis
  (0; tercis dos positivos), porque 25% dos valores são exatamente 0. Teste
  χ² de independência por par, sem correção de continuidade.
- **ρ de Spearman** (com sinal) para os pares entre atributos numéricos,
  binários e `reuso` ordinal (`n_donos_fora_catalogo`, só sem
  `so_catalogo`): atributos 2–7, 9, 10 → 28 pares.
- **Comparações múltiplas:** Holm sobre os 73 testes da abordagem 1
  (45 χ² + 28 ρ), α = 0,05.
- **Limiar de relevância (declarado antes):** com n ≈ 9.600 quase tudo é
  significativo. Só chamo de "relação" um par com V ≥ 0,10 (ou |ρ| ≥ 0,10)
  **e** Holm < 0,05; "forte" se V ou |ρ| ≥ 0,30. Abaixo de 0,10:
  desprezível, mesmo com p pequeno.
- **Sensibilidades:**
  - 1 conteúdo por dono, 200 sorteios (semente 42), mesmo mecanismo da
    dec. 013: mediana de V/ρ e fração dos sorteios em que o par passa o
    limiar e Holm. Par "robusto" se passa em ≥ 80% dos sorteios.
  - `rec_estrito_spec`: mesmo cálculo; par mantém se continua ≥ 0,10.
  - Discretização: V com tercis e quintis em vez de quartis (hiperparâmetro).
- **Perfil dos grupos:** para cada um dos 8 grupos, mediana de `tamanho`,
  `codigo` e `dens_titulos`, e proporção de `scripts`, `referencias`,
  `fm_estendido`, `gerador`, cada nível de `localizacao` e de `reuso`.
  Sempre "por conteúdo" e "1 por dono" (média de 200 sorteios), com a
  faixa. Para os pares que envolvem `grupo`, resíduos padronizados
  ajustados por célula, corte Bonferroni pelo número de células da tabela.

## Abordagem 2 — regras de associação sobre atributos binarizados

Implementável só com pandas/numpy (sem pacote novo): matriz booleana de
itens e suportes por produto de matrizes.

- **Itens:** um por nível de cada atributo nominal ou discretizado
  (`grupo`=Axx, `tamanho`=Q1..Q4, `codigo`=0/baixo/médio/alto,
  `dens_titulos`=Q1..Q4, `localizacao`, `reuso`) e só a presença para os
  binários (`scripts`, `referencias`, `fm_estendido`, `gerador`): a
  ausência tem suporte de 76–90% e geraria regras triviais.
- **Regras:** antecedente de 1 ou 2 itens, consequente de 1 item, nunca
  dois itens do mesmo atributo.
- **Parâmetros (dec. 015):** suporte ≥ 1% (≈ 97 conteúdos), lift ≥ 1,5.
  Regra de 2 itens só fica se o lift superar em ≥ 10% o maior lift das
  regras de 1 item com o mesmo consequente (poda de redundância).
- **Estabilidade:** fração dos 200 sorteios de 1 por dono em que a regra
  ainda tem suporte ≥ 1% e lift ≥ 1,5. Regra "estável" se ≥ 80%.
- **Sensibilidade:** lift ≥ 1,3 e ≥ 2,0; suporte ≥ 0,5% e ≥ 2% (número de
  regras e quantas estáveis).
- **Sem teste de significância por regra:** o número de regras candidatas
  é grande e a estabilidade por dono é o critério. Declarado como limitação.

**Comparação entre as abordagens:** a 1 opera no nível do atributo (há ou
não relação entre duas colunas); a 2 no nível do valor (que combinações
específicas se repetem). Verifico se as regras estáveis caem nos pares que
a abordagem 1 marcou como relação, e quais regras aparecem em pares que a 1
chamou de desprezíveis (relação localizada num nível).

## Hipóteses

Prévias (formuladas sem ter visto esses cruzamentos):

| | Hipótese | Esperado se verdadeira | Refuta |
| --- | --- | --- | --- |
| H4a | Scripts e referências co-ocorrem (skill "pacote" vs. "só instrução") | ρ(`scripts`, `referencias`) ≥ 0,10, robusto a 1 por dono | ρ < 0,10 |
| H4b | Conteúdo reutilizado por 2+ donos é mais longo (mais acabado) | ρ(`tamanho`, `reuso`) ≥ 0,10, positivo | ρ < 0,10 ou negativo |
| H4c | Conteúdo reutilizado vem mais empacotado | ρ(`reuso`, `scripts`) ou ρ(`reuso`, `referencias`) ≥ 0,10 | ambos < 0,10 |
| H4d | Classe de localização se associa a reuso: cópias caem mais em `canonical` (instaladores copiam para `.claude/skills`) | V(`localizacao`, `reuso`) ≥ 0,10 e resíduo positivo de `canonical` em 2+ donos | V < 0,10 ou resíduo de `canonical` ≤ 0 |

**Exploratórias** (vêm de 001/002, mesmos dados; reportadas, nunca como
confirmação):

| | Hipótese | Origem | Esperado |
| --- | --- | --- | --- |
| H4e | Grupo × localização: V ≈ 0,15 | 001 §6 (V = 0,15) | replicação na base 9.647 |
| H4f | Grupo × tamanho: A02 mais curto, A00/A06 mais longos | 001 (mediana de palavras por grupo) | V ≥ 0,10 |
| H4g | Grupo × gerador: A02 concentra geradores em lote | 001 §3.2 (33,6% de geradores em A02) | V ≥ 0,10, resíduo positivo de A02 |
| H4h | Grupo × código: A03 e A04 com mais código que A00, A01, A02 | rótulos provisórios da 001 (termos de código) | V ≥ 0,10; medianas na ordem prevista |

Os demais pares não têm hipótese: são descritivos e reportados todos.

## O que não se pode concluir

- Nenhuma relação é causal; atributos de repositório (`localizacao`,
  `gerador`) são do representante (dec. 001).
- `tamanho` afeta mecanicamente várias contagens; por isso a estrutura vai
  normalizada, mas `scripts`/`referencias` podem ainda acompanhar tamanho.
- Relações que envolvem `grupo` herdam R2: se o grupo for de forma, a
  relação com `codigo` ou `dens_titulos` pode ser circular (o TF-IDF viu
  vocabulário de procedimento e de código; o `texto_limpo` remove blocos de
  código, o que reduz mas não elimina essa circularidade).
- Só inglês; nada sobre os 1.441 conteúdos em outros idiomas.

## Saídas previstas

`data/intermediario/mineracao/003_atributos.parquet` (base com os 10
atributos), `003_pares.csv`, `003_pares_sensibilidade.csv`,
`003_perfil_grupos.csv`, `003_residuos_grupo.csv`, `003_regras.csv`,
`003_regras_sensibilidade.csv`; figuras `docs/02-mineracao/figuras/003_*`;
dicionário `docs/01-dados/dicionario-mineracao-003.md`; decisões 014 e 015.
