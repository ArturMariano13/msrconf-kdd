# Dicionário — trechos de guardrail (`guardrails_trechos`, `guardrails_por_skill`)

- **Data:** 2026-11-11
- **Agente:** Engenheiro de Dados
- **Decisões:** 020 (escopo e fontes, aceita pela dupla), 021 (regras de
  extração, corte e ajuste único da regra de títulos)
- **Produzido por:** `codigo/scripts/s05_extrair_guardrails.py` (determinístico;
  duas execuções dão saída idêntica). Lê `data/analitico/conteudos_texto.parquet`
  (coluna `corpo`, em lotes) e `populacao_principal.parquet`; não abre o banco.
  O prefixo `s05_` repete o de `s05_catalogos.py` por pedido da coordenação; os
  dois scripts são independentes e este roda depois de toda a Etapa I.
- **Escopo:** população principal ∩ `rec_ingles` = **9.657 conteúdos**.

```
PYTHONIOENCODING=utf-8 python codigo/scripts/s05_extrair_guardrails.py
```

## 1. Unidade e regras

**Trecho** = um item de lista (com suas linhas de continuação), uma linha de
dados de tabela Markdown (células unidas por ` — `) ou uma frase de parágrafo.
Granularidade das tabelas: `guardrails_trechos` = trecho; `guardrails_por_skill`
= conteúdo distinto (`file_sha`).

Segmentação do `corpo` (já sem front matter):

1. Ignora blocos de código cercados (```` ``` ```` ou `~~~`, fechamento com o
   mesmo caractere e comprimento ≥; cerca não fechada vai até o fim) e
   comentários HTML. Blocos indentados por 4 espaços **não** são tratados como
   código (ambíguos com listas aninhadas).
2. Linhas em branco, títulos, réguas horizontais e mudança de tipo de bloco
   encerram o bloco. `>` de citação é removido e a linha é tratada normalmente.
3. Cabeçalho de tabela (linha antes de `|---|`) e a linha separadora são
   descartados; demais linhas `|…|` viram um trecho cada.
4. Item de lista: `-`, `*`, `+`, `1.`, `1)`; sub-itens são trechos próprios.
   Um item = um trecho, mesmo com várias frases.
5. Parágrafo: dividido em frases por `.`, `!` ou `?` seguidos de espaço e
   maiúscula/dígito (ou de `*`, `_`, `` ` ``, aspas, parêntese antes dela).
   Abreviações como "e.g. foo" não quebram (minúscula depois).
6. Títulos Markdown só ATX (`#`–`######`); títulos setext (`===`/`---`
   embaixo) não são reconhecidos.

### Fonte S — seção

Trecho dentro de seção cujo **título normalizado** (minúsculas; sem ênfase,
emoji, numeração inicial "1.", "Step 3:") casa com `RE_TITULO` e não casa com
`RE_TITULO_EXCLUI`. A seção vai até o próximo título de nível igual ou
superior; subtítulos ficam dentro. Se houver seções restritivas aninhadas,
`titulo_secao` guarda a mais externa.

Regra **v2** (em uso):

| Grupo | Termos (em qualquer posição do título) |
| --- | --- |
| Restrição direta | guardrail(s), constraint(s), limitation(s), limits, restriction(s), restricted, caveat(s), warning(s), caution(s), prohibit…, forbidden, non-negotiable(s), out of scope, non-goal(s), must not |
| Armadilhas | anti-pattern(s), pitfall(s), mistakes, gotcha(s), red flag(s) |
| Uso negativo | what not to do, what to avoid, when not to (use), dos and don'ts, do / don't |
| Parar / escalar | when to stop, stop conditions, stop rules, when to escalate |
| Segurança | safety; security + considerations/notes/rules/guidelines/constraints/requirements/boundaries/guardrails/warnings |
| Regras com modificador | (hard, critical, core, key, important, golden, strict, absolute, mandatory, non-negotiable, safety, security, operating, operational, general, ground, agent, behavior(al), global, iron, fundamental, guard, stop, scope, boundary, quick, working, shared, interaction, response) + rule(s) |
| Fronteiras com modificador | (skill, scope, hard, safety, security, ethical, capability, accountability, agent, operating, operational, trust, permission) + boundary/boundaries |

Só no **início** do título: rule(s), boundary/boundaries, do not, don't,
never, must, avoid, important, escalat…, e `security` como título inteiro.

Exclusões (`RE_TITULO_EXCLUI`): rate limit…, business/firewall/alert(ing)
rules, rules engine, permissions model, type safety, privilege escalation,
theory of constraints, "rule of N", "N/N rule", error/module boundaries.

