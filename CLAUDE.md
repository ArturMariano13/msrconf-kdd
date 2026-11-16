# msrconf-kdd

Trabalho de CMP259 (KDD, UFRGS): tipos de **guardrail** nas agent skills do
GitSkills (MSR 2027 Mining Challenge), por modelagem de tópicos (BERTopic
principal, LDA comparação; dec. 020–023). A branch `guardrails` contém só esse
recorte; rodadas 001–004 e material anterior estão no `main`. A rodada 005 usa
entradas congeladas das rodadas 001 e 004
(`data/intermediario/mineracao/ENTRADAS_CONGELADAS.md`).
Contexto completo em `docs/00-contexto-do-projeto.md`.

## Caminhos

- Banco bruto (somente leitura): `data/agent_skills_sample.db`
- Saídas: `data/intermediario/`, `data/analitico/` (Parquet)
- Código: `codigo/sql/`, `codigo/scripts/`, `codigo/notebooks/`
- Documentação: `docs/` (decisoes, 01-dados, 02-mineracao, 03-avaliacao,
  `REGISTRO.md`, `PENDENCIAS_HUMANAS.md`)
- Trabalho anterior ao protocolo, apresentações e rascunhos: fora do
  repositório, em `../msrconf-kdd-fora-do-git/`
