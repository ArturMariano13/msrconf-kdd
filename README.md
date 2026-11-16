# msrconf-kdd — Guardrails em Agent Skills

Trabalho de CMP259 (KDD, UFRGS) sobre o GitSkills (MSR 2027 Mining Challenge).
Foco: **que tipos de guardrail** (proibições, obrigações, limites de escopo,
avisos) os autores escrevem nas agent skills, por modelagem de tópicos
(BERTopic como abordagem principal, LDA como comparação).

Esta branch (`guardrails`) contém só esse recorte. O histórico completo
(rodadas 001–004, notebooks exploratórios, apresentações) está no `main`.

## Fluxo

1. **Preparação dos dados + extração dos guardrails**
   `python codigo/scripts/executar_etapa1.py --db data/agent_skills_sample.db`
   (passos 1–7: auditoria, perfil, população, tabelas analíticas; passo 8:
   `s05_extrair_guardrails.py` → `data/analitico/guardrails_trechos.parquet`).
   O banco vem de `data/agent_skills_sample.zip`.
2. **Baseline LDA (autocontido, roda no Colab):**
   `codigo/notebooks/006_lda_guardrails_baseline.ipynb`
3. **Rodada 005 — BERTopic + LDA e cruzamentos:**
   `codigo/notebooks/005_guardrails_topicos.ipynb` e
   `005b_guardrails_corpus_completo.ipynb` (gerados por
   `codigo/notebooks/geradores/gerar_005.py`). Usa duas entradas congeladas de
   rodadas anteriores: ver `data/intermediario/mineracao/ENTRADAS_CONGELADAS.md`.

## Documentação

- Decisões: `docs/decisoes/` (020–023 são as de guardrails; 001–007 e 011–014, 017 são as citadas pela preparação e pela rodada 005)
- Dados: `docs/01-dados/` (inclui `dicionario-guardrails.md`)
- Mineração e parecer: `docs/02-mineracao/005-*.md`, `docs/03-avaliacao/005-parecer.md`