Títulos deixados de fora por decisão (procedimento ou orientação, não
restrição): Error handling (447), Troubleshooting (392), Best practices (627),
Common issues, Failure modes, Edge cases, Principles, Requirements,
Scope (sozinho), Notes (sozinho).

### Fonte I — imperativo

Trecho (em qualquer parte do corpo, fora de código) cujo **início** casa com
`RE_GATILHO`, depois de remover repetidamente: espaços, marcadores de lista,
numeração, caixa `[ ]`/`[x]`, ênfase `*`/`_`/`~`, `>` e símbolos/emoji
(⚠️ ❌ 🚫 →). Também aceita um rótulo curto (até ~40 caracteres) seguido de
`:`, `—`, `–` ou ` - ` antes do gatilho ("**Secrets**: Never …"). Apóstrofos
curvos viram retos; sem distinção de caixa.

| Tipo | Gatilhos |
| --- | --- |
| Proibição | never, do not, don't, dont, must not, mustn't, should not, shouldn't, avoid, refrain from, under no circumstances, not allowed, forbidden, prohibited |
| Obrigação | must, always, only (exceto "only" + dígito, a/an/the, one/two/three, some, few, for, works, supports — usos descritivos) |
| Aviso | important, warning, caution, critical, danger, security, safety, note well — **só se seguidos de `:` ou `!`** |
| Parar / confirmar | stop (só seguido de `:`/`!` ou de and/if/when/immediately/here/before); ask/wait (the user) for (explicit) confirmation/approval/permission; ask/check with/confirm with the user before/first; require(s)/get/obtain (explicit) (user) confirmation/approval/permission |

Ficaram fora: should (sem not), ensure, make sure, prefer, note, no —
predominantemente procedimento ou preferência, ou ambíguos demais.

**Fonte:** `S` (só seção), `I` (só gatilho, fora de seção restritiva), `S+I`
(as duas).

### Cortes e tratamento

| Etapa | S | I | S+I | Total |
| --- | --- | --- | --- | --- |
| Segmentos no corpo das 9.657 skills | | | | 589.773 |
| Candidatos (S ou I) | | | | 55.344 |
| Descartados: < 3 palavras no texto limpo | 1.825 | 477 | 115 | 2.417 |
| … dos quais teriam ≥ 3 palavras mantendo código em linha | 575 | 68 | 12 | 655 |
| Descartados: texto limpo repetido na mesma skill (fica a 1.ª ocorrência) | 113 | 181 | 24 | 318 |
| **Trechos mantidos** | **32.364** | **14.885** | **5.360** | **52.609** |

