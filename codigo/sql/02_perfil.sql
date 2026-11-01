-- Perfilamento agregado (somente leitura). Cada bloco vira um CSV em
-- data/intermediario/02_perfil_<nome>.csv. Granularidade indicada em cada bloco.

-- name: filename_por_classe
-- granularidade: ocorrência e conteúdo (representante)
SELECT filename, location_class,
       COUNT(*) AS ocorrencias,
       SUM(dedup_primary = 1) AS representantes,
       COUNT(DISTINCT file_sha) AS conteudos,
       COUNT(DISTINCT repo_full_name) AS repositorios
FROM artifacts GROUP BY 1, 2 ORDER BY 3 DESC;

-- name: frontmatter_por_classe
-- granularidade: representante (conteúdo)
SELECT location_class, frontmatter_valid, COUNT(*) AS representantes
FROM artifacts WHERE dedup_primary = 1 GROUP BY 1, 2 ORDER BY 1, 2;

-- name: nulos_representantes
-- granularidade: representante. Nulo medido no universo em que o campo deveria existir.
SELECT COUNT(*) AS representantes,
       SUM(content IS NULL) AS content_nulo,
       SUM(frontmatter_valid IS NULL) AS frontmatter_valid_nulo,
       SUM(name IS NULL OR name = '') AS name_nulo_ou_vazio,
       SUM(frontmatter_valid = 1 AND (name IS NULL OR name = '')) AS name_nulo_com_fm_valido,
       SUM(description IS NULL OR description = '') AS description_nula_ou_vazia,
       SUM(frontmatter_valid = 1 AND (description IS NULL OR description = '')) AS description_nula_com_fm_valido,
       SUM(body_chars IS NULL) AS body_chars_nulo,
       SUM(composition_fetched = 1) AS com_composicao,
       SUM(sibling_count IS NULL) AS sibling_count_nulo,
       SUM(composition_truncated = 1) AS composicao_truncada,
       SUM(history_fetched = 1) AS com_historico,
       SUM(history_fetched = 1 AND first_commit_author_type IS NULL) AS hist_sem_tipo_autor,
       SUM(history_fetched = 1 AND first_commit_author_type = '') AS hist_tipo_autor_vazio
FROM artifacts WHERE dedup_primary = 1;

-- name: historico_por_classe
-- granularidade: representante. Cobertura da coleta de histórico.
SELECT location_class, COUNT(*) AS representantes, SUM(history_fetched = 1) AS com_historico,
       ROUND(100.0 * SUM(history_fetched = 1) / COUNT(*), 1) AS pct
FROM artifacts WHERE dedup_primary = 1 GROUP BY 1;

-- name: first_commit_por_mes
-- granularidade: representante com histórico
SELECT substr(first_commit_at, 1, 7) AS mes, COUNT(*) AS representantes
FROM artifacts WHERE dedup_primary = 1 AND history_fetched = 1 GROUP BY 1 ORDER BY 1;

-- name: autor_tipo
-- granularidade: representante com histórico
SELECT COALESCE(first_commit_author_type, '<nulo>') AS first_commit_author_type, COUNT(*) AS representantes
FROM artifacts WHERE dedup_primary = 1 AND history_fetched = 1 GROUP BY 1 ORDER BY 2 DESC;

-- name: discovered_por_dia
-- granularidade: ocorrência
SELECT substr(discovered_at, 1, 10) AS dia, COUNT(*) AS ocorrencias, SUM(dedup_primary = 1) AS representantes
FROM artifacts GROUP BY 1 ORDER BY 1;

-- name: copias_distribuicao
-- granularidade: conteúdo (file_sha)
SELECT n AS ocorrencias_do_conteudo, COUNT(*) AS conteudos
FROM (SELECT file_sha, COUNT(*) AS n FROM artifacts GROUP BY file_sha) GROUP BY n ORDER BY n;

-- name: repos_resumo
-- granularidade: repositório
SELECT COUNT(*) AS repositorios, COUNT(DISTINCT owner) AS donos,
       SUM(stars IS NULL) AS stars_nulo, SUM(stars = 0) AS stars_zero,
       SUM(language IS NULL OR language = '') AS language_vazia,
       SUM(license IS NULL OR license = '') AS license_vazia,
       SUM(description IS NULL OR description = '') AS description_vazia,
       SUM(created_at IS NULL) AS created_nulo, SUM(pushed_at IS NULL) AS pushed_nulo,
       MIN(created_at) AS created_min, MAX(created_at) AS created_max,
       MIN(pushed_at) AS pushed_min, MAX(pushed_at) AS pushed_max,
       MAX(stars) AS stars_max, SUM(is_fork = 1) AS forks_repo
FROM repos;

-- name: repos_estrelas_faixas
-- granularidade: repositório
SELECT CASE WHEN stars IS NULL THEN '<nulo>' WHEN stars = 0 THEN '0' WHEN stars < 10 THEN '1-9'
            WHEN stars < 100 THEN '10-99' WHEN stars < 1000 THEN '100-999' ELSE '1000+' END AS faixa,
       COUNT(*) AS repositorios
FROM repos GROUP BY 1 ORDER BY MIN(COALESCE(stars, -1));

-- name: repos_linguagem_top
-- granularidade: repositório
SELECT COALESCE(NULLIF(language, ''), '<vazia>') AS language, COUNT(*) AS repositorios
FROM repos GROUP BY 1 ORDER BY 2 DESC LIMIT 25;

-- name: repos_licenca
-- granularidade: repositório
SELECT COALESCE(NULLIF(license, ''), '<vazia>') AS license, COUNT(*) AS repositorios
FROM repos GROUP BY 1 ORDER BY 2 DESC LIMIT 25;

-- name: repos_por_conteudos
-- granularidade: repositório (nº de conteúdos distintos da amostra no repo)
SELECT n AS conteudos_no_repo, COUNT(*) AS repositorios
FROM (SELECT repo_full_name, COUNT(DISTINCT file_sha) AS n FROM artifacts GROUP BY 1) GROUP BY n ORDER BY n;

-- name: siblings_resumo
-- granularidade: entrada de arquivo empacotado
SELECT entry_type, content_fetched, COUNT(*) AS entradas, SUM(content IS NOT NULL) AS com_texto,
       SUM(entry_size) AS bytes_declarados, SUM(length(content)) AS chars_texto
FROM artifact_siblings GROUP BY 1, 2;

-- name: composicao_representantes
-- granularidade: representante
SELECT has_scripts, has_references, composition_truncated, COUNT(*) AS representantes,
       AVG(sibling_count) AS sibling_count_medio
FROM artifacts WHERE dedup_primary = 1 GROUP BY 1, 2, 3;
