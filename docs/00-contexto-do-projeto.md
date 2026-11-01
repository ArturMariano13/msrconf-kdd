# 00 — Contexto do projeto

Fonte: `Relatorio-Trab_KDD.pdf` (Relatório de Compreensão do Negócio e dos
Dados, CMP259 — Profa. Karin Becker). Estudantes: Artur Mariano da Silva e
Felipe Poletti Garcia. Este arquivo resume a proposta para uso dos agentes; em
caso de divergência, vale o relatório, exceto nos ajustes de escopo listados
em "Plano" (dec. 012), que prevalecem.

## Objetivo de negócio

Agentes de IA usados no desenvolvimento de software são configurados por
*agent skills*: artefatos em linguagem natural (`SKILL.md`) que orientam a
execução de tarefas e podem incorporar práticas, procedimentos, regras, padrões
e decisões de desenvolvimento. O GitSkills (MSR 2027 Mining Challenge) reúne
milhões dessas skills coletadas de repositórios públicos do GitHub.

Não se sabe de forma sistemática que tipos de conhecimento de Engenharia de
Software (ES) estão sendo incorporados nesses artefatos, nem em que medida
correspondem a práticas gerais ou a características específicas de um projeto.
Os organizadores registram que ainda não existe taxonomia de propósitos de
skills.

**Objetivo principal:** identificar e caracterizar o conhecimento de ES
incorporado às agent skills, distinguindo práticas gerais de regras e decisões
específicas de contexto, e analisando quais atividades de desenvolvimento
aparecem com mais frequência e como esses tipos se distribuem. As ausências
interessam tanto quanto as presenças: áreas de ES pouco representadas indicam o
que ainda não está sendo delegado a agentes.

**Objetivo secundário:** avaliar o potencial do dataset para as linhas de
pesquisa da dupla — base para estudos qualitativos posteriores (ES) e
estratégias de exploração de grandes conjuntos de artefatos textuais
(mineração de dados).

## Objetivos de mineração

Geral: identificar e analisar padrões presentes nas agent skills que permitam
caracterizar os diferentes tipos de conhecimento de ES incorporados.

1. Identificar os diferentes tipos de conhecimento de ES presentes nas skills.
2. Identificar as atividades e práticas de desenvolvimento mais frequentemente
   representadas.
3. Caracterizar a distinção entre conhecimento geral de ES e conhecimento
   específico de contexto ou projeto, considerando características do conteúdo.
4. Identificar padrões e relações entre as características das skills.
5. Explorar formas de representação, agrupamento e/ou classificação que
   permitam identificar esses padrões em escala, dada a dimensão do dataset e a
   natureza textual dos dados.

As técnicas não são fixadas de antemão: a exploração dos dados orienta a
escolha da representação (frequência de termos vs. embeddings, por exemplo) e
das técnicas.

## Dados

- Amostra: `data/agent_skills_sample.db` — SQLite, 277 MB. 29.786
  ocorrências, 13.000 conteúdos distintos, 11.841 repositórios. Sorteada por
  conteúdo (os 13.000 de menor hash), com todas as ocorrências de cada
  conteúdo; contagem de cópias exata.
- Conjunto completo: 41 GB (Hugging Face), 3.797.117 ocorrências, 1.877.981
  conteúdos, 282.200 repositórios, mesmo esquema.
- Tabelas: `artifacts` (ocorrência de arquivo; texto, front matter e histórico
  só nos representantes), `repos`, `artifact_siblings`, `mining_runs`.

## Plano

1. Preparação: delimitação da população (nome do arquivo, classe de
   localização, validade do front matter; exclusão de arquivos anteriores à
   especificação e de symlinks), remoção de duplicatas, nulos e
   inconsistências. Resultado: tabela com uma linha por skill distinta.
2. ~~Esquema de codificação e anotação manual de uma amostra, cada integrante
   separadamente, com cálculo de concordância.~~ **Removido em 2026-10-19
   (dec. 012):** anotação manual inviável pelo volume. Os grupos do passo 3
   são nomeados pela dupla a partir de termos e exemplos, sem concordância
   medida.
3. Agrupamento não supervisionado e cruzamentos (frequência dos grupos;
   distribuição por reuso entre donos como proxy de geral vs. específico).
   ~~Treino e avaliação de classificador~~ removido (dec. 012).
4. Tudo desenvolvido sobre a amostra e replicado no conjunto completo quando
   estável.

### Ajustes de escopo decididos pela dupla (2026-10-19, dec. 012)

Prevalecem sobre o relatório de proposta nestes pontos:

- **Complexidade mínima** nesta primeira fase; refinamentos depois.
- **Só inglês** (`rec_ingles`, 9.657 conteúdos); outros idiomas só como
  contagem descritiva.
- **População principal** (front matter válido, não symlink, corpo com 20+
  palavras), sem filtro por data nem por nome exato/classe de localização;
  `rec_estrito_spec` apenas como sensibilidade.
- **Partição de referência:** K-Means k = 8 (rodada 001).
- **Objetivo 3** operacionalizado por `faixa_reuso` (1 dono vs. 2+ donos fora
  de catálogo).

## Cronograma

| Marco | Data | Entregável |
| --- | --- | --- |
| Proposta | 25/09 | Relatório e apresentação |
| Etapa I — Preparação | Outubro | Tabela analítica pronta |
| Etapa II — Mentoria | 06/11 ou 13/11 | Taxonomia preliminar e baseline para o objetivo 2 |
| Consolidação | Novembro | Execução dos objetivos |
| Etapa III | 11/12 ou 18/12 | Artigo (formato MSR 2027 Mining Challenge) e apresentação |

## Recursos

Python (pandas, numpy, matplotlib, seaborn, scikit-learn), SQLite para as
agregações pesadas (ex.: `copy_count` por `file_sha` é agregação de banco, não
de dataframe). Parquet e DuckDB como alternativa para o conjunto completo.
Jupyter local, código versionado em Git.
