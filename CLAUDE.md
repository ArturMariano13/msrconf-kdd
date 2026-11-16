# msrconf-kdd

Trabalho de CMP259 (KDD, UFRGS): tipos de **guardrail** nas agent skills do
GitSkills (MSR 2027 Mining Challenge), por modelagem de tópicos (BERTopic
principal, LDA comparação; dec. 020–023). A branch `guardrails` contém só esse
recorte; rodadas 001–004 e material anterior estão no `main`. A rodada 005 usa
entradas congeladas das rodadas 001 e 004
(`data/intermediario/mineracao/ENTRADAS_CONGELADAS.md`).
Contexto completo em `docs/00-contexto-do-projeto.md`; regras do time em
`agents/PROTOCOLO_DO_TIME.md`.

## Time de agentes

Três subagentes em `.claude/agents/`, derivados das especificações em
`agents/`:

| Subagente | Quando acionar |
| --- | --- |
| `engenheiro-de-dados` | Etapa I (auditoria, perfilamento, população, tabelas analíticas; amostra de anotação suspensa pela dec. 012) e após veredito RETROCEDER |
| `minerador` | Após `docs/01-dados/handoff.md` existir; uma rodada por objetivo de mineração, e após veredito REVISAR |
| `avaliador` | Após cada rodada do minerador; emite ACEITO / REVISAR / RETROCEDER |

Fluxo: engenheiro → minerador → avaliador, no máximo três iterações por
objetivo; depois disso, escalar em `docs/PENDENCIAS_HUMANAS.md`. A taxonomia
final é decisão da dupla, não dos agentes.

## Caminhos

- Banco bruto (somente leitura): `data/agent_skills_sample.db`
- Saídas: `data/intermediario/`, `data/analitico/` (Parquet)
- Código: `codigo/sql/`, `codigo/scripts/`, `codigo/notebooks/`
- Documentação: `docs/` (decisoes, 01-dados, 02-mineracao, 03-avaliacao,
  `REGISTRO.md`, `PENDENCIAS_HUMANAS.md`)
- Trabalho anterior ao protocolo: só no `main` (removido desta branch)
