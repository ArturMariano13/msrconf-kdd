# 005 — Detecção de idioma (regra por escrita + langdetect com semente)

- **Data:** 2026-10-19
- **Agente:** Engenheiro de Dados
- **Etapa:** preparação
- **Status:** aceita

## Contexto
O idioma condiciona a representação textual (frequência de termos ou
embeddings monolíngues) e o quadro da anotação manual. `langdetect` é não
determinístico sem semente. O trabalho anterior usou `langdetect` puro e
rotulou como inglês 914 conteúdos que são majoritariamente chinês, japonês,
coreano ou russo: em texto CJK misturado com termos técnicos em inglês, o
detector devolve rótulos como `no`, `ca`, `vi` ou `en`.

## Alternativas consideradas
1. **`langdetect` puro com semente.** Reprodutível, mas com o erro
   sistemático em CJK observado.
2. **Outro detector (fastText `lid.176`, `lingua`).** Provavelmente mais
   preciso, mas exige instalar pacote e baixar modelo, fora das dependências
   do projeto.
3. **Regra por escrita para CJK + `langdetect` com semente para o resto.**
   Corrige o caso que falha, sem dependência nova.

## Decisão
Alternativa 3, aplicada a `texto_limpo` (nome + descrição + corpo sem
código):

- < 20 letras → `indeterminado` (método `curto`).
- Se ≥ 15% das letras são CJK: `ja` se kana ≥ 5% dos CJK; `ko` se hangul ≥
  50%; senão `zh` (método `escrita`).
- Senão, `langdetect.detect_langs` nos primeiros 1.500 caracteres, com
  `DetectorFactory.seed = 0` (`SEED_LANGDETECT`); `zh-*` → `zh`.
- `idioma_confiavel` = `escrita`, ou `langdetect` com prob ≥ 0,9 e ≥ 20
  palavras.

## Justificativa
- Resultado: `en` 11.282; `zh` 726; `ja` 204; `de` 177; `ko` 139; `pt` 122;
  13 indeterminados; 289 não confiáveis (2,2%).
- Os 914 rerrotulados em relação ao trabalho anterior vão quase todos para
  CJK (858) e russo (31), o que é o padrão esperado do erro corrigido.
- Semente 0 mantém comparabilidade com `dados_derivados/idioma_por_conteudo.parquet`;
  concordância geral de 91,3%, e nenhum conteúdo passou de não inglês para
  inglês.
- Limitar a 1.500 caracteres reduz custo (decisivo no conjunto completo)
  sem mudar o rótulo de textos longos e monolíngues.

## Consequências e riscos
- Rótulo único por texto: skills bilíngues recebem o idioma predominante.
- Os limiares 15% / 5% / 50% não foram calibrados contra rótulos manuais;
  foram conferidos por leitura de casos na amostra.
- Não houve avaliação da precisão de `langdetect` para idiomas europeus
  próximos (ex.: `pt`/`es`, `no`/`da`/`sv`); `idioma_confiavel` sinaliza os
  casos de baixa probabilidade.
- A população principal **não** é filtrada por idioma (dec. 006); o recorte
  `rec_ingles` existe.
- Reverter/ajustar: `idioma()` em `s04_atributos_texto.py`; reexecutar
  passos 4–8.
