# 002 — Tratamento das falhas de invariantes e campos suspeitos do banco

- **Data:** 2026-10-19
- **Agente:** Engenheiro de Dados
- **Etapa:** preparação
- **Status:** aceita

## Contexto
A auditoria (`docs/01-dados/auditoria.md`) testou 37 verificações; 10
falharam. Nenhuma afeta as contagens publicadas (29.786 / 13.000 / 11.841,
todas conferem) nem a chave `file_sha`. Era preciso decidir, para cada
falha, se ela invalida dados, exige correção, ou só documentação.

## Alternativas consideradas
1. **Excluir as linhas envolvidas.** Ganha: invariantes passam a valer.
   Perde: remove conteúdos legítimos (ex.: os 10 representantes sem
   composição têm texto válido) e esconde o problema.
2. **Corrigir valores** (ex.: recalcular `sibling_count` a partir de
   `artifact_siblings`). Perde: nos 10 casos truncados a tabela é a fonte
   incompleta, não o contador; a "correção" pioraria o dado.
3. **Manter, documentar e neutralizar na origem de cada uso.** Ganha: nada
   é descartado; quem usa sabe o limite. Perde: exige leitura do dicionário.

## Decisão
Alternativa 3, caso a caso:

| Falha | Tratamento |
| --- | --- |
| 16 não representantes com texto/front matter/composição | não usados como fonte (texto idêntico) |
| 13 entradas de `artifact_siblings` desses 16 | fora de `arquivos_empacotados` |
| 10 representantes sem composição | mantidos; campos de composição nulos (não zero) |
| `sibling_count` ≠ entradas da tabela (3.042) | documentado: conta só `file` |
| `sibling_count`/`sibling_bytes` ≠ arquivos listados (10, truncados) | `sibling_count` é o total; a tabela é parcial |
| 1 par `(repo, path)` igual sem caixa | mantido como 2 ocorrências |
| `body_chars` > texto (1) | coluna mantida, não usada; `n_chars_corpo` recalculado |
| `content_sha_ok = 2` (151, semântica desconhecida) | mantida, não usada em filtro |
| `discovered_at` = carimbo de lote | mantida; documentada como não sendo data da skill |

## Justificativa
Todas as falhas estão fora do caminho crítico (texto e chave), confirmadas
pelo hash conferido em 13.016 de 13.016 textos. Excluir ou corrigir
removeria informação válida; documentar custa só leitura.

## Consequências e riscos
- Quem usar `sibling_count` em composições truncadas tem o total; quem
  contar linhas de `arquivos_empacotados` tem um mínimo.
- Se o conjunto completo mostrar as mesmas falhas em escala maior (ex.:
  milhares de não representantes com texto), reavaliar.
