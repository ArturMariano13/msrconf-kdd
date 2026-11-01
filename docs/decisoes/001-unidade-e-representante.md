# 001 — Unidade de análise e escolha do representante

- **Data:** 2026-10-19
- **Agente:** Engenheiro de Dados
- **Etapa:** preparação
- **Status:** aceita

## Contexto
O protocolo fixa o conteúdo distinto (`file_sha`) como unidade de análise.
Cada conteúdo tem várias ocorrências (até 188), mas só uma — a de
`dedup_primary = 1` — traz texto, front matter, composição e histórico. Era
preciso decidir de qual ocorrência vêm os atributos "do conteúdo" que
variam entre ocorrências: caminho, nome do arquivo, classe de localização,
metadados do repositório. A auditoria mostrou que (a) há exatamente um
representante por grupo, (b) o hash confere em 100% dos textos, (c) em 16
grupos o representante não é a ocorrência descoberta primeiro, e essas 16
primeiras ocorrências também têm texto (idêntico).

## Alternativas consideradas
1. **Usar o representante do coletor (`dedup_primary = 1`)** para todos os
   atributos de nível de ocorrência. Ganha: simples, consistente com o
   dataset e com o conjunto completo; texto e metadados vêm da mesma linha.
   Perde: o representante pode estar num catálogo mesmo que haja cópia
   fora de catálogo. (A versão original dizia também "ou numa classe `other`
   mesmo que haja cópia `canonical`"; isso é falso — ver nota de revisão de
   2026-10-19 abaixo.)
2. **Eleger um representante próprio** (ex.: ocorrência mais antiga, ou fora
   de catálogo, ou de maior número de estrelas). Ganha: metadados de
   repositório mais "originais". Perde: composição e histórico só existem no
   representante do coletor; misturaria texto de uma linha com composição de
   outra; regra adicional a justificar.
3. **Agregar atributos de ocorrência** em vez de escolher um (contagens por
   classe, por nome). Complementa 1, não substitui (o texto continua vindo de
   uma ocorrência).

## Decisão
Atributos de nível de ocorrência na tabela principal vêm do representante do
coletor. Além disso, as distribuições entre ocorrências são agregadas em
colunas próprias (`n_ocorr_canonical`, `n_ocorr_skills_dir`,
`n_ocorr_other`, `n_ocorr_filename_exato`, `n_variantes_filename`,
`max_stars_entre_repos`, reuso fora de catálogos). As 16 ocorrências não
representantes com texto são ignoradas como fonte; as 13 entradas de
arquivos empacotados ligadas a elas ficam fora de `arquivos_empacotados`.

## Justificativa
O texto é idêntico em todas as ocorrências (hash verificado), então a escolha
só afeta metadados. Composição e histórico existem apenas no representante
do coletor; trocar o representante criaria linhas com campos de origens
diferentes. As colunas agregadas cobrem o caso em que a classe ou o nome do
representante não é típico do conteúdo.

## Consequências e riscos
- Em 441 conteúdos da população principal, o representante está num
  repositório-catálogo embora o conteúdo também exista fora dele: `stars`,
  `repo_language`, `repo_license`, `owner` desses conteúdos descrevem o
  catálogo. Análises por metadado de repositório devem usar
  `rep_repo_catalogo` como controle ou recorrer a `ocorrencias.parquet`.
- `rec_estrito_spec` usa a classe e o nome do representante.
- Reverter exigiria refazer os passos 3–8 com outra regra de seleção, e
  aceitar que composição/histórico fiquem nulos para os novos representantes.

## Nota de revisão — 2026-10-19 (Engenheiro de Dados, após parecer 003, ponto 7a)

A alternativa 1 afirmava que o representante "pode estar [...] numa classe
`other` mesmo que haja cópia `canonical` em outro lugar". Os dados mostram
o contrário: **o coletor escolhe o representante por prioridade de classe
de localização, `canonical` > `skills-dir` > `other`.** Conferido em SQL
sobre `artifacts` (`codigo/scripts/v01_verificacoes_parecer003.py`, saída
`data/intermediario/v01_regra_representante.csv`); os números coincidem com
os do parecer 003:

| Conjunto (conteúdos com > 1 ocorrência: 3.378 de 13.000) | Conteúdos | Representante na classe de maior prioridade |
| --- | --- | --- |
| com alguma ocorrência `canonical` | 638 | `canonical` em 638 (100%) |
| sem `canonical`, com ocorrências `skills-dir` e `other` | 1.263 | `skills-dir` em 1.263 (100%) |
| todos os 3.378 | 3.378 | a classe do representante é a de maior prioridade presente em 3.378 (100%) |

O critério de desempate dentro da mesma classe não foi investigado (os 16
grupos em que o representante não é a primeira ocorrência descoberta,
auditoria §3, indicam que não é a ordem de descoberta).

Consequências que se somam às da seção anterior:

- `location_class` (e `rec_estrito_spec`, que depende dela) não é a classe
  "típica" do conteúdo: é a **melhor** classe entre as suas ocorrências.
  Quanto mais cópias, maior a chance de alguma estar em `canonical`, e o
  representante vai para lá por construção.
- Por isso, qualquer análise que cruze a localização do representante com
  número de cópias, reuso, donos ou atributo correlacionado com eles mede,
  ao menos em parte, essa regra. No parecer 003, a associação localização ×
  reuso (V 0,19) cai para V 0,043 e inverte o sinal de `canonical` quando se
  usa a classe de uma ocorrência sorteada.
- Para essas análises, usar `n_ocorr_canonical`, `n_ocorr_skills_dir`,
  `n_ocorr_other` (proporções) ou sortear uma ocorrência em
  `ocorrencias.parquet`. A decisão (usar o representante do coletor) não
  muda; muda a orientação de uso, registrada em `dicionario-conteudos.md`
  (`location_class`) e em `handoff.md` §4.
