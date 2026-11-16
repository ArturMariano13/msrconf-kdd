# Nomeação dos grupos (dupla)

- **Status:** concluída (2026-10-31) — justificativas revisadas pela dupla
- **Base:** partição K-Means k = 8 da rodada 001, só inglês (dec. 012)
- **Material de leitura:** `data/intermediario/mineracao/nomeacao_leitura.csv`
  (25 skills por grupo, no máximo 1 por dono: 5 "típicas", mais próximas do
  centroide, e 20 sorteadas, semente 42). Gerado por
  `codigo/scripts/preparar_nomeacao.py`.

## Como preencher

1. Para cada grupo, leia os termos abaixo e as 25 linhas do CSV (filtrar por
   `grupo_A`). As 5 típicas mostram o núcleo; as sorteadas, a variedade.
2. **Nome definitivo:** curto e descritivo. Pode repetir o provisório.
3. **Área de ES:** uma área do SWEBOK (ex.: construção, testes, gerência de
   configuração, design, segurança, requisitos, manutenção) **ou** uma
   categoria fora dele (ex.: operação do agente, uso de ferramentas, fora de
   ES). Se o grupo mistura assuntos, diga isso: "misto: X + Y".
4. **Justificativa:** uma frase; cite exemplos (`ordem` no CSV) que decidiram.
5. Façam a leitura separadamente e depois conciliem; registrem divergências
   relevantes na seção ao fim (não há medida formal de concordância — dec. 012).

Colunas de apoio: **Faixa %** = proporção do grupo entre "por conteúdo" e
"1 por dono" (rodada 002). **Coerência** = NPMI dos termos; valores perto de
0,15 ficam pouco acima de grupos aleatórios (≈0,14) e sugerem grupo de *forma*
(procedimento) e não de assunto (parecer 001, R2). **Gerador** = fração de
skills vindas de repositórios que geram skills em lote.

## Ficha

| Grupo | Rótulo provisório | Termos característicos | Faixa % | Coerência | Gerador | **Nome definitivo** | **Área de ES** | **Justificativa** |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A00 | Negócio, produto e pesquisa | product, specific, data, research, content, analysis, step, time, questions, market, output, risk | 11,1–12,0 | 0,16 | 12% | Negócio, produto e pesquisa | Fora de ES | Predominam tarefas de negócio, marketing e jurídico sem relação com software (#5 respostas a avaliações, #15 conformidade aduaneira, #19 entrevistas, #20 copywriting, #21 SEO). Poucos casos tocam requisitos de produto (#3, #6, #13), insuficientes para enquadrar o grupo em Requisitos. |
| A01 | Fluxo de trabalho do agente | read, file, agent, run, task, files, step, md, context, code, work, project | 22,2–28,0 | 0,16 | 3% | Fluxo de trabalho do agente | N/A | Procedimentos de condução do trabalho pelo agente: workflows guiados por especificação e planejamento (#1 spec-folder, #2 e #12 planejamento de features, #18 adição de feature), revisão de planos (#4, #6), orquestração e guardrails de agentes (#9, #20) e registro de sessões (#22). Toca requisitos (#15), gestão de projeto (#11, #14, #17) e testes (#16, #25), mas o núcleo é o processo de operação do agente, sem área própria no SWEBOK (o mais próximo seria Processo de ES). |
| A02 | Boas práticas, segurança e operação | security, practices, best practices, best, production, step, patterns, data, performance, documentation, validation, resources | 8,1–14,4 | 0,18 | 34% | Boas práticas, segurança e operação | Prática Profissional de Engenharia de Software e Segurança de Software | Núcleo de segurança (#7 gestão de vulnerabilidades, #9 auditoria de políticas, #10 revisão de privacidade, #11 Spring Security, #12 criptografia) e de boas práticas gerais. Obs.: parte relevante é infraestrutura e entrega (#1, #17, #18 Docker; #14 Kafka/K8s; #2 feature flags), mais próxima de Operações; 34% vem de geradores em lote. |
| A03 | Construção de código e testes | tests, code, patterns, test, api, testing, data, error, type, logic, functions, types | 13,5–15,1 | 0,16 | 3% | Construção de código e testes | Construção, Testes e Qualidade de Software | Convenções e padrões de código por linguagem/framework (#1 Python, #3 Django, #5–#6 C#, #9 Ktor, #16 FastAPI, #24 Android) e escrita de testes (#13, #15). Qualidade aparece em #11 (padrões de qualidade de código). |
| A04 | Ferramentas, APIs, CLI | api, cli, search, url, run, json, file, server, check, default, id, command | 17,8–18,6 | 0,15 | 13% | Ferramentas, APIs, CLI | Fora de ES (ferramentas) | Skills que ensinam o agente a operar uma ferramenta ou serviço específico (#1 n8n, #4 CLI do YouTube, #6 e #9 Twitter/X, #10 e-mail temporário, #19 .docx, #22 GitLab); o conhecimento é de uso da ferramenta, não de engenharia. |
| A05 | Versionamento (git, PR, release) | commit, pr, branch, changes, git, commits, push, run, fix, github, release, files | 7,2–8,9 | 0,30 | 3% | Versionamento (git, PR, release) | Gerência de Configuração | Fluxos de versionamento e integração de mudanças: commits, branches, PRs e releases (#1, #4, #8, #10 PRs; #16 mensagens de commit; #19 release; #23 branches/worktrees), além de revisão de PR (#5) e issues→PR (#6, #7). |
| A06 | UI e design visual | color, visual, css, design, ui, layout, text, component, colors, px, html, elements | 6,3–7,3 | 0,36 | 4% | UI e design visual | Design de Software | Construção de interfaces e sistemas visuais (#1 React Native UI, #5 design system, #12 componentes acessíveis, #13 estilos/temas). Obs.: parte é produção de conteúdo visual sem software (#18 animações educativas, #23 Manim, #24 slides). |
| A07 | Ciência de dados e domínios científicos | data, model, analysis, models, using, input, python, evaluation, training, dataset, based, output | 3,7–5,8 | 0,17 | 30% | Ciência de dados e domínios científicos  | Fora de ES (domínio científico) | Conhecimento de domínio científico e de dados: bioinformática (#1–#6, #11, #14), treino e avaliação de modelos de ML (#8, #13, #17, #18, #25), finanças quantitativas (#21, #22) e física/hardware (#9, #10). Mesmo quando há código (#7 Triton, #15 pandas), o conteúdo ensina a técnica do domínio, não engenharia; 30% vêm de geradores em lote. |

## Divergências e observações da dupla

- **A07 é parcialmente misto.** Três das 25 skills lidas não pertencem a
  ciência de dados nem a domínio científico: #16 (periodização de treino
  físico), #20 (guia de uso do FFmpeg) e #24 (notação em tabelas Markdown).
  O vocabulário compartilhado ("training", "model", "data") explica a
  atribuição. Isso ilustra que os grupos são temáticos por vocabulário e não
  por propósito, uma limitação a declarar no artigo (ver síntese final, R2).

## Depois de preencher

Mudar o status para "concluída" e acionar o `minerador` para aplicar os nomes
nas tabelas e relatórios; o `avaliador` atualiza a síntese final.
