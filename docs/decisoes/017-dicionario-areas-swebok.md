# 017 — Dicionário de termos por área do SWEBOK v4 (RQ2)

- **Data:** 2026-10-31
- **Agente:** Minerador
- **Etapa:** mineração (rodada 004, RQ2)
- **Status:** proposta

## Contexto

A síntese final apontou como lacuna principal a busca dirigida das áreas de
ES que não formam grupo (manutenção, arquitetura, documentação etc.). Sem
grupo próprio, a ausência não pode ser afirmada: o tema pode estar diluído
sob vocabulário de procedimento (R2). A dupla pediu uma medida por termos,
simples (dec. 012), com dicionário versionado e uma segunda abordagem.

## Alternativas consideradas

1. **Dicionário de termos por área, casado no texto.** Transparente,
   auditável termo a termo, roda em escala sem modelo. Perde: recall
   desconhecido (sinônimos não listados) e precisão dependente de termos
   ambíguos.
2. **Projeção dos termos de cada área nos tópicos NMF da rodada 001.** Usa a
   estrutura já validada. Perde: os 12 tópicos são grossos; termos de
   3+ palavras e termos com `min_df < 5` não estão no vocabulário TF-IDF; a
   medida fica no nível do tópico e não da skill, o que não responde
   "fração de skills".
3. **Busca semântica (embeddings) por descrição de área.** Recall maior.
   Fora do escopo (dec. 012).
4. **Leitura manual de uma amostra.** Mede precisão e recall de verdade.
   Fora do escopo (dec. 012, P1).

## Decisão

1. Abordagem 1 = dicionário (alternativa 1) sobre o texto completo
   (`name` + `description` + corpo). Abordagem 2 = o mesmo dicionário só em
   `name` + `description` (o texto que o agente usa para decidir carregar a
   skill, independente do corpo). A projeção NMF não foi usada.
2. **Áreas:** as 14 áreas de prática do SWEBOK v4 pedidas pela dupla, mais
   duas categorias de contraste fora de ES: operação do agente (`AGT`) e
   domínios fora de software (`NEG`). Economia de ES e os três fundamentos
   (computação, matemática, engenharia) ficam fora: os fundamentos não são
   práticas de desenvolvimento, e o vocabulário de economia (custo, preço,
   ROI) colide com `NEG` sem termo específico que o separe.
3. **Arquivo:** `docs/01-dados/dicionario-areas-swebok.csv` (`;`), colunas
   `area_cod`, `area`, `subarea`, `tipo`, `padrao` (regex), `nota`. Versão 1
   congelada antes da primeira contagem.
4. **Tipos de termo:** `especifico` (refere-se à área na quase totalidade
   dos usos em texto técnico) e `ambiguo` (uso comum fora da área). A
   medida principal usa só específicos; o **teto** soma os ambíguos, como
   limite superior.
5. **Texto:** blocos de código cercados, URLs e tags removidos; código em
   linha mantido (ferramentas como `pytest` costumam vir entre crases);
   minúsculas; tudo fora de `[a-z0-9+#]` vira espaço (hífen e barra também,
   então `CI/CD` → `ci cd`, `unit-test` → `unit test`). Casamento com
   fronteira de palavra. Não se usa `texto_limpo`, porque ele apaga dígitos
   (`k8s`, `owasp top 10`) e o código em linha.
6. **Medidas:** menção (≥ 1 específico), foco (≥ 3 ocorrências de ≥ 2
   termos específicos distintos), teto (≥ 1 específico ou ambíguo). Áreas
   não são exclusivas: uma skill pode mencionar várias.
7. **Design** tem uma subárea `interface` (UI/UX/acessibilidade), relatada
   também à parte, porque a SWEBOK inclui design de interface em Design e
   porque ela sozinha pode dominar a área.

## Justificativa dos termos ambíguos (resumo; nota por linha no CSV)

| Termo | Por que é ambíguo |
| --- | --- |
| `requirements` | em skills é quase sempre a seção de pré-requisitos (Python 3.10, chave de API) |
| `use cases` | usado como "quando usar esta skill" |
| `architecture` | também "model architecture" (ML) e "information architecture" (UX) |
| `design` | design gráfico, de produto, de prompt |
| `tests`, `test` | verbo genérico ("test the hypothesis") |
| `production`, `pipeline`, `container`, `cloud`, `aws` | pipeline de dados, contêiner de UI, nuvem usada como API |
| `migration`, `upgrade`, `bug`, `maintenance` | migração de banco; manutenção de equipamento |
| `branch`, `merge`, `release`, `PR`, `github` | decisão, junção de dados, relações públicas, plataforma |
| `roadmap`, `backlog`, `KPI`, `deadline`, `metrics` | vocabulário de negócio e produto |
| `process`, `iteration`, `lean` | genéricos |
| `diagram`, `mermaid`, `modeling` | diagramas genéricos; modelagem em ML e 3D |
| `quality`, `review`, `audit` | revisão de qualquer conteúdo |
| `authentication`, `secret`, `credentials`, `api key`, `OAuth` | passo de configuração de uma API, não prática de segurança |
| `documentation`, `readme`, `license`, `compliance` | genéricos ou de negócio |
| `agent`, `prompt`, `context`, `skill`, `tool` | aparecem em quase toda skill |

Escolhas que pedem atenção: `security` e `testing` foram classificados como
específicos (designam a área diretamente; a profundidade é tratada pelo
limiar de foco); `deploy` também. Integração contínua ficou em Operações
(SWEBOK v4 trata entrega e implantação em *Software Engineering
Operations*), e não em Gerência de configuração, que fica com versionamento,
mudanças e releases. Linters ficaram em Construção (padrões de codificação),
não em Qualidade (que fica com revisão e análise estática).

## Consequências e riscos

- **Recall desconhecido.** Uma área com cobertura baixa pode estar escrita
  com termos que não estão no dicionário. Por isso a ausência só é afirmada
  com o critério do plano (baixa nas duas abordagens e no teto), e o
  resultado é "pouco representada **pelos termos do dicionário**".
- **Precisão estimada por um leitor** (8 trechos por categoria), sem
  validação. Termos com precisão baixa geram uma versão 2 só como
  sensibilidade.
- **Viés de autor do dicionário:** as listas foram escritas pelo Minerador.
  A dupla pode revisar o CSV; a contagem é refeita rodando o notebook.
- **Comprimento:** textos longos mencionam mais áreas; a cobertura é
  relatada por quartil de tamanho.
- **Reversível:** basta editar o CSV (nova versão) e reexecutar.
