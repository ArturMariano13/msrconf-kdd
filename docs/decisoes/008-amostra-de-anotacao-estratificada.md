# 008 — Amostra de anotação estratificada por reuso

- **Data:** 2026-10-19
- **Agente:** Engenheiro de Dados
- **Etapa:** preparação
- **Status:** proposta (tamanho, alocação e idiomas aguardam a dupla em `PENDENCIAS_HUMANAS.md`)

## Contexto
A dupla vai anotar manualmente um subconjunto para construir a taxonomia e
medir concordância. Na população principal, 80,9% dos conteúdos têm um
único dono fora de catálogos e só 2,2% têm 5 ou mais. A amostra anterior
(aleatória simples, 200) tinha 156 de dono único e 7 com 5+ donos: quase
nenhum template amplamente copiado. A dupla lê inglês e português; 13% da
população está em outros idiomas. Megadonos (`MikeCheng1208`, 663 conteúdos
na população) podem dominar qualquer sorteio.

## Alternativas consideradas
1. **Aleatória simples.** Estimativas diretas, mas ~4 conteúdos com 5+
   donos em 200; não permite caracterizar o que é reusado.
2. **Estratificada proporcional.** Mesmo problema da 1.
3. **Estratificada por reuso com sobre-representação e pesos.** Garante
   casos de reuso alto; estimativas de população exigem ponderar.
4. **Estratificação adicional por classe de localização ou idioma.**
   Multiplica estratos (12+) para 200 casos; células muito pequenas.

## Decisão
Alternativa 3:

- Quadro: população principal com `idioma ∈ {en, pt}` (9.760).
- Estratos por `faixa_reuso` (donos fora de catálogos): `1_dono`,
  `2a4_donos`, `5+_donos`, `so_catalogo`.
- Alocação 45% / 22,5% / 22,5% / 10% → 90 / 45 / 45 / 20 para n = 200.
- Teto de 1 conteúdo por dono do representante em cada estrato.
- Permutação com `numpy.random.default_rng(42)`; lista com o dobro do
  alocado (reserva); primeiros ~25% de cada estrato = piloto (52).
- Pesos `N_h / n_h` gravados para estimativas.

## Justificativa
- 45% em `1_dono` preserva a maioria da população como o maior estrato
  (cerca de metade da leitura), suficiente para a taxonomia cobrir o caso
  típico; 45% divididos entre os dois estratos de reuso dão 45 casos em
  cada um, o mínimo razoável para comparar proporções de categorias entre
  reuso baixo e alto; 10% em `so_catalogo` mantém visível o que só circula
  em catálogos sem gastar leitura com conteúdo replicado.
- O teto por dono leva 200 conteúdos a 194 donos distintos.
- Com os pesos, a distribuição de reuso da amostra reproduz a do quadro
  (80,0 / 4,7 / 2,4 / 13,0%).
- Reserva ordenada permite aumentar o tamanho sem novo sorteio.

## Consequências e riscos
- Mesmo ponderada, a amostra sub-representa repositórios massivos e
  catálogos (24,7% vs 28,5%) e a classe `other` (24,5% vs 28,2%), por causa
  do teto por dono. Proporções estimadas a partir da amostra têm esse viés.
- Nenhum conteúdo em português foi sorteado (esperado ~2). Conhecimento em
  outros idiomas (13% da população) fica fora da anotação.
- O tamanho 200 é proposta: depende do tempo de leitura (mediana de 568
  palavras por conteúdo amostrado). Ajustar com `--n` ou usando a reserva.
- Reverter/ajustar: `ALOCACAO`, `TAMANHO_AMOSTRA_PADRAO`,
  `MAX_POR_DONO_NO_ESTRATO`, `IDIOMAS_ANOTACAO` em `s08` / `config.py`.
