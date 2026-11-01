# Parecer 003 — Objetivo 4 (relações entre as características das skills)

- **Rodada:** 1 (iteração 1 do objetivo 4)
- **Veredito:** REVISAR
- **Data:** 2026-10-19 · **Agente:** Avaliador
- **Volta para:** `minerador`. Há também uma nota de documentação para o `engenheiro-de-dados` (ponto 7). Ela não bloqueia e não é retrocesso.

## O que foi avaliado

- Plano `docs/02-mineracao/003-plano.md` e relatório `docs/02-mineracao/003-resultados.md`.
- Notebook `codigo/notebooks/003_relacoes_atributos.ipynb` e gerador `codigo/notebooks/geradores/gerar_003.py`.
- Saídas `data/intermediario/mineracao/003_*` (8 arquivos) e figuras `docs/02-mineracao/figuras/003_*.png`.
- Dicionário `docs/01-dados/dicionario-mineracao-003.md` e decisões `docs/decisoes/014-*` e `015-*`, com 001, 012 e 013 como contexto.
- Errata F1–F4 no topo de `docs/02-mineracao/002-resultados.md`.

**Verificação própria.** Todos os scripts ficaram fora do repositório, e nenhuma saída do Minerador foi escrita.
- **Réplica do notebook.** Executei as células de código do notebook redirecionando as saídas para uma pasta temporária. Os 7 CSVs comparados (`003_pares`, `_pares_sensibilidade`, `_residuos`, `_perfil_grupos`, `_regras`, `_regras_sensibilidade`, `_artefato_dens_titulos`) são idênticos aos do Minerador: diferença numérica máxima 0,0 e colunas de texto iguais.
- **Checagem de localização × reuso.** Usei `ocorrencias.parquet` para verificar a regra de escolha do representante e refazer a tabela 3 × 2 com a classe de uma ocorrência sorteada.

## Avaliação por critério

**Alinhamento.**
- A rodada responde ao objetivo 4 com relações entre 10 atributos que já existem, em duas abordagens.
- Não trocou a pergunta por outra mais fácil.

**Validade.**
- Megadonos e catálogos foram tratados com cuidado: 1 por dono como critério de robustez, `so_catalogo` como nível e recorte estrito.
- Há um confundidor não tratado que inverte o achado que o relatório apresenta como o mais relevante para o objetivo 3: localização × reuso (ponto 1). Ele também contamina, em grau menor, os outros pares com `localizacao` (ponto 2).
- A unidade de análise foi mantida.

**Disciplina estatística.**
- Hipóteses H4a–H4d foram declaradas antes. H4e–H4h estão marcadas como exploratórias.
- O limiar de efeito também foi declarado antes. Holm foi aplicado sobre 73 testes e refeito dentro de cada sorteio.
- Há hipóteses refutadas (H4b, H4c) e pares desprezíveis reportados.
- A verificação pós-hoc (§2.4) está marcada como tal.
- O relatório não tem só resultados favoráveis.

**Justificativa das escolhas.**
- As decs. 014 e 015 têm alternativas e justificativa.
- A sensibilidade à discretização (tercis e quintis) e aos cortes das regras (grade 3 × 3) está mostrada.
- Nenhum resultado só existe sob um valor arbitrário, exceto os que o próprio relatório já marca como de fronteira.

**Reprodutibilidade.**
- Total: semente 42 e réplica idêntica.
- O versionamento em Git segue pendente com a dupla (ponto 7 do parecer 001).

**Honestidade do relato.**
- Rótulos provisórios em todo o texto. Limitações no Resumo, ao lado de cada resultado.
- O artefato de `dens_titulos` foi relatado espontaneamente, com números.
- Duas falhas:
  - a leitura de H4d (ponto 1);
  - "grupo × reuso desprezível", sem conciliar com a associação pequena aceita na 002 (ponto 4).