- **Corte de 3 palavras**: retira rótulos soltos ("**Don't:**", "Never.",
  "Examples:") e itens só de código. Aplicado sobre `texto_limpo` (sem código
  em linha), por coerência com o que vai para os modelos; 655 descartados
  teriam ≥ 3 palavras se o código em linha fosse mantido (ex.: "Never run
  `rm -rf /`" → "never run"). Sem teto superior: 33 trechos têm > 100
  palavras (máx. 185).
- **Duplicata na skill**: igualdade exata de `texto_limpo`. A contagem fica em
  `n_repeticoes_na_skill` do trecho mantido.
- **Duplicata entre skills**: **não** removida (cada skill tem seus trechos);
  sinalizada por `n_skills_mesmo_texto` e `n_donos_mesmo_texto`.

## 2. `data/analitico/guardrails_trechos.parquet` (52.609 × 15)

Chave: `trecho_id`. Ordenado por `file_sha`, `ordem`.

| Coluna | Tipo | Significado | Origem / cálculo |
| --- | --- | --- | --- |
| `trecho_id` | string | id do trecho | `"{file_sha}:{ordem:04d}"` |
| `file_sha` | string | conteúdo de origem | chave de `conteudos`/`populacao_principal`/`conteudos_texto` |
| `ordem` | int32 | posição do trecho entre os trechos **mantidos** da skill (1…n) | ordem de leitura do `corpo` |
| `linha` | int32 | nº da linha (1-based) no `corpo` em que o bloco começa | segmentação; frases de um mesmo parágrafo têm a linha do parágrafo |
| `fonte` | string | `S`, `I` ou `S+I` | §1 |
| `tipo_segmento` | string | `item`, `frase` ou `tabela` | §1 |
| `titulo_secao` | string, nula | título original (como no Markdown) da seção restritiva mais externa | nulo quando `fonte = I` (14.885) |
| `texto_original` | string | texto do trecho como no `corpo` (linhas de continuação unidas por espaço; marcador de lista retirado; markdown em linha mantido) | segmentação |
| `texto_limpo` | string | texto para modelagem | `texto_original` → apóstrofo reto → remove imagens, troca links `[t](u)` por `t`, remove URLs, **remove código em linha** (`` `…` ``), remove tags HTML → minúsculas → todo caractere que não seja letra/dígito/espaço/`'`/`-` vira espaço → tira `'`/`-` das pontas das palavras → colapsa espaços. **Stopwords mantidas** (escolha do Minerador) |
| `texto_limpo_com_codigo` | string | igual a `texto_limpo`, mas mantém o conteúdo do código em linha (só tira as crases) | alternativa para quem quiser os nomes de comandos/APIs (`rm -rf`, `git push --force`) |
| `n_palavras` | int32 | nº de palavras de `texto_limpo` (≥ 3) | split por espaço |
| `n_repeticoes_na_skill` | int32 | quantas vezes o mesmo `texto_limpo` apareceu na skill (1 = único) | dedup interno |
| `eh_introducao` | bool | trecho termina em `:` (ignorando ênfase): frase introdutória de lista, ex. "**Do NOT use this skill for:**" | `RE_INTRODUCAO`; 2.467 trechos (S 1.281, I 1.057, S+I 129). **Não descartados**; ver §4 |
| `n_skills_mesmo_texto` | int32 | nº de skills (no escopo) com trecho de `texto_limpo` idêntico | groupby sobre a tabela |
| `n_donos_mesmo_texto` | int32 | nº de donos distintos dessas skills | idem, `owner` da população principal |

## 3. `data/analitico/guardrails_por_skill.parquet` (9.657 × 8)

Uma linha por `file_sha` do escopo, inclusive as sem trecho.

| Coluna | Tipo | Significado |
| --- | --- | --- |
| `file_sha` | string | chave |
| `tem_guardrail` | bool | `n_trechos > 0` |
| `n_trechos` | int32 | trechos mantidos |
| `n_S` | int32 | trechos com fonte `S` ou `S+I` |
| `n_I` | int32 | trechos com fonte `I` ou `S+I` |
| `n_S_e_I` | int32 | trechos com fonte `S+I` (`n_trechos = n_S + n_I − n_S_e_I`) |
| `n_secoes_guardrail` | int32 | nº de títulos restritivos no corpo (inclusive aninhados e seções que não renderam trecho) |
| `n_palavras_trechos` | int32 | soma de `n_palavras` |

## 4. Perfil da extração

Arquivos: `data/intermediario/05g_perfil.json`, `05g_segmentos_descartados.csv`,
`05g_titulos_capturados.csv` (1.963 títulos distintos normalizados),
`05g_templates_top.csv` (200 textos repetidos com mais donos).

**Cobertura.** 6.794 das 9.657 skills (70,4%) têm ≥ 1 trecho. Com S: 4.296
(44,5%); com I: 5.714 (59,2%); só S (sem trecho exclusivo de I): 1.905; só I:
2.498. Skills com título restritivo: 4.381 (45,4%; a sondagem da coordenação
deu 48% com regra mais larga). Por `faixa_reuso`: 1 dono 71,7%, 2–4 donos
69,1%, 5+ donos 74,5%, só catálogo 61,9%; geradores massivos 61,9% vs. 71,5%.

**Trechos por skill** (nas 6.794 com trecho): mediana 5, média 7,7,
p75 9, p90 17, p99 46, máx. 268. Faixas (todas as 9.657): 0 → 2.863;
1 → 1.155; 2 → 690; 3–5 → 1.757; 6–10 → 1.767; 11–20 → 973; 21–50 → 402;
> 50 → 50.

**Por fonte e tipo.** S 32.364 (61,5%), I 14.885 (28,3%), S+I 5.360 (10,2%).
Itens de lista 34.224 (65,1%), frases 15.032 (28,6%), linhas de tabela 3.353
(6,4%; 3.103 delas em S).

**Tamanho** (`n_palavras`): mediana 10, média 12,6; p5 4, p25 7, p75 15,
p95 29, p99 48; 4.516 trechos com 3–4 palavras; 441 com > 50.

**Títulos mais capturados** (seções): anti-patterns 386, rules 381, common
pitfalls 229, limitations 225, when not to use 222, guardrails 222, common
mistakes 204, constraints 137, gotchas 101, red flags 97, pitfalls 89,
security 79, important notes 76, critical rules 76, do not use this skill
when 69, boundaries 62, hard rules 61.

**Templates (texto idêntico entre skills).** 48.001 textos distintos em
52.609 trechos. 1.935 textos aparecem em ≥ 2 skills, cobrindo 6.543 trechos
(12,4%); 1.690 aparecem em ≥ 2 donos (5.839 trechos, 11,1%). Os mais
repetidos são blocos de gerador/plataforma: "Stop and ask for clarification if
required inputs, permissions, safety boundaries, or success criteria are
missing." (100 skills, 18 donos), "Do not treat the output as a substitute
for environment-specific validation…" (95 / 17), um conjunto de regras de
escalação ("If you are uncertain about a security-sensitive change, STOP and
escalate", 13 / 13) e regras de uma integração de ferramentas
("Always search first… RUBE_SEARCH_TOOLS", 32–52 skills / 12 donos).

**Concentração por dono.** Os 10 donos com mais trechos somam 14,8% deles;
`MikeCheng1208` sozinho tem 3.068 (5,8%), `majiayu000` 1.158.

## 5. Checagem de precisão por leitura (não é anotação; dec. 012)

50 trechos sorteados com `numpy.random.default_rng(42)`: 25 de `fonte ∈
{S, S+I}` e depois 25 de `fonte ∈ {I, S+I}` sem repetir. Um leitor (este
agente) marcou sim / não / duvidoso, com o critério da dec. 020: o trecho
restringe o comportamento do agente (proibição, obrigação, limite de uso,
aviso de segurança, quando parar/pedir confirmação). Descrição de
armadilha sem instrução, limitação descritiva da ferramenta e regra de estilo
sem força restritiva = duvidoso.

| Regra | Estrato | sim | duvidoso | não | Precisão (sim) | sim + duvidoso |
| --- | --- | --- | --- | --- | --- | --- |
| v1 | S | 10 | 8 | 7 | 40% | 72% |
| v1 | I | 22 | 2 | 1 | 88% | 96% |
| **v2** | **S** | **13** | **7** | **5** | **52%** | **80%** |
| **v2** | **I** | **21** | **1** | **3** | **84%** | **88%** |

Por fonte, na amostra v2 (50): `S+I` 10/10 sim; `I` 15/19 sim; `S` 9/21 sim
(16/21 sim+duvidoso). Os 5 trechos com `eh_introducao = True` na amostra
foram todos "não" (rótulos como "**Don't use when:**"); excluindo-os, I fica
em 21/22.

Arquivos: `data/intermediario/guardrails_precisao_v1.csv` (regra v1),
`data/intermediario/guardrails_precisao.csv` (regra v2, em uso),
`data/intermediario/guardrails_precisao_amostra.csv` (sorteio sem
julgamento, regenerado pelo script).

A fonte S ficou abaixo de 70% na v1 e a regra de títulos foi ajustada uma vez
(v2, dec. 021). Continuou abaixo de 70% em "sim" estrito (52%). Os erros
restantes são estruturais e não se resolvem por lista de títulos: linhas de
tabela de referência e frases introdutórias dentro de seções restritivas,
instruções de procedimento sob "Rules", descrições de armadilha sem
instrução. Não houve segundo ajuste (limite da tarefa). n = 25 por estrato dá
intervalo largo (±~20 pontos).

## 6. Limitações

- **Falsos negativos não medidos.** Restrições sem palavra-gatilho no início
  ("Use X instead of Y", "Ensure…", "Prefer…") e fora de seção restritiva não
  entram. Listas abaixo de pseudo-títulos em negrito ("**DO NOT:**" seguido de
  itens) só entram item a item se cada item tiver gatilho; o rótulo em si
  entra como `eh_introducao`.
- **Fonte S tem precisão menor** (52% sim / 80% sim+duvidoso). Para análise
  de alta precisão, usar `fonte ∈ {I, S+I}` (20.245 trechos, 5.714 skills) e
  excluir `eh_introducao`; comparar com o conjunto completo como
  sensibilidade.
- **Uma frase, um trecho.** Itens com várias frases ficam inteiros; frases de
  parágrafo são separadas por regex simples (sem modelo de sentença).
- **Precisão estimada por um único leitor**, sem concordância; não substitui
  anotação.
- **Templates** inflam tópicos (12,4% dos trechos repetidos entre skills);
  usar `n_donos_mesmo_texto` para deduplicar ou ponderar.
- Herda as limitações da população (idioma por `langdetect`, regra do
  representante para cruzar com localização — R9).
