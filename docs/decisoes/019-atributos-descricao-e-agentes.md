# 019 — Atributos da descrição e menção a agentes de IA (RQ4)

- **Data:** 2026-10-31
- **Agente:** Minerador
- **Etapa:** mineração (rodada 004, RQ4)
- **Status:** proposta

## Contexto

RQ4 (desafios 4c, 2b, 5c) pergunta se propriedades do texto se relacionam
com reuso: tamanho e forma da `description`, presença de gatilho de
ativação, nomes de ferramentas e menção a um agente específico. Nenhum
desses atributos existe na base; precisam ser derivados por regra.

## Alternativas consideradas

1. **Regras explícitas (regex e listas fixas)** (escolhida). Determinísticas,
   auditáveis, baratas no conjunto completo. Perdem casos não previstos
   (gatilho escrito de outra forma, verbo fora da lista).
2. **Etiquetador morfossintático (POS) para detectar imperativo.** Mais
   preciso para verbos; exige biblioteca nova (spaCy/NLTK com modelos), o que
   a dec. 012 desaconselha nesta fase, e POS em frases sem sujeito é pouco
   confiável.
3. **Classificador treinado.** Fora do escopo (dec. 012).

## Decisão

Implementação em `codigo/scripts/texto_areas.py`:

- `desc_palavras`: palavras de `description` (`split`).
- `gatilho`: regex na `description`, sem distinção de caixa:
  `use (this skill|this|it)? (when|whenever|if)`, `use this skill`,
  `when (the)? user`, `trigger(s|ed)`, `invoke(d)? when`,
  `activate(s|d)? when`.
- `forma_inicio`: primeira palavra alfabética da `description`.
  `imperativo` se está numa lista fixa de ~170 verbos na forma base;
  `terceira_pessoa` se é verbo da lista + s/es/ies; `outro` caso contrário
  (substantivo, "This skill…", "A…", "Expert…"). "Use when…" conta como
  imperativo e também como gatilho; a sobreposição é relatada.
- `ferramenta_desc`: `name` + `description` normalizados mencionam alguma
  tecnologia de uma lista fixa de ~130 nomes (linguagens, frameworks,
  serviços, ferramentas). Agentes de IA não estão nesta lista.
- `agente_corpo` / `agente_desc`: menciona Claude/Claude Code/Anthropic,
  Cursor, Codex, Copilot, Gemini, Windsurf, Cline/Roo Code, Aider, OpenCode
  ou Kiro. No **corpo com blocos de código**, porque caminhos de instalação
  (`.claude/skills/`, `.cursor/`) amarram a skill a uma ferramenta e
  costumam estar em código. "Cursor" só com maiúscula inicial ou nas formas
  `.cursor/`, `.cursorrules`, `cursor rules`, `cursor ide`, porque
  "cursor" é palavra comum (cursor do mouse, de banco de dados).
- Reuso: 1 dono vs. 2+ donos fora de catálogo, sem `so_catalogo`; ρ com
  `n_donos_fora_catalogo` para `desc_palavras`.
- Critério de relação da dec. 014; Holm sobre os 12 testes de RQ4.

## Justificativa

É o processo mais simples que produz atributos auditáveis. As listas e os
padrões ficam no código, versionados, e podem ser revisados pela dupla.

## Consequências e riscos

- **Precisão não medida** para `forma_inicio` e `ferramenta_desc`; erros
  vêm de verbos fora da lista e de nomes que também são palavras comuns
  (`linear`, `go`, `spring` foram evitados ou mantidos com risco: `spring`
  e `express` estão na lista e podem gerar falso positivo).
- **"Claude" domina a menção a agentes** por construção do dataset
  (skills nasceram no ecossistema Claude). A menção a Claude pode medir
  instruções de instalação, não dependência real de ferramenta.
- O gatilho é a forma recomendada pela especificação e pelas ferramentas
  de criação de skills; relação com reuso pode refletir a ferramenta usada
  para escrever, não a qualidade do texto.
