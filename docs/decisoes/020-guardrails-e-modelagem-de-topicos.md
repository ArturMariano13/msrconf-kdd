# 020 — Extração de guardrails e modelagem de tópicos (LDA e BERTopic)

- **Data:** 2026-11-11
- **Agente:** dupla (registrado pela sessão coordenadora), a partir da orientação da professora
- **Etapa:** preparação (extração) / mineração (rodada 005)
- **Status:** aceita

## Contexto

Na orientação, a professora recomendou (a) não usar o `SKILL.md` inteiro como
documento, mas **extrair uma parte específica** dele, e (b) aplicar
**modelagem de tópicos** (LDA e BERTopic). A dupla escolheu como parte a
extrair os **guardrails**: instruções que restringem o comportamento do agente
(proibições, obrigações, limites de uso, avisos de segurança, quando parar e
pedir confirmação).

Sondagem feita pela sessão coordenadora (regex simples, sem validação), nas
9.657 skills em inglês da população principal:
48% têm algum título de seção do tipo guardrail (*Guardrails, Rules,
Constraints, Limitations, Anti-patterns, Common pitfalls/mistakes, When not to
use, Security, Safety, Warning…*) e 38% têm linhas imperativas do tipo
*NEVER / Do not / Always / Must not / Avoid / Important*. Títulos literais:
"Guardrails" 222, "Anti-patterns" 394, "When not to use" 225,
"Constraints" 153, "Limitations" 227.

## Alternativas consideradas

1. **Documento = skill inteira (como nas rodadas 001–004).** Grupos refletem o
   assunto geral (tecnologia, fluxo), não um aspecto; contraria a orientação.
2. **Documento = trecho de guardrail (escolhida).** Muda a unidade de análise
   para frases/itens de lista extraídos por regra. Responde à orientação e
   abre uma pergunta nova (que limites os autores impõem aos agentes).
3. **Outros trechos (só `description`, só "When to use", só "Workflow").** A
   `description` já foi explorada na RQ4; as demais não têm o mesmo apelo
   para o artigo.

Para a representação/agrupamento dos trechos:

- **LDA** (bag-of-words, mistura de tópicos): clássico, interpretável, muito
  usado no MSR; fraco em textos curtos.
- **BERTopic** (embeddings de sentença → UMAP → HDBSCAN → c-TF-IDF):
  adequado a textos curtos, decide o nº de tópicos e marca ruído; mais
  pesado e com mais aleatoriedade.

## Decisão

1. **Extração (Engenheiro de Dados).** Unidade = **trecho de guardrail**
   (uma frase ou um item de lista), com `file_sha` de origem. Duas fontes,
   ambas registradas por trecho:
   - **(S) seção:** texto sob títulos Markdown cujo texto casa com uma lista
     fixa de termos de restrição, até o próximo título de mesmo nível ou
     superior;
   - **(I) imperativo:** frases ou itens, em qualquer parte do corpo, que
     começam (após marcadores de lista/ênfase) com marcadores de
     proibição/obrigação (*never, do not, don't, must not, must, always,
     avoid, important, warning, caution*…).
   Fora de blocos de código. Escopo: população principal ∩ `rec_ingles`.
   Listas e padrões ficam no código, versionados. Precisão checada por
   leitura de uma amostra pequena (≈ 50 trechos), sem anotação formal.
2. **Mineração (Minerador, rodada 005).** **BERTopic como abordagem
   principal e LDA como comparação**, nos mesmos trechos. Cruzamentos com o
   que já existe: grupo de propósito (k = 8), áreas do SWEBOK (dec. 017) e
   reuso (`faixa_reuso`, 1 por dono).
3. **Revisão da dec. 012.** A diretriz "sem embeddings / sem técnicas extras"
   é revista **somente** para esta rodada, por orientação da professora. As
   demais diretrizes da 012 continuam: sem anotação manual, sem classificador
   supervisionado, só inglês, complexidade mínima no restante.

## Justificativa

Atende às duas recomendações da orientação ao mesmo tempo. Guardrails são
textos curtos, caso em que o BERTopic tende a superar o LDA; comparar os dois
fortalece o método e cumpre a exigência do protocolo de duas abordagens. O
tema (segurança e limites de agentes de código) é atual e não exige anotação.

## Consequências e riscos

- Nova pergunta de pesquisa (RQ5, guardrails) além das RQ1–RQ4.
- Dependências novas: `bertopic`, `sentence-transformers` (com `torch`),
  `umap-learn`, `hdbscan`, `gensim`. Modelo de embeddings baixado da internet
  na 1.ª execução; registrar nome e versão.
- A extração por regra tem falsos positivos ("Always" descritivo) e falsos
  negativos (restrições sem palavra-gatilho); declarar como ameaça à
  validade, com a precisão estimada pela leitura.
- Skills sem guardrail extraído ficam fora dos tópicos; a ausência em si é
  um resultado (taxa de skills com guardrail por grupo/reuso).
- A regra do representante (R9) continua valendo para qualquer cruzamento
  com localização.
