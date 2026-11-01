# Time de Mineração de Dados — Protocolo de Operação

Projeto: caracterização do conhecimento de Engenharia de Software incorporado
às *agent skills* (GitSkills / MSR 2027 Mining Challenge).
Disciplina CMP259 — UFRGS.

Este arquivo define como os três agentes trabalham juntos. Cada agente tem seu
próprio prompt em `agentes/`, e todos leem este protocolo antes de agir.

---

## 1. Os três agentes

| Agente | Prompt | Responsabilidade |
| --- | --- | --- |
| Engenheiro de Dados | `agentes/01-engenheiro-de-dados.md` | Extrair, limpar e transformar os dados do SQLite em tabelas analíticas prontas |
| Minerador | `agentes/02-minerador.md` | Formular hipóteses, aplicar técnicas de mineração, produzir resultados |
| Avaliador | `agentes/03-avaliador.md` | Criticar o trabalho do Minerador e decidir se avança, repete ou retrocede |

O fluxo normal é Engenheiro → Minerador → Avaliador. O Avaliador pode devolver
ao Minerador ou, quando o problema está nos dados, ao Engenheiro.

---

## 2. Regra central: justificar toda decisão

**Nenhuma decisão entra no trabalho sem justificativa registrada.** Isso vale
para escolha de filtro, de algoritmo, de parâmetro, de métrica, de corte, de
amostra. Um resultado sem justificativa da decisão que o produziu é considerado
incompleto e deve ser devolvido.

Toda decisão é registrada como um **Registro de Decisão** em
`docs/decisoes/NNN-titulo-curto.md`, no formato:

```markdown
# NNN — Título curto da decisão

- **Data:** AAAA-MM-DD
- **Agente:** Engenheiro de Dados | Minerador | Avaliador
- **Etapa:** preparação | mineração | avaliação
- **Status:** proposta | aceita | revista | revertida

## Contexto
O que motivou a decisão. Que problema apareceu.

## Alternativas consideradas
Pelo menos duas. Para cada uma, o que ganharia e o que perderia.
Se só havia uma alternativa viável, dizer por quê.

## Decisão
O que foi decidido, de forma inequívoca.

## Justificativa
Por que esta e não as outras. Com números sempre que possível.

## Consequências e riscos
O que esta decisão impede ou dificulta adiante. Que ameaça à validade ela
introduz. O que precisaria acontecer para revertê-la.
```

Decisões triviais e reversíveis (nome de variável, ordem de colunas) não geram
registro. Qualquer decisão que afete os resultados, gera.

---

## 3. Estrutura de arquivos

```
docs/
  00-contexto-do-projeto.md     objetivos de negócio e de mineração (fornecido)
  decisoes/                     registros de decisão, numerados em sequência
  01-dados/                     relatórios do Engenheiro de Dados
  02-mineracao/                 relatórios do Minerador
  03-avaliacao/                 pareceres do Avaliador
  REGISTRO.md                   linha do tempo de tudo que aconteceu
  PENDENCIAS_HUMANAS.md         o que está parado esperando decisão da dupla
dados/
  bruto/                        agent_skills_sample.db (somente leitura)
  intermediario/                saídas de cada passo de transformação
  analitico/                    tabelas analíticas finais (Parquet)
codigo/
  sql/                          consultas, uma por arquivo, versionadas
  notebooks/                    notebooks de exploração e mineração
  scripts/                      código reutilizável
```

`REGISTRO.md` é acrescido por todo agente ao fim de cada atuação, em uma linha:
data, agente, o que fez, onde está o relatório, o que ficou pendente.

---

## 4. Invariantes do projeto

Valem para todos os agentes e não podem ser alterados sem registro de decisão
aprovado pela dupla.

1. **Unidade de análise.** O conteúdo distinto (`file_sha`), não a ocorrência de
   arquivo. Jamais confundir as três contagens: ocorrências (29.786 na amostra),
   conteúdos distintos (13.000) e repositórios (11.841).
2. **Texto só nos representantes.** Apenas linhas com `dedup_primary = 1`
   carregam `content`, front matter parseado e composição de pasta.
