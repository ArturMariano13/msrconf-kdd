# msrconf-kdd — Guardrails em Agent Skills

Trabalho para o MSR 2027 Mining Challenge (GitSkills).

**Pergunta:** que *guardrails* (proibições, obrigações e pedidos de confirmação
ao usuário) os autores escrevem nos arquivos `SKILL.md`, sobre quais temas, e
quanto da decisão eles devolvem ao usuário? As frases de *guardrail* são
extraídas por regras (Regra S: seção de restrições; Regra I: imperativo
restritivo) e agrupadas com **BERTopic**.

## Estado atual

| Item | Onde | O que é |
|---|---|---|
| **Notebook principal** | `codigo/notebooks/03_guardrails_bertopic_completo.ipynb` | Dataset **completo** do GitSkills (Hugging Face, 3,8 milhões de ocorrências). Fonte de todos os números do artigo. |
| Piloto | `codigo/notebooks/02_guardrails_bertopic_colab.ipynb` | Mesmo pipeline na **amostra oficial** (13 mil conteúdos). Onde as regras foram desenhadas e o BERTopic calibrado. |
| Artigo (MSR) | `article/main.tex` | Inglês, IEEEtran, 4 páginas + 1 de referências, anônimo. |
| Apresentação | `apresentacao/` | Roteiro, fala, colinha e figuras da apresentação da disciplina. **Ainda com os números da amostra.** |
| Resultados e pendências | `docs/RESULTADOS_E_PENDENCIAS.md` | Resumo dos achados e do que falta. |

Principais números (notebook 03): 1.631.024 skills em inglês, das quais 68,7%
têm *guardrails*; 7.851.201 frases únicas em 211 microtópicos e seis famílias;
74,5% das frases imperativas são proibições; 37,4% das frases são cópias;
2,3% falam em perguntar ou confirmar com o usuário.

## Como executar

```bash
git clone https://github.com/ArturMariano13/msrconf-kdd.git
cd msrconf-kdd
python -m venv venv                      # Python 3.11
venv\Scripts\activate                    # Windows (Linux/Mac: source venv/bin/activate)
pip install -r requirements.txt
jupyter notebook codigo/notebooks/
```

### Notebook 03 — dataset completo

O dataset é baixado do Hugging Face (`mvaccargiu/gitskills`) numa revisão fixa,
um *shard* por vez; nada precisa ser baixado à mão.

- **Google Colab (recomendado):** ambiente com **GPU T4** e *Executar tudo*. Os
  resultados vão para o Google Drive (`Trabalho de KDD/saidas/bertopic_completo/`).
  A Etapa 1 leva horas e retoma de onde parou se a sessão cair.
- **Computador local (Windows):** rode antes a Etapa 1 em paralelo pelo script,
  e depois abra o notebook, que pula os *shards* prontos:

  ```bash
  python codigo/scripts/processar_shards_local.py              # todos os shards pendentes
  python codigo/scripts/processar_shards_local.py --processos 12
  ```

  A Etapa 2 (embeddings e k-NN) precisa de GPU com CUDA. A execução de
  referência foi local, em 17–18/12/2026, numa RTX 2050 (4 GB).
- **Reproduzir os números exatos:** com `modelo_bertopic_fit/`,
  `amostra_fit_topicos.parquet`, `bertopic_topicos.csv`,
  `guardrails_com_topicos_bertopic.parquet` e os arquivos `*_assinatura.txt` na
  pasta de saída, o notebook **carrega** o modelo em vez de treinar. Sem eles (ou
  com `TREINAR = True`), o BERTopic é treinado de novo e os números mudam um pouco.
- O notebook é salvo **sem saídas**. Para ver os resultados sem executar, use os
  CSVs e PNGs em `data/intermediario/bertopic_completo/`.

### Notebook 02 — piloto na amostra

```bash
# extrai a amostra (data/agent_skills_sample.db; o .db não vai para o git)
python -c "import zipfile; zipfile.ZipFile('data/agent_skills_sample.zip').extractall('data')"
```

Roda local ou no Colab (instruções na célula 0.1). Saídas em
`data/intermediario/lda_bertopic/`.

## Estrutura

```
article/            artigo (main.tex), figura do pipeline (pipeline-msr.tex -> figs/pipeline-msr-en.pdf)
apresentacao/       slides da disciplina: roteiro, fala, colinha, figuras
codigo/notebooks/   03 (principal), 02_colab (piloto); 01/02/005/006 são versões anteriores
codigo/notebooks/geradores/   scripts que geram os notebooks (gerar_03_completo.py etc.)
codigo/scripts/     processar_shards_local.py (Etapa 1 do 03 em paralelo) e scripts da preparação antiga
data/               amostra (.zip); resultados em data/intermediario/ (Parquet grandes ficam fora do git)
docs/               decisões, dicionários, resultados e pendências
```

Arquivos grandes **não** versionados (ver `.gitignore`): `data/gitskills_hf/`
(shards baixados), os Parquet, embeddings e o modelo em
`data/intermediario/bertopic_completo/`, e todos os PDFs.

## Histórico

O projeto passou por rodadas anteriores (001–004 de caracterização geral; 005 e
006 com BERTopic e LDA), cujos notebooks continuam em `codigo/notebooks/`. O LDA
foi retirado do artigo em 09/12/2026 (frases curtas demais para modelos de
coocorrência). As decisões estão em `docs/decisoes/` (020–023 tratam dos
*guardrails*), e o registro das rodadas, em `docs/REGISTRO.md`.