**Proporcionalidade (critério 7).**
- Nenhuma técnica, pacote ou representação nova. As regras foram implementadas com numpy em vez de instalar `mlxtend` (dec. 015), o que está correto.
- O volume de saídas é grande (73 testes, 536 resíduos, 310 regras, grade de 9 cortes, 200 sorteios), mas é barato e foi declarado antes.
- Não penalizo. Peço só que a iteração 2 não amplie o escopo (ponto 8).

## Conferência dos números

Conferi contra os CSVs e todos batem dentro do arredondamento:
- tabela §2.1 (19 pares, V, ρ, V 1/dono, % sorteios, V estrito);
- classes 26 / 15 / 4;
- 13 pares robustos;
- 59 de 73 testes com Holm < 0,05 (39 χ² e 20 ρ);
- menor esperado 13,1;
- 305 de 536 resíduos acima do corte;
- tabela 3 × 2 de H4d (219, 391, 76; taxas 16,8 / 7,8 / 3,6; resíduos +12,3 / −1,4 / −8,8);
- 35,2% e 21,7% do §2.4 e a tabela do §2.4;
- perfil dos grupos (§3);
- regras: 310, 157 estáveis, 28 de 1 item, 129 de 2 itens, 116 com todos os pares em relação, grade §4.1.

A única omissão está no ponto 5.

## Pontos levantados

### Bloqueante

**1. H4d (localização × reuso) é um artefato da regra de escolha do representante. Com uma medida de localização que não depende dessa regra, o sinal se inverte.**

*O que está errado.*
- `localizacao` é a classe do representante (`dedup_primary = 1`). O coletor escolhe o representante pela prioridade `canonical` > `skills-dir` > `other`. Verifiquei nos 3.378 conteúdos com mais de uma ocorrência:
  - nos 638 que têm alguma ocorrência `canonical`, o representante é `canonical` em 638 (100%);
  - nos 1.263 sem `canonical` e com ocorrências `skills-dir` e `other`, o representante é `skills-dir` em 100%.
- Logo, quanto mais cópias um conteúdo tem, maior a chance de alguma estar em `canonical`, e o representante vai para lá por construção. Conteúdos em 2+ donos têm mediana de 6 ocorrências. Os de 1 dono têm mediana de 1 (84,5% com uma só).
- Entre os 686 conteúdos em 2+ donos:
  - 31,9% têm representante `canonical`;
  - só 8,1% das suas ocorrências estão em `canonical` (média por conteúdo);
  - nas ocorrências não representantes, só 4,9% estão em `canonical`.

*Evidência de que o sinal é do mecanismo, não das cópias.*
- **Ocorrência sorteada** (uma por conteúdo, 200 sorteios, base 8.390): V = 0,043 (faixa 0,020–0,064), abaixo do limiar. O resíduo de `canonical` em 2+ donos fica **negativo**, −2,9 (faixa −4,6 a −1,2), e o de `other` fica positivo (+3,3). A previsão de H4d ("cópias caem mais em `canonical`") se inverte.
- **Todas as ocorrências:** 6,9% em `canonical` para conteúdos de 2+ donos, contra 10,5% para 1 dono.
- **Número de ocorrências fixo em 2:** representante `canonical` em 25,9% dos 1 dono (556) contra 11,0% dos 2+ donos (146).

*Por que importa.*
- O relatório apresenta H4d como "sustentada" e "robusta" e como "o achado mais relevante para o objetivo 3" (§8). Põe a relação no "Permite" (§10: "conteúdo copiado por 2+ donos está mais nos caminhos canônicos") e constrói sobre ela a explicação "ferramentas de instalação" e a proposta de uma variável de origem.
- A robustez a 1 por dono (V 0,121) não protege contra esse confundidor, porque o sorteio por dono não muda a regra do representante.

