# msrconf-kdd — Guardrails em Agent Skills

Trabalho de CMP259 (KDD, UFRGS) sobre o GitSkills (MSR 2027 Mining Challenge).
Foco: **que tipos de guardrail** (proibições, obrigações, limites de escopo,
avisos) os autores escrevem nas agent skills, por modelagem de tópicos
(BERTopic como abordagem principal, LDA como comparação).

Esta branch (`guardrails`) contém só esse recorte. O histórico completo
(rodadas 001–004, notebooks exploratórios, apresentações) está no `main`.

## Como executar

```bash
git clone -b guardrails --single-branch https://github.com/ArturMariano13/msrconf-kdd.git
cd msrconf-kdd
python -m venv venv                      # Python 3.11
venv\Scripts\activate                    # Windows (Linux/Mac: source venv/bin/activate)
pip install -r requirements.txt

# 1. Extrair o banco (fica em data/agent_skills_sample.db; não vai para o git)
python -c "import zipfile; zipfile.ZipFile('data/agent_skills_sample.zip').extractall('data')"

# 2. Preparação + extração de guardrails (~5 min) -> data/analitico/*.parquet
python codigo/scripts/executar_etapa1.py

# 3. Abrir os notebooks
jupyter notebook codigo/notebooks/
```

- **Só ler os resultados:** os notebooks já estão salvos com as saídas; basta abrir,
  sem executar nada.
- **006 (LDA baseline)** não depende do passo 2; roda também no Colab (instruções no
  próprio notebook).
- **005 / 005b (BERTopic + LDA)** dependem do passo 2. Na primeira execução calculam os
  embeddings (CPU; o modelo `all-MiniLM-L6-v2` é baixado da internet) e guardam em
  cache em `data/intermediario/mineracao/`.
- Rodar `gerar_005.py` / `gerar_006.py` **regera e sobrescreve** os notebooks.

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

4. **LDA e BERTopic separados, mesmo pré-processamento (parte do banco bruto, roda no Colab):**
   `codigo/notebooks/01_guardrails_lda.ipynb` (rodar primeiro) e
   `codigo/notebooks/02_guardrails_bertopic.ipynb`, gerados por
   `codigo/notebooks/geradores/gerar_lda_bertopic.py`. Saídas em
   `data/intermediario/lda_bertopic/`.

## Documentação

- Decisões: `docs/decisoes/` (020–023 são as de guardrails; 001–007 e 011–014, 017 são as citadas pela preparação e pela rodada 005)
- Dados: `docs/01-dados/` (inclui `dicionario-guardrails.md`)
- Mineração e parecer: `docs/02-mineracao/005-*.md`, `docs/03-avaliacao/005-parecer.md`
- Resultados dos notebooks 01/02 e o que falta para fechar o trabalho: `docs/RESULTADOS_E_PENDENCIAS.md`
