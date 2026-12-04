# msrconf-kdd

Trabalho de CMP259 (KDD, UFRGS): tipos de **guardrail** nas agent skills do
GitSkills (MSR 2027 Mining Challenge), por modelagem de tópicos (BERTopic
principal, LDA comparação; dec. 020–023). A branch `guardrails` contém só esse
recorte; rodadas 001–004 e material anterior estão no `main`. A rodada 005 usa
entradas congeladas das rodadas 001 e 004
(`data/intermediario/mineracao/ENTRADAS_CONGELADAS.md`).
Trabalho de CMP259 (KDD, UFRGS): caracterização do conhecimento de Engenharia
de Software nas agent skills do GitSkills (MSR 2027 Mining Challenge).
Contexto completo em `docs/00-contexto-do-projeto.md`.

## Caminhos

- Banco bruto (somente leitura): `data/agent_skills_sample.db`
- Saídas: `data/intermediario/`, `data/analitico/` (Parquet)
- Código: `codigo/sql/`, `codigo/scripts/`, `codigo/notebooks/`
- Documentação: `docs/` (decisoes, 01-dados, 02-mineracao, 03-avaliacao,
  `REGISTRO.md`, `PENDENCIAS_HUMANAS.md`)
- Trabalho anterior ao protocolo, apresentações e rascunhos: fora do
  repositório, em `../msrconf-kdd-fora-do-git/`
  repositório, em `../msrconf-kdd-fora-do-git/` (o passo 9 da Etapa I,
  `s09_comparacao_anterior.py`, espera `dados_derivados/` na raiz)