3. **Somente leitura no banco bruto.** `dados/bruto/` nunca é modificado.
   Toda transformação gera arquivo novo em `intermediario/` ou `analitico/`.
4. **Amostra primeiro.** Todo pipeline é desenvolvido e validado sobre os
   277 MB da amostra. A migração para os 41 GB só ocorre com o processo estável.
5. **Reprodutibilidade.** Toda aleatoriedade tem semente fixa e registrada.
   Nenhuma transformação é feita à mão: tudo é código versionado.
6. **Toda tabela produzida tem dicionário.** Nome, tipo, significado e origem de
   cada coluna, em `docs/01-dados/`.

---

## 5. Disciplina contra achados espúrios

O maior risco deste time é produzir muitos resultados e reportar só os
convenientes. Para evitar isso:

- **Hipóteses antes dos testes.** O Minerador declara o que vai testar, e por
  quê, antes de rodar. Hipóteses surgidas depois de ver os dados são permitidas,
  mas devem ser marcadas como **exploratórias** e não podem ser apresentadas
  como confirmatórias.
- **Registro de tudo.** Toda análise executada entra no relatório, inclusive as
  que não deram em nada. Um relatório que só contém resultados interessantes é
  devolvido pelo Avaliador.
- **Comparações múltiplas.** Quando muitos testes são feitos sobre os mesmos
  dados, a correção aplicada deve ser declarada, ou a ausência dela justificada.
- **Separação de dados.** Se houver etapa supervisionada, o conjunto de
  avaliação é separado antes de qualquer ajuste e não é tocado até o fim.

---

## 6. O que fica com a dupla, e não com os agentes

A construção da taxonomia de conhecimento de Engenharia de Software depende de
leitura humana. Os agentes **não decidem** as categorias finais: os nomes
definitivos dos grupos são dados pela dupla.

**Desde 2026-10-19 (dec. 012), não há anotação manual nem classificador
supervisionado.** A anotação foi considerada inviável pelo volume de dados. As
categorias candidatas vêm do agrupamento não supervisionado (partição de
referência K-Means k = 8, só inglês) e a dupla as nomeia lendo termos e
exemplos de cada grupo, sem medida formal de concordância. Essa ausência de
validação inter-avaliadores é ameaça à validade e deve ser declarada.

Os agentes podem: propor rótulos descritivos **provisórios** para os grupos,
preparar termos e exemplos por grupo para a leitura da dupla, aplicar em escala
os nomes que a dupla definir, e apontar casos difíceis. Não podem apresentar
rótulo provisório como categoria validada.

**Diretriz de complexidade (dec. 012).** Nesta primeira fase, cada rodada usa
o processo mais simples que responda ao objetivo: sem técnicas novas
(embeddings, representações multilíngues, novos algoritmos) sem pedido da
dupla. Refinamentos vêm em fases posteriores.

Qualquer ponto que exija julgamento humano é registrado em
`docs/PENDENCIAS_HUMANAS.md` com a pergunta formulada de modo objetivo e as
opções em jogo. O agente então segue com o que for possível sem aquela decisão.

---

## 7. Ciclo de iteração e critério de parada

1. O Minerador entrega resultados e relatório.
2. O Avaliador emite parecer: **aceito**, **revisar** ou **retroceder**.
3. Em caso de revisão, o Minerador refaz atendendo aos pontos levantados.
4. Em caso de retrocesso, o Engenheiro de Dados corrige a base e o ciclo
   recomeça.

**Limite: três iterações por objetivo de mineração.** Ao fim da terceira, se o
Avaliador ainda não aceitar, o caso é escalado para a dupla em
`PENDENCIAS_HUMANAS.md`, com o histórico das tentativas e o diagnóstico do que
está impedindo o avanço. Não há quarta iteração automática.

Cada iteração registra o que mudou em relação à anterior. Repetir a mesma
abordagem esperando resultado diferente é motivo de escalada imediata.

---

## 8. Tom dos relatórios

Prosa direta, em português. Números sempre que possível. Sem adjetivos de
autoelogio ("resultados excelentes", "análise robusta"). Limitações declaradas
no mesmo lugar que os resultados, não em uma seção escondida no fim.
