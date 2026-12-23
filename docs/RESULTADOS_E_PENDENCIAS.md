# Resultados, insights e pendências (04/12/2026)

Resumo dos resultados dos notebooks `codigo/notebooks/01_guardrails_lda.ipynb` e
`02_guardrails_bertopic.ipynb` e do que falta para fechar o trabalho. Os números são da
**execução local** salva nesses notebooks; alguns valores do `achados-pesquisa.md` (em `../msrconf-kdd-fora-do-git/apresentacoes-e-rascunhos/`) vêm da
execução do Colab e diferem (ver Parte 2).

# Parte 1 — O que os resultados mostram

## 1. O corpus (pré-processamento)

| Etapa | Quantidade |
|---|---|
| Ocorrências de SKILL.md | 29.786 |
| Conteúdos únicos | 13.000 |
| Em inglês | 11.363 |
| **Com ≥ 1 guardrail** | **7.677 (67,6%)** |
| Frases de guardrail → únicas | 82.280 → 74.277 |

**Insight:** cerca de **2 em cada 3 skills** têm pelo menos uma regra que restringe o agente, então
guardrail é prática comum. Além disso, **8.003 frases (~10%) são cópias** de outras skills: há templates
de regras circulando entre os autores.

## 2. Como os guardrails são formulados (RQ2)

Contagem nova, que o rascunho afirmava mas ninguém tinha feito. Entre as 19.887 frases que começam com
imperativo (Regras I e S+I):

- **74% são proibições** (*Never, Do not, Avoid, Must not…*);
- **25% são obrigações** (*Always, Must, Only…*).

**Insight:** os autores restringem o agente muito mais dizendo **o que não fazer** do que o que fazer.
É uma resposta direta à RQ2 ("restrições proibitivas"). Hoje a RQ2 do `achados-pesquisa.md` é respondida
com micro-tópicos, que não correspondem à pergunta.

Defeito pequeno na extração: frases com *Important:*, *Warning:* ou *Critical:* nunca são capturadas pela
Regra I. A expressão regular exige uma letra logo depois do ":", e normalmente vem um espaço. Corrigir
mudaria todos os números, então a sugestão é só declarar isso como limitação.

> Esta contagem ainda não está nos notebooks (ver Parte 2, item 5).

## 3. LDA — os 4 grandes temas (visão macro, documento = skill)

| Tópico | Skills | Palavras que o definem |
|---|---|---|
| T3 Arquivos e Workflow | 35,6% | file, read, write, commit, git, path, **ask**, review |
| T2 Design/Requisitos/Análise | 28,9% | evidence, spec, design, plan, analysis, source |
| T4 Segurança/APIs | 18,7% | security, api, access, key, secrets, auth, production |
| T1 Interface/UI | 16,8% | text, page, state, component, image |

- **Insight:** as skills são bem "puras". A probabilidade média do tópico dominante é 0,73, ou seja,
  cada skill costuma ter guardrails de um tipo principal.
- **Como apresentar:** k = 4 é uma **escolha de granularidade**. A coerência U_Mass praticamente empata
  entre k = 4, 6 e 8, então não serve como prova de que 4 é o melhor.

## 4. Controle humano (HITL, RQ3)

Só **2,6% das frases** (1.949) pedem confirmação ou permissão do usuário. Em taxa (frases HITL por 100
frases de guardrail do tópico):

| T1 UI | T2 Design | T3 Arquivos/Workflow | T4 Segurança |
|---|---|---|---|
| 1,0 | 2,6 | **3,6** | 2,7 |

**Insight:** a confirmação humana é **rara**. Ela é relativamente mais frequente em skills que mexem em
arquivos e git (3,6× mais que em UI), o que é compatível com o receio de ações irreversíveis.

A frase "43,77% das frases HITL estão no T3" é verdadeira, mas engana: o T3 é simplesmente o maior
tópico. Para o artigo, usar a **taxa**.

## 5. BERTopic — os temas específicos (visão micro, documento = frase)

- **Resultado geral:** 217 tópicos, com ~50% das frases como ruído. É uma **cauda longa**: a mediana é de
  114 frases por tópico, e só 59 tópicos têm 200 frases ou mais.