*O que fazer.*
- **(a) Refazer a tabela 3 × 2 de H4d** com a localização de uma ocorrência sorteada (200 sorteios, semente declarada) ou com a distribuição de classes entre as ocorrências fora de catálogo, que já está em `ocorrencias.parquet` e em `n_ocorr_canonical/_skills_dir/_other`.
- **(b) Julgar H4d pelo critério do plano** com essa medida. Manter a versão "representante" ao lado, como demonstração do artefato.
- **(c) Reescrever o que depende de H4d:**
  - linha do Resumo;
  - §2.3;
  - tabela do §5;
  - §8;
  - §10;
  - regra `reuso=5+_donos → localização=canonical`, que tem o mesmo artefato.
- **(d) Retirar** a explicação "ferramentas de instalação" e a sugestão de variável de origem como consequência deste achado. Elas só fazem sentido se sobrar algum sinal na medida corrigida.

Não é preciso técnica nova, coluna nova nem pendência para a dupla.

### Relevantes

**2. Os outros pares com `localizacao` herdam o mesmo viés.**

*O que está errado.*
- O efeito é menor, porque 84,5% dos conteúdos de 1 dono têm uma ocorrência só. Mesmo assim, qualquer atributo correlacionado com o número de cópias empurra o representante para `canonical`.
- Pares afetados:
  - grupo × localização (H4e, V 0,151; e o "A05 tem a maior fração em `canonical`" do §3);
  - scripts × localização e referências × localização (só com 1 por dono);
  - fm_estendido × localização;
  - localização × gerador.
- A01 versus A05 em `canonical` pode refletir diferença de reuso entre grupos, não de onde as skills são escritas.

*O que fazer.*
- Repetir o V desses 5 pares numa base em que a regra não age, isto é, nos conteúdos com uma única ocorrência.
- Ou, para os pares que não usam atributos de pasta, usar a ocorrência sorteada.
- Reportar se cada par continua ≥ 0,10.
- Basta uma linha a mais por par na tabela de sensibilidade.

**3. `dens_titulos`: trocar pelo atributo corrigido na análise principal (ponto b do pedido).**

*O que está errado.*
- O erro está declarado com clareza (§2.4, Resumo, §10).
- Mas os dois pares "fortes" com `dens_titulos` continuam na tabela principal como relações fortes.
- 83 das 157 regras estáveis envolvem `dens_titulos`. 109 envolvem `dens_titulos` ou o par mecânico tamanho × código.
- Portanto, metade do que a abordagem 2 produz se apoia numa medida que o próprio Minerador considera defeituosa.

*Por que não é RETROCEDER.*
- O defeito está em `n_titulos` da base. O dicionário diz "linhas de título Markdown", mas o código de `s04` conta comentários `# ` dentro de blocos de código.
- Isso não inviabiliza o resultado: a contagem correta já está calculada no notebook a partir de `conteudos_texto.parquet`, com a mesma regex.
- A correção na base fica como nota para o Engenheiro (ponto 7).

*Por que não basta declarar.*
- Se este fosse o único problema, eu aceitaria com a declaração.
- Como a rodada volta por causa do ponto 1, o custo de trocar é uma linha de código.

*O que fazer.*
- Usar `dens_titulos` com títulos fora de código como atributo principal em V, ρ, resíduos e regras.
- Manter a versão original como errata, com a tabela do §2.4.
- Manter a ressalva de que tamanho × densidade é em boa parte efeito de razão.

**4. "Grupo × reuso desprezível (V = 0,07)" contradiz, sem conciliar, o resultado aceito na 002.**

*O que está errado.*
- O §10 ("Permite") diz que "o grupo não se relaciona com reuso de forma relevante". A 002 (aceita) diz que há "associação pequena (V = 0,07)" e que A01 está sub-representado em 2+ donos sob todas as ponderações (parecer 002, R5).
- As duas leituras usam operacionalizações diferentes: aqui são 4 níveis com `so_catalogo`; lá eram 2 faixas sem ele.
- Além disso, o limiar 0,10 é o mesmo para tabelas com dimensões diferentes. Para grupo × reuso, min(k) − 1 = 3, e V = 0,068 equivale a w ≈ 0,12, que pela convenção de Cohen já é efeito pequeno. A dec. 014 reconhece que o critério é conservador para pares com `grupo`, mas o texto do §10 trata "abaixo do limiar" como "sem relação".

