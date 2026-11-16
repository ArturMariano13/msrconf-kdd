# Handoff — preparação dos dados → mineração

- **Data:** 2026-10-19
- **Banco:** `data/agent_skills_sample.db` (amostra, 277 MB)
- **Estado:** Etapa I concluída em código e documentação. Pendências de
  escopo com a dupla em `docs/PENDENCIAS_HUMANAS.md` (não bloqueiam o início
  da mineração exploratória).

## 1. O que foi entregue

| Artefato | Caminho |
| --- | --- |
| Tabela principal (todos os conteúdos + flags de recorte) | `data/analitico/conteudos.parquet` (13.000 × 102) |
| População principal | `data/analitico/populacao_principal.parquet` (11.098 × 102) |
| Texto por conteúdo (`content`, `corpo`, `texto_limpo`) | `data/analitico/conteudos_texto.parquet` (13.000) |
| Ocorrências (auxiliar) | `data/analitico/ocorrencias.parquet` (29.786) |
| Repositórios e sinais de catálogo (auxiliar) | `data/analitico/repositorios.parquet` (11.841) |
| Arquivos empacotados (auxiliar) | `data/analitico/arquivos_empacotados.parquet` (47.816) |
| Amostra de anotação | `data/analitico/amostra_anotacao.parquet` (400) e `.csv` (200) |
| Relatórios | `docs/01-dados/auditoria.md`, `perfilamento.md`, `populacao.md`, `preparacao.md`, `amostra-anotacao.md` |
| Dicionários | `docs/01-dados/dicionario-*.md` (um por tabela) |
| Decisões | `docs/decisoes/001` a `008` |
| Código | `codigo/scripts/s01..s09`, `executar_etapa1.py`, `config.py`; `codigo/sql/` |

Junção padrão: `populacao_principal` ⋈ `conteudos_texto` por `file_sha`
(1:1).

## 2. Números-chave

| | Conteúdos | Ocorrências | Repositórios | Donos |
| --- | --- | --- | --- | --- |
| Amostra inteira | 13.000 | 29.786 | 11.841 | 10.786 |
| **População principal** | **11.098** | **26.808** | **10.849** | **9.893** |

Recortes (colunas em `conteudos.parquet`): `rec_amplo` 12.724,
`rec_fm_recuperavel` 11.444, `rec_estrito_spec` 7.920, `rec_sem_catalogo`
9.713, `rec_sem_catalogo_e_massivo` 8.283, `rec_ingles` 9.657.

## 3. O que pode assumir como confiável

- **`file_sha` como chave do conteúdo.** Hash git-blob recalculado e
  conferido em 13.016 de 13.016 textos; um representante por grupo.
- **Texto** (`content`) íntegro, UTF-8, idêntico ao arquivo no GitHub em
  julho/2026.
- **Contagens de reuso** (`n_ocorrencias`, `n_repos`, `n_donos`) exatas na
  amostra: grupos de conteúdo completos e junções íntegras (0 órfãos).
  Coincidem com as do trabalho anterior nos 13.000.
- **Front matter** (`frontmatter_valid`, `name`, `description`) como o
  coletor parseou; `name` e `description` não nulos na população principal.
- **Indicadores de população e recortes**: determinísticos, recalculáveis
  pelo código.
- **Reprodutibilidade**: semente 42 (amostra) e 0 (`langdetect`); rodar
  `executar_etapa1.py` reproduz tudo.

## 4. O que tratar com cautela

- **Reuso bruto é inflado por catálogos.** Use `n_donos_fora_catalogo` /
  `faixa_reuso` como medida de reuso; `n_donos` bruto mistura replicação em
  massa (2.391 conteúdos com ≥ 2 donos, só 799 fora de catálogos). A
  sinalização de catálogo é heurística (dec. 004), não validada manualmente.
- **Idioma.** 13% da população principal não é inglês (934 CJK). Qualquer
  representação monolíngue precisa usar `rec_ingles` ou tratar idiomas. 110
  rótulos na população têm `idioma_confiavel = False`.
- **Concentração por dono.** `MikeCheng1208` (663), `majiayu000` (300) e
  os 8 donos seguintes somam 1.808 conteúdos da população (16,3%). Agrupamentos
  podem capturar "estilo do dono" em vez de tipo de conhecimento; use
  `owner` / `dono_n_conteudos_principal` para controlar.
- **Geradores massivos** (`rep_repo_gerador_massivo`, 1.379 conteúdos da
  população): skills geradas em lote por template; tendem a formar clusters
  homogêneos.
- **Metadados do representante.** Caminho, classe, estrelas, linguagem e
  licença são da ocorrência escolhida pelo coletor; em 441 conteúdos ela
  está num catálogo, embora o conteúdo exista também fora (dec. 001).
- **Classe de localização do representante (revisão de 2026-10-19).** O
  coletor escolhe o representante pela classe de maior prioridade entre as
  ocorrências (`canonical` > `skills-dir` > `other`; 100% dos 3.378
  conteúdos com várias ocorrências). `location_class` e `rec_estrito_spec`
  ficam, por construção, associados ao número de cópias. Para cruzar
  localização com reuso/cópias, use `n_ocorr_*` ou uma ocorrência sorteada de
  `ocorrencias.parquet` (dec. 001, nota de revisão; parecer 003, ponto 1).
