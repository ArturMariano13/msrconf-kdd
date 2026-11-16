# 021 — Regras de extração de trechos de guardrail

- **Data:** 2026-11-11
- **Agente:** Engenheiro de Dados
- **Etapa:** preparação (insumo da rodada 005)
- **Status:** proposta (detalha a dec. 020, aceita)

## Contexto

A dec. 020 fixou a unidade (trecho de guardrail), as duas fontes (S: seção
com título restritivo; I: início imperativo) e o escopo (população principal
∩ `rec_ingles`, 9.657). Faltava definir as listas, a segmentação, os cortes e
o tratamento de duplicatas, e checar a precisão por leitura.

## Alternativas consideradas

1. **Títulos: lista larga** (v1: qualquer ocorrência de rules, boundaries, do
   not, never, must, important, escalation, permissions, safety…). Cobre mais;
   leitura de 25 trechos de S deu 10 sim / 8 duvidoso / 7 não (40%).
2. **Títulos: lista com modificadores e âncora no início** (v2). "Rules" e
   "boundaries" só como título inteiro/no início ou com modificador de
   restrição; "do not / never / must / avoid / important / escalation" só no
   início; sai "permissions"; exclusões de termos de domínio (type safety,
   privilege escalation, rule of N…). Leitura de 25: 13 / 7 / 5 (52%).
3. **S só com trechos que também têm gatilho.** Precisão alta (S+I 10/10),
   mas S deixaria de acrescentar algo a I (perde 32.364 trechos, 1.905
   skills só com S).
4. **Corte de tamanho:** 2, 3 ou 5 palavras. 3 retira rótulos soltos e itens
   só de código sem eliminar proibições curtas ("Do not flag it.").

## Decisão

- Regra de títulos **v2** (alternativa 2), listas no código
  (`codigo/scripts/s05_extrair_guardrails.py`, `TERMOS_TITULO`,
  `TERMOS_TITULO_INICIO`, `RE_TITULO_EXCLUI`; v1 mantida como
  `TERMOS_TITULO_V1` para reprodução). "Error handling", "Troubleshooting" e
  "Best practices" ficam fora (procedimento/orientação).
- Gatilhos I: proibição (never, do not, don't, must not, should not, avoid…),
  obrigação (must, always, only restritivo), avisos (important/warning/
  caution/critical/danger/security/safety só com `:` ou `!`), parar/confirmar
  (stop + and/if/when…; ask for confirmation/approval/permission). Sem
  "should", "ensure", "prefer", "note".
- Trecho = item de lista, linha de dados de tabela ou frase de parágrafo;
  código cercado ignorado.
- Corte: `n_palavras` (texto limpo, sem código em linha) ≥ 3; 2.417
  descartados, contados por fonte.
- Duplicata exata de `texto_limpo` na mesma skill: mantém a 1.ª (318
  removidas). Entre skills: mantida e sinalizada (`n_skills_mesmo_texto`,
  `n_donos_mesmo_texto`).
- Frases introdutórias terminadas em `:` sinalizadas (`eh_introducao`), não
  removidas.

## Justificativa

A v2 corrige os falsos positivos de título vistos na leitura da v1 (títulos
de passo com "do not", "Design rules" de domínio, "Rule categories by
priority", "Safety & Constraints" com procedimento de teste) sem perder as
seções nomeadas na dec. 020. A fonte I já estava acima de 70% (88% na v1, 84%
na v2, com outra amostra) e não foi alterada.

## Consequências e riscos

- Resultado: 52.609 trechos em 6.794 skills (70,4%); S 32.364, I 14.885,
  S+I 5.360.
- **A fonte S continua abaixo de 70% em "sim" estrito (52%; 80% contando
  duvidosos).** Os erros restantes são estruturais (linhas de tabela de
  referência, frases introdutórias, procedimento sob "Rules"). Ameaça à
  validade a declarar. Sensibilidade recomendada ao Minerador: repetir os
  tópicos em `fonte ∈ {I, S+I}` sem `eh_introducao`.
- Precisão estimada por um leitor, n = 25 por estrato (sem concordância;
  dec. 012). Falsos negativos não medidos.
- Reversível: listas e corte são constantes no script; rodada em ~15 s.