*Por que importa.* A síntese final vai citar as duas rodadas. Do jeito que estão, elas parecem se contradizer.

*O que fazer.* Trocar a frase por algo como:
> "abaixo do limiar desta rodada (V 0,07); a associação pequena concentrada em A01, descrita na 002, não é contradita".

Fazer o mesmo no Resumo.

### Menores (não bloqueiam; corrigir na iteração 2)

**5. Três pares parciais omitidos no §2.1.** Não são "desprezíveis em todas as versões" nem robustos:
- código × fm_estendido (passa em 57% dos sorteios);
- fm_estendido × reuso (40%);
- tamanho × scripts (34%).

O texto conta 19 desprezíveis "em todas as versões", o que está certo pela definição do notebook, mas esses três não aparecem em lugar nenhum do relatório. Basta uma linha.

**6. Não abrir pendência para a dupla sobre variável de origem (ponto e do pedido).**
- A motivação vinha de H4d, que o ponto 1 desfaz.
- A pergunta de popularidade da origem (parecer 002, R7) continua válida como trabalho futuro. Pela diretriz de complexidade mínima, porém, ela não justifica pedido de coluna nova nesta fase, porque nenhum objetivo aceito depende dela.
- Se depois da correção sobrar sinal de localização × reuso, o Minerador descreve a lacuna em limitações, sem pendência.

**7. Nota para o Engenheiro de Dados.** Não bloqueia e não é retrocesso. Pode ser feita quando ele voltar à base, sem nova rodada de mineração.
- **(a) Regra do representante.** Documentar em `dicionario-conteudos.md` (`location_class`) e na dec. 001 que o representante é escolhido por prioridade de classe (`canonical` > `skills-dir` > `other`), com os números deste parecer. A dec. 001 diz que "o representante pode estar [...] numa classe `other` mesmo que haja cópia `canonical` em outro lugar". Isso não ocorre em nenhum dos 638 conteúdos com cópia `canonical` (vale para catálogo, não para classe).
- **(b) `n_titulos`.** Corrigir para excluir linhas dentro de blocos de código, ou corrigir o dicionário para dizer o que a coluna mede.

**8. Escopo da iteração 2.**
- Restringir às mudanças dos pontos 1–5. Sem novos atributos, sem novos cortes e sem nova grade.
- Registrar no relatório o que mudou em relação à iteração 1 (protocolo §7).
- A abordagem 2 pode continuar como está (ponto d do pedido, abaixo).

## Sobre os pontos específicos do pedido

**(c) Critério de relação.**
- Com 59 de 73 testes passando Holm, o p não discrimina. Quem separa relação de ruído é o efeito ≥ 0,10, declarado antes, e a robustez a 1 por dono. Está correto e foi dito no §6.
- A ressalva é a do ponto 4: o limiar único é conservador para tabelas com mais de 2 níveis nos dois lados, e "abaixo do limiar" não deve ser escrito como "sem relação".
- O critério não exige mudança.

**(d) Regras de associação.**
- Acrescentam pouco, e o relatório diz isso com clareza: "não trouxe nenhuma relação forte nova" (§4.4). As estáveis caem nos mesmos pares da abordagem 1, e a discordância (pares com gerador e `so_catalogo`) confirma, por outro caminho, o que depende de megadonos.
- Há dois usos legítimos:
  - localizar scripts → referências dentro de `other`;
  - mostrar uma relação num nível só, sem promovê-la a relação de atributo.