- **`n_titulos` conta linhas `# ` dentro de blocos de código** (21,3% das
  linhas contadas na população; 35,3% dos conteúdos afetados). Não é
  contagem de títulos; não dividir por `n_palavras_corpo`. Correção prevista
  na próxima revisão da preparação.
- **`texto_limpo` remove código.** Para estrutura Markdown ou código, partir
  de `corpo`.
- **Arquivos empacotados**: listagem truncada em 13,5% dos conteúdos; use
  `sibling_count` para totais. `has_scripts` (coletor) ≠ `eh_script` (nosso).
- **Amostra de anotação**: estratificada com pesos; não é aleatória simples.
  Estimativas a partir dela exigem `peso_amostral` e ainda sub-representam
  megadonos e catálogos (teto de 1 por dono).

## 5. Limitações a carregar para a interpretação

1. **Histórico de commits existe para 23% dos conteúdos**, quase todos de
   classe `canonical` (99,6% vs ~11% nas outras). Não há base para análises
   temporais gerais nem para afirmar que a população é posterior à
   especificação; observou-se só 2 casos anteriores a out/2025 entre os que
   têm histórico.
2. **`discovered_at` é carimbo de lote**; não é data de criação da skill.
3. **A amostra é 0,69% dos conteúdos**, sorteada por hash (uniforme em
   relação ao conteúdo). Proporções por conteúdo generalizam para o
   completo; contagens por repositório não (um repositório aparece com
   ~0,7% dos seus conteúdos).
4. **Filtros não aplicados por decisão** (dec. 003): data, nome exato e
   classe de localização. A população inclui 91 conteúdos cujo representante não se chama exatamente `SKILL.md` (81 `skill.md`) e a
   classe `other` (3.121).
5. **Fora da população**: 1.709 sem front matter válido (352
   recuperáveis), 39 symlinks, 193 corpos com < 20 palavras. Se um achado
   depender da presença desses casos, comparar com `rec_amplo`.
6. **A taxonomia é da dupla.** As colunas de anotação na planilha são
   marcadores; nenhuma categoria foi proposta nesta etapa.

## 6. Pendências que podem afetar a mineração

Ver `docs/PENDENCIAS_HUMANAS.md`: P1 tamanho da amostra; P2 idiomas no
escopo; P3 alocação dos estratos; P4 confirmação de não filtrar por data e
nome. Até haver resposta, usar a população principal e declarar em cada
análise se o resultado muda em `rec_ingles`, `rec_sem_catalogo` e
`rec_estrito_spec`.

## 7. Rodada 005 — trechos de guardrail (2026-11-11)

Insumo da modelagem de tópicos (dec. 020: BERTopic principal, LDA
comparação). Regras e números completos em
`docs/01-dados/dicionario-guardrails.md`; decisão 021.

| O que | Caminho |
| --- | --- |
| Trechos (unidade de análise da rodada) | `data/analitico/guardrails_trechos.parquet` (52.609 × 15) |
| Indicadores por skill (as 9.657, inclusive sem trecho) | `data/analitico/guardrails_por_skill.parquet` (9.657 × 8) |
| Perfil, títulos capturados, templates, descartes | `data/intermediario/05g_*` |
| Checagem de precisão por leitura | `data/intermediario/guardrails_precisao.csv` (v2) e `_v1.csv` |
| Código | `codigo/scripts/s05_extrair_guardrails.py` |

**Números.** Escopo 9.657 (população principal ∩ `rec_ingles`). 6.794 skills
(70,4%) com ≥ 1 trecho; mediana 5 trechos por skill com trecho. Fontes: S
32.364, I 14.885, S+I 5.360. `n_palavras` mediana 10 (p95 29).

**Pode assumir:** cada trecho vem de um `file_sha` do escopo; código cercado
excluído; `texto_limpo` em minúsculas, sem markdown, código em linha e URLs,
**com stopwords** (a remoção é sua); ≥ 3 palavras; sem duplicata exata dentro
da mesma skill; saída determinística.

**Cautela:**

- **Precisão da fonte S é baixa** (leitura de 25: 52% sim, 80% sim+duvidoso;
  I: 84% / 88%; S+I 10/10). Rode a sensibilidade em `fonte ∈ {I, S+I}` &
  `~eh_introducao` (19.059 trechos) e diga se os tópicos mudam.
- **Templates:** 12,4% dos trechos têm texto idêntico em outra skill (1.935
  textos; o maior em 100 skills/18 donos). Sem tratamento, viram tópicos
  próprios. Use `n_skills_mesmo_texto` / `n_donos_mesmo_texto` para
  deduplicar (um por texto) ou para controlar.
- **Concentração por dono:** top 10 donos = 14,8% dos trechos
  (`MikeCheng1208` 5,8%). Junte `owner` via `populacao_principal` para
  controlar como nas rodadas anteriores.
- **Textos curtos** (mediana 10 palavras; 4.516 com 3–4): fraco para LDA,
  como previsto na dec. 020.
- `texto_limpo` perde nomes de comandos em código em linha; se importar,
  use `texto_limpo_com_codigo`.
- **Ausência não é medida exata.** `tem_guardrail = False` (2.863 skills)
  quer dizer "nenhum trecho casou as regras"; falsos negativos não foram
  medidos. Taxa por `faixa_reuso`: 1 dono 71,7%, 2–4 69,1%, 5+ 74,5%, só
  catálogo 61,9%.
- R9 continua: para cruzar com localização, não use a classe do
  representante.