- **Os 10 maiores:** testes (1.408), subagentes (1.072), escopo da skill (1.032), ameaças/vulnerabilidades
  (748), cores/tema (668), segredos/credenciais (615), métricas de negócio (597), evidência × suposição
  (572), revisão de código (488) e idioma (478).
- **Logo abaixo:** trilha de auditoria, escopo de edição de arquivos, commits, validação de entrada,
  caminhos/*path traversal*, autenticação, concorrência, tratamento de erros, scripts bash, datas/fuso,
  estilo de prosa e **perguntas ao usuário** (284).

**Insight principal: os guardrails vão muito além de "segurança".** Agrupando os micro-tópicos, aparecem
**seis famílias**:

1. **Segurança clássica:** segredos, ameaças, autenticação, validação de entrada, caminhos, auditoria.
2. **Limites de ação no ambiente:** quais arquivos editar, commits, repositório, comandos shell.
3. **Práticas de Engenharia de Software:** testes, revisão, tratamento de erros, concorrência.
4. **Governança do próprio agente:** subagentes, escopo da skill, planos de tarefa, quando perguntar ao
   usuário.
5. **Integridade do conteúdo:** evidência × suposição (contra "alucinação"), estilo de prosa, idioma,
   formato JSON.
6. **Regras de domínio:** métricas de negócio, cores, espectrometria…

**Isso é um achado forte.** São praticamente as mesmas seis famílias que a rodada 005 encontrou por um
caminho independente (outra população, outra extração, outros parâmetros). Dois pipelines diferentes
chegando à mesma taxonomia é um **argumento de robustez** para o artigo.

## 6. Cruzamento LDA × BERTopic

Percentual das frases de cada micro-tópico, por tópico LDA da skill:

| Micro-tópico | Para onde vai |
|---|---|
| Cores | 90% Interface |
| Métricas de negócio | 83% Design |
| Ameaças | 80% Segurança |
| Subagentes | 69% Arquivos/Workflow |
| Segredos | 65% Segurança |
| Evidência | 65% Design |
| Revisão | 56% Arquivos/Workflow |
| **Testes** | **espalhado:** 35% Segurança, 34% Design, 23% Workflow, 8% UI |

**Dois insights:**

- **As duas técnicas se validam.** Os micro-tópicos caem nos macro-tópicos "certos", o que confirma que
  os nomes do LDA fazem sentido.
- **Teste é um guardrail transversal.** Ele aparece em todo tipo de skill, como barreira genérica antes
  de aceitar o trabalho do agente.

## 7. O ruído (~50%)

Formulação segura: "quase metade das frases não forma grupos de ≥ 50 frases semelhantes". Isso é
compatível com regras específicas de cada projeto, mas depende dos parâmetros. Não serve como prova de
"customização".

# Parte 2 — O que falta para finalizar

O prazo é a Etapa III: artigo + apresentação em **11/12 ou 18/12**. O artigo da disciplina está em
`article/main.tex` (ver Parte 3). Em 09/12 ele tem introdução, metodologia e resultados das três RQs;
faltam a repetição de frases na RQ2, discussão com ameaças, trabalhos relacionados e conclusão.

## Decisões da dupla (bloqueiam o texto)

1. **Qual análise é a principal.** Recomendação: os **dois notebooks novos** como base, por serem mais
   simples de explicar e alinhados ao que já foi escrito. A rodada 005 entraria em um parágrafo como
   verificação de robustez (as mesmas seis famílias).
2. **Fixar uma execução do BERTopic.** Recomendação: a **local**, que está salva nos notebooks e
   reproduz na mesma máquina. Depois, atualizar `achados-pesquisa.md` e `rascunhos.docx.md`, que usam a
   do Colab. As diferenças importam:

   | Item | Colab (no texto atual) | Local |
   |---|---|---|
   | Tópicos | 220 | 217 |
   | Testes | 1.435 | 1.408 |
   | **Segredos** | **1.037 (3º lugar)** | **615 (6º lugar)** |

3. ~~**Nomear os micro-tópicos 4, 6, 7, 8 e 9** e decidir sobre as **seis famílias**~~ (feito em 09/12:
   "Cores e tema visual", "Métricas de negócio e preço", "Evidência × suposição", "Revisão de código" e
   "Idioma e tradução", já em `NOMES_MICRO` no gerador e no Notebook 2; os CSVs só mudam de rótulo na
   próxima execução. O artigo apresenta as seis famílias na Tabela III. Os rótulos dos micro-tópicos
   fora dos 10 maiores, usados nas Tabelas III e IV, ainda não foram revisados pela
   dupla. Caminhos/diretórios ficou em "limites de ação", não em segurança: as frases tratam de caminhos
   absolutos, não de *path traversal*.)
4. **Alinhar a RQ2** ao que foi medido. Ou ela passa a usar a divisão 74% proibições / 25% obrigações, ou
   é reescrita.

## Tarefas de análise (pequenas)

5. ~~**Pôr a contagem proibições × obrigações no Notebook 1**~~ (feito em 08/12: Notebook 1, seção 2.9,
   reproduz 14.705 / 4.875 / 307 = 73,9% / 24,5% / 1,5%; por tópico LDA a proibição predomina em todos,
   de 69% em Segurança a 79% em Design). Também em 08/12: Notebook 2, seção 2.6 (HITL por micro-tópico) e
   2.7 (forma por micro-tópico). CSVs `forma_imperativa_*.csv` e `hitl_por_micro_topico.csv` gerados a
   partir da execução local salva; as células novas ficam sem saída até a próxima execução dos notebooks.
6. **Opcional, mas recomendado:** ler ~100 frases sorteadas (50 da Regra S e 50 da Regra I) para estimar
   a precisão da extração, e ler a amostra HITL. Leva 1–2 horas e transforma a maior limitação (precisão
   não medida) em número. Se não der, declarar como limitação.

## Texto e entrega

7. **Corrigir no rascunho** (`rascunhos.docx.md`, em `../msrconf-kdd-fora-do-git/apresentacoes-e-rascunhos/`):
   - trocar "Gibbs" por inferência variacional;
   - apresentar k = 4 como escolha de granularidade;
   - citar HITL pela taxa;
   - tirar os exemplos HITL inventados pelo Gemini;
   - evitar "perfeita coerência" e "ruído como achado crucial".
8. **Escrever** resultados, discussão, ameaças à validade e conclusão, em voz impessoal. As limitações já
   estão listadas no fim de cada notebook.
9. **Apresentação:** os gráficos já estão gerados em `data/intermediario/lda_bertopic/*.png`.
10. **Organização:**
    - ~~fazer o commit de tudo; tirar o `LDA_corrigido.ipynb` do repositório~~ (feito; rascunhos e
      `SITUACAO_DO_TRABALHO.md` também foram para `../msrconf-kdd-fora-do-git/apresentacoes-e-rascunhos/`);
    - avisar o Felipe da nova pasta de saída no Colab (`Trabalho de KDD/saidas/lda_bertopic/`).

# Parte 3 — Dois artigos: disciplina (KDD) e MSR 2027

Decisão da dupla em 09/12/2026:

- **`article/main.tex` é o artigo da disciplina CMP259 (KDD)**, em português. Ele **mantém o LDA** (visão
  macro por skill, $k = 4$) e o cruzamento LDA × BERTopic, como demonstração do esforço de aplicar e
  comparar as duas técnicas. Não remover o LDA desse texto.
- **O artigo do MSR 2027 dispensará o LDA.** O BERTopic sozinho responde às RQs.

O que hoje depende do LDA e precisará de substituto na versão do MSR:

| Resultado no artigo da disciplina | Substituto proposto para o MSR |
|---|---|
| Visão macro: 4 tópicos LDA (RQ1, Tabela "Tópicos do LDA") | As **seis famílias** de micro-tópicos como visão macro |
| Cruzamento micro × LDA (Tabela II) | Distribuição dos micro-tópicos por família |
| Testes como *guardrail* transversal (frases espalhadas pelos 4 tópicos LDA) | Outra evidência, p. ex. diversidade das skills/repositórios em que as frases de teste aparecem |
| % proibição por tópico LDA (RQ2: 69,3% Segurança a 78,5% Design) | % proibição por família |
| Taxa HITL por tópico LDA (RQ3: 1,0 Interface a 3,6 Arquivos) | Taxa HITL por família |

Pré-requisito: transformar o agrupamento em famílias, hoje manual (Tabela III do artigo), em um
mapeamento explícito micro-tópico → família no Notebook 2, para que as contagens por família sejam
reproduzíveis.