- O relato é honesto.
- O peso de `dens_titulos` nas regras se resolve com o ponto 3.
- Não exijo retirar a abordagem 2: o papel do Minerador pede duas, e ela foi implementada sem pacote novo.

**(e) Localização × reuso.** Ver pontos 1 e 6. A explicação alternativa que o Minerador listou (ferramentas de instalação) era razoável no papel. A explicação que de fato opera, a regra do representante, é mais simples e está nos dados que ele já tinha (`n_ocorr_*`, `ocorrencias.parquet`).

**(f) Proporcionalidade.** Ver critério 7 e ponto 8.

## Errata F1–F4 da 002 (pontos 9–11, R5, R6, R8 do parecer 002)

| Item | Atendido? | Onde |
| --- | --- | --- |
| Ponto 9 (45,7%) | Sim | F1; §1 corrigido |
| Ponto 10 / R5 (A06 frágil) | Sim | F2; Resumo, §2.5 e §7 distinguem A01 robusto de A06 frágil, com os números do parecer 002 |
| Ponto 11 / R7 (popularidade) | Sim | F3; §2.5 condiciona o controle a uma variável de origem e explica a circularidade |
| R6 (não independência) | Sim | F4; §6 com χ² médio 42,0 e p máximo 2,8 × 10⁻⁵ |
| R8 (A02 com ponderação) | Sim | F4; Resumo e §7 ("nem associado nem não associado sem a ponderação") |

A errata atribui os números ao parecer 002 e não os apresenta como saída do notebook. Está correto. Os objetivos 2 e 3 continuam aceitos.

## O que está bem resolvido

Para a iteração 2 não desfazer:
- **Plano antes da execução:** hipóteses prévias e exploratórias separadas, e H4b/H4c reportadas como refutadas.
- **Critério operativo:** efeito ≥ 0,10 mais robustez a 1 por dono, com Holm refeito dentro de cada sorteio.
- **Identificação do que depende de megadonos:** grupo × gerador cai de 0,34 para 0,13; localização × gerador, reuso × gerador, fm_estendido × gerador e grupo × fm_estendido caem abaixo de 0,10. Tudo isso fica fora do "Permite".
- **Pares que só aparecem com 1 por dono,** reportados como tais.
- **Artefato de `dens_titulos`** encontrado, medido e declarado pelo próprio Minerador, com o pós-hoc marcado.
- **H4c e H4b** (reuso não acompanha tamanho nem empacotamento). Não dependem de `localizacao` e se mantêm.
- **Scripts × referências** (ρ 0,35) e **referências × tamanho** (ρ 0,20), robustos.
- **Perfil dos grupos** sempre com a faixa por conteúdo ↔ 1 por dono.
- **Regras implementadas sem pacote novo,** com grade de cortes e estabilidade por dono.
- **Reprodutibilidade:** réplica idêntica.

## Fundamentação do veredito

**Por que REVISAR e não ACEITO.** O ponto 1 compromete a validade do resultado que o relatório apresenta como sustentado e como o mais importante para o objetivo 3. Com uma medida de localização que não depende da regra do representante, a direção prevista se inverte (resíduo +12,3 → −2,9). Não é limitação que se possa declarar ao lado: é uma conclusão errada no "Permite". Deixá-la seguir levaria à síntese final a afirmação de que "conteúdo copiado está mais em caminhos canônicos", que os dados não sustentam.

**Por que não RETROCEDER.** A base está correta e já traz o necessário para a correção (`ocorrencias.parquet`, `n_ocorr_*`). O problema está na escolha de usar a classe do representante como atributo de um conteúdo com muitas cópias, e isso é condução da mineração. Os defeitos de documentação (regra do representante) e de `n_titulos` são do Engenheiro, mas não impedem o resultado (ponto 7).

**Custo da iteração 2.** É baixo. Todos os pontos são mudanças de medida ou de texto dentro do notebook existente, sem técnica nova.

**Iterações.** Esta é a iteração 1 de 3 do objetivo 4.
