# 003 — Critério da população principal (front matter, symlink, limiar de palavras, data, nome)

- **Data:** 2026-10-19
- **Agente:** Engenheiro de Dados
- **Etapa:** preparação
- **Status:** aceita (os pontos de escopo marcados estão em `PENDENCIAS_HUMANAS.md` para confirmação da dupla)

## Contexto
Nem todo `SKILL.md` coletado é uma agent skill no sentido da especificação.
A proposta previa filtrar por nome do arquivo, classe de localização,
validade do front matter, data anterior à especificação (out/2025) e
symlinks. O perfilamento mostrou: 13,1% sem front matter válido; 39
symlinks; 276 corpos com < 20 palavras; nome do arquivo e classe são
atributos de ocorrência (120 conteúdos com grafias diferentes entre cópias);
histórico disponível para só 23% dos conteúdos, quase todo `canonical`, com
2 casos anteriores a 2025-10-01.

## Alternativas consideradas
Para cada componente:

1. **Front matter.** (a) Exigir `frontmatter_valid = 1` do coletor
   (11.291). (b) Aceitar também os "recuperáveis" por regex (11.643 antes dos
   demais filtros; 11.444 no recorte). (c) Ignorar (12.724 após os demais).
   (a) é o que a especificação exige (`name` e `description` obrigatórios) e
   é reprodutível no completo sem parser próprio; (b) recupera 352 com YAML
   quebrado mas depende de regex nossa; (c) inclui 1.123 arquivos sem front
   matter algum, que podem ser outra coisa (README, documentação).
2. **Symlink.** Excluir (39) ou manter. Manter não faz sentido: o texto é um
   caminho.
3. **Tamanho mínimo do corpo.** 0, 5, 10, 20, 30, 50, 100 palavras
   (sensibilidade em `populacao.md` §2). Sem limiar, entram 193 skills sem
   instrução; acima de 50, a perda passa de 5%.
4. **Data.** (a) Excluir `first_commit_at < 2025-10-01` (descarta 2,
   deixa 8.498 desconhecidos). (b) Exigir histórico e data ≥ out/2025
   (descarta 77%, enviesado por classe). (c) Não filtrar; marcar.
5. **Nome/classe.** (a) Exigir `SKILL.md` exato e classe `canonical`/
   `skills-dir` (7.920). (b) Aceitar qualquer caixa e qualquer classe.

## Decisão
População principal = representantes com **`frontmatter_valid = 1`**, **não
symlink** e **corpo limpo com ≥ 20 palavras** (`MIN_PALAVRAS_CORPO = 20` em
`config.py`), em qualquer grafia de `skill.md` e qualquer classe de
localização, **sem filtro de data**. Resultado: 11.098 conteúdos (85,4%),
26.808 ocorrências, 10.849 repositórios. Alternativas 1(b), 1(c) e 5(a)
ficam materializadas como recortes (dec. 006); data fica como indicador
`anterior_especificacao` (nulo = desconhecido).

## Justificativa
- Front matter válido é o critério mínimo de conformidade da especificação
  e o único que não depende de heurística nossa. As 10 divergências entre o
  parser do coletor e o nosso (0,1%) não justificam trocar a fonte.
- Limiar 20: entre 0 e 30 palavras a população varia menos de 3%
  (11.291 → 10.997), logo o resultado é pouco sensível ao valor exato; 20
  fica abaixo do percentil 1 da população resultante (31 palavras). Os 193
  descartados têm mediana de 10 palavras — títulos ou só front matter.
- Data: o filtro só seria aplicável a 23% dos conteúdos e removeria 2. Com
  esse nível de cobertura, filtrar por data é aplicar um critério diferente a
  cada classe de localização. A amostra **não** confirma a menção a "commits
  de 2014" do contexto.
- Nome/classe: a busca do GitHub é insensível à caixa e a classe é da
  ocorrência; exigir `SKILL.md` + classe canônica cortaria 3.178 conteúdos
  (28,6%), sobretudo da classe `other` (3.121), que inclui pacotes e plugins
  legítimos.

## Consequências e riscos
- A população inclui 13% de conteúdos não ingleses (dec. 005) e conteúdos de
  catálogos (dec. 004); quem precisar excluí-los usa os recortes.
- Pode haver arquivos `SKILL.md` anteriores à especificação não detectados
  (sem histórico). Risco baixo na amostra pelo que se observa nos 23% com
  histórico (2 de 3.010), mas não mensurável nos demais.
- 352 skills com front matter "quase válido" ficam fora; se a dupla
  entender que são skills, usar `rec_fm_recuperavel`.
- Reverter: mudar a máscara em `s06_populacao.recortes()` e reexecutar os
  passos 6–8.
