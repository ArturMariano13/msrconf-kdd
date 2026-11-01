# 004 — Sinalização de repositórios-catálogo e reuso descontado

- **Data:** 2026-10-19
- **Agente:** Engenheiro de Dados
- **Etapa:** preparação
- **Status:** aceita

## Contexto
Alguns repositórios replicam skills de terceiros em massa (registros,
espelhos, coleções "awesome"). Na amostra, 3 repositórios concentram 19% das
ocorrências e `majiayu000/claude-skill-registry-data` sozinho tem 1.300
conteúdos (~188 mil estimados no completo). Isso infla a contagem de cópias:
2.391 conteúdos aparecem em ≥ 2 donos, mas só 799 quando se descontam esses
repositórios. O trabalho anterior identificava "megacatálogos por dono" de
forma ad hoc. Era preciso um critério reprodutível, que valesse igual na
amostra (0,69% dos conteúdos) e no conjunto completo.

## Alternativas consideradas
1. **Lista manual de catálogos.** Precisa, mas não escala para 282 mil
   repositórios e não é reprodutível.
2. **Só volume** (repositórios com muitos conteúdos). Confunde catálogos com
   projetos que geram skills em lote (ex.: `NeuralBlitz/ncx`, 287 conteúdos,
   0% compartilhado), que não inflam cópias.
3. **Só nome** (palavras como `awesome`, `registry`). 1.054 repositórios
   casam, a maioria pequenos e sem replicação.
4. **Combinação: replicação + (volume ou nome com volume mínimo)**, com
   limiares em tamanho estimado no completo.

## Decisão
Alternativa 4. Por repositório:

- `frac_compartilhado` = fração dos seus conteúdos que também aparecem em
  outro dono.
- `repo_massivo`: `n_conteudos / fração_amostral ≥ 1.000`.
- `repo_catalogo_nomeado`: `frac_compartilhado ≥ 0,5` **e** nome/descrição
  casa `RE_PALAVRA_CATALOGO` **e** volume estimado ≥ 400.
- `repo_replicador_massivo`: `frac_compartilhado ≥ 0,5` **e** `repo_massivo`.
- `repo_catalogo` = nomeado **ou** replicador massivo.
- `repo_gerador_massivo` = massivo **e** `frac_compartilhado < 0,5`
  (sinalizado, não é catálogo).

Catálogos **não são removidos**. O reuso é recalculado sem eles
(`n_donos_fora_catalogo`, `faixa_reuso`), e conteúdos que só existem em
catálogos são marcados (`so_em_catalogo`). Parâmetros em `config.py`
(`LIMIAR_VOLUME_ESTIMADO`, `LIMIAR_KW_ESTIMADO`, `LIMIAR_REPLICACAO_FRAC`,
`RE_PALAVRA_CATALOGO`).

## Justificativa
Resultado na amostra: 260 catálogos (120 nomeados, 192 replicadores, com
sobreposição) contendo 11.347 ocorrências (38,1%); 1.517 conteúdos só
existem neles; 75 geradores massivos. Os maiores catálogos detectados são os
esperados por inspeção (`claude-skill-registry-data`, `awesome-omni-skill`,
`agent-skills-mirror`, `claude-skill-registry`). Expressar os limiares em
tamanho estimado faz o mesmo critério valer nos 41 GB, onde a fração
amostral é 1.

## Consequências e riscos
- Na amostra, "massivo" equivale a ≥ 7 conteúdos e "nome com volume" a ≥ 3.
  Com a amostragem por hash, a contagem de um repositório na amostra tem
  variância alta: um repositório de ~500 conteúdos reais pode aparecer com 7
  e ser marcado massivo, e vice-versa. No completo, as contagens são exatas.
- `frac_compartilhado` não tem direção: o repositório original de uma skill
  muito copiada também tem fração alta. Um autor original com muitas skills
  muito copiadas pode ser marcado como replicador. Não foi feita validação
  manual sistemática da lista.
- A regex de nomes é em inglês (com `agregador`); catálogos com nomes em
  outras línguas só são pegos pelo critério de volume.
- Reverter ou ajustar: mudar limiares em `config.py` e reexecutar passos 5–8.
