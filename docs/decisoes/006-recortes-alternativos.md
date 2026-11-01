# 006 — Recortes alternativos materializados e idioma fora do critério principal

- **Data:** 2026-10-19
- **Agente:** Engenheiro de Dados
- **Etapa:** preparação
- **Status:** aceita

## Contexto
A delimitação da população envolve escolhas com efeito material (front
matter, nome/classe, catálogos, idioma). O Minerador e o Avaliador precisam
testar a sensibilidade dos resultados a essas escolhas sem voltar ao
Engenheiro. Em particular, o idioma: 13% da população principal não é
inglês; excluir ou não depende da técnica e do escopo do estudo.

## Alternativas consideradas
1. **Entregar só a população principal.** Simples; sensibilidade exige
   retrabalho de preparação.
2. **Uma tabela Parquet por recorte.** Explícito, mas duplica ~100 colunas
   seis vezes e facilita usar a tabela errada.
3. **Uma tabela com todos os 13.000 conteúdos e uma coluna booleana por
   recorte**, mais a principal já filtrada para o uso comum.
4. **Filtrar idioma na população principal** (como o trabalho anterior, só
   inglês) vs **manter todos os idiomas** e oferecer o recorte.

## Decisão
Alternativa 3: `conteudos.parquet` (13.000, com `pop_principal` e seis
colunas `rec_*`) e `populacao_principal.parquet` (11.098). Recortes:
`rec_amplo` (12.724), `rec_fm_recuperavel` (11.444), `rec_estrito_spec`
(7.920), `rec_sem_catalogo` (9.713), `rec_sem_catalogo_e_massivo` (8.283),
`rec_ingles` (9.657). Idioma **não** entra no critério principal.

## Justificativa
- Uma tabela com flags permite combinar recortes (ex.: inglês sem catálogo)
  e garante que todos usem os mesmos atributos; a contagem de cada recorte e
  sua relação com o principal estão em `06_recortes.csv`.
- Idioma: filtrar removeria 1.441 conteúdos, incluindo 934 em CJK e 174 em
  alemão; é decisão de escopo da dupla (taxonomia multilíngue ou não) e de
  técnica do Minerador (representação monolíngue ou não). Manter todos e
  oferecer `rec_ingles` deixa ambas as opções abertas.

## Consequências e riscos
- O Minerador precisa declarar qual recorte usa em cada análise; usar a
  população principal com bag-of-words em inglês sem filtrar idioma mistura
  vocabulários.
- Os recortes são definidos sobre atributos do representante (dec. 001).
- Novos recortes exigem nova coluna em `s06_populacao.recortes()` e registro.
