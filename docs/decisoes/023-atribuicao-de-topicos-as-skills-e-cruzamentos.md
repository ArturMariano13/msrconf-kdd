# 023 — Atribuição de tópicos de guardrail às skills e cruzamentos

- **Data:** 2026-11-11
- **Agente:** Minerador
- **Etapa:** mineração (rodada 005)
- **Status:** proposta

## Contexto

Os modelos da rodada 005 trabalham com textos distintos de trecho; os
cruzamentos com grupo k = 8, áreas do SWEBOK e reuso são propriedades da
skill (conteúdo distinto, unidade de análise do projeto). Uma skill tem em
mediana vários trechos, possivelmente de tópicos diferentes.

## Alternativas consideradas

1. **Unidade = trecho.** Simples, mas skills com muitos trechos (até 268) e
   megadonos dominam; viola a unidade de análise do projeto.
2. **Unidade = skill, tópico dominante.** Uma categoria por skill; permite
   uma tabela N × 8. Perde os tópicos secundários.
3. **Unidade = skill, presença de cada tópico.** Mantém a multiplicidade;
   gera um teste por tópico (mais comparações).
4. **Unidade = skill, proporção de trechos por tópico** (perfil contínuo).
   Exigiria outro tipo de teste (fora do critério da dec. 014).

## Decisão

Unidade = skill com ≥ 1 trecho do corpus principal. **Presença** (alt. 3)
como codificação principal dos cruzamentos por tópico, e **dominante**
(alt. 2; empate → tópico de menor número) como teste global por família.
Critério da dec. 014 (V ≥ 0,10, Holm < 0,05, robusto em ≥ 80% de 200
sorteios de 1 por dono, semente 42). Famílias de Holm: F1 cobertura
(`tem_guardrail` × grupo e × reuso, principal e completo), F2 tópico ×
grupo, F3 tópico × área (17 categorias de `004_areas_por_skill`, 2 × 2),
F4 tópico × reuso (sem `so_catalogo`). Dentro de cada sorteio, Bonferroni
pelo tamanho da família. Sensibilidades: presença só com membros do
HDBSCAN (sem atribuição do ruído) e prevalência sem templates (trechos de
texto em 1 dono).

## Justificativa

Presença responde "quantas skills impõem este tipo de restrição", que é a
pergunta; o dominante dá um teste único comparável ao da rodada 004. O
critério e o mecanismo de 1 por dono são os mesmos das rodadas 003–004,
sem testes novos.

## Consequências e riscos

- F3 tem 17 N testes; Holm controla, mas o lift é descritivo.
- Presença depende do número de trechos da skill. **Errata pós-parecer 005
  (ponto 3):** o nº de tópicos presentes acompanha o nº de trechos (Spearman
  0,92), e os grupos diferem nesse número (A01/A06 ≈ 4 trechos; A02/A07 ≈
  2,5). Por estrato de nº de trechos (1 / 2–3 / 4+), o dominante × grupo
  (V 0,33 / 0,39 / 0,41) e as correspondências T03 × SCM e T07 × TST se
  mantêm. T08, T11, T15 e T19 ficam abaixo de 0,10 no estrato de 1 trecho.
  O "T17 transversal" não se mantém (0,13–0,14 em 2–3 e 4+). Script:
  `codigo/scripts/v02_errata_005.py`; saída `005_errata_estratos.csv`. Os
  demais cruzamentos (F3 completo, F4) seguem sem esse controle.
- Tópicos atribuídos a textos só da avaliação e ao ruído por centróide têm
  confiança menor; a sensibilidade "antes da atribuição" mede o efeito.
